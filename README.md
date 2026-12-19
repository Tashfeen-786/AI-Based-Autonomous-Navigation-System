# AI-Based Autonomous Navigation System

**Developed by Mohammad Tashfeen**

A portfolio-ready, browser-based 2D autonomous navigation demonstrator. Configure an occupancy grid, calculate a shortest safe path with a Python A* implementation, move a virtual agent one grid cell at a time, inject an obstacle during travel, and inspect genuine navigation metrics. The optional Vision Lab uses OpenCV classical image segmentation to propose dark connected regions in an uploaded image.

> This is an educational software simulation, not a production vehicle or safety-certified controller. No physical robot, camera, GPS, LiDAR, ROS, CARLA, Gazebo, Webots, or trained YOLO model is included.

## Project overview

Autonomous navigation combines an environment representation, obstacle perception, route planning, movement control, and feedback when conditions change. The application demonstrates this loop in a deterministic, editable grid so that each planning decision can be inspected.

### What works

- Professional responsive website with a public overview, account screens, overview dashboard, interactive simulator, image-perception lab, analytics, profile, preferences, and architecture/help pages.
- Interactive occupancy map with selectable start/goal cells and place/erase obstacle tools.
- Real Python A* (open priority queue, g-costs, Manhattan heuristic, closed/explored set, path reconstruction and unreachable reporting). Four-directional unit-cost moves; diagonal movement and corner cutting are not enabled.
- Virtual cell-by-cell movement, run/pause/resume/stop/reset, boundaries, obstacle checks, dynamic blockage injection, safe replanning, and no-route stop.
- Measured path length, explored cells, planning duration, movement duration, obstacle/replan/collision counts, arrival results, locally persisted run history and CSV export.
- Optional OpenCV grayscale threshold, morphology and contour segmentation of uploaded PNG/JPEG images. Region bounds are proposals only; there are no semantic labels or confidence estimates.
- Guest access using the display name **Mohammad Tashfeen**. Local email/password demo accounts use salted scrypt password hashes and SQLite sessions.

### Deliberately not claimed

- Google OAuth, real email sending/verification, production identity management, cloud sync, trained model inference, YOLO, lane detection, webcam capture, physical robot actuation, or ROS/3D simulator integration.
- Account verification is not active. The signup message identifies the local-demo limitation. Google sign-in displays a setup notice rather than pretending to authenticate.
- The OpenCV lab is a hand-engineered intensity heuristic, not a learned object detector. It is optional and is not required for the navigation simulator.

## Technical options considered

| Option | Technologies | Difficulty / setup | Hardware / GPU | Expected result and fit |
|---|---|---|---|---|
| **A — virtual navigation (selected)** | Python, custom Canvas 2D map, Python A*, standard-library HTTP/SQLite; optional OpenCV | Beginner-friendly; minimal setup, no frontend build step | Ordinary laptop, CPU only; no GPU | Complete route planning, simulation, movement, re-planning and portfolio UI. Best practical balance for reliable beginner demonstration. |
| **B — AI/CV enhancement** | OpenCV, NumPy, Pygame or custom UI, A*, pretrained lightweight YOLO | Intermediate; model packages/weights and camera/model compatibility add setup burden | CPU possible for small models; GPU improves speed but is not guaranteed | Adds image/video inference when legitimate weights and camera conditions are available. This project implements only optional classical OpenCV segmentation, not YOLO. |
| **C — robotics simulation** | ROS 2 and one of Gazebo, CARLA or Webots, plus perception/navigation integrations | Advanced; OS/version matching, multi-service setup and simulator asset costs | Larger CPU/RAM; GPU often useful for 3D graphics and deep models | More realistic robot/sensor integration, but disproportionate to this lightweight laptop-ready demonstration. Not installed or integrated. |

### Simulator decision

A custom 2D browser Canvas simulation is the primary simulator. It was selected over Pygame to make the same simulation accessible inside the website-style application without an extra graphical dependency. The actual planner/controller are Python modules reached through the local HTTP API. CARLA, Gazebo, Webots and ROS 2 were evaluated as alternatives only; they are not implemented. Future integration would require a compatible ROS/simulator installation and an adapter translating grid/pose and obstacle data into the simulator's messages/APIs.

## Architecture and data flow

```text
Browser UI (HTML / CSS / JS)
  ├─ map tools, start/goal, run controls, charts, account screens
  ├─ Canvas occupancy-grid renderer and one-cell movement timer
  ├─ optional image upload ─────────────────────────────┐
  └─ same-origin JSON API                               │
          │                                               ▼
Python ThreadingHTTPServer                         OpenCV perception
  ├─ input validation                              grayscale threshold
  ├─ demo auth/session + SQLite                     morphology + contours
  ├─ /api/plan ──> navigation.planner.astar         region proposals
  └─ /api/vision/analyze ────────────────────────────────┘
          │
          ▼
A* search -> path + explored cells + timing -> UI visualization
          │
          └─ virtual controller checks the next cell, replans before entry,
             stops safely if blocked, and records arrival/run metrics
```

**Modules:** `src/navigation/planner.py` handles A*. `control.py` provides a UI-independent navigation state machine. `perception.py` contains optional classical OpenCV image segmentation. `src/server.py` provides the local API, input checks, password hashing and SQLite-backed local demo accounts. `frontend/` contains the single-page web experience and canvas simulation. Browser movement advances by exactly one adjacent grid node per tick; the browser does not teleport the agent to the goal.

## Folder structure

```text
AI-Based-Autonomous-Navigation-System/
├── frontend/                 Website, styles, SPA and Canvas simulation
├── src/
│   ├── server.py             Local HTTP/JSON API and local demo auth
│   └── navigation/
│       ├── planner.py        A* grid planner
│       ├── control.py        Navigation state machine and replan logic
│       └── perception.py     Optional OpenCV dark-region proposals
├── tests/                    Automated planner, controller, API and CV tests
├── scripts/                  Screenshot and presentation-generation utilities
├── docs/                     Architecture, assessment, tests, deployment, troubleshooting
├── screenshots/              Genuine images captured from the running app
├── presentation/             Generated .pptx presentation
├── data/                     Runtime SQLite database (ignored; created on first run)
├── outputs/                  Local generated exports
├── START_APPLICATION.bat     Windows virtual-environment-aware launcher
├── requirements.txt          Core application: standard library only
├── requirements-vision.txt   Optional OpenCV install
├── requirements-dev.txt      Optional QA/document-generation dependencies
└── README.md
```

## Requirements and setup

- Windows, macOS or Linux; Python **3.12 recommended** (Python 3.11+ is generally suitable). The project core uses Python's standard library.
- A current desktop/mobile browser. No GPU is needed. OpenCV is optional; the navigation simulator works without it.

### Windows (beginner path)

1. Extract the ZIP to a writable folder.
2. Double-click `START_APPLICATION.bat`.
3. If a Windows firewall prompt appears, allow local/private access only as appropriate.
4. Open `http://127.0.0.1:8000` and choose **Continue as Guest**.
5. Stop the server with **Ctrl+C** in the console window.

The launcher prefers the Python 3.12 launcher (`py -3.12`) if present; otherwise it uses `python`. It creates an isolated `.venv` and does not modify global Python packages. The extracted project must be writable so the SQLite database can be created.

### Manual setup (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python src\server.py
```

If PowerShell activation is restricted, do not change machine-wide policy; call `.venv\Scripts\python.exe src\server.py` directly.

### macOS / Linux

```bash
python3 -m venv .venv
. .venv/bin/activate
python src/server.py
```

Open `http://127.0.0.1:8000`; stop using Ctrl+C. No `pip install` is necessary for core features.

### Optional OpenCV image lab

Install the optional package inside the project's environment:

```bash
# Windows
.venv\Scripts\python.exe -m pip install -r requirements-vision.txt
# macOS/Linux
.venv/bin/python -m pip install -r requirements-vision.txt
```

The server checks OpenCV availability and makes Vision Lab limitations clear. No model weights are downloaded or required.

## How to use

1. Select **Open the navigation studio** or **Continue as Guest**. The guest display name is Mohammad Tashfeen.
2. Open **Navigation simulator**. The 24 × 16 map includes deterministic static obstacles and an open passage.
3. Choose a map interaction tool: **Place obstacle**, **Set start**, **Set destination**, or **Erase obstacle**. Click a free grid cell. Start and goal cells cannot be occupied.
4. Select **Plan route**. Inspect the explored cells, route, planner timing and route length.
5. Use **Start navigation**, **Pause / resume**, **Stop**, or **Reset**. The robot moves one cell per timer step.
6. For a dynamic obstacle demonstration, start navigation and select **Inject route blockage**. The API replans from the current robot position before it advances again. If no safe route remains, it stops.
7. Open **Analytics & reports** to see completed-run metrics and export the local history as CSV.
8. Open **Vision lab**, load the built-in sample scene or upload a PNG/JPEG, then run segmentation. Adjust the threshold to see how image intensity affects region proposals.

### Keyboard/mouse

The simulator map is mouse-operated. Select the relevant tool before clicking. The grid origin is the upper-left; coordinates are integer `(column, row)` values.

## Planning implementation

For a cell `n`, the priority is `f(n) = g(n) + h(n)`. Each of the four adjacent in-bounds free cells costs 1; `h(n) = |x_goal-x_n| + |y_goal-y_n|`. The implementation uses a heap-backed open queue, per-cell best cost, predecessor links, stale-queue-entry suppression, and an explored set. This heuristic is admissible/consistent on this four-neighbor uniform-cost grid, so the returned path is shortest. Invalid dimensions/coordinates, blocked start/goal, and unreachable paths return meaningful outcomes instead of raising through the UI. Start equal to goal returns a one-cell route with zero moves.

## Authentication and privacy notes

Local account passwords are hashed with Python `hashlib.scrypt` and random per-user salt; session tokens are random and only their SHA-256 digests are stored. SQLite data is written to `data/navigation.db` and excluded from Git. This is a portfolio demonstration, not a hardened public SaaS authentication service. The Render-hosted instance is publicly reachable, so use synthetic credentials only. There is no email provider, verification, password reset, Google OAuth, cross-origin API, or production database migration process. Do not submit sensitive personal information or use this demo for real operational workloads.

Configure local port/database via `NAV_HOST`, `NAV_PORT` and optional `NAV_DB_PATH`. `.env.example` documents reserved provider variables; the application does not load `.env` or implement those external providers.

## Screenshots

Genuine automated captures are stored in [`screenshots/`](screenshots/). Captures are generated from the running application with browser automation; they are evidence of the current implemented build, not mockups. The set includes public, auth, simulator, path, dynamic obstacle, vision, analytics, profile and settings views.

| Homepage | Live A* simulation |
|---|---|
| ![Homepage](screenshots/01_Homepage.png) | ![A* route planning](screenshots/09_AStar_Path_Planning.png) |

| Dynamic obstacle replanning | OpenCV region proposals |
|---|---|
| ![Dynamic obstacle replanning](screenshots/11_Obstacle_Avoidance.png) | ![OpenCV computer vision lab](screenshots/14_Computer_Vision.png) |

One observed completed browser run (captured in `screenshots/12_Navigation_Results.png`) produced a 19-cell route, 58 explored cells, a 0.20 ms planning duration, 2.02 seconds elapsed navigation, one dynamic replan and zero collision entries on the build sandbox. These are run-specific observations, not general hardware-independent performance guarantees.

## Tests and verification

Run the automated suite with:

```bash
python -m unittest discover -s tests -v
```

The suite covers A* optimality and edge cases, blocked/unreachable routes, route following, pause/resume, dynamic replanning, collisions/bounds, local guest/auth/profile flows and optional OpenCV image segmentation. The recorded results and execution environment are in [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md). Browser automation evidence and environment-specific limitations are documented there; do not infer Windows/Python 3.12 testing from a Linux/Python 3.13 run.

## Presentation and portfolio content

The 14-slide portfolio deck is in [`presentation/AI_Autonomous_Navigation_System.pptx`](presentation/AI_Autonomous_Navigation_System.pptx). It uses actual project screenshots, measured test information and the implemented system scope.

Suggested repository name: `ai-based-autonomous-navigation-system`  
Suggested description: `Interactive 2D autonomous navigation demo with Python A*, occupancy-grid perception, collision-aware movement, dynamic replanning, and optional OpenCV segmentation.`  
Suggested topics: `autonomous-navigation`, `path-planning`, `a-star`, `robotics-simulation`, `opencv`, `python`, `canvas`, `occupancy-grid`, `simulation`.

Suggested meaningful commit sequence: `chore: scaffold navigation studio`; `feat: implement tested A-star grid planner`; `feat: add collision-aware movement and route replanning`; `feat: build responsive simulation workspace`; `feat: add local guest and demo account flow`; `feat: add optional OpenCV region proposals`; `test: cover planner, controller and API cases`; `docs: add architecture, test report and portfolio assets`.

**Published repository:** https://github.com/Tashfeen-786/AI-Based-Autonomous-Navigation-System

**Live portfolio demo:** https://ai-based-autonomous-navigation-system-jt5v.onrender.com

The Render demo runs on the Free plan for portfolio viewing. Its SQLite database is on the instance filesystem and is not backed by a persistent disk, so account/session data may be cleared by redeploys or restarts. Use synthetic credentials only; never commit `.env`, SQLite databases, or real account data.

### Resume bullet ideas (scope-accurate)

- Implemented an interactive 2D autonomous navigation demonstrator with a Python A* planner, Manhattan heuristic, occupancy-grid validation, route visualization and unreachable-goal handling.
- Built a cell-step virtual robot controller with pause/resume, collision checks, dynamic-obstacle replanning and measured navigation metrics.
- Added optional OpenCV threshold/morphology-based obstacle-region proposals, local SQLite demo accounts, automated tests and browser-captured portfolio documentation.

### LinkedIn project description

Developed a browser-based autonomous navigation demonstrator that connects an editable occupancy grid to a real Python A* path planner and a cell-by-cell virtual robot controller. The simulation visualizes explored nodes and routes, handles dynamic obstacles through replanning, and reports measured run metrics. An optional OpenCV lab demonstrates classical dark-region image segmentation; it is not a trained object detector. The project is an educational simulation, with no hardware or ROS/3D simulator integration.

## Limitations and future work

The occupancy map is directly provided by the simulator; no localization, SLAM, sensor fusion, camera-based lane extraction, learned object detection, continuous kinematics, uncertainty, dynamic physical models, or real-world safety guarantees are implemented. OpenCV proposals are intensity-based and will fail on varied lighting/backgrounds. Demo accounts and local data are not appropriate for internet-facing production use. Guest run history is local to the browser; registered demo accounts do not synchronize run history across devices.

Future possibilities (not current features): webcam/video input, calibrated image-to-grid obstacle extraction, a separately configured lightweight pretrained detector, lane segmentation, ROS 2 navigation adapter, Gazebo/Webots/CARLA bridge, SLAM, LiDAR, multiple agents, reinforcement learning, deployment hardening and a managed database.

## Troubleshooting

See [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) for startup, Python, OpenCV, browser, authentication and route-planning guidance. The project has no Node/frontend build dependency, GPU model, dataset or internet fetch requirement for core operation.

## License and authorship

This project is released under the custom **All Rights Reserved** notice in `LICENSE`. No permission to copy, modify, redistribute, publish, or commercially use the project is granted without prior written permission from the copyright holder, except where applicable law requires otherwise.

**Developed by Mohammad Tashfeen.**
