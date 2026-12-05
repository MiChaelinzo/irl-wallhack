# Requirements: RF model parity

## Overview

Keep the Python RF reference model and the browser RF model consistent for supported floor-plan inputs. The planner must communicate that the output is an estimate rather than a live measurement.

## Requirements

### 1. Equivalent model inputs

**User Story:** As a planner user, I want the Python and browser implementations to interpret the same project inputs consistently, so that local analysis and browser analysis do not disagree unexpectedly.

#### Acceptance Criteria

1. WHEN a valid project contains rooms, walls, and access points, THE RF model implementations SHALL apply the same documented units and model assumptions.
2. WHEN invalid or incomplete project data is supplied, THE implementation SHALL reject, normalize, or safely default that data according to the existing project contract rather than producing non-finite output.
3. WHEN a model change affects coverage or room grades, THE change SHALL include regression coverage for the affected behavior.

### 2. Honest model output

**User Story:** As a planner user, I want estimated results clearly identified, so that I do not mistake a simulation for a radio measurement.

#### Acceptance Criteria

1. THE planner SHALL label RF predictions as model estimates wherever results are presented or exported.
2. THE model SHALL remain deterministic for identical inputs and settings.
3. THE planner SHALL not imply that a modeled grade, ping, throughput, or signal value was measured from a real network.

### 3. Safe browser and local boundaries

**User Story:** As a user planning a private space, I want my floor plan to remain local to the browser unless I explicitly export it.

#### Acceptance Criteria

1. THE browser planner SHALL keep floor-plan state in the browser and SHALL NOT upload it as part of analysis.
2. THE default local service SHALL remain loopback-only unless the operator explicitly enables LAN mode.
