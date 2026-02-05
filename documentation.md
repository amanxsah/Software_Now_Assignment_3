# Biste Image Tool – Documentation

## Overview
Biste Image Tool is a Tkinter desktop app that demonstrates OOP, OpenCV image processing, and a user-friendly UI. It lets you open common image formats, apply adjustments/effects, undo/redo edits, and save the result.

## Features
- **Formats**: JPG, PNG, BMP.
- **Adjustments**: Blur (Gaussian), Brightness, Contrast.
- **Effects**: Grayscale, Canny Edge Detection.
- **Transforms**: Rotate 90°/180°/270°, Flip Horizontal/Vertical, Resize with custom dimensions.
- **Workflow aids**: Undo/Redo, Reset to original, Non‑cumulative reapply per effect, Dirty indicator in status bar.
- **Accessibility/UX**: Keyboard shortcuts, scrollable control panel for small screens, message boxes for errors/confirmations.

## Keyboard Shortcuts
- Open: `Ctrl+O` (macOS: `Cmd+O`)
- Save: `Ctrl+S` (macOS: `Cmd+S`)
- Save As: `Ctrl+Shift+S` (macOS: `Cmd+Shift+S`)
- Undo: `Ctrl+Z` (macOS: `Cmd+Z`)
- Redo: `Ctrl+Y` (macOS: `Cmd+Y`)

## Running the App
1) Install dependencies (recommended in the provided venv):
```bash
source .venv/bin/activate
pip install -r requirements.txt
```
2) Launch:
```bash
python main.py
```

## Using the UI
1) Click **Open Image…** (or use `Ctrl/Cmd+O`) to load a JPG/PNG/BMP.
2) Apply adjustments/effects from the sidebar. Sliders set blur kernel, brightness, and contrast.
3) Use **Undo/Redo** from the menu or shortcuts to step through history.
4) **Reset to Original** restores the first-loaded state.
5) **Resize…** prompts for new width/height (guarded to ≤ 10,000 px).
6) Save with **Save** or **Save As…**; status bar shows filename and dimensions, with `*` when unsaved changes exist.

## Project Structure
- `main.py` — entry point launching the GUI.
- `app/main_window.py` — Tkinter UI and wiring of controls, file dialogs, history, and display.
- `app/image_document.py` — encapsulates image state, file paths, dirty flag, and history integration.
- `app/history.py` — undo/redo stack management.
- `app/image_processor.py` — stateless OpenCV operations (adjustments, effects, transforms).
- `requirements.txt` — Python dependencies (opencv-python, Pillow).

## Design Notes
- OOP principles: state is encapsulated in `ImageDocument` and `ImageHistory`; processing is separated into `ImageProcessor`; `MainWindow` coordinates interactions.
- Each effect keeps its own base image to prevent unintended cumulative stacking when reapplying the same effect.
- Controls disable until an image is loaded; scrollable sidebar keeps all options reachable on small screens.
- Status bar provides quick context (filename, dimensions, dirty indicator).

## Common Issues / Tips
- If Tkinter is missing on macOS, install `python-tk` (Homebrew: `brew install python-tk`).
- Large resize requests are limited to 10,000 px per side to avoid memory errors.
- If images look washed after multiple brightness/contrast tweaks, reapply from original using **Reset to Original**.

## License
Internal/educational use; no explicit license provided. Adjust as needed for distribution.
