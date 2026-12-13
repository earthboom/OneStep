"""Cooperative checkpoints for native Windows modules and managed assemblies."""
from contextlib import ExitStack
import ctypes
from ctypes import wintypes as w
import mmap
import os
from pathlib import Path
import struct
import subprocess
import time
import uuid

import check_evidence as evidence


MESSAGE = struct.Struct("<IQ128s")


def kernel(name, result, *args):
    fn = getattr(ctypes.WinDLL("kernel32", use_last_error=True), name)
    fn.argtypes = args
    fn.restype = result
    return fn


def loaded_path(process, module):
    query = kernel("K32GetModuleFileNameExW", w.DWORD, w.HANDLE, w.HMODULE, w.LPWSTR, w.DWORD)
    buf = ctypes.create_unicode_buffer(32768)
    n = query(process, module, buf, len(buf))
    if not n or n >= len(buf):
        raise ValueError("Could not resolve live module path")
    return Path(buf.value).resolve(strict=True)


class Trace:
    def __init__(self, stack: ExitStack, root, builds):
        import _winapi
        self.paths = {root / name: name for name in builds}
        self.builds = builds
        self.observed = {}
        self.token = uuid.uuid4().hex
        self.env = dict(os.environ, ONESTEP_TRACE=self.token)
        prefix = "Local\\OneStep-" + self.token
        self.managed = bool(builds) and "mvid" in next(iter(builds.values()))
        size = 131072  # Also holds variable-length argument and result records.
        self.shared = stack.enter_context(mmap.mmap(-1, size, tagname=prefix))
        create = kernel("CreateEventW", w.HANDLE, ctypes.c_void_p, w.BOOL, w.BOOL, w.LPCWSTR)

        def event(suffix):
            h = create(None, False, False, prefix + suffix)
            if not h:
                raise ctypes.WinError(ctypes.get_last_error())
            stack.callback(_winapi.CloseHandle, h)
            return h

        self.ready = event("-ready")
        self.ack = event("-ack")

    def checkpoint(self, process, pid):
        if self.managed:
            length = int.from_bytes(self.shared[:4], "little")
            if not 0 < length <= len(self.shared) - 4:
                raise ValueError("Invalid CLR checkpoint size")
            fields = self.shared[4:4 + length].decode("utf-8").split("\0")
            owner, location, assembly, mvid, function = fields
            if owner != str(pid) or not Path(location).is_absolute():
                raise ValueError("Wrong process or missing assembly location")
            identity = dict(method="CLR.Module", assembly=assembly, mvid=mvid)
            return Path(location), function, identity
        owner, base, symbol = MESSAGE.unpack(self.shared[:MESSAGE.size])
        if owner != pid or not base:
            raise ValueError("Wrong process or missing module handle")
        function = symbol.split(b"\0", 1)[0].decode("ascii")
        return loaded_path(process, base), function, dict(method="K32GetModuleFileNameExW")

    def wait(self, process, pid, timeout, cmd):
        import _winapi
        deadline = time.monotonic() + timeout
        while True:
            remaining = max(0, int(1000 * (deadline - time.monotonic())))
            if not remaining:
                raise subprocess.TimeoutExpired(cmd, timeout)
            signal = _winapi.WaitForMultipleObjects([process, self.ready], False, remaining)
            if signal == 0:
                return
            if signal != 1:
                raise subprocess.TimeoutExpired(cmd, timeout)
            self.observe(process, pid, self.observed)

    def sender(self):
        if self.managed:
            raw = self.shared[4:16].split(b"\0", 1)[0]
            if not raw.isdigit() or int(raw) > 0xffffffff:
                raise ValueError("Invalid CLR checkpoint PID")
            return int(raw)
        return MESSAGE.unpack(self.shared[:MESSAGE.size])[0]

    def observe(self, process, pid, observed):
        acknowledge = kernel("SetEvent", w.BOOL, w.HANDLE)
        path, function, identity = self.checkpoint(process, pid)
        name = self.paths.get(path)
        if not name:
            raise ValueError(f"Unexpected module image: {path}")
        if self.managed and any(identity[k] != self.builds[name][k] for k in ("assembly", "mvid")):
            raise ValueError(f"Loaded assembly differs from the build: {name}")
        if name not in observed:
            digest = evidence.file_digest(path)
            if digest != self.builds[name]["sha256"]:
                raise ValueError("Loaded module differs from the build")
            observed[name] = dict(path=str(path), pid=pid, sha256=digest, trace_id=self.token,
                                  functions=[], **identity)
        functions = observed[name]["functions"]
        if function and function not in functions:
            functions.append(function)
            if self.managed:
                observed[name]["method"] = "CLR.StackFrame"
        if not acknowledge(self.ack):
            raise ctypes.WinError(ctypes.get_last_error())
