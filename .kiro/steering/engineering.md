---
inclusion: always
---
# Engineering guidance

- Follow the repository's existing Python and browser-JavaScript patterns; avoid adding runtime dependencies without a clear need.
- Keep the RF planner's Python reference model (`wallhack/rfmodel.py`) and browser mirror (`wallhack/static/rf-engine.js`) behavior aligned. Add or update tests for both sides when changing shared model behavior.
- Keep input validation, units, attenuation assumptions, and confidence labels explicit. RF outputs are model estimates, not measured signal strength.
- Preserve the default local-only behavior: bind to `127.0.0.1` unless LAN mode is explicitly enabled, and do not expose secrets to browser code.
- Prefer focused tests and run the relevant pytest or project check target from the `Makefile` after changing behavior.
- Do not edit generated replay files in `dist/` as a substitute for changing their source in `tools/` or `wallhack/`.
