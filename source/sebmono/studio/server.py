"""Loopback-only SebMono Design Studio with a bundled Fontra editor."""

import asyncio
import signal
from concurrent.futures import ProcessPoolExecutor

from aiohttp import web
from fontra.core import subprocess as fontra_workers
from fontra.core.server import FontraServer
from fontra.filesystem.projectmanager import FileSystemProjectManager

from sebmono.engine import metadata
from sebmono.engine.extensions import FEATURES, EXTRA
import unicodedata2
from sebmono.engine.model import CMAP, FACES
from sebmono.paths import ROOT, UI, WORK
from sebmono.studio.projects import handle


class Projects(FileSystemProjectManager):
    def setupWebRoutes(self, server):
        self.mutex = asyncio.Lock()
        app = server.httpApp
        host = f"127.0.0.1:{server.httpPort}"

        @web.middleware
        async def local(request, handler):
            origin = request.headers.get("Origin")
            if (
                request.host != host
                or origin
                and origin != "http://" + host
                or (request.method != "GET" or request.path == "/websocket")
                and origin != "http://" + host
            ):
                raise web.HTTPForbidden()
            return await handler(request)

        app.middlewares.append(local)
        app.router.add_get("/studio", self.index)
        app.router.add_get("/studio/config", self.config)
        app.router.add_get("/studio/proof/{stem}", self.proof)
        app.router.add_post("/studio/{action}", self.action)
        app.router.add_static("/ui", UI)

    async def index(self, request):
        return web.FileResponse(UI / "index.html")

    async def config(self, request):
        return web.json_response(
            {
                "families": list(metadata.SIZES),
                "built": [
                    key
                    for key, face in FACES.items()
                    if (ROOT / face.path("WOFF2")).is_file()
                ],
                "styles": [
                    "Regular",
                    "Italic",
                    "Medium",
                    "MediumItalic",
                    "SemiBold",
                    "SemiBoldItalic",
                    "Bold",
                    "BoldItalic",
                ],
                "features": FEATURES,
                "alternates": list(EXTRA),
                "unicode": {
                    str(v): unicodedata2.name(chr(v), "") for v in CMAP.values()
                },
                "cmap": {str(v): n for n, v in CMAP.items()},
            }
        )

    async def proof(self, request):
        face = FACES.get(request.match_info["stem"])
        if face is None:
            raise web.HTTPNotFound()
        path = ROOT / face.path("WOFF2")
        if not path.is_file():
            raise web.HTTPNotFound()
        return web.FileResponse(path, headers={"Cache-Control": "no-cache"})

    async def action(self, request):
        try:
            async with self.mutex:
                result = await asyncio.to_thread(
                    handle, request.match_info["action"], await request.json()
                )
            return web.json_response(result)
        except (ValueError, TypeError, KeyError, OSError) as exc:
            return web.json_response(dict(error=str(exc)), status=409)

    def _getProjectPath(self, path):
        result = super()._getProjectPath(path)
        if (
            result
            and result.suffix == ".ufo"
            and result.stem in FACES
            and result.parent.parent == self.rootPath
        ):
            return result
        return None


def serve(port):
    WORK.mkdir(exist_ok=True)
    srv = FontraServer(
        host="127.0.0.1", httpPort=port, projectManager=Projects(rootPath=WORK)
    )
    srv.setup()
    print(f"SebMono Studio  http://127.0.0.1:{port}/studio", flush=True)
    # Fontra lazily creates a shared executor without a worker initializer.
    # Let aiohttp handle Ctrl+C and Fontra's shutdown hook stop the workers.
    if fontra_workers._processPool is None:
        fontra_workers._processPool = ProcessPoolExecutor(
            initializer=signal.signal, initargs=(signal.SIGINT, signal.SIG_IGN)
        )
    try:
        srv.run(showLaunchBanner=False)
    finally:
        # Also release the executor if startup fails before the hook runs.
        fontra_workers.shutdownProcessPool()
