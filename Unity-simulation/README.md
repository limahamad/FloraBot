# FloraBot Unity Simulation

3D simulation environment for visualizing and testing FloraBot autonomous farm navigation and monitoring.

## Demo

![FloraBot Simulation](Recordings/Movie_001.gif)

## Overview

Unity-based simulation that recreates a farm environment where FloraBot can navigate, detect plants, and gather sensor data before deployment to physical hardware.

## Features

- 🌾 **Low Poly Farm Environment** - Optimized 3D farm scene with crops and terrain
- 🤖 **Robot Visualization** - 3D model of FloraBot with realistic movement
- 📡 **Sensor Simulation** - Virtual sensors for testing navigation algorithms
- 🎮 **Interactive Controls** - Manual and autonomous navigation modes

## Requirements

- Unity 2020.3 or later
- Windows/Mac/Linux

## Setup

1. **Open in Unity**
   - Launch Unity Hub
   - Click "Open" and select this folder
   - Wait for Unity to import assets

2. **Open Main Scene**
   - Navigate to `Assets/Scenes/`
   - Double-click the main scene to load

3. **Run Simulation**
   - Press Play button in Unity Editor
   - Use keyboard/gamepad for manual control

## Project Structure

```
Assets/
  ├── Scenes/          # Unity scenes
  ├── Scripts/         # C# control scripts
  ├── Materials/       # Textures and materials
  ├── LowPolyFarmLite/ # Farm environment assets
  └── Plugins/         # External libraries

Packages/              # Unity package dependencies
ProjectSettings/       # Unity project configuration
```

## Controls

*Configure controls based on your setup*

## What to Upload to GitHub

**Upload:**
- `Assets/` - Your project files
- `Packages/` - Package manifests
- `ProjectSettings/` - Project settings
- `README.md` and `.gitignore`

**Don't Upload** (handled by .gitignore):
- `Library/` - Unity cache (regenerated)
- `Logs/` - Log files
- `obj/`, `Builds/` - Build outputs
- `.vs/`, `*.csproj`, `*.sln` - IDE files
- `UserSettings/` - User preferences

## Development

This simulation serves as a safe testing ground for:
- Navigation algorithms
- Obstacle detection
- Path planning
- Sensor data collection
- Camera positioning

## Tech Stack

Unity Engine • C# • Low Poly Assets
