# Design: RF model parity

## Current architecture

The repository has a Python RF model in `wallhack/rfmodel.py` and a browser-side model in `wallhack/static/rf-engine.js`. The planner UI consumes the browser implementation, while Python tests cover the reference implementation. The project README describes the browser and Python models as corresponding implementations and emphasizes that all predictions are model estimates.

## Change approach

1. Treat the Python model and its documented assumptions as the reference when extending shared calculations.
2. Keep the browser implementation dependency-light and compatible with the existing static planner.
3. Validate both implementations with focused deterministic cases, including edge cases for missing or invalid geometry.
4. Keep presentation and export language consistent with the estimate-only nature of the model.
5. Preserve browser-local floor-plan handling and the service's loopback-by-default behavior.

## Verification

- Run the focused RF model and planner tests in `tests/` after model changes.
- Run `make typecheck` when changing the checked JavaScript modules.
- Review planner labels and export paths when changing how model results are presented.

This document captures the existing architecture and the design constraints for future parity work; it does not claim that an unimplemented change has already been made.
