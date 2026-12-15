# Modern Calculator v2.0

A clean desktop calculator built with Python and CustomTkinter.

## Features
- Light and dark themes
- Calculation history (up to 30 recent calculations)
- Keyboard support
- Basic arithmetic, percentages, and sign toggle

## Run
```bash
python -m pip install -r requirements.txt
python app.py
```

On Windows, you can also double-click `start.bat`.

## Build a Windows EXE
```bash
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name ModernCalculator --collect-all customtkinter app.py
```
The EXE will be in the `dist` folder.
