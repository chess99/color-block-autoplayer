# Color Block Game Auto-Player

This tool automatically plays the "Find the different color block" game. It uses ADB to capture screenshots from an Android device (or emulator), analyzes the image to find the unique color block, and taps it.

## Requirements

- Python 3
- Android Device or Emulator connected via ADB
- ADB installed and in system PATH

## Installation

1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Connect your Android device via USB or start your emulator.
2. Ensure ADB sees your device:
   ```bash
   adb devices
   ```
3. Open the game app on your device.
4. Run the script:
   ```bash
   python main.py
   ```
5. Choose **[s]** to Start the auto-player.
6. To stop, press `Ctrl+C` in the terminal or use the stop condition (not being on the game screen).

## Configuration

You can adjust parameters in `utils.py` if detection fails:
- `min_area`: Minimum size of a block to be detected.
- Color thresholds in `find_odd_block`.

## Logic

1. **Capture**: Screenshot via `adb exec-out screencap -p`.
2. **Detect**: Converts to HSV, thresholds non-black areas, finds square contours.
3. **Analyze**: Calculates average color of each square. Identifies the outlier by sum of distances to other colors.
4. **Action**: Taps the center of the outlier block.

