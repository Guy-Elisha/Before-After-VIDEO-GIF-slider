# Before & After Slider Animation Generator

A Python GUI tool that creates before/after comparison animations with a sliding line effect.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)


  ## Demo
        
   https://github.com/Guy-Elisha/Before-After-VIDEO-GIF-slider/blob/main/comparison.mp4
      

## Features

- Sliding line reveals "before" image over "after" image
- Supports GIF and video output (MP4, AVI, MOV)
- Customizable line width and color
- Adjustable animation speed and frame count
- Ping-pong animation (slides back and forth)
- Live image previews
- Color picker for the dividing line

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/Python-Before-After.git
cd Python-Before-After
```

2. Install dependencies:
```bash
pip install Pillow opencv-python numpy
```

## Usage

```bash
python before_after_gui.py
```

### Settings

| Setting | Description | Default |
|---------|-------------|---------|
| Frames | Number of frames in animation | 60 |
| Duration (ms) | Frame duration (GIF only) | 80 |
| FPS | Frames per second (video only) | 20 |
| Line Width | Dividing line width in pixels | 1 |
| Line Color | RGB color of the dividing line | White |
| Ping-pong | Slide back and forth | On |
| Loop | Repeat animation | On |
| Loop Count | Times to repeat in video | 3 |
| Format | GIF, MP4, AVI, or MOV | GIF |

## Tips

### Making the animation slower
- Increase **Frames** (e.g., 120 instead of 60)
- Increase **Duration** for GIF (e.g., 100-150ms)
- Decrease **FPS** for video (e.g., 10-15)

### Making the animation faster
- Decrease **Frames** (e.g., 30)
- Decrease **Duration** for GIF (e.g., 30-50ms)
- Increase **FPS** for video (e.g., 30-60)

### Line visibility
- Use a contrasting color for the line
- Increase line width for more visibility
- Set line width to 0 to hide the line completely

## Requirements

- Python 3.8+
- Pillow
- OpenCV (opencv-python)
- NumPy

## License

MIT License
