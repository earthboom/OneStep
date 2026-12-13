"""Local, one-request-per-connection Windows result receiver."""
import ctypes
from ctypes import wintypes as w
import hashlib
import os

import check_evidence as evidence
import effect_evidence
from module_trace import kernel


class Receiver:
    """Drive overlapped pipe operations on the trace loop, with the same job deadline."""

    def __init__(self, trace, root, inputs):
        import _winapi as win
        self.trace = trace
        self.host = inputs["argv"][0]
        source = inputs["tasks"]["receiver"]
        digest = inputs["targets"][source]
        queue = evidence.read(evidence.document(root, source), digest)
        before = dict(phase="before", trace_id=trace.token, tasks=queue, state={}, commits=[])
        effect_evidence.snapshot(before, "before", trace.token)
        for key, job in queue.items():
            if job["effects"] != {"out:" + key: {"result": True}}:
                raise ValueError("Receiver needs one out:<task> result per assignment")
        self.proof = dict(source=source, sha256=digest, before=before)
        self.path = root / effect_evidence.destination(trace.token)
        self.rows = {}
        self.rejected = []
        pipe = "OneStep-Results-" + trace.token
        trace.env["ONESTEP_RECEIVER"] = pipe
        # First instance only, local clients only, message boundaries preserved.
        self.handle = win.CreateNamedPipe(
            "\\\\.\\pipe\\" + pipe,
            win.PIPE_ACCESS_DUPLEX | win.FILE_FLAG_OVERLAPPED | win.FILE_FLAG_FIRST_PIPE_INSTANCE,
            win.PIPE_TYPE_MESSAGE | win.PIPE_READMODE_MESSAGE | 0x8, 1, 64, 65536, 5000, 0)
        trace.stack.callback(win.CloseHandle, self.handle)
        self.output = trace.stack.enter_context(self.path.open("xb"))
        self.pending = None
        trace.stack.callback(self.cancel)
        self.connect()

    def connect(self):
        import _winapi as win
        self.step = "connect"
        self.pending = win.ConnectNamedPipe(self.handle, overlapped=True)

    def cancel(self):
        if self.pending is not None:
            self.pending.cancel()
            self.pending.GetOverlappedResult(True)
            self.pending = None

    def peer(self, process, pid):
        import _winapi as win
        client = w.DWORD()
        query = kernel("GetNamedPipeClientProcessId", w.BOOL, w.HANDLE, ctypes.POINTER(w.DWORD))
        if not query(self.handle, ctypes.byref(client)):
            raise ctypes.WinError(ctypes.get_last_error())
        owner = client.value
        if owner == pid:
            handle, exe = process, self.host
        elif owner in self.trace.handles:
            handle, item = self.trace.handles[owner]
            exe = item["exe"]
        else:
            raise ValueError("Receiver client is not a verified process")
        member = w.BOOL()
        belongs = kernel("IsProcessInJob", w.BOOL, w.HANDLE, w.HANDLE, ctypes.POINTER(w.BOOL))
        if (not belongs(handle, self.trace.job, ctypes.byref(member)) or not member.value
                or kernel("GetProcessId", w.DWORD, w.HANDLE)(handle) != owner
                or win.WaitForSingleObject(handle, 0) != win.WAIT_TIMEOUT):
            raise ValueError("Receiver client is outside the live verification job")
        return owner, exe

    def commit(self, message, process, pid):
        owner, exe = self.peer(process, pid)
        fields = message.decode("utf-16-le").split("\0")
        if len(fields) != 4:
            raise ValueError("Receiver requires exactly ID, type, input and result")
        key, kind, value, result = fields
        job = self.proof["before"]["tasks"].get(key)
        if not job or key in self.rows or (exe, kind, value) != (job["exe"], job["type"], job["input"]):
            self.rejected.append(dict(id=key, pid=owner, exe=exe))
            return b"\x00"
        row = dict(id=key, trace_id=self.trace.token, pid=owner, type=kind, input=value,
                   result=result, targets=["out:" + key])
        self.output.write(effect_evidence.encode_commit(row))
        self.output.flush()
        os.fsync(self.output.fileno())
        self.rows[key] = row
        return b"\x01"

    def advance(self, process, pid):
        import _winapi as win
        pending, self.pending = self.pending, None
        try:
            size, error = pending.GetOverlappedResult(True)
            if error:
                raise ctypes.WinError(error)
            if self.step == "read":
                ack = self.commit(pending.getbuffer(), process, pid)
                self.step = "ack"
                self.pending, _ = win.WriteFile(self.handle, ack, overlapped=True)
            else:
                if self.step == "close" or (self.step == "ack" and size != 1):
                    raise ValueError("Unexpected receiver traffic")
                # Wait for client closure before disconnecting to avoid losing the ACK.
                self.step = "close" if self.step == "ack" else "read"
                self.pending, _ = win.ReadFile(self.handle, 65536, overlapped=True)
        except OSError as exc:
            if self.step != "close" or exc.winerror not in (109, 232, 233):
                raise
            if not kernel("DisconnectNamedPipe", w.BOOL, w.HANDLE)(self.handle):
                raise ctypes.WinError(ctypes.get_last_error())
            self.connect()

    def finish(self):
        self.output.close()
        before = self.proof["before"]
        data = self.path.read_bytes()
        if data != b"".join(map(effect_evidence.encode_commit, self.rows.values())):
            raise ValueError("Stored output differs from receiver commits")
        self.proof["after"] = dict(before, phase="after", commits=list(self.rows.values()),
                                   state={"out:" + k: v["result"] for k, v in self.rows.items()})
        self.proof["receiver"] = dict(method=effect_evidence.METHOD, pid=os.getpid(),
                                      path=self.path.name, sha256=hashlib.sha256(data).hexdigest(),
                                      rejected=self.rejected)
        return self.proof
