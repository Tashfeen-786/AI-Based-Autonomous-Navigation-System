# Environment assessment and stack selection

## Original project source reviewed

The provided `AI-Based Autonomous Navigation System.pdf` was extracted and reviewed in full: **28 pages, approximately 22,700 extracted text characters**. It describes an industry-oriented virtual-first navigation system; proposes Python/OpenCV/NumPy/Matplotlib and A*/Dijkstra/BFS as choices; identifies CARLA/Gazebo/Webots/Pygame/custom simulation as alternatives; shows hardware and camera/YOLO ideas; requests architecture, practical implementation, GitHub proof, documentation and a tested simulation workflow. Later pages include physical hardware illustrations and staged camera/sensor deployment material. They are options/reference material, not proof that such hardware is available. The project brief explicitly excludes question-bank material, so the final project does not reproduce that material.

## Observed build sandbox

| Item | Observed value | Implication |
|---|---|---|
| OS | Debian GNU/Linux 13 (container) | Development/testing occurs in Linux, not target Windows. |
| Architecture | x86_64 | Standard CPU path available. |
| Python | Python 3.13.18 | No Python 3.12.10 executable was exposed in this sandbox. Windows launcher prefers `py -3.12` when available. |
| CPU / memory | 2 vCPU; approximately 1.9 GiB reported RAM | Lightweight deterministic simulation and standard-library server are appropriate. |
| GPU | `nvidia-smi` not present | No GPU assumed or needed. This is not proof that no accelerator exists. |
| Node | v20.20.2 available | Not needed; no Node build chain included. |
| Packages observed | NumPy 2.3.5, OpenCV 4.11.0, Matplotlib 3.11.2, Pillow 13.0.0, pytest 9.0.3, Playwright Python package | OpenCV is available for the optional CV demo in this sandbox. Core app remains dependency-free. |
| Browser automation | Playwright Chromium 153.0.8010.12 installed in sandbox for verification | Actual rendered screenshots can be and were captured. Browser is not bundled. |
| Version control | Git 2.47.3 | Local Git-ready structure and commit plan prepared; no remote was authorized. |
| Target environment requested | Windows + VS Code + Python 3.12.10 (64-bit) | This environment was not available; Windows behavior is documented but not executed here. |

## Three feasible options compared

1. **A — lightweight virtual navigation (selected):** Python A* API, custom Canvas 2D map/controller, SQLite demo auth and optional OpenCV segmentation. Low complexity, CPU-only, no model assets. Meets the key route/perception/control demonstration without simulator install.
2. **B — intermediate learned perception:** Python + OpenCV + a YOLO family model + weight distribution/versioning and camera/frame input, plus A*. More object-recognition capability but model source/licensing, weight download, inference and CPU/mobile performance introduce external setup uncertainty. Not required for a genuine grid planner; not selected. A classical OpenCV segmentation demo is included, but not misrepresented as this option's YOLO capability.
3. **C — advanced robotics simulation:** ROS 2 plus one simulator (Gazebo, CARLA or Webots), camera/lidar/pose bridges and navigation adapters. High setup/OS compatibility and graphics/runtime demands; no simulator/hardware here. Not selected or installed.

## Why the selected application is practical

A custom Canvas simulation delivers a high-quality browser product and reliable headless screenshots, while the backend runs true Python A*. The core application requires no pip packages. The optional OpenCV interface offers an honest, inspectable computer-vision example with explicit limitations. It preserves important engineering ideas without pretending to train a model or connect sensors.

## Alternatives not integrated

No Pygame, CARLA, Gazebo, Webots or ROS 2 were installed. Future integration is feasible only after selecting one target stack and implementing an adapter/data model for pose, occupancy and sensor readings; current demonstration is a grid/world simulation.
