# Anti AFK Macro

A lightweight desktop utility for **Linux X11** that periodically performs a double-click on another workspace while restoring your original workspace and cursor position.

The macro also temporarily disables physical mouse input during execution. This prevents accidental mouse movement from interfering with the automated clicks.

![Application Screenshot](screenshot.png)

> **⚠️ This project is designed specifically for Linux running an X11 session.**
>
> It does **not support Windows, macOS, or Wayland**.

## Features

- Periodic automatic double-clicks
- Adjustable click interval
- Capture a custom click position
- Automatically switches to the target workspace
- Restores your original workspace
- Restores your mouse cursor position
- Temporarily disables physical mouse input during execution
- Configurable XInput device ID
- Clicks the center of the screen if no custom position is set
- Simple PyQt6 interface

## Requirements

### Operating System

- Linux
- **X11 desktop session**

This application uses:

- `xdotool` to control the mouse and workspaces.
- `xinput` to temporarily disable and enable physical mouse input.

It will **not work** on:

- ❌ Windows
- ❌ macOS
- ❌ Wayland sessions

### Python Requirements

- Python 3.10 or newer (recommended)

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Or install them directly:

```bash
pip install PyQt6 pynput
```

### requirements.txt

```text
PyQt6
pynput
```

## System Dependencies

The application requires **xdotool** and **xinput**.

### Ubuntu / Debian

```bash
sudo apt install xdotool xinput
```

### Arch Linux

```bash
sudo pacman -S xdotool xorg-xinput
```

### Fedora

```bash
sudo dnf install xdotool xinput
```

## Installation

Clone the repository:

```bash
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

(Optional) Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Install `xdotool` and `xinput` using your distribution's package manager.

Run the application:

```bash
python main.py
```

## Usage

1. Launch the application.
2. Set the click interval in seconds.
3. Set the XInput device ID for your physical mouse.
4. Click **Set Click Position** and select the location to click.
5. Press **Start** to begin the macro.
6. Press **Stop** to stop the macro.

### Finding Your Mouse Device ID

The macro uses `xinput` to disable physical mouse input during execution.

To list available input devices, run:

```bash
xinput list --short
```

Find the mouse device that you want to disable.

Enter its device ID in the application.

**Important:** Device IDs can change after a reboot, reconnecting a device, or restarting the input system. Check the ID if the mouse lock stops working.

## How It Works

The application periodically:

1. Saves your current mouse cursor position.
2. Disables the configured physical mouse device.
3. Switches to the target workspace.
4. Moves the cursor to the configured click position.
5. Performs two separate mouse clicks.
6. Switches back to your original workspace.
7. Restores your original cursor position.
8. Re-enables physical mouse input.

### Click Timing

The current tested click timing is:

| Action | Delay |
|---|---:|
| Move cursor before first click | 0.05 seconds |
| Between first and second click | 0.01 seconds |
| After second click | No additional delay |

These values are configured in `main.py` inside `instant_click()`.

The delays are kept short to reduce the time spent switching between workspaces.

## Project Structure

```text
.
├── main.py
├── ui.py
├── requirements.txt
└── assets/
```

## Notes

- This application requires an **X11 session**.
- Workspace numbers are configured in the source code.
- The default workspace indices are `0` and `1`.
- The target click position can be left unset. In that case, the macro clicks the center of the screen.
- The physical mouse device ID must match the device used by your system.
- Physical mouse input is restored after each macro execution.
- Click timing can be adjusted in `main.py`.

## License

This project is open source. Feel free to modify and distribute it under the terms of the license included with this repository.

## Disclaimer

This software is intended for automation and accessibility purposes. Users are responsible for ensuring they comply with the terms of service of any software or games in which they choose to use it.
