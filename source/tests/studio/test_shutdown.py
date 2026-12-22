"""Simulate terminal Ctrl+C in an isolated Studio process group."""

import os
import subprocess
import sys
import unittest
from pathlib import Path


@unittest.skipUnless(hasattr(os, "killpg"), "Requires POSIX process groups")
class ShutdownTests(unittest.TestCase):
    def test_ctrl_c_with_idle_fontra_worker(self):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve())],
            start_new_session=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Worker ready", result.stdout)
        self.assertNotIn("KeyboardInterrupt", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    import asyncio
    import signal
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    from fontra.core.subprocess import runInSubProcess

    from sebmono.studio import server

    async def interrupt(app):
        # Wait for a real worker to finish a job before signalling the group.
        worker = await runInSubProcess(os.getpid)
        assert worker != os.getpid()
        print("Worker ready", flush=True)
        asyncio.get_running_loop().call_soon(os.killpg, os.getpid(), signal.SIGINT)

    class TestProjects(server.Projects):
        def setupWebRoutes(self, studio):
            super().setupWebRoutes(studio)
            studio.httpApp.on_startup.append(interrupt)

    with (
        TemporaryDirectory() as work,
        patch.multiple(server, Projects=TestProjects, WORK=Path(work)),
    ):
        server.serve(0)
