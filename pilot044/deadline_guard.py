"""Isolated, single-flight dubbing deadline guard. No model imports.
Caller serializes choose() calls in source order. Job writes only private output.
Original media must be ready before choose(). Not wired into pilot034 yet.
"""
from concurrent.futures import ThreadPoolExecutor,TimeoutError
from dataclasses import dataclass
from pathlib import Path
import time

@dataclass(frozen=True)
class Decision:
    mode:str
    reason:str
    path:Path
    details:object=None

class DeadlineGuard:
    def __init__(self):
        self._pool=ThreadPoolExecutor(max_workers=1)
        self._job=None
        self._closed=False

    def choose(self,source,target,cutoff,work,verify):
        source,target=Path(source),Path(target)
        def original(reason):return Decision("original",reason,source)
        if self._closed:raise RuntimeError("closed")
        if source==target:raise ValueError("private output must differ")
        if time.monotonic()>=cutoff:return original("deadline")
        # No queued AI tasks: a slow job may finish privately, but never delays the next item.
        if self._job is not None and not self._job.done():return original("worker-busy")
        def run():
            details=work()
            if time.monotonic()>=cutoff:return False,"deadline",None
            if not verify():return False,"mux-check",None
            return True,"ready",details
        self._job=self._pool.submit(run)
        try:
            valid,reason,details=self._job.result(timeout=max(0,cutoff-time.monotonic()))
        except TimeoutError:
            return original("deadline")
        except Exception as exc:
            return original(type(exc).__name__)
        if time.monotonic()>cutoff:return original("deadline")
        if not valid:return original(reason)
        if not target.is_file():return original("missing-output")
        return Decision("dub","ready",target,details)

    def close(self):
        # Wait before caller deletes private files. Running AI cannot be killed by Future.cancel().
        self._closed=True
        self._pool.shutdown(wait=True,cancel_futures=True)
