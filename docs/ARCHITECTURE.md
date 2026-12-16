# Architecture and data flow

## System boundary

This project is an educational, local 2D simulation. The browser draws and animates the virtual world; Python performs the path-planning request and optional OpenCV processing. It is not connected to physical sensors, actuators, cloud services, an identity provider or a robotics middleware stack.

## Block diagram

```text
                         ┌─────────────────────────────────────┐
                         │ Browser UI: HTML / CSS / JavaScript │
                         │ pages · forms · Canvas · local chart │
                         └──────────────┬──────────────────────┘
                                  same-origin JSON
                                        │
        Image data URL                 │ /api/plan
             │                         ▼
             ▼                 ┌────────────────────────┐
   ┌────────────────────┐      │ Python HTTP API server │
   │ OpenCV image lab   │      │ validation · demo auth │
   │ threshold/contours │      │ planner request router │
   └────────────────────┘      └───────┬──────────┬─────┘
                                       │          │
                            ┌──────────▼───┐  ┌───▼─────────────┐
                            │ A* grid      │  │ SQLite local    │
                            │ path planner │  │ demo accounts   │
                            └──────┬───────┘  └─────────────────┘
                                   │ path + explored + measured ms
                                   ▼
                    ┌───────────────────────────────┐
                    │ Browser virtual movement loop │
                    │ adjacent-cell check / replan  │
                    │ rendered robot + run metrics  │
                    └───────────────────────────────┘
```

## Data flow

1. The UI represents each occupied cell as integer `(x, y)`. Static and injected dynamic obstacles are held separately and combined for a planning request.
2. Start/goal selection and obstacle edits validate that cells remain inside the map and do not overlap protected start/goal positions.
3. JavaScript submits `{width,height,start,goal,obstacles}` over same-origin JSON to `/api/plan`.
4. The server passes values to `navigation.planner.astar`. The planner validates shape/dimensions and endpoint state, searches the four-neighbor grid, reconstructs the path, and returns a structured result with explored coordinates and elapsed `perf_counter` time.
5. The browser renders visited cells, route, obstacles, start, goal and robot. Its timer advances exactly one route node each tick. Before moving, it checks the next coordinate against current occupancy.
6. If the next node becomes occupied, the UI requests a new plan from the current position. A failed plan halts navigation; the route is not allowed to cross the blockage.
7. Completed run records are stored in browser `localStorage`; charts and CSV export derive from those actual records. Local accounts/settings use SQLite; run history is not account-synced.
8. In Vision Lab, a PNG/JPEG is sent to `/api/vision/analyze`. OpenCV applies grayscale thresholding, morphology and contour extraction, then returns measured region bounds and a rendered annotation. It does not output semantic class confidence.

## Modules

| Module | Responsibility | Actual implementation |
|---|---|---|
| `frontend/index.html`, `styles.css`, `app.js` | Responsive website and controls | Vanilla browser code, inline SVG icon symbols, Canvas 2D, no frontend build system |
| `src/server.py` | API, local demo sessions, storage | `ThreadingHTTPServer`, JSON routes, SQLite, scrypt password hashes, random cookie sessions |
| `src/navigation/planner.py` | Route planning | A* with heap queue, unit move costs, Manhattan heuristic, predecessor reconstruction |
| `src/navigation/control.py` | Testable navigation state machine | Position/route following, pause/resume/stop, blocked-cell detection and safe replanning |
| `src/navigation/perception.py` | Optional image obstacle proposals | OpenCV threshold, morphological opening and contours; classical CV only |
| `tests/` | Behavior validation | `unittest` planner, control, API/auth and CV checks |
| `scripts/capture_screenshots.py` | Browser proof capture | Playwright Chromium screenshots plus guest, map-edit, run, replan, CV, auth and mobile checks |

## API surface

- `GET /api/health` — health state and optional OpenCV availability.
- `GET /api/me` — current local/guest session (401 when signed out).
- `POST /api/guest` — issue temporary guest session with the specified display name.
- `POST /api/signup`, `POST /api/login`, `POST /api/logout` — local demonstration account lifecycle.
- `POST /api/profile`, `POST /api/settings` — authenticated local profile/preferences (guests are not allowed to save these account records).
- `POST /api/plan` — validated A* request (session required).
- `POST /api/vision/analyze` — optional image processing request (session required).

## Design decisions and limitations

- **Canvas rather than Pygame:** one UI hosts both product pages and the real-time visual map, with no extra graphical window/process dependency.
- **Standard library backend:** no Flask/FastAPI/Node install or package lock is needed. The local server serves the static frontend and JSON API on one origin.
- **No pretrained model:** no licensed/compatible inference model or weights were needed for the selected grid simulation. The small OpenCV module is clearly distinguished from YOLO/semantic detection.
- **Local only:** `ThreadingHTTPServer` is a development/portfolio server. It is not a hardened production service. Production deployment would require a WSGI/ASGI server, robust auth/CSRF/rate limiting, secure cookies over HTTPS, a managed database, backup/monitoring and provider configuration.
