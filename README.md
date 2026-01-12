# MyNotes

A standalone Linux desktop note-taking app with a glassmorphism UI.

## Features

*   **Glassmorphism UI**: Transparent, blurred background (dependent on compositor).
*   **Simple Layout**: Vertical sidebar for notes, large text area for writing.
*   **Persistence**: Notes are saved as JSON files in `~/.config/mynotes`.
*   **Auto-save**: Notes are saved automatically as you type and on exit.

## Requirements

*   Python 3
*   GTK4
*   PyGObject

## Installation

1.  **Install System Dependencies**:
    *   **Ubuntu/Debian**:
        ```bash
        sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 libgirepository1.0-dev libcairo2-dev
        ```
    *   **Fedora**:
        ```bash
        sudo dnf install python3-gobject gtk4 gobject-introspection-devel cairo-gobject-devel
        ```
    *   **Arch**:
        ```bash
        sudo pacman -S python-gobject gtk4
        ```

2.  **Install Python Dependencies**:
    It is recommended to use the system-provided `python3-gi` if possible. However, if you are in a virtual environment, you can install the dependencies via pip:

    ```bash
    pip install -r requirements.txt
    ```

    *Note: Installing PyGObject via pip requires the development headers (`libgirepository1.0-dev`, `libcairo2-dev`) installed in step 1.*

## Running the App

Run the `main.py` script:

```bash
python3 main.py
```

## Configuration

Notes are stored in `~/.config/mynotes` as JSON files. You can back them up or edit them manually if needed.
