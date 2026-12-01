# Realistic 3D Solar System

A real-time, interactive solar system visualization built with Python, Pygame, PyOpenGL, NumPy, and Pillow. The scene includes the Sun, the eight planets, selected moons, Saturn's rings, an asteroid belt, orbital paths, a procedural star field, and a heads-up display.

## Features

- Procedurally generated textures for the Sun and planets
- Animated planetary orbits and axial rotation
- Moon orbits for Earth, Mars, Jupiter, and Saturn
- Saturn's textured ring system
- Procedurally generated asteroid belt and star field
- Orbit-line and HUD toggles
- Adjustable simulation speed
- Mouse and keyboard camera controls
- Planet and Sun camera-focus modes
- Resizable window

## Requirements

- Python 3.9 or newer
- A desktop environment with OpenGL support
- Python packages:
  - `pygame`
  - `PyOpenGL`
  - `numpy`
  - `Pillow`

## Installation

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd CG
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required packages:

```bash
python -m pip install pygame PyOpenGL numpy Pillow
```

On Windows, activate the virtual environment with:

```powershell
.venv\Scripts\activate
```

## Run the Project

```bash
python main.py
```

A 1280 x 800 resizable window will open with the solar system scene.

## Controls

| Input | Action |
| --- | --- |
| Left mouse drag | Rotate the camera |
| Mouse wheel / `W` / `S` | Zoom in and out |
| Arrow keys | Rotate or pitch the camera |
| `Space` | Pause or resume the simulation |
| `+` / `-` | Increase or decrease simulation speed |
| `O` | Toggle orbital paths |
| `H` | Toggle the HUD |
| `0` | Focus the camera on the Sun |
| `1`-`8` | Focus the camera on Mercury through Neptune |
| `Esc` | Exit the application |

## Project Structure

```text
.
├── main.py          # Application entry point, input handling, and HUD
├── gl_core.py       # Pygame/OpenGL context, lighting, camera, and rendering setup
├── solar_system.py  # Scene graph, planet specifications, animation, and drawing
├── textures.py      # Procedural planet and ring texture generation
└── README.md
```

## How It Works

- `SolarSystemScene` stores all orbital and visual data for the Sun, planets, moons, rings, asteroids, and stars.
- `SpaceGLContext` creates the Pygame/OpenGL window and manages projection, viewport, lighting, camera movement, and frame swapping.
- `textures.py` generates equirectangular-style RGB/RGBA textures at startup using seeded NumPy noise and Pillow.
- `main.py` runs the 60 FPS update loop, processes controls, updates simulation speed, and draws the HUD.

## Notes

- Orbital sizes and speeds are visually scaled and do not represent real astronomical distances or periods.
- The application uses legacy fixed-function OpenGL APIs.
- Older or virtualized graphics drivers may require an active, OpenGL-capable Pygame display.
