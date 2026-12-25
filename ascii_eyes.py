"""
ASCII Eyes - recreates the reel effect:
a close-up video of eyes, redrawn live as ASCII characters,
revealing from scattered dots over the first few seconds.

Setup:
    pip install -r requirements.txt

Use:
    python ascii_eyes.py eyes.mp4 [--cols 118] [--intro 5] [--font-size 11]
    A tight crop of just the eyes works best.
    Press Esc / Q to quit, Space to pause.
"""

import argparse
import time

import numpy as np

DEFAULT_COLS = 118      # characters across (more = more detail, slower)
BG = (24, 26, 38)       # dark blue-black background from the reel
INK = (240, 220, 205)   # warm off-white characters
RAMP = 1.8              # contrast curve; higher = darker shadows

# Dark -> bright. Bright parts of the frame get the densest characters.
CHARS = " .:-=+*#%@"


def rows_for_cols(cols):
    """Rows for a grid `cols` wide. Characters are taller than wide,
    so fewer rows keep the image's proportions."""
    return max(1, int(cols * 0.32))


def brightness_to_indices(gray):
    """Map a 0-255 grayscale array to indices into CHARS.

    A contrast curve deepens shadows before quantising, so mid-tones
    fall toward sparser glyphs and highlights stay dense.
    """
    norm = np.clip((gray.astype(np.float32) / 255.0) ** RAMP, 0, 1)
    return (norm * (len(CHARS) - 1)).astype(np.int32)


def eye_crop(frame):
    """Crop to the eye band. Uses a face cascade if it finds one,
    otherwise falls back to the upper-middle strip of the frame."""
    import cv2

    h, w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = cascade.detectMultiScale(gray, 1.1, 5)
    if len(faces):
        x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
        # Eyes sit roughly 25%-50% down the face box.
        return frame[y + int(fh * 0.22): y + int(fh * 0.55), x: x + fw]
    # Already a close-up? Just take the middle band.
    return frame[int(h * 0.25): int(h * 0.75), :]


def frame_to_ascii(frame, cols, rows):
    """Resize a frame to cols x rows and map brightness to characters."""
    import cv2

    crop = eye_crop(frame)
    small = cv2.resize(crop, (cols, rows), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    return brightness_to_indices(gray)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Redraw a close-up eyes video as live ASCII art.")
    parser.add_argument("video", nargs="?", default="eyes.mp4",
                        help="path to the eyes clip (default: eyes.mp4)")
    parser.add_argument("--cols", type=int, default=DEFAULT_COLS,
                        help="characters across (default: %(default)s)")
    parser.add_argument("--intro", type=float, default=5.0,
                        help="seconds for the dots-to-eyes reveal "
                             "(default: %(default)s)")
    parser.add_argument("--font-size", type=int, default=11,
                        help="glyph size in points (default: %(default)s)")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    import cv2
    import pygame
    cols = args.cols
    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"Could not open {args.video!r} - pass the path "
                         "to your eyes clip, e.g. python ascii_eyes.py eyes.mp4")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30

    pygame.init()
    font = pygame.font.SysFont("consolas,menlo,monospace", args.font_size)
    char_w, char_h = font.size("M")
    rows = rows_for_cols(cols)
    screen = pygame.display.set_mode((cols * char_w, rows * char_h))
    pygame.display.set_caption("ascii_eyes.py")

    # Pre-render each glyph once - much faster than rendering every frame.
    glyphs = [font.render(c, True, INK) for c in CHARS]

    # Each cell gets a random reveal moment during the intro,
    # which gives the scattered-dots-resolving-into-eyes effect.
    rng = np.random.default_rng(7)
    reveal_at = rng.random((rows, cols)) * args.intro

    clock = pygame.time.Clock()
    start = time.time()
    paused = False
    idx = None

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    return
                if event.key == pygame.K_SPACE:
                    paused = not paused

        if not paused:
            ok, frame = cap.read()
            if not ok:  # loop the clip
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = cap.read()
                if not ok:
                    return
            idx = frame_to_ascii(frame, cols, rows)

        elapsed = time.time() - start
        screen.fill(BG)
        if idx is not None:
            visible = elapsed >= reveal_at
            for y in range(rows):
                row = idx[y]
                for x in range(cols):
                    if visible[y, x] and row[x] > 0:
                        screen.blit(glyphs[row[x]], (x * char_w, y * char_h))
                    elif not visible[y, x] and elapsed > reveal_at[y, x] - 0.4:
                        screen.blit(glyphs[1], (x * char_w, y * char_h))  # dot
        pygame.display.flip()
        clock.tick(fps)


if __name__ == "__main__":
    main()
