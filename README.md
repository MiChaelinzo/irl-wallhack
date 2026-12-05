# irl-wallsense

**Skeleton Crew reference build: one small foundation, two practical Wi-Fi applications.** Wallhack is local-first and keeps its boundaries visible: input adapters, domain engines, explicit data contracts and focused interfaces.

- **Sense a space** (`/`): adapters or a labelled simulator feed a local runtime that estimates **presence, motion, activity, breathing rate, experimental heart rate and coarse zones**, with optional air-quality sensors.
- **Plan a network** (`/planner`): draw a floor plan with wall materials and access points, then get a **model-based signal estimate**, room grades, router placement advice, mesh comparisons and PDF, PNG, CSV and JSON reports. Floor plans stay in the browser.
- **Explore the skeleton** (`/crew`): see how the two apps use different domain modules while keeping the same lean shape. The hosted demo includes a deterministic replay and a browser-only planner.

![After applying Fix 1 (change the WiFi channel) the grade card shows grade C (76) to grade A (92), model estimate](docs/screenshot-planner-quick-fix.png)
![WiFi architect Quick start: pick a plan, press Analyse my WiFi, get a grade, per-room gaming ratings and the main cause (model estimate)](docs/screenshot-planner-quick.png)

## Skeleton Crew: one pattern, two domains

The foundation is intentionally a small set of seams, not a generic framework that dictates every feature. Inputs are replaceable, domain logic stays deterministic and testable, data crosses explicit boundaries, and each interface is built for one job. The sensing and planning engines remain separate on purpose; the shared structure makes each one easier to swap and verify.

| Foundation seam | Sense a space | Plan a network |
|---|---|---|
| Input | `wallhack/collectors/` or the simulator | Floor plan, materials and access points |
| Domain logic | `runtime.py`, `processing.py`, `insights.py` | `rfmodel.py` mirrored by `rf-engine.js` |
| Contract | REST status plus WebSocket frames | Validated project state plus reproducible analysis |
| Interface | Dashboard, mobile companion and timeline | Browser editor, heat map and exports |

Open the `/crew` route for the visual tour. Extend a source at the collector boundary, or add a planning rule to the Python reference model and its tested browser mirror. The current folder map and extension steps are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Try it in a minute
Needs Python 3.9+. No WiFi hardware or account is needed; after `make install` it runs offline.

```
make install      # Windows: install.bat
make run          # Windows: run.bat  (opens the dashboard at http://127.0.0.1:8000)
```
Then open `/crew` for the foundation tour, `/planner` for the RF planner, `/mobile` for the phone view and `/judge` for an honest list of what is built and what is not. To try it without the server, build the static simulated replay (needs numpy): `python3 tools/build_demo.py && python3 -m http.server -d dist` (details under [Hosted demo](#hosted-demo-vercel-or-any-static-host)).

| Page | What you get | Honesty label on screen |
|---|---|---|
| `/` dashboard | presence, vitals, zones, 3D signal view, timeline, insights, router game | SIMULATED (simulator), EXPERIMENTAL (heart rate) |
| `/planner` | Quick start (grade, rooms, best router spot), floor-plan editor, heat map layers, analytics, Score card, Assistant, Mesh, Time Machine, smart planner, 3D view, lessons, exports | MODEL ESTIMATE, not a measurement |
| `/crew` | reusable seams and the two distinct reference applications | simulator replay and MODEL ESTIMATE labels |
| `/mobile` | phone companion with occupancy, vitals and alerts | SIMULATED when simulated |
| `/judge` | every capability with Built / Experimental / Future / Unsupported and its verification label | taken from the README table |

Everything runs locally: floor plans and images stay in the browser, the server binds `127.0.0.1` unless you start it with `--lan`, and the pages load no external scripts, fonts or images. The hosted demo adds a strict content security policy (`vercel.json`); the local server does not send one.

## What it is not
It does not make images and cannot literally see through walls. Bodies disturb radio signals, and that disturbance can be measured. Expect "someone is moving in the room", not a picture. Plain RSSI is coarse; richer data (ESP32 or Nexmon CSI) works better. **Breathing needs CSI-rate data** (4+ readings per second, not rounded to whole steps) and **heart rate needs 8+ readings per second** and a still person; it is experimental and low confidence. With Windows, macOS or `nmcli` signal readings (about 1 per second, coarse steps) breathing is switched off and the dashboard says so; presence and motion remain. Mood, perspiration and through-wall imaging are not supported (see [Not built, on purpose](#not-built-on-purpose)).

![Dashboard in simulator mode, every simulated value labelled SIMULATED](docs/screenshot.png)

## Features
- **Vitals from WiFi**: breathing (0.1-0.5 Hz) and heart rate (0.8-2.0 Hz, gated at 8 Hz or more raw sampling and a strong spectral peak, peak ratio 30). Activity badge: empty, still, walking, active. The walking cadence rule is a heuristic that has only been tried on the simulator.
- **Environment tiles** (optional sensors, see below): PM, CO2, TVOC, HCHO, temperature, humidity, dew point, heat index, surface temperature, AQI ring and a worst-of air-quality rating with its drivers. Ratings are general guidance bands, not medical advice.
- **3D room view**: plain canvas, own projection maths, drag to orbit, zoom, auto-rotate, a Low/Medium/High quality selector for Raspberry Pi class devices, and reduced-motion support. It is a schematic signal-activity visualisation, not imaging.
- **Simulator**: every simulated value (vitals and environment) is marked SIMULATED. The simulated heartbeat is exaggerated so the demo shows it. With a real source and no sensors configured, environment tiles show "no sensor" and nothing is invented.
- **Mobile companion and judge mode**: `/mobile` (occupancy, vitals, sensors, alerts; pair a phone by scanning the QR on the dashboard after starting with `--lan`) and `/judge` (every capability with its Built / Experimental / Future / Unsupported status). Glass UI and particle effects follow the quality selector and reduced-motion setting.
- **RF planner**: `/planner` is a floor-plan editor with a model-based signal heat map (MODEL ESTIMATE, not a measurement): draw walls, place access points, import a floor-plan image and calibrate its scale, undo/redo, contours, dead zones, quality bands and hover readouts, plus an analytics dashboard, scenario comparison, a smart planner (AP placement, power and channel advice with confidence), PNG, CSV, JSON and PDF export, and mesh, capacity, IoT and enterprise planning modes. Details in `docs/rf-planner.md`, measured speed in `docs/perf-rf.md`.
- **Wi-Fi architect Quick start**: on `/planner` pick a template, press Analyse my WiFi and get a grade, per-room gaming grades, the main cause and the best router spot. The `Fix my weakest room` card shows the lowest-grade room, the top model-tested recommendation and its expected room and whole-floor effect; `Apply and check again` is undoable and reports the actual modeled grade change and whether the cause remains. Applying any other fix, including a channel change, also shows a before-and-after grade card, plus an Ask box, Mesh and Time Machine tabs and optional Signal waves. All model estimates.
- **Comfort settings**: light and dark themes, a high-contrast mode (planner Contrast button or the system `prefers-contrast` setting), reduced motion and Low/Medium/High quality for slow devices.

| | |
|---|---|
| ![Planner SINR layer with the colour-blind safe viridis palette](docs/screenshot-planner-layers.png) | ![Planner analytics: coverage, dead zones and capacity estimates](docs/screenshot-planner-analytics.png) |
| ![Planner, light theme](docs/screenshot-planner-light.png) | ![Judge mode: each capability with its status and verification label](docs/screenshot-judge.png) |
| ![Planner on a phone](docs/screenshot-planner-mobile.png) | ![Dashboard on a phone](docs/screenshot-mobile.png) |

### WiFi architect in five steps (no RF knowledge needed)
1. Open `/planner`. The Quick start card is at the top.
2. Step 1: pick a starting plan (a studio, a two bedroom condo, a small office, a three story house and ten more) or keep the plan on screen.
3. Step 2: press **Analyse my WiFi**. The result takes well under a second on the presets (0.1 to 0.5 s measured in headless Chromium, see [docs/perf-rf.md](docs/perf-rf.md)).
4. Read the big letter grade, the Gaming grade, Streaming and Video calls chips, and the room table. Ping is always a range and packet loss risk is Low, Medium or High: there is no standard formula from signal strength to ping, so these are MODEL ESTIMATES.
5. Use **Fix my weakest room** to review the top tested recommendation, then press **Apply and check again**. The result shows that room's gaming grade before and after and whether the original cause remains; Ctrl+Z undoes it. You can also preview or apply the best router spot, or ask "Why is my Bedroom 2 WiFi slow?" The tabs **Mesh** and **Time Machine** compare a single router, mesh nodes and what-if upgrades, and **Score card** downloads `wifi_assessment.pdf`.

| | |
|---|---|
| ![Rooms and gaming tab with per-room ping range, loss risk and grade](docs/screenshot-planner-rooms.png) | ![Score card with the grade breakdown and the PDF button](docs/screenshot-planner-scorecard.png) |
| ![Assistant answering why a bedroom is slow](docs/screenshot-planner-assistant.png) | ![Mesh topologies side by side](docs/screenshot-planner-mesh.png) |
| ![Time Machine comparing three versions with a wipe](docs/screenshot-planner-timemachine.png) | ![Aurora palette with signal waves](docs/screenshot-planner-aurora.png) |

More screenshots (spectrum, engineering dashboard, scenario comparison, 3D view, timeline, beams, lessons, advice, report) are in [`docs/`](docs/). They are produced by `tools/screenshot.py` and `tools/planner_smoke.py` in headless Chromium.

Type check (dev only, needs `npx` and network once, nothing is installed into the repo): `make typecheck` runs `tsc` with `checkJs` over `rf-engine.js`, `rf-optimizer.js` and `planner-state.js`. The app itself has no build step and no Node dependency.

## Not built, on purpose
- **Smart Home Automation and enterprise analytics**: Future. Only read-only air-quality status cards exist; nothing controls a device.
- **Mood / emotion**: there is no established way to infer it from WiFi, so nothing is shown.
- **Perspiration**: no WiFi or listed-sensor method exists.
- **Through-wall "sights" / body images**: not possible with this hardware and software; the 3D view is schematic.
- **Thermal camera image** (MLX90640, AMG8833): would need an image driver; only mentioned as future hardware in [docs/hardware.md](docs/hardware.md).

## Run options
`python -m wallhack --source simulator|real|auto --no-browser`. Hardware notes: [docs/hardware.md](docs/hardware.md).

## Environment sensors (optional)
Supported parts: PMS5003 (PM, UART), SCD40/41 (CO2, temperature, humidity, I2C), ENS160 (TVOC, I2C), ZE08-CH2O (formaldehyde, UART), MLX90614 (surface temperature, I2C). Wiring and warm-up notes are in [docs/hardware.md](docs/hardware.md). All of it is UNVERIFIED on real devices.
```
./install.sh --sensors        # adds pyserial and smbus2 (never needed for the default install)
.venv/bin/python -m wallhack --sensors pms5003,scd4x,ens160,ze08,mlx90614 --pms-port /dev/serial0 --hcho-port /dev/ttyUSB0 --i2c-bus 1
```
Same settings as environment variables: `WALLHACK_SENSORS`, `WALLHACK_SERIAL_PMS`, `WALLHACK_SERIAL_HCHO`, `WALLHACK_I2C_BUS`. Pick any subset in `--sensors`. A sensor that fails to open shows as an error chip in the dashboard instead of being hidden.

## Raspberry Pi 4 real CSI
Real (not simulated) CSI on a Pi 4 Model B uses the nexmon_csi firmware patch. UNVERIFIED on hardware; see [docs/hardware.md](docs/hardware.md) for the full guide, buy list and what it can and cannot see.
```
./install.sh --pi-csi && scripts/pi_setup.sh install      # asks before replacing WiFi firmware
scripts/pi_setup.sh start                                  # pick your router's channel
.venv/bin/python -m wallhack --source real --csi-source nexmon --interface wlan0
```
Run the script as your normal user; it asks for sudo where needed. `install` runs `apt full-upgrade` as upstream does. Undo with `scripts/pi_setup.sh restore` (see docs/hardware.md for what it does not undo). Add `--dry-run` to any command to only print what it would do.

## Hosted demo (Vercel or any static host)
`python3 tools/build_demo.py` writes a static, simulated replay to `dist/` (needs numpy only). The recording is produced by the real Python pipeline (simulator and signal processing), one frame per WebSocket tick, and is deterministic. The page says it is a simulated replay: there is no WebSocket, it cannot read your WiFi and it is not live sensing. Heart rate in the demo is experimental and may show `--`. Preview locally with `python3 -m http.server -d dist`.

### Deploy to Vercel
No Vercel account details are stored in the repo. Vercel reads `vercel.json`, creates an isolated Python virtual environment to install the pinned numpy used by `tools/build_demo.py`, then serves the generated `dist/` files. This is a static site, not a FastAPI deployment.

**Dashboard import**
1. Push this repo to your GitHub account.
2. In Vercel choose Add New, Project, and import the repo.
3. Set Framework Preset to **Other** (not FastAPI). If importing into an existing project, change its Framework Preset to Other and remove any dashboard-level build/install overrides so the checked-in `vercel.json` is used.
4. Click Deploy.

**CLI**
```
npx vercel          # preview deployment
npx vercel --prod   # production deployment
```
A real Vercel deployment has not been tried from this repo (UNVERIFIED, see the table).

![demo](docs/screenshot-demo.png)

## Digital twin, insights and mobile pairing (backend)
New endpoints, all local and simulated unless real sensors are attached:

| Endpoint | What it serves |
|---|---|
| `GET/PUT /api/twin` | Building model (floors, rooms, walls, doors/windows, furniture, sensors, APs). Saved to `data/twin.json` (gitignored). The default is a sample house. |
| `GET /api/rf/coverage?floor=&cell_m=` | Coverage grid from a log-distance path-loss model with wall attenuation. A model ESTIMATE, not a measurement. |
| `GET /api/history?from=&to=&step=` | Downsampled SQLite history (`data/history.db`): occupancy, motion, vitals, signal, CSI trend, air. `history_max_rows` bounds it. |
| `GET /api/insights` | Deterministic rules: signal drop, occupancy trend, air thresholds and peaks, wall attenuation, AP relocation advice. |
| `POST /api/insights/explain` | Optional LLM rewording of those findings. Off by default (`llm_provider`: `ollama`, `llamacpp`, `openai`, `azure`). Keys only from env vars (`OPENAI_API_KEY`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT`). Cloud providers send finding text off-device and need `confirm_off_device: true` per request. |
| `GET /api/scores` | Coverage, Signal Health, Environment, Occupancy Confidence, Hardware Status with colour band and trend. |
| `GET /api/environment` | Now also `status`: Healthy, Warning or Danger per CO2, humidity, temperature, TVOC, PM2.5, PM10, AQI. |
| `GET /api/health` | Wellness readings plus explicit lists of what is not supported (mood, perspiration, thoughts, through-wall imaging). |
| `GET /api/game/scenario` | Apartment placement game with precomputed per-candidate RSSI grids; scoring lives in `wallhack/game.py`. |
| `GET /api/pair` | LAN mode only, from the host machine only: the pairing URL for a phone and its QR code as module rows. |
| `GET /api/judge` | Judge page items with status and verification label (kept consistent with the table below by a test). |
| `GET /api/diagnostics` | Host machine only (loopback, no Origin header): version, uptime, limits and recent server error counts. No keys or tokens. Every response also carries an `X-Request-ID` header; `WALLHACK_LOG_JSON=1` switches logs to one JSON object per line. |

**LAN mode for the mobile companion** is opt-in: `--lan` or `WALLHACK_LAN=1`. It binds `0.0.0.0`, and every non-loopback request (HTTP and WebSocket) needs a random pairing token, sent as the `wallhack_pair` HttpOnly cookie (set by opening the pairing URL) or as `Authorization: Bearer`. The token is generated at start and kept in memory. In LAN mode requests from the host machine are trusted only when the Host header is `localhost`, `127.0.0.1`, `::1`, the LAN address or the configured host (blocks DNS rebinding). Cloud LLM use needs the `confirm_off_device` flag in the request, which is a consent prompt for the owner and is not enforced against a paired phone. `PUT /api/twin` accepts bodies up to about 23 MB and the server does not cap concurrent requests, so a paired device on the LAN can make the host hold several such buffers at once. Without `--lan` nothing changes: the server binds `127.0.0.1` and keeps the Host/Origin checks.

## How to run each mode
All modes start from `make run` (or `python -m wallhack`) and open `http://127.0.0.1:8000`. Add `--source simulator` to avoid needing hardware.

| Mode | How |
|---|---|
| Live dashboard and 3D view | `python -m wallhack --source simulator`. Quality selector (Low, Medium, High) is in the 3D card; Low turns off blur, bloom and particles, and `prefers-reduced-motion` freezes the effects. |
| Digital twin designer | Dashboard, Twin card, Edit. Add rooms, furniture, doors, windows, sensors and access points, then Save (`PUT /api/twin`, stored in `data/twin.json`). Read-only in the hosted demo. |
| Timeline playback | Dashboard, Timeline card. Drag the slider to replay `/api/history`; the PLAYBACK badge shows while you are off live. The demo uses a simulated 08:00 clock. |
| AI insights | Dashboard, Insights card. Rule findings always work. The "Explain with LLM" button needs a provider (next section). |
| Placement game | Dashboard, Game card: place access points in the apartment to reach the coverage goal within budget. |
| Mobile companion | `/mobile` on the same machine. For a phone: `python -m wallhack --lan` (or `WALLHACK_LAN=1`), then scan the QR in the dashboard pairing card with a phone on the same Wi-Fi. Opt-in only; default stays `127.0.0.1`. |
| Judge page | `/judge` lists every capability with Built, Experimental, Future or Unsupported and its verification label. |
| Hosted demo | `python tools/build_demo.py`, then `python3 -m http.server -d dist`. Pages: `/`, `/mobile.html`, `/judge.html`. |

## LLM provider configuration
Off by default (`llm_provider` empty). Set it with `--config`/`config.json` or `WALLHACK_LLM_PROVIDER`; related settings are `WALLHACK_LLM_MODEL`, `WALLHACK_LLM_ENDPOINT` and `WALLHACK_LLM_TIMEOUT_S`. The LLM only rewords rule findings. API keys are read from environment variables only and never sent to the browser.

| Provider | Endpoint (default) | Model | Environment variables |
|---|---|---|---|
| `ollama` | `http://localhost:11434` + `/api/chat` | `llama3.2` | none |
| `llamacpp` | `http://localhost:8080` + `/v1/chat/completions` | `default` | none |
| `openai` | `https://api.openai.com` + `/v1/chat/completions` | `gpt-4o-mini` | `OPENAI_API_KEY` |
| `azure` | `$AZURE_OPENAI_ENDPOINT` + `/openai/deployments/<deployment>/chat/completions?api-version=2024-02-01` | deployment name | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT` |

`llm_endpoint` / `llm_model` override the defaults (for Azure they replace the endpoint and deployment variables). OpenAI and Azure send finding text to a cloud service, so each request must confirm it (`confirm_off_device`); the UI shows a disclosure. All four providers are UNVERIFIED against real services (mock servers only).

## Status of the ten platform items
| Item | Status | Notes |
|---|---|---|
| Digital twin (3D building, designer) | Complete | PARTIALLY VERIFIED UI (headless Chromium; designer save not clicked). |
| Timeline playback | Complete | PARTIALLY VERIFIED; playback heat is a model shifted by measured signal change. |
| AI insights | Partial | Deterministic rules complete and VERIFIED. LLM rewording UNVERIFIED against real providers. |
| Smart home | Partial | Read-only Healthy/Warning/Danger cards. Device control and enterprise analytics are deferred (Future). |
| Health mode | Partial | Breathing and experimental heart rate only. Mood, perspiration, thoughts and through-wall imaging are not supported. |
| Placement game | Complete | JS scoring matches Python on all 257 selections. |
| Mobile companion | Partial | Works in headless Chromium; real phone, notifications UNVERIFIED. |
| Premium UI | Complete | PARTIALLY VERIFIED; no Pi 4 frame-rate measurement. |
| RF intelligence scores | Complete | Model constants are textbook values, UNVERIFIED against real buildings. |
| RF lab (non-WiFi interferers, PER/latency/airtime estimates, stairwell voids, explain, spectrum, decay, roaming map) | Complete | VERIFIED by automated Python tests and Python/JS parity (`tests/test_rf_lab.py`). Every number is a MODEL ESTIMATE with assumed constants (no standard SINR to PER formula exists); UNVERIFIED against real radios, microwave ovens or buildings. Interferers and floor openings are editable in the planner (PARTIALLY VERIFIED, see the lab UI row in the table below). |
| Scenario presets, educational mode, plan explanation, richer PDF report | Complete | VERIFIED by automated tests (`tests/test_scenarios.py`, `test_planner_learn.py`, `test_explain.py`) and headless Chromium (`tools/planner_smoke.py`, live and `--demo`). The explain endpoint is VERIFIED against a mocked provider only, UNVERIFIED against real LLM services. Lesson content is not reviewed by a teacher, and PDFs are UNVERIFIED in a real viewer. |
| V2 timeline with handoffs, what-if diff, ranked recommendations, Design my network, fourteen scenario presets | Complete | VERIFIED by automated tests (`tests/test_rf_timeline.py` Python and JS identical output, `tests/test_rf_recommend.py` determinism and measured deltas) and headless Chromium (`tools/planner_smoke.py`, live and `--demo`). Hysteresis, thresholds and score weights are planning assumptions. LLM wording of a plan is mock tested only, UNVERIFIED with a real model. |
| Accessibility, diagnostics, throttled performance | Complete | VERIFIED: axe-core (`tools/a11y_check.py`, headless Chromium) reports 0 violations on the planner and dashboard, live and demo, in dark, light and high contrast; request ids, JSON logs, `/api/diagnostics` and the JSON error handler by `tests/test_api.py`; throttled numbers in `docs/perf-rf.md`. UNVERIFIED: screen readers, real phones and low-end devices (the 4x and 6x CPU throttle is an approximation and does not reach the Web Worker). The 3D view, timeline and beams tabs are also axe-checked (live, 0 serious or critical); axe runs in the CI `browser` job together with `planner_smoke.py` (the job has not run on GitHub yet, UNVERIFIED). |
| V2 reports and measurements (PDF network health, device recommendations, before and after; CSV SINR rows; V2 timings; screenshots of the new tabs) | Complete | VERIFIED by `tests/test_planner_panels.py` (CSV and PDF structure under node) and by measurement (`node tools/perf_rf_v2.js`, `tools/perf_3d.py`, numbers in `docs/perf-rf.md`, headless Chromium with software GL, not a Pi 4). PARTIALLY VERIFIED: the PDF sections were checked structurally, not in a real viewer. The 2 to 3 s main-thread AP move at 4x throttle was profiled and is not fixed. The room creation tool is not built. |
| Judge mode | Complete | Statuses are checked against this README by a test. |

## Using the RF lab
Open `/planner` (or the hosted demo). Pick a preset from the Project card or draw walls (W), place APs (A), doors (D), windows (O), floor openings (S), furniture and metal objects (B) and interference sources (X). Walls take an optional thickness in cm. Set an AP's Wi-Fi standard to unlock SINR, latency and packet-loss layers. Choose a map layer and palette from the layer bar, open Spectrum and Dashboard tabs for channel congestion and statistics, toggle Learn for lessons, use Smart planner for advice and Export for PDF, PNG, CSV and JSON. All values are MODEL ESTIMATES. Contributor guide: [CONTRIBUTING.md](CONTRIBUTING.md). What is complete, partial and deferred: [docs/platform/24-rf-lab-status.md](docs/platform/24-rf-lab-status.md).

## Platform documentation
The audit and design set is in [docs/platform/README.md](docs/platform/README.md): repository audit with evidence-based scores, technical debt, architecture, security review, Wi-Fi physics and inaccuracy report, material database, rendering measurements, the frontend stack decision ([ADR](docs/platform/adr-frontend-stack.md), no rewrite done), roadmap, a ranked top 100 list with Done / Partial / Not started status, a top 10 demo script and a hackathon pitch with caveats.

## Privacy and consent
Use it only in your own space, and only on people who know about it. The dashboard listens on localhost only and rejects requests whose Host or WebSocket Origin is not local, so other web pages in your browser cannot read it. Do not expose it to a network. If you open the UDP receiver to your LAN for an ESP32, set `--udp-token` so spoofed packets are ignored. The tool never uploads anything unless you enable an OpenAI or Azure LLM provider, which sends finding text (not raw signals) to that cloud service after a per-request confirmation. `--lan` exposes the dashboard to your network behind a pairing token; use it only on a network you trust. Sensing people without their knowledge may be illegal where you live.

## Verification status
| Area | Status |
|---|---|
| Signal processing on **simulated** data (presence, motion, breathing) | VERIFIED (automated tests, simulator only) |
| Signal processing accuracy on **real** RSSI or CSI | UNVERIFIED (no recorded real traces; thresholds were tuned on the simulator) |
| Breathing gating for slow or quantised data | VERIFIED (unit tests) |
| Host/Origin checks, JSON-only settings, explicit `real` failure, stale-data note | VERIFIED (automated tests) |
| WebSocket `/ws` on a real uvicorn process | VERIFIED (smoke test) |
| Simulator determinism (same seed, same output) | VERIFIED |
| Platform output parsers (on fixture text) | VERIFIED |
| REST API and static files served | VERIFIED |
| Server smoke test (real process) | VERIFIED |
| `install.sh` in the Linux sandbox | VERIFIED |
| `run.sh` (syntax checked; same command as smoke test) | PARTIALLY VERIFIED |
| Dashboard files and JS syntax | VERIFIED (automated tests) |
| Dashboard in headless Chromium (simulator mode: loads, live WebSocket, no JS errors, `docs/screenshot.png`, via `tools/screenshot.py`) | VERIFIED (one run in this sandbox; not Firefox/Safari, not a phone) |
| `POST /api/calibrate` and cross-origin refusal | VERIFIED (automated tests) |
| Dashboard theme toggle, export, beep, offline banner | PARTIALLY VERIFIED (JS syntax check; headless Chromium load showed no JS errors and rendered the light theme; toggle, export, beep and offline banner were not clicked or exercised) |
| Heart rate, breathing and activity classifier on **synthetic** signals (gating for low rate, quantised data and motion) | VERIFIED (unit tests, synthetic only) |
| Heart rate and walking-cadence accuracy on **real** CSI (peak ratio 30 chosen against white noise and the simulator) | UNVERIFIED |
| US EPA AQI, dew point, heat index, rating bands (unit tests at breakpoints) | VERIFIED |
| Sensor frame parsers (PMS5003, SCD4x, ENS160, MLX90614) on hand-built frames from datasheet layouts | PARTIALLY VERIFIED (never fed by a real device) |
| ZE08-CH2O frame layout (`FF 17 04 dec CH CL RH RL SUM`) | PARTIALLY VERIFIED (matches two third-party transcriptions of the Winsen manual; the PDF itself could not be fetched, no module) |
| Sensor drivers and `EnvironmentHub` with fake transports (stale, error, merge) | VERIFIED (fakes only) |
| Sensor drivers on real hardware (UART, I2C, wiring, warm-up, calibration) | UNVERIFIED |
| `/api/environment`, `/api/vitals`, simulated flag, real source without sensors gives `null` | VERIFIED (automated tests) |
| 3D view projection helpers (`static/view3d.js`, run under node) | VERIFIED |
| Planner 3D view maths (floor stack, camera and WebGL matrix, slicing, interpolated volume, scene), beam pattern, generation table, load balance under node (`tests/test_planner_3d.py`) | VERIFIED (automated tests) |
| Planner 3D view and Beams and generations tab in headless Chromium (SwiftShader WebGL and canvas fallback, live and demo, no console errors) | PARTIALLY VERIFIED (software GL only, no touch device) |
| Planner 3D view frame rate on a Raspberry Pi 4 | UNVERIFIED |
| Signal volume between floors | MODEL ESTIMATE: interpolated from per-floor 2D maps, not a 3D propagation simulation |
| 3D view and environment tiles in headless Chromium (simulator data: no JS errors, SIMULATED ribbons, non-blank canvas, three screenshots) | VERIFIED (one run in this sandbox, simulated data only; touch orbit on phones not tried) |
| 3D upgrade (quality levels, reduced motion, seeded dust helpers) under node tests | VERIFIED (automated tests) |
| Static demo build (`tools/build_demo.py`, deterministic output, tests) and playback in headless Chromium via `python3 -m http.server` (`docs/screenshot-demo.png`, no JS errors) | VERIFIED (one run in this sandbox, Chromium only) |
| Game scoring in JS (`static/game.js`) equals Python `game.score_selection` on all 257 selections (node vs Python) | VERIFIED (automated parity test) |
| Twin geometry helpers, panels, designer and game UI in headless Chromium (demo build + live simulator, no JS errors, non-blank canvas) | PARTIALLY VERIFIED (screenshot run only; designer save, playback and LLM button not clicked; not a Pi 4) |
| Demo heart rate | VERIFIED in the recording (simulated, exaggerated heartbeat; visible in about 40 % of frames of the 145 s loop); real heart rate UNVERIFIED |
| Actual deployment on Vercel (`vercel.json` build, headers, CSP) | UNVERIFIED (no Vercel access from the sandbox) |
| 3D view frame rate on a Raspberry Pi 4 | UNVERIFIED (low quality and auto-downgrade exist but were never measured on a Pi) |
| Twin validation and persistence, RF model determinism and monotonicity, history retention and sessions, status bands, insight rules, scores, game scoring (pytest) | VERIFIED (automated tests, simulated data) |
| RF coverage numbers versus a real building | UNVERIFIED (textbook constants, never compared with measurements) |
| RF planner basic-mode engine maths and Python/JavaScript parity | VERIFIED (golden fixture of the legacy numbers, hand-computed cases and parity tests within 0.1 dB) |
| RF planner enhanced and multipath modes (single reflection, knife-edge diffraction `v = sqrt(4 delta / lambda)`) | PARTIALLY VERIFIED (knife-edge value checked against a hand-computed Fresnel case; reflection and diffraction totals not compared with an independent reference) |
| WiFi 4-7 PHY-rate formula, noise floor, SINR with co-channel and adjacent-channel coupling, antenna pattern, MLO capacity, AP field validation, Python/JavaScript parity (`tests/test_wifi_standards.py`) | VERIFIED (hand-computed values and parity tests; legacy output unchanged) |
| WiFi standards SINR throughput, adjacent-channel rejection table, per-MCS minimum SNR, antenna and MLO numbers against real radios | UNVERIFIED (rounded planning figures, never compared with measurements) |
| Material database (ten families, ranges, confidence, schema, generated doc `docs/platform/material-database.md`) structure and consistency | VERIFIED (schema and doc-sync tests, legacy values unchanged) |
| Material attenuation and reflection figures, including reinforced concrete, stone, flooring and roofing, against real buildings | UNVERIFIED (rounded typical values within ITU-R P.2040 style ranges, low confidence for the new entries) |
| AP panel controls for standard, width, antenna pattern and azimuth | PARTIALLY VERIFIED (JavaScript syntax check only; not clicked in a browser) |
| RF planner propagation accuracy against real buildings, throughput and capacity numbers | UNVERIFIED (planning estimates only) |
| RF planner UI (draw, undo, drag, import, calibrate, analytics, scenarios, smart planner, exports, modes), live and static demo | PARTIALLY VERIFIED (scripted run in headless Chromium on SwiftShader, `tools/planner_smoke.py`; no real GPU, no touch device) |
| RF planner lab UI: AP WiFi standard, width, streams and MLO controls, 11 map layers plus a combined layer, side-by-side compare, colour-blind palettes (viridis, cividis), roaming, strongest-AP and blend overlays, spectrum canvas, engineering dashboard, door, window, stairwell and interference-source editing, floor up and down | PARTIALLY VERIFIED (driven in headless Chromium by `tools/planner_smoke.py`, live, `--demo`, `--canvas2d` and `--no-worker`, zero console errors; pure parts tested in node; AP panel controls clicked through the page; no real GPU, no touch, no screen reader, colour-blind rendering judged from the palette definitions, not simulated) |
| RF planner on a real GPU, touch and pinch, Raspberry Pi 4 speed | UNVERIFIED |
| WiFi architect insight layer (`rf-insight.js`: rooms, Gamer Mode, Score card, Assistant parser, placement report, mesh topologies, Time Machine), wall thickness and objects, `wifi_assessment.pdf` structure | VERIFIED (node driven tests `tests/test_rf_insight.py`, `tests/test_planner_quick.py`, `tests/test_rf_parity.py`, export tests) as code behaviour; the numbers are MODEL ESTIMATES. `wifi_assessment.pdf` was also rendered with PyMuPDF and viewed (page footer and table fixes); Acrobat, Preview and browser viewers UNVERIFIED |
| WiFi architect UI (Quick start, tabs, find best spot, signal waves) in headless Chromium, live, `--demo` and canvas fallback, a11y 0 serious or critical | PARTIALLY VERIFIED (scripted run on software GL, `tools/planner_smoke.py`, `tools/a11y_check.py`, screenshots viewed; no real GPU, phone or screen reader) |
| WiFi architect speed: presets re-simulate after an AP move in 3 to 8 ms, insight functions 1 to 360 ms (hotel preset, repeated calls 40 to 184 ms after the optimizer grid cache), signal waves 0.1 ms draw per frame | VERIFIED on the benchmark machine (`node tools/perf_architect.js`, `tools/perf_3d.py`, `docs/perf-rf.md`). Misses against 100 ms: stress floor re-simulation 0.5 s and what-if 1.3 s, hotel preset `placementReport` 0.18 s repeated and 0.3 s first call, other hotel insight functions about 0.2 s on a first call |
| Ping ranges, packet loss risk, gaming grades, streaming and video call ratings against real games, calls and routers | UNVERIFIED (no standard RSSI to ping formula; thresholds are planning assumptions, never compared with measured traffic) |
| Optional "Explain in plain words" (LLM rephrase of the assistant numbers) with a real model | UNVERIFIED (mock server only; hidden in the static demo) |
| Mesh backhaul penalty (throughput factor and per-hop delay) and wall thickness scaling against real mesh kits and walls | UNVERIFIED (documented assumptions) |
| WiFi architect speed on integrated graphics, a Raspberry Pi 4 or a phone | UNVERIFIED (software GL in headless Chromium only) |
| RF planner PDF and PNG exports opened in a real viewer | UNVERIFIED (structure and signature checked by script only) |
| LLM providers (ollama, llama.cpp, OpenAI, Azure) request and response handling | UNVERIFIED (mocked local HTTP servers only; never called a real model or cloud service) |
| LAN pairing: default stays loopback, unauthenticated remote HTTP and WebSocket refused, cookie and bearer accepted, loopback client with a foreign Host header refused (DNS rebinding), `/api/pair` refused with an Origin header | VERIFIED (automated tests with a simulated remote client; not tried from a real phone) |
| Demo exports (`history.json`, `twin.json`, `insights.json`, `scores.json`, `scenario.json`, `health.json`), numpy pinned in `vercel.json` | VERIFIED locally (deterministic build); Vercel build with the pinned numpy UNVERIFIED |
| Mood, perspiration, thoughts, through-wall imaging | NOT BUILT (no valid method; see above) |
| Smart Home Automation and enterprise analytics (Future) | NOT BUILT (only read-only air-quality status cards exist; nothing controls a device) |
| QR pairing code (`wallhack/qr.py`, versions 1-6, level M) | VERIFIED (decoded by OpenCV in tests when installed; never scanned by a phone camera) |
| Mobile companion page and phone pairing from a real phone | PARTIALLY VERIFIED (loaded in headless Chromium with simulated data; no real phone or Wi-Fi network) |
| Phone occupancy notifications (Notification API) | UNVERIFIED (not exercised in a browser; blocked on plain http LAN addresses by many browsers) |
| Premium UI effects (glass cards, glow, particles; low quality and reduced motion switch them off) | PARTIALLY VERIFIED (headless Chromium screenshots and node tests of the helpers; not a Pi 4, no frame-rate measurement) |
| Judge page statuses (`wallhack/judge.py`) match this table | VERIFIED (automated test compares each item with its row) |
| Real collectors on Raspberry Pi 4 | UNVERIFIED |
| Windows 11 (collector, `install.ps1`, `install.bat`, `run.bat`) | UNVERIFIED |
| macOS collector | UNVERIFIED |
| `netsh` parsing on non-English Windows | PARTIALLY VERIFIED (hand-written German/Spanish fixtures, no real captures) |
| `tools/csi_forwarder.py` (Nexmon frames to UDP JSON; BCM43455c0 decoded as int16 per upstream) | PARTIALLY VERIFIED (synthetic frames only, never a real capture) |
| Nexmon frame/pcap decoding and `NexmonCollector` on fixtures built from upstream docs | VERIFIED (synthetic only) |
| End-to-end synthetic CSI to breathing rate | VERIFIED (synthetic only) |
| `scripts/pi_setup.sh` dry-run and check logic with a fake model file | PARTIALLY VERIFIED (not run on a Pi) |
| nexmon build and firmware install, monitor-mode config, tcpdump capture, real CSI decoding with real frames, real breathing accuracy, systemd unit | UNVERIFIED (no Pi 4 in the sandbox) |
| ESP32 CSI over UDP: packets, token (collector and `Runtime` wiring) and timestamps over a local socket | VERIFIED |
| ESP32 / Nexmon hardware end to end | UNVERIFIED |
| 100,000 point RF benchmark (100,489 points, 1000 walls, 4 APs: worker final about 1.9 s node and 2.1 s headless Chromium, first frame about 145 ms; quadtree measured slower than the grid and not adopted) | VERIFIED on the benchmark machine (`docs/perf-rf.md`); UNVERIFIED on a Raspberry Pi 4 and on a real GPU |
| Platform documentation set (`docs/platform/`: audit, architecture, security review, physics, roadmap, top 100, pitch) and `tests/test_platform_docs.py` | VERIFIED for existence, ranking and cited files (automated test); scores and competitor statements are judgements, competitor statements are general knowledge and not freshly researched |
| AR and computer vision, floor-plan extraction, campus and smart-city planning, measured-survey calibration, true 3D or exact ray-tracing propagation, a room creation tool, DXF and IFC import | NOT BUILT (design only in `docs/platform/`, status per section in `docs/platform/24-rf-lab-status.md`) |
| Per-section status of the RF lab mandate (complete, partial, deferred) and its documentation set (`CONTRIBUTING.md`, architecture diagram, methodology, optimization guide) | VERIFIED for existence, links and cited files (`tests/test_platform_docs.py`); the statuses themselves are the author's reading of the code |

## Tests
The QR tests decode codes with OpenCV and are skipped without it (`pip install opencv-python-headless`; CI installs it).
```
.venv/bin/python -m pip install -r requirements-dev.txt   # pytest and httpx, test-only
.venv/bin/python -m pytest -q
```
