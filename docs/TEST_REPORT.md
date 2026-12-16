# Test and verification report

## Execution environment

- OS: Debian GNU/Linux 13, x86_64; Python 3.13.18.
- Project virtual environment: `.venv` (Python 3.13.18; generated only for this build and excluded from the ZIP).
- Installed for QA/build in that isolated environment: OpenCV 4.14.0, NumPy 2.5.5, python-pptx 1.0.2, Playwright, pytest 9.2.0. Core application itself does not require these third-party packages; OpenCV is optional.
- Browser: Playwright-managed headless Chromium 153.0.8010.12.
- Target Windows/Python 3.12.10 is not available in this sandbox. Windows launcher is prepared but not executed on Windows.

## Automated Python suite

Command executed: `.venv/bin/python -m unittest discover -s tests -v`  
Result: **22 tests passed, 0 failures** on the final source tree.

| Test | Expected result | Actual result | Status |
|---|---|---|---|
| Clear grid | Shortest 4-neighbor route includes endpoints | 13 moves on 8×7 grid | PASS |
| Multiple obstacles | Reach goal without entering blocked cells | Valid route and adjacency checks passed | PASS |
| Narrow passage | Find route through one free opening | Found shortest 4-move route | PASS |
| Fully blocked corridor | Report no route | `found=False` and meaningful reason | PASS |
| Occupied start | Reject plan | Clear start-occupied reason | PASS |
| Occupied goal | Reject plan | Clear destination-occupied reason | PASS |
| Invalid coordinates/dimensions | Reject out-of-bounds/non-integer coordinates and invalid grid | Returned no-path result without crash | PASS |
| Start equals goal | Return a one-cell, zero-move path | Correct result | PASS |
| Dynamic obstacle on route | Find an alternate shortest path | Blocked cell omitted from new path | PASS |
| Controller follows route | Advance one adjacent cell at a time | Arrived at goal via adjacent moves | PASS |
| Controller sees dynamic block | Replan before entering the occupied next cell | Alternate route; zero collision count | PASS |
| Unreachable dynamic block | Stop safely | State `blocked`; position unchanged; zero collision | PASS |
| Pause/resume/stop | Honor state transitions | Verified in controller tests | PASS |
| Endpoint obstacle guards | Prevent placing under robot/start/goal | Rejected protected positions | PASS |
| API health / unauthenticated profile | Health works; private route denies signed-out access | HTTP 200 / HTTP 401 | PASS |
| Guest identity/plan | Issue guest as Mohammad Tashfeen and plan route | Guest session and valid plan returned | PASS |
| Guest profile mutation | Deny account-profile change | HTTP 403 | PASS |
| API plan validation | Handle invalid endpoint request without server crash | Structured no-path response | PASS |
| Local signup/profile/settings/logout | Persist data, update identity and clear session | HTTP success and session revoked | PASS |
| Duplicate/invalid signup | Reject bad data and duplicate email | HTTP 400 / HTTP 409 | PASS |
| Login failure/success | Reject wrong password; accept valid one | HTTP 401 / HTTP 200 | PASS |
| OpenCV segmentation | Detect synthetic dark rectangle from PNG | Correct single bounding-box origin | PASS |

### Unit test scope caveat

The planner test suite uses small deterministic grids; a separate large-map stress benchmark was not run. A performance sample in the UI is measured for a single local scenario and should not be generalized to other hardware.

## Browser automation and genuine screenshot evidence

Command executed: `python scripts/capture_screenshots.py` against the live local server.  
Result: **PASS**; 16 screenshots generated from the actual rendered application. The script checks for uncaught browser page errors and mobile horizontal overflow.

Browser flows exercised: public homepage, login and signup screens; guest entry and exact guest name; A* planning; selecting a destination; placing a real obstacle; route visualization; robot movement; dynamic obstacle replan; pause/resume; destination arrival; stop and reset; analytics; CSV download; OpenCV built-in sample image analysis; profile update; settings persistence; local account signup/logout/login; responsive 390px mobile workspace. The screenshots include the homepage, auth screens, guest view, dashboard, grid states, path, movement, replanning, arrival, chart, OpenCV annotations, profile and settings.

Screenshot output paths/names:

- `screenshots/01_Homepage.png`
- `screenshots/02_Login.png`
- `screenshots/03_Signup.png`
- `screenshots/04_Guest_Access.png`
- `screenshots/05_Dashboard.png`
- `screenshots/06_Simulation_Environment.png`
- `screenshots/07_Start_Goal_Selection.png`
- `screenshots/08_Obstacle_Placement.png`
- `screenshots/09_AStar_Path_Planning.png`
- `screenshots/10_Robot_Navigation.png`
- `screenshots/11_Obstacle_Avoidance.png`
- `screenshots/12_Navigation_Results.png`
- `screenshots/13_Analytics.png`
- `screenshots/14_Computer_Vision.png`
- `screenshots/15_Profile.png`
- `screenshots/16_Account_Settings.png`

These PNGs are genuine browser captures. The sample image in Vision Lab is a synthetic test fixture rendered by the application; the UI labels its image segmentation limits. Screenshots are not generated UI mockups.

## Observed end-to-end run (one captured scenario)

In the final captured run (see `screenshots/12_Navigation_Results.png` / `13_Analytics.png`):

| Metric | Observed value |
|---|---:|
| Grid | 24 × 16 cells |
| Final route length | 19 cell-to-cell moves |
| Explored nodes | 58 |
| A* planning duration | 0.20 ms (single local measured run) |
| Navigation duration | 2.02 s (movement interval set to 100 ms/cell; virtual browser timer) |
| Dynamic replans | 1 |
| Blocked-entry collisions | 0 |
| Destination | Reached |
| Image sample | 480 × 300 pixels; 2 dark-region proposals |

These are observed values from one sandbox run; timing varies by device/browser. No average-speed or real-vehicle claim is made. The README cites the same captured run.

## Application / API verification status

- **Fully tested in this environment:** Python planner and controller, local API routes and demo auth, OpenCV image endpoint, core browser navigation workflow, screenshot generation, CSV export, local account/profile/settings flow, responsive viewport smoke test.
- **Partially tested:** cross-platform startup instructions (static review only on Windows; executed natively on Linux), mobile layout (390px headless browser smoke test), moderate grid planning (not a large-map stress suite).
- **Not available / not tested:** Windows 3.12.10 execution, macOS execution, Google OAuth provider callbacks, real email delivery/verification, public deployment/custom domain, physical camera, hardware sensors/motors, YOLO model inference/training, ROS 2 and 3D simulator integration.
- **PPTX:** Generated as a 14-slide OOXML presentation with captured screenshots; validated by reopening the package with `python-pptx` and counting slides. No PowerPoint/LibreOffice visual rendering was available in the sandbox.
- **ZIP:** Created `Mohammad_Tashfeen_AI_Autonomous_Navigation_System.zip`; Python `zipfile.testzip()`/CRC validation passed. The 46-entry archive contains 16 genuine PNG screenshots and a valid OOXML PowerPoint package; requirements/source/tests/docs/startup are present and no `.venv`, cache, `.env` secret or SQLite database is bundled. The ZIP was extracted to a temporary directory and its server, homepage/static frontend, guest session and A* API plan were smoke-tested successfully.
