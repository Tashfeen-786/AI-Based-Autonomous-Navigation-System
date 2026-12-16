# Troubleshooting

## Python version / venv

- **Python is not found / `py -3.12` fails:** Install Python 3.12 64-bit from python.org and enable the launcher, or edit the startup selection to use another compatible Python (3.11+). The application was executed in the build sandbox on Python 3.13.18; Python 3.12.10/Windows was not available for a native test.
- **`.venv` creation reports permissions or missing `venv`:** Extract to a writable directory, confirm the Python installation includes its standard `venv` module, remove only the project's incomplete `.venv`, then rerun the batch script.
- **PowerShell refuses activation:** Do not change machine-wide policy just for this demo; directly run `.venv\Scripts\python.exe src\server.py`.
- **Dependency install fails:** Core application has no third-party pip dependencies. The image lab alone needs `python -m pip install -r requirements-vision.txt`. Use the same interpreter/virtual environment for installation and startup. Check internet/proxy policy if wheel download fails.

## Startup and local server

- **Port 8000 already in use:** Set `NAV_PORT=8001` in the launch console before starting, then visit `http://127.0.0.1:8001`; or stop the other local process. The default Windows batch launcher uses port 8000.
- **Browser cannot connect:** Keep the server console open; look for the startup URL and any bind/database error. Local server is started with `python src/server.py`.
- **Database read-only/locked:** Ensure the extracted project and `data/` directory are writable and that no second instance is writing the same SQLite DB. Set `NAV_DB_PATH` to a writable file path to move local DB state.
- **Blank/old frontend after editing:** Hard-refresh the browser (Ctrl+F5). Static resources are same-origin and the local server uses no frontend bundler.
- **No buttons respond:** Open browser developer console and server console. Check that JavaScript was not disabled and the app loads `/app.js` without 404/JavaScript errors.
- **Mobile map does not fit:** Use current browser zoom/default scale; the canvas scales with its container. Report any persistent horizontal overflow with viewport width and screenshot.

## OpenCV / Vision Lab

- **Vision Lab says OpenCV unavailable:** Install the optional `requirements-vision.txt` inside the project environment and restart the local Python server. The core simulator remains usable without OpenCV.
- **`cv2` binary import error:** Remove conflicting `opencv-python` and `opencv-python-headless` packages from this isolated venv, then install only the headless requirement; install a wheel compatible with Python and operating system.
- **Image not accepted:** Choose PNG or JPEG smaller than 6 MB and no larger than 16 megapixels. The endpoint validates media/data and OpenCV decoding.
- **No regions found / too many regions:** Adjust the dark-pixel threshold. The implemented method is grayscale intensity segmentation with morphology and area filtering. Lighting, shadows, texture and low contrast can yield missed/merged/noisy proposals; it does not infer object categories or confidence.
- **YOLO weights missing:** No YOLO model is part of this project, so do not download arbitrary weight/config pairs into the UI. YOLO is a documented future possibility only.

## Grid planning and movement

- **No route reported:** Check that start and goal are in-bounds, unoccupied and connected by free cells. For the default map, the wall openings are intentional. Erase an obstacle or choose another destination.
- **Start/destination click appears ignored:** Select the corresponding map tool first; choose a distinct free cell. The simulator rejects out-of-bounds and obstacle-overlap selections.
- **A* API error after a code edit:** Restart the Python process after modifying backend modules; the standard server does not hot-reload. The browser's route planner requires an authenticated guest/account session.
- **Robot stops at obstacle:** This is a safety behavior. If a safe route exists, a replanning request finds it; if the goal is cut off, the agent stops and the UI shows the blocked state.
- **Replan does not visibly change route:** Inject a blockage ahead of the moving robot, not under its current or destination cell. A map with multiple alternatives may produce a visibly different route; pause after injection to inspect it.
- **Agent speed:** Set the movement interval slider; lower milliseconds advance cells faster. Speed affects the demo animation, not the cost of an A* edge.
- **Collision count non-zero:** This indicates the controller was prevented from entering an occupied cell. It should not pass through that obstacle. Re-run after applying a new route. Unit tests cover safe replan and stop cases.

## Authentication and providers

- **Signup email already used:** Local SQLite enforces unique email. Use a different email, or remove only the local demo DB when you intentionally want to reset all demo accounts.
- **Cannot sign in:** Verify local email/password and that the same project's SQLite DB is used. There is no password reset or email verification flow.
- **Google button displays setup notice:** Expected. Google OAuth client credentials and callback URI are not configured or implemented in this local deliverable. Do not treat the button as successful login.
- **No verification email arrives:** Expected. No SMTP/email provider is integrated or configured; local sign-up is a demo fallback only.
- **Guest cannot save profile:** By design. Guest is temporary and can explore the simulator, but persistent profile/settings are reserved for registered local demo accounts.

## Browser automation and screenshots

- **`playwright` import/browser missing:** Install optional development requirements in the chosen environment, then install Chromium with `python -m playwright install chromium`. Network access may be required for the browser download.
- **Chromium launch reports OS libraries missing:** Install the browser's supported shared libraries for the operating system; browser automation is a development task, not a runtime requirement.
- **Screenshot script can't connect:** Start the application first, or pass `--base-url` to `scripts/capture_screenshots.py`.
- **A screenshot step times out:** Inspect the server log and browser console; rerun from a clean browser context after fixing any genuine app issue. Do not manually fabricate replacement images. The capture script waits for app toasts to clear before recording.
- **Screenshots are not included in ZIP:** Ensure the final packaging command includes `screenshots/*.png`; verify each opens and has non-zero size.

## GitHub / deployment

- **Git says identity missing:** Configure a local Git username/email before creating commits; the project includes commit message suggestions but no commits/remotes have been pushed.
- **Push rejected/authentication error:** Create/authorize a GitHub remote and use the official credential flow. No remote URL or credentials are included here.
- **Public deployment:** Do not expose the demo server directly on the internet. Follow `DEPLOYMENT.md` for what must be replaced before production: server, database, authentication/CSRF protections, rate limits, secure cookies, HTTPS and monitoring.
