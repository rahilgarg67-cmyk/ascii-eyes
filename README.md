# ASCII Eyes

Turn a close-up video of eyes into a live ASCII-art animation. Each frame is
cropped to the eye band, mapped from brightness to characters, and revealed
from scattered dots over the first few seconds — the effect popularised by
short-form video reels, recreated in plain Python.

## Install

```bash
pip install -r requirements.txt
```

Requires Python 3.10+.

## Use

Put a close-up eyes clip next to the script (a tight crop of just the eyes
works best), then:

```bash
python ascii_eyes.py eyes.mp4
```

Options:

```bash
python ascii_eyes.py eyes.mp4 --cols 140 --intro 3 --font-size 10
```

- `--cols` — characters across (more = more detail, slower). Default `118`.
- `--intro` — seconds for the dots-to-eyes reveal. Default `5`.
- `--font-size` — glyph size in points. Default `11`.

Press **Esc** or **Q** to quit, **Space** to pause. The clip loops.

## How it works

1. OpenCV reads each frame and crops to the eye band (face cascade when a
   face is found, otherwise the middle strip of the frame).
2. The crop is resized to the character grid and converted to grayscale.
3. Brightness is mapped through a contrast curve onto the character ramp
   ` .:-=+*#%@`, so bright areas get the densest glyphs.
4. Pygame renders pre-rendered glyphs; every cell has a random reveal time
   during the intro, which produces the scattered-dots-resolving effect.

## Contributing

Issues and pull requests are welcome. Ideas: webcam input, colour output,
exporting the animation as a GIF, and alternative character ramps.

## License

MIT — see [LICENSE](LICENSE).
