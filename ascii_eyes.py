
import cv2
import numpy as np
import pygame
import random
import sys
import os

# ==========================================
# HER EYES V2 - BRIGHT COLOR EDITION
# ==========================================

COLS = 140
CELL_W = 8
CELL_H = 12
FONT_SIZE = 12
FPS = 30

INTRO_DURATION = 2.5

ASCII_CHARS = " .:-=+*#%@"

BACKGROUND = (0, 0, 0)

# Brightness controls
BRIGHTNESS = 1.45
CONTRAST_LOW = 2
CONTRAST_HIGH = 98

# RGB color palette
LEVELS = np.array([0, 51, 102, 153, 204, 255])


def load_video(path):

    cap = cv2.VideoCapture(path)

    if not cap.isOpened():
        print("ERROR: Cannot open video:", path)
        sys.exit(1)

    color_frames = []
    gray_frames = []
    rows = None

    print("\nLoading HER EYES video...")

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        gray = cv2.cvtColor(
            frame, cv2.COLOR_BGR2GRAY
        )

        if rows is None:

            h, w = gray.shape

            rows = max(
                1,
                int((h / w) * COLS * CELL_W / CELL_H)
            )

        size = (COLS, rows)

        small_gray = cv2.resize(
            gray,
            size,
            interpolation=cv2.INTER_AREA
        )

        small_color = cv2.resize(
            frame,
            size,
            interpolation=cv2.INTER_AREA
        )

        small_color = cv2.cvtColor(
            small_color,
            cv2.COLOR_BGR2RGB
        )

        gray_frames.append(small_gray)
        color_frames.append(small_color)

    cap.release()

    if not gray_frames:
        print("ERROR: No frames found.")
        sys.exit(1)

    print("Frames loaded:", len(gray_frames))
    print("ASCII resolution:", COLS, "x", rows)

    # Global contrast adjustment
    stack = np.stack(gray_frames).astype(np.float32)

    lo, hi = np.percentile(
        stack,
        [CONTRAST_LOW, CONTRAST_HIGH]
    )

    if hi - lo < 1e-5:
        hi = lo + 1

    ascii_frames = []

    print("Creating bright ASCII frames...")

    for frame in gray_frames:

        normalized = np.clip(
            (frame.astype(np.float32) - lo) / (hi - lo),
            0,
            1
        )

        # Brightness boost
        normalized = np.clip(
            normalized * BRIGHTNESS + 0.08,
            0,
            1
        )

        indices = (
            normalized * (len(ASCII_CHARS) - 1)
        ).astype(np.uint8)

        ascii_frames.append(indices)

    del stack
    del gray_frames

    print("Color ASCII conversion complete!")

    return ascii_frames, color_frames, rows


def main():

    if len(sys.argv) < 2:

        print("Usage: python ascii_eyes.py video.mov")
        sys.exit(1)

    video_path = os.path.expanduser(sys.argv[1])

    if not os.path.isfile(video_path):

        print("ERROR: Video not found:", video_path)
        sys.exit(1)

    ascii_frames, color_frames, rows = load_video(
        video_path
    )

    win_w = COLS * CELL_W
    win_h = rows * CELL_H

    pygame.init()
    pygame.font.init()

    # Resizable window
    screen = pygame.display.set_mode(
        (win_w, win_h),
        pygame.RESIZABLE
    )

    pygame.display.set_caption("HER EYES")

    clock = pygame.time.Clock()

    font = pygame.font.SysFont(
        "menlo",
        FONT_SIZE,
        bold=True
    )

    # Cache only colors actually needed in video
    print("Preparing ASCII characters...")

    surfaces = {}

    def get_surface(char_idx, color):

        rgb = tuple(
            (
                np.rint(
                    np.asarray(color, dtype=np.float32) / 51
                ) * 51
            )
            .clip(0, 255)
            .astype(int)
        )

        key = (int(char_idx), *rgb)

        if key not in surfaces:

            surfaces[key] = font.render(
                ASCII_CHARS[int(char_idx)],
                True,
                rgb
            )

        return surfaces[key]

    # Particle intro
    first_grid = ascii_frames[0]
    first_color = color_frames[0]

    particles = []

    for r in range(rows):

        for c in range(COLS):

            idx = int(first_grid[r, c])

            if idx == 0:
                continue

            sx = random.randint(-50, win_w + 50)
            sy = random.randint(-50, win_h + 50)

            tx = c * CELL_W
            ty = r * CELL_H

            color = first_color[r, c]

            particles.append(
                (sx, sy, tx, ty, idx, color)
            )

    running = True
    frame_idx = 0
    elapsed = 0

    print("\n================================")
    print("          HER EYES")
    print("================================")
    print("Playing your original color video.")
    print("Press ESC to exit.")
    print("================================\n")

    while running:

        dt = clock.tick(FPS) / 1000
        elapsed += dt

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill(BACKGROUND)

        if elapsed < INTRO_DURATION:

            t = min(
                elapsed / INTRO_DURATION,
                1
            )

            ease = 1 - (1 - t) ** 3

            for sx, sy, tx, ty, idx, color in particles:

                x = sx + (tx - sx) * ease
                y = sy + (ty - sy) * ease

                screen.blit(
                    get_surface(idx, color),
                    (int(x), int(y))
                )

        else:

            grid = ascii_frames[frame_idx]
            colors = color_frames[frame_idx]

            for r in range(rows):

                for c in range(COLS):

                    idx = int(grid[r, c])

                    if idx == 0:
                        continue

                    screen.blit(
                        get_surface(idx, colors[r, c]),
                        (c * CELL_W, r * CELL_H)
                    )

            frame_idx = (
                frame_idx + 1
            ) % len(ascii_frames)

        pygame.display.flip()

    pygame.quit()

    print("\nHER EYES closed successfully.")


if __name__ == "__main__":
    main()

