# Development and verification log

## Phase 1 — Environment and source review

- **Plan:** Read the complete supplied PDF, inventory the sandbox, compare three realistic stack options.
- **Work:** Extracted/reviewed all 28 PDF pages. Observed Debian 13, x86_64, Python 3.13.18, 2 vCPU, ~1.9 GiB RAM, no `nvidia-smi`, Node 20.20.2, Playwright and OpenCV available. No Windows/Python 3.12.10 available in the build container.
- **Actual result:** Selected a Python standard-library API + custom Canvas 2D simulation, genuine A*, optional OpenCV threshold/contour lab. Avoided Pygame/3D platform installs and pretrained weights.
- **Limitations:** Windows startup is prepared/documented but not natively executed in this Linux sandbox.

## Phase 2 — Architecture and project scaffold

- **Plan:** Keep planner, controller, perception, API, UI, QA, docs and portfolio outputs separated.
- **Work:** Added Python modules under `src/navigation`, same-origin API under `src/server.py`, responsive website under `frontend/`, tests/scripts/docs/assets folders, Windows launcher and dependency files.
- **Verification:** Python import and HTTP health checks, API and browser smoke tests.

## Phase 3 — Environment, perception and A*

- **Plan:** Model a bounded 24×16 occupancy grid, movable start/goal, static/dynamic obstacles, shortest-path planner and optional image feature.
- **Work:** Implemented A* with an explored set, priority queue, Manhattan heuristic, route reconstruction, bounds and endpoint validation; optional OpenCV threshold/morphology/contours.
- **Observed defects and fixes:** Initial test run exposed a controller dataclass field/method naming collision; renamed the data field. An API integration run exposed JSON coordinate arrays being unhashable in planner obstacle normalization; converted/validated coordinates. Both are covered by repeated tests.
- **Verification:** Path cases include clear, obstacle-rich, narrow-passage, blocked/unreachable, occupied endpoints, invalid coordinates, equal endpoints and dynamic obstacle. CV endpoint was tested against a generated in-memory image.

## Phase 4 — Navigation/control

- **Plan:** Make movement incremental and prevent entry into newly occupied cells.
- **Work:** Added a Python controller state machine and browser cell-by-cell timer with pause/resume/stop, wall checks, replan and safe stop.
- **Observed defect and fix:** The first dynamic-obstacle controller test assumed replanning on a cell farther than the next move. Updated the scenario to block the immediate next cell after advancing one step; now it verifies replanning before entry.
- **Verification:** Controller movement, dynamic blockage, no-route stop, pause/resume/stop and obstacle-placement guards pass. Browser automation also verified arrival and a dynamic replan.

## Phase 5 — Website, authentication and analytics

- **Plan:** Use one consistent responsive product UI, guest-first access, local account demo and measured metrics.
- **Work:** Added public overview, sign-in/sign-up, guest, dashboard, simulator, Vision Lab, analytics/export, profile, preferences and architecture/help. Implemented scrypt-hashed local passwords and SQLite sessions. Google OAuth/email delivery are explicitly not configured.
- **Observed defect and fix:** Test execution exposed a SQLite connection lifecycle/commit issue in the custom connection context; context manager now commits/rolls back and closes, and API tests pass without leaking connection warnings.
- **Verification:** HTTP API tests cover guest identity, auth success/failure, duplicates, input checks, saved profile/settings, logout and protected routes. Browser automation exercised signup/login/logout.

## Phase 6 — Testing, visual QA and deliverables

- **Plan:** Run unit/API tests, boot real app, inspect browser output, capture genuine screenshots, create deck, package and inspect ZIP.
- **Work:** Started the actual local application; installed a sandbox-only Playwright Chromium binary for real rendered-page captures; automated desktop and mobile flow. Captured screenshots with `scripts/capture_screenshots.py`.
- **Verification:** Detailed results are in `TEST_REPORT.md`; all screenshots are live rendered application captures, not generated mockups. PowerPoint uses these screenshots and real implemented scope.

## Final packaging phase

- **Plan:** Exclude runtime DB/credentials/venvs/caches; include source, tests, documentation, 16 screenshot assets and the deck.
- **Work:** Generated a 14-slide OOXML `.pptx`, validated its package/slide count, created a 16-image screenshot set, and built the requested named ZIP.
- **Verification:** All 22 Python tests passed; Playwright desktop/mobile and account/simulation flows passed; genuine screenshots were captured; ZIP CRC and embedded PowerPoint package validation passed; the extracted archive started and served its homepage, static frontend, guest session and A* API successfully.
- **Packaging exclusions:** Project `.venv`, test/browser caches, actual `.env` files and runtime SQLite DB were excluded. Only `.env.example` is included.
- **External limitations:** No Windows/Python 3.12.10, real OAuth/email provider, public GitHub remote, real hardware or external deployment credentials were available; these limitations are documented and are not claimed as functional integrations.
