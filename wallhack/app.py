"""FastAPI application: JSON API, WebSocket stream and static dashboard."""
import asyncio
import json
import logging
import platform
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import __version__
from .config import LOCAL_HOSTS, Config, load_config
from . import game, judge, llm, pairing, qr, rfmodel
from .logging_setup import REQUEST_ID_HEADER, ErrorLog, new_request_id, request_id_var
from .runtime import WS_EVENTS_PER_FRAME, WS_TICK_S, Runtime
from .twin import TwinError

MAX_BODY_BYTES = 1_000_000


def _twin_body_limit() -> int:
    """Largest PUT /api/twin body: every floor at its limits (background image, walls, openings and the other lists
    at twin_json_bytes_per_item each, voids included) plus the interferer list and a fixed overhead. All inputs are rf-config.json limits."""
    lim = rfmodel.LIMITS
    items = lim["max_walls_per_floor"] + lim["max_openings_per_floor"] + 6 * lim["max_items_per_list"]
    per_floor = lim["max_background_chars"] + items * lim["twin_json_bytes_per_item"]
    sources = rfmodel.EXTERNAL["max_sources"] * lim["twin_json_bytes_per_item"]
    return lim["max_floors"] * per_floor + sources + lim["twin_body_overhead_bytes"]


MAX_TWIN_BODY_BYTES = _twin_body_limit()
MAX_CONCURRENT_TWIN_PUTS = rfmodel.LIMITS["max_concurrent_twin_puts"]

STATIC = Path(__file__).parent / "static"
log = logging.getLogger("wallhack")


class SettingsUpdate(BaseModel):
    source: Optional[str] = None
    scenario: Optional[str] = None
    sensitivity: Optional[float] = None


def create_app(config: Optional[Config] = None) -> FastAPI:
    config = config or load_config()
    runtime = Runtime(config)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if config.background:
            runtime.start()
        yield
        runtime.stop()

    app = FastAPI(title="Wallhack WiFi sensing", version=__version__, lifespan=lifespan)
    app.state.runtime = runtime
    if config.lan:
        # LAN opt-in: the host names are unknown, so a random pairing token guards every non-loopback request.
        app.state.pair_token = pairing.new_token()
        lan_hosts = ["localhost", "127.0.0.1", "::1", pairing.lan_address()]
        if config.host not in lan_hosts and config.host != "0.0.0.0":
            lan_hosts.append(config.host)
        app.add_middleware(pairing.PairingMiddleware, token=app.state.pair_token, allowed_hosts=lan_hosts)
    elif config.host in LOCAL_HOSTS:
        # Blocks DNS rebinding: a loopback server must only answer to its own names.
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

    started = time.monotonic()
    errors = ErrorLog()

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        """Give every request an id (echoed in X-Request-ID), log one line per API call, count server errors and
        turn an unhandled exception into explanatory JSON. Query strings and bodies are never logged."""
        rid = new_request_id(request.headers.get(REQUEST_ID_HEADER))
        token = request_id_var.set(rid)
        t0 = time.monotonic()
        try:
            try:
                response = await call_next(request)
                if response.status_code >= 500:
                    errors.record("http_%d" % response.status_code)
            except Exception:
                log.exception("unhandled error in %s %s", request.method, request.url.path)
                errors.record("unhandled_exception")
                response = JSONResponse(status_code=500, content={
                    "error": "internal_error", "request_id": rid,
                    "detail": "The server hit an unexpected error. Nothing was changed by this request. "
                              "Quote the request_id when reporting it; the server log has the details."})
            response.headers[REQUEST_ID_HEADER] = rid
            if request.url.path.startswith("/api/"):
                log.info("%s %s -> %d", request.method, request.url.path, response.status_code,
                         extra={"method": request.method, "path": request.url.path, "status": response.status_code,
                                "duration_ms": round((time.monotonic() - t0) * 1000, 1)})
            return response
        finally:
            request_id_var.reset(token)

    @app.get("/api/diagnostics")
    def diagnostics(request: Request):
        """Version, limits, uptime and recent error counts for the person running the app. Local only: refused for
        non-loopback clients and for requests carrying an Origin header. Holds no keys, tokens, paths or addresses."""
        if not pairing.is_loopback(request.client.host if request.client else None):
            raise HTTPException(status_code=403, detail="diagnostics are only shown on the host machine")
        if request.headers.get("origin") is not None:
            raise HTTPException(status_code=403, detail="diagnostics are not available to cross-origin requests")
        lim = rfmodel.LIMITS
        return {"version": __version__, "python": platform.python_version(), "platform": platform.system(),
                "uptime_s": round(time.monotonic() - started, 1),
                "source": runtime.source, "lan": config.lan, "history_enabled": config.history_enabled,
                "llm_provider": config.llm_provider or "off", "log_json": config.log_json,
                "limits": {"max_json_body_bytes": MAX_BODY_BYTES, "max_twin_body_bytes": MAX_TWIN_BODY_BYTES,
                           "max_concurrent_twin_puts": MAX_CONCURRENT_TWIN_PUTS, "max_floors": lim["max_floors"],
                           "max_walls_per_floor": lim["max_walls_per_floor"]},
                "errors": errors.recent()}

    @app.get("/api/status")
    def status():
        return runtime.status()

    @app.get("/api/samples")
    def samples(limit: int = Query(200, ge=1, le=6000), link: Optional[str] = None, since: int = 0):
        with runtime.lock:
            rows = [s for s in runtime.samples if s["seq"] > since and (link is None or s["link"] == link)]
        return rows[-limit:]

    @app.get("/api/events")
    def events(limit: int = Query(100, ge=1, le=500)):
        with runtime.lock:
            return [e.as_dict() for e in list(runtime.engine.events)[-limit:]][::-1]

    @app.get("/api/links")
    def links():
        with runtime.lock:
            return runtime.engine.link_states()

    @app.get("/api/zones")
    def zones():
        with runtime.lock:
            return list(runtime.engine.zones().values())

    @app.get("/api/environment")
    def environment():
        """Environment readings, or null when no sensors are configured and the source is real."""
        return runtime.environment()

    @app.get("/api/vitals")
    def vitals():
        return runtime.vitals()

    @app.get("/api/settings")
    def get_settings():
        return runtime.settings()

    def require_same_origin(request: Request) -> None:
        origin = request.headers.get("origin")
        if origin is not None and urlparse(origin).netloc != request.headers.get("host"):
            raise HTTPException(status_code=403, detail="cross-origin request refused")

    @app.post("/api/calibrate")
    def calibrate(request: Request):
        """Reset learned baselines. Run it while the monitored space is empty and still."""
        require_same_origin(request)
        runtime.calibrate()
        return {"calibrated": True}

    @app.post("/api/settings")
    async def post_settings(request: Request):
        require_same_origin(request)
        require_json(request)
        try:
            update = SettingsUpdate(**(await read_json(request)))
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=f"invalid settings: {exc}")
        try:
            await run_in_threadpool(runtime.update_settings, update.source, update.scenario, update.sensitivity)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
        return runtime.settings()

    async def read_json(request: Request, max_bytes: int = MAX_BODY_BYTES):
        """Parse a JSON body, refusing more than max_bytes before it is fully buffered."""
        declared = request.headers.get("content-length", "")
        if declared.isdigit() and int(declared) > max_bytes:
            raise HTTPException(status_code=413, detail="request body too large")
        chunks, size = [], 0
        async for chunk in request.stream():
            size += len(chunk)
            if size > max_bytes:
                raise HTTPException(status_code=413, detail="request body too large")
            chunks.append(chunk)
        try:
            return json.loads(b"".join(chunks))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=f"invalid JSON: {exc}")

    def require_json(request: Request) -> None:
        # Requiring JSON forces a CORS preflight for cross-site pages, which this server never approves.
        if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
            raise HTTPException(status_code=415, detail="Content-Type must be application/json")

    twin_puts_running = {"n": 0}

    @app.get("/api/twin")
    def get_twin():
        return runtime.get_twin()

    @app.put("/api/twin")
    async def put_twin(request: Request):
        require_same_origin(request)
        require_json(request)
        if twin_puts_running["n"] >= MAX_CONCURRENT_TWIN_PUTS:
            raise HTTPException(status_code=429, headers={"Retry-After": "1"},
                                detail=f"Too many twin uploads at once (limit {MAX_CONCURRENT_TWIN_PUTS}); retry shortly")
        twin_puts_running["n"] += 1      # no await between check and increment, so the event loop cannot interleave
        try:
            body = await read_json(request, MAX_TWIN_BODY_BYTES)
            return await run_in_threadpool(runtime.set_twin, body)
        except TwinError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
        finally:
            twin_puts_running["n"] -= 1

    @app.get("/api/rf/coverage")
    def rf_coverage(floor: Optional[str] = None, cell_m: float = Query(rfmodel.DEFAULT_CELL_M, ge=0.1, le=5.0),
                    band: Optional[str] = None, mode: str = "basic"):
        """Estimated WiFi coverage grid from the twin. A MODEL, labelled as such.

        `band` (2.4, 5 or 6) overrides every AP's band; `mode` is basic, enhanced or multipath.
        """
        try:
            if band is not None:
                rfmodel.check_band(band)
            rfmodel.check_mode(mode)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
        twin = runtime.get_twin()
        try:
            return rfmodel.coverage_grid(twin, floor or twin["floors"][0]["id"], cell_m, band=band, mode=mode)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc))

    @app.get("/api/rf/config")
    def rf_config():
        """The shared RF configuration (bands, materials, tables). Typical estimates, not measurements."""
        return rfmodel.CONFIG

    @app.get("/api/history")
    def history(t_from: float = Query(0.0, alias="from", ge=0), to: Optional[float] = Query(None, ge=0),
                step: float = Query(5.0, gt=0)):
        """Downsampled local history for the current session: occupancy, motion, vitals, signal, air."""
        if runtime.history is None:
            raise HTTPException(status_code=404, detail="history is disabled (history_enabled=false)")
        try:
            return {"session_t": runtime.engine.last_t, "step": step,
                    "rows": runtime.history.query(t_from, to, step)}
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

    game_scenario = game.build_scenario()   # deterministic and small, so build it once

    @app.get("/api/game/scenario")
    def game_scenario_endpoint():
        """Apartment placement game: precomputed per-candidate RSSI grids (model estimates)."""
        return game_scenario

    @app.get("/api/health")
    def health_mode():
        return runtime.health()

    @app.get("/api/insights")
    def insights():
        return runtime.insights()

    @app.post("/api/insights/explain")
    async def explain_insights(request: Request):
        """Optional LLM rewording of the rule findings. Cloud providers need confirm_off_device=true."""
        require_same_origin(request)
        require_json(request)
        body = await read_json(request)
        confirm = isinstance(body, dict) and body.get("confirm_off_device") is True
        try:
            return await run_in_threadpool(runtime.explain_insights, confirm)
        except llm.LlmError as exc:
            raise HTTPException(status_code=409, detail=str(exc))

    @app.post("/api/planner/explain")
    async def explain_planner(request: Request):
        """Plain-language explanation of planner advice, grounded on the engine numbers in the body.
        Works with the LLM off (deterministic rules). Cloud providers need confirm_off_device=true."""
        require_same_origin(request)
        require_json(request)
        body = await read_json(request)
        confirm = isinstance(body, dict) and body.get("confirm_off_device") is True
        try:
            return await run_in_threadpool(runtime.explain_planner, body, confirm)
        except llm.LlmError as exc:
            status = 409 if "off-device" in str(exc) else 422
            raise HTTPException(status_code=status, detail=str(exc))

    @app.get("/api/scores")
    def scores():
        return {"scores": runtime.scores(), "label": "Coverage is a model estimate; the rest are live readings."}

    @app.get("/api/pair")
    def pair(request: Request):
        """Pairing URL for the mobile companion. Only the host machine itself may read it."""
        if not config.lan:
            raise HTTPException(status_code=404, detail="LAN mode is off. Start with --lan to pair a phone.")
        if not pairing.is_loopback(request.client.host if request.client else None):
            raise HTTPException(status_code=403, detail="the pairing URL is only shown on the host machine")
        if request.headers.get("origin") is not None:
            # Browsers attach Origin to cross-site fetches; the owner's own page does a plain same-origin GET.
            raise HTTPException(status_code=403, detail="the pairing URL is not available to cross-origin requests")
        url = f"http://{pairing.lan_address()}:{config.port}{pairing.PAIR_PATH}?token={app.state.pair_token}"
        return {"url": url, "qr": qr.encode(url),
                "note": "Open on your phone while on the same network. Treat it like a password."}

    @app.get("/api/judge")
    def judge_data():
        return judge.judge_report()

    @app.get(pairing.PAIR_PATH, include_in_schema=False)
    def pair_exchange(token: str = ""):
        """Swap the token in the URL for an HttpOnly cookie, then drop it from the address bar."""
        if not config.lan or not pairing.token_matches(token, app.state.pair_token):
            raise HTTPException(status_code=403, detail="invalid pairing token")
        resp = RedirectResponse("/", status_code=303)
        resp.set_cookie(pairing.COOKIE_NAME, token, httponly=True, samesite="strict")
        return resp

    @app.websocket("/ws")
    async def ws(sock: WebSocket):
        # Browsers do not apply the same-origin policy to WebSockets, so check it here.
        origin = sock.headers.get("origin")
        if origin is not None and urlparse(origin).netloc != sock.headers.get("host"):
            await sock.close(code=1008)
            return
        await sock.accept()
        last = 0
        try:
            while True:
                with runtime.lock:
                    if runtime.seq < last:  # source was reconfigured and numbering restarted
                        last = 0
                    new = [s for s in runtime.samples if s["seq"] > last][-600:]
                if new:
                    last = new[-1]["seq"]
                await sock.send_json({"status": runtime.status(), "zones": zones(),
                                      "links": links(), "samples": new,
                                      "events": events(limit=WS_EVENTS_PER_FRAME)})
                await asyncio.sleep(WS_TICK_S)
        except (WebSocketDisconnect, RuntimeError):
            return

    if STATIC.is_dir():
        @app.get("/", include_in_schema=False)
        def index():
            page = STATIC / "index.html"
            if not page.is_file():
                raise HTTPException(status_code=404, detail="dashboard not installed")
            return FileResponse(page)

        for route, name in (("/mobile", "mobile.html"), ("/judge", "judge.html"), ("/planner", "planner.html"), ("/crew", "crew.html")):
            def page_route(name=name):
                page = STATIC / name
                if not page.is_file():
                    raise HTTPException(status_code=404, detail="page not installed")
                return FileResponse(page)
            app.add_api_route(route, page_route, methods=["GET"], include_in_schema=False)

        app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
