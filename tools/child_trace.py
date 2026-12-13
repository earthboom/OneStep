"""Contain a declared Windows process family and attribute live checkpoints by PID."""
import ctypes
from ctypes import wintypes as w
import struct
import subprocess
import time

import check_evidence as evidence
from module_trace import Trace, kernel


class Accounting(ctypes.Structure):
    _fields_ = [("times", ctypes.c_longlong * 4), ("faults", w.DWORD),
                ("total", w.DWORD), ("active", w.DWORD), ("terminated", w.DWORD)]


class ProcessEntry(ctypes.Structure):
    _fields_ = [("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD),
                ("heap", ctypes.c_size_t), ("module", w.DWORD), ("threads", w.DWORD),
                ("parent", w.DWORD), ("priority", w.LONG), ("flags", w.DWORD),
                ("exe", w.WCHAR * 260)]


def parent_pid(pid):
    import _winapi
    snapshot = kernel("CreateToolhelp32Snapshot", w.HANDLE, w.DWORD, w.DWORD)(2, 0)
    if snapshot == w.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        entry = ProcessEntry()
        entry.size = ctypes.sizeof(entry)
        first, following = [kernel("Process32" + op + "W", w.BOOL, w.HANDLE, ctypes.POINTER(ProcessEntry))
                            for op in ("First", "Next")]
        ok = first(snapshot, ctypes.byref(entry))
        while ok:
            if entry.pid == pid:
                return entry.parent
            ok = following(snapshot, ctypes.byref(entry))
        raise ValueError("Cannot establish parent process")
    finally:
        _winapi.CloseHandle(snapshot)


class ChildTrace(Trace):
    def __init__(self, stack, root, builds, children, by_pid, task_compiler=None):
        import _winapi
        super().__init__(stack, root, builds)
        self.stack = stack
        self.expected = {root / n: n for n in children}
        self.children = children
        self.by_pid = by_pid
        self.handles = {}
        self.results = {}
        self.events = []
        self.tasks = []
        self.receiver = None
        self.env.pop("ONESTEP_RECEIVER", None)
        if task_compiler:
            self.managed = task_compiler in evidence.MANAGED
        self.completed = set()
        self.job = kernel("CreateJobObjectW", w.HANDLE, ctypes.c_void_p, w.LPCWSTR)(None, None)
        if not self.job:
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(_winapi.CloseHandle, self.job)

    def attach(self, process):
        # Assign while suspended. Descendants inherit this private job.
        if not kernel("AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)(self.job, process):
            raise ctypes.WinError(ctypes.get_last_error())

    def register(self, pid, parent):
        import _winapi
        from binary_evidence import process_image
        handle = _winapi.OpenProcess(0x100000 | 0x400 | 0x10, False, pid)
        self.stack.callback(_winapi.CloseHandle, handle)
        member = w.BOOL()
        belongs = kernel("IsProcessInJob", w.BOOL, w.HANDLE, w.HANDLE, ctypes.POINTER(w.BOOL))
        if not belongs(handle, self.job, ctypes.byref(member)) or not member.value:
            raise ValueError("Checkpoint is outside the verification job")
        actual_parent = parent_pid(pid)
        if not self.by_pid and actual_parent != parent:
            raise ValueError("Checkpoint is not from a direct child of the verified process")
        path = process_image(handle)
        name = self.expected.get(path)
        key = str(pid) if self.by_pid else name
        if not name or key in self.results:
            raise ValueError(f"Unexpected or repeated child image: {path}")
        digest = evidence.file_digest(path)
        if digest != self.children[name]["sha256"]:
            raise ValueError(f"Child image differs from build: {name}")
        image = dict(pid=pid, path=str(path), sha256=digest, method="QueryFullProcessImageNameW")
        # Retain the OS handle until the whole job is done, even after this PID exits.
        item = dict(image=image, parent_pid=actual_parent, trace_id=self.token, loaded={})
        if self.by_pid:
            item["exe"] = name
            item["first_event"] = len(self.events)
        self.results[key] = item
        self.handles[pid] = handle, item

    def receive(self, process, pid):
        # Both probes send bounded, NUL-terminated UTF-16 fields. An empty argument
        # must survive, including when it is the last element.
        tag, sender, size = struct.unpack_from("<III", self.shared)
        work = tag == 0xffffffff
        owner = sender if work else self.sender()
        if owner == pid:
            handle, loaded = process, self.observed
        else:
            if owner not in self.handles:
                self.register(owner, pid)
            handle, item = self.handles[owner]
            loaded = item["loaded"]
        if owner in self.completed:
            raise ValueError(f"PID {owner}: checkpoint after final work result")
        if not work:
            self.observe(handle, owner, loaded)
            return
        if size < 2 or size > len(self.shared) - 12 or size % 2:
            raise ValueError("Invalid work checkpoint size")
        payload = self.shared[12:12 + size].decode("utf-16-le")
        if not payload.endswith("\0"):
            raise ValueError("Truncated work checkpoint")
        fields = payload[:-1].split("\0")
        event = dict(pid=owner, trace_id=self.token, kind=fields[0])
        if fields[0] == "queue" and len(fields) == 5:
            event.update(exe=fields[1], id=fields[2], type=fields[3], input=fields[4])
        elif fields[0] == "start" and len(fields) >= 4:
            event.update(id=fields[1], type=fields[2], input=fields[3], argv=fields[4:])
        elif fields[0] == "finish" and len(fields) == 3:
            event.update(id=fields[1], value=fields[2])
        elif fields[0] == "dispatch" and len(fields) == 3:
            event.update(exe=fields[1], id=fields[2])
        elif fields[0] == "begin":
            event.update(argv=fields[1:])
        elif fields[0] == "result" and len(fields) == 2:
            event.update(value=fields[1])
            self.completed.add(owner)
        else:
            raise ValueError("Malformed work checkpoint")
        if fields[0] in ("queue", "start", "finish"):
            self.tasks.append(event)
        else:
            self.events.append(event)
        if not kernel("SetEvent", w.BOOL, w.HANDLE)(self.ack):
            raise ctypes.WinError(ctypes.get_last_error())

    def wait(self, process, pid, timeout, cmd):
        import _winapi
        query = kernel("QueryInformationJobObject", w.BOOL, w.HANDLE, w.INT, ctypes.c_void_p,
                       w.DWORD, ctypes.c_void_p)
        accounting = Accounting()
        deadline = time.monotonic() + timeout
        try:
            while True:
                if not query(self.job, 1, ctypes.byref(accounting), ctypes.sizeof(accounting), None):
                    raise ctypes.WinError(ctypes.get_last_error())
                if not accounting.active:
                    break
                remaining = int(1000 * (deadline - time.monotonic()))
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(cmd, timeout)
                # The parent can finish before a short-lived worker reports or exits.
                events = [self.ready]
                if self.receiver:
                    events.append(self.receiver.pending.event)
                which = _winapi.WaitForMultipleObjects(events, False, min(remaining, 25))
                if which == 0:
                    self.receive(process, pid)
                elif which == 1:
                    self.receiver.advance(process, pid)
            self.count = accounting.total
            for handle, item in self.handles.values():
                if _winapi.WaitForSingleObject(handle, 5000) != 0:
                    raise subprocess.TimeoutExpired(cmd, timeout)
                item["exit"] = _winapi.GetExitCodeProcess(handle)
        except BaseException:
            # Only this run's job, never a process located by name.
            terminate = kernel("TerminateJobObject", w.BOOL, w.HANDLE, w.UINT)
            if not terminate(self.job, 1):
                raise ctypes.WinError(ctypes.get_last_error())
            cleanup = time.monotonic() + 5
            while True:
                if not query(self.job, 1, ctypes.byref(accounting), ctypes.sizeof(accounting), None):
                    raise ctypes.WinError(ctypes.get_last_error())
                if not accounting.active:
                    break
                if time.monotonic() >= cleanup:
                    raise ValueError("Verification job did not stop after cancellation")
                time.sleep(0.01)
            # Job accounting can reach zero before the process handle signals.
            # Wait here so outer cleanup cannot terminate it twice and hide the cause.
            if _winapi.WaitForSingleObject(process, 5000) != 0:
                raise ValueError("Host did not stop after job cancellation")
            raise
