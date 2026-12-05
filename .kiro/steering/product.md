---
inclusion: always
---
# Wallhack product context

Wallhack is a local-first Wi-Fi sensing and network-planning project. It has two distinct domains: a sensing dashboard backed by a Python runtime, and a browser-based RF planner backed by a deterministic model. Keep the boundary between measured hardware data, simulated data, and model estimates explicit in both code and UI.

## Product principles

- Do not present simulator output or RF model output as a real measurement.
- Preserve privacy by keeping floor plans in the browser and keeping the default runtime bound to loopback.
- Prefer small, testable domain modules and explicit data contracts over a generic framework.
- Treat heart-rate output as experimental; do not imply medical accuracy.
- Do not claim unsupported capabilities such as through-wall images, mood, or perspiration.
- Keep the `/judge` capability status and its verification labels consistent with the project's documented feature status.
