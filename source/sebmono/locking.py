import os
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def locked(directory: Path):
    """Use a kernel lock so a terminated process never leaves a stale lock."""
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        yield
