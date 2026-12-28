#!/usr/bin/env python3
"""Generate dark and light dot-matrix GitHub profile banners.

Design language:
- Left-aligned monochrome dot-matrix display typography (10-row bold geometric caps)
- Compact card height tightly wrapping the text block
- Organic topographic contour wave rings rising from bottom-right upward into the
  right-side vacant space, rendered with 4x4 Bayer ordered dithering
"""

import math
from pathlib import Path

# ---------------------------------------------------------------------------
# Canvas & Grid Configuration
# ---------------------------------------------------------------------------
WIDTH = 1280
HEIGHT = 288
CELL = 8  # Unified dot grid pitch in px (160 x 36 cells)
COLS = WIDTH // CELL
ROWS = HEIGHT // CELL

LEFT_PAD_COLS = 5  # 40px left margin
TEXT_DOT_R = 3.45

LINES = [
    "ACCEPT",
    "THE ABNORMAL.",
    "MAKE IT NORMAL.",
]

# 4x4 Bayer ordered dithering matrix normalized to [0, 1)
BAYER_4X4 = [
    [0 / 16, 8 / 16, 2 / 16, 10 / 16],
    [12 / 16, 4 / 16, 14 / 16, 6 / 16],
    [3 / 16, 11 / 16, 1 / 16, 9 / 16],
    [15 / 16, 7 / 16, 13 / 16, 5 / 16],
]

# ---------------------------------------------------------------------------
# Hand-tuned 10-row Bold Geometric Dot-Matrix Font
# '#' = filled dot, '.' = empty
# ---------------------------------------------------------------------------
GLYPHS = {
    "A": [
        "..###..",
        ".#####.",
        "##...##",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
    ],
    "B": [
        "######.",
        "#######",
        "##...##",
        "##...##",
        "######.",
        "######.",
        "##...##",
        "##...##",
        "#######",
        "######.",
    ],
    "C": [
        ".#####.",
        "#######",
        "##...##",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##...##",
        "#######",
        ".#####.",
    ],
    "E": [
        "######",
        "######",
        "##....",
        "##....",
        "#####.",
        "#####.",
        "##....",
        "##....",
        "######",
        "######",
    ],
    "H": [
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ],
    "I": [
        "##",
        "##",
        "##",
        "##",
        "##",
        "##",
        "##",
        "##",
        "##",
        "##",
    ],
    "K": [
        "##...##",
        "##..##.",
        "##.##..",
        "####...",
        "###....",
        "####...",
        "##.##..",
        "##..##.",
        "##...##",
        "##...##",
    ],
    "L": [
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "######",
        "######",
    ],
    "M": [
        "##.....##",
        "###...###",
        "####.####",
        "##.###.##",
        "##..#..##",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
    ],
    "N": [
        "##...##",
        "###..##",
        "####.##",
        "##.####",
        "##..###",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ],
    "O": [
        ".#####.",
        "#######",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "#######",
        ".#####.",
    ],
    "P": [
        "######.",
        "#######",
        "##...##",
        "##...##",
        "#######",
        "######.",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
    ],
    "R": [
        "######.",
        "#######",
        "##...##",
        "##...##",
        "#######",
        "######.",
        "##..##.",
        "##...##",
        "##...##",
        "##...##",
    ],
    "T": [
        "######",
        "######",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
    ],
    ".": [
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "##",
        "##",
    ],
    " ": [
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
    ],
}

LETTER_GAP = 1
LINE_GAP = 1
GLYPH_HEIGHT = 10


def measure_line(text: str) -> int:
    total = 0
    for i, ch in enumerate(text):
        glyph = GLYPHS[ch]
        total += len(glyph[0])
        if i < len(text) - 1:
            # Slightly tighter gap before a period
            next_ch = text[i + 1]
            if next_ch == ".":
                total += 1
            elif ch == " " or next_ch == " ":
                total += 1
            else:
                total += LETTER_GAP
    return total


def build_text_dots(
    lines: list[str],
) -> tuple[list[tuple[float, float]], list[tuple[float, float, float, float]]]:
    """Left-align the stacked dot-matrix lines on the unified grid and return dots + per-line bboxes."""
    total_h = len(lines) * GLYPH_HEIGHT + (len(lines) - 1) * LINE_GAP
    start_row = (ROWS - total_h) // 2
    start_x_px = LEFT_PAD_COLS * CELL

    dots: list[tuple[float, float]] = []
    line_bboxes: list[tuple[float, float, float, float]] = []
    for li, line in enumerate(lines):
        cursor_x = 0
        base_row = start_row + li * (GLYPH_HEIGHT + LINE_GAP)
        for i, ch in enumerate(line):
            glyph = GLYPHS[ch]
            for gy, row_str in enumerate(glyph):
                for gx, pixel in enumerate(row_str):
                    if pixel == "#":
                        cx = start_x_px + (cursor_x + gx + 0.5) * CELL
                        cy = (base_row + gy + 0.5) * CELL
                        dots.append((cx, cy))
            cursor_x += len(glyph[0])
            if i < len(line) - 1:
                next_ch = line[i + 1]
                if next_ch == "." or ch == " " or next_ch == " ":
                    cursor_x += 1
                else:
                    cursor_x += LETTER_GAP
        line_bboxes.append((
            float(start_x_px),
            float(base_row * CELL),
            float(start_x_px + cursor_x * CELL),
            float((base_row + GLYPH_HEIGHT) * CELL),
        ))

    dots.sort(key=lambda p: (p[1], p[0]))
    return dots, line_bboxes


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def contour_intensity(
    col: int,
    row: int,
    cols: int,
    rows: int,
    line_bboxes: list[tuple[float, float, float, float]],
) -> float:
    """Organic topographic contour rings rising from bottom-right upward into the right-side space."""
    aspect = WIDTH / HEIGHT  # 4.44
    nx = (col + 0.5) / cols
    ny = (row + 0.5) / rows

    # Organic domain warp so contour bands undulate like elevation lines
    wx = (
        0.045 * math.sin(nx * 6.5 + ny * 4.0 + 0.5)
        + 0.020 * math.cos(nx * 12.2 - ny * 7.6 + 1.1)
    )
    wy = (
        0.065 * math.cos(nx * 5.2 - ny * 4.4 - 0.3)
        + 0.026 * math.sin(nx * 9.8 + ny * 8.2 + 1.8)
    )

    # Single cohesive topographic mound anchored at bottom-right, radiating smoothly
    # upward and leftward across the entire right-side vacant space (no seam/kink)
    dx1 = (nx - 1.02 + wx) * aspect * 0.52
    dy1 = (ny - 1.10 + wy) * 1.02
    d1 = math.sqrt(dx1 * dx1 + dy1 * dy1)

    # Soft harmonic modulation of ring spacing for a natural contour-map rhythm
    ring_phase = d1 * 28.0 + 1.1 * math.sin(dx1 * 3.8 - dy1 * 3.2)
    wave = 0.5 + 0.5 * math.cos(ring_phase)
    r1 = (wave ** 1.85) * (1.0 - smoothstep(0.35, 2.25, d1))

    # Richer solid/dense core near the bottom-right origin
    core = (1.0 - smoothstep(0.0, 0.58, d1)) * 0.42
    val = min(1.0, r1 + core)

    # Subtle diagonal sweep into the extra vacant space next to the shorter top lines
    # ("ACCEPT" ends at x=0.31, "THE ABNORMAL." at x=0.61, "MAKE IT NORMAL." at x=0.67)
    start_x = 0.24 + 0.22 * ny
    right_fade = smoothstep(start_x, start_x + 0.36, nx)
    val *= right_fade

    # Per-line rounded-rectangle SDF clearance so the art tucks naturally into the
    # vacant space beside shorter lines without ever crowding letters
    px = (col + 0.5) * CELL
    py = (row + 0.5) * CELL
    min_sdf = 1e9
    for bx0, by0, bx1, by1 in line_bboxes:
        half_w = (bx1 - bx0) / 2.0 + 22.0
        half_h = (by1 - by0) / 2.0 + 12.0
        cx = (bx0 + bx1) / 2.0
        cy = (by0 + by1) / 2.0
        corner_r = 20.0
        qx = abs(px - cx) - (half_w - corner_r)
        qy = abs(py - cy) - (half_h - corner_r)
        sdf = math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2) + min(max(qx, qy), 0.0) - corner_r
        if sdf < min_sdf:
            min_sdf = sdf

    text_clearance = smoothstep(2.0, 84.0, min_sdf)
    return val * text_clearance


def render_svg(
    theme: str,
    text_dots: list[tuple[float, float]],
    line_bboxes: list[tuple[float, float, float, float]],
) -> str:
    if theme == "dark":
        bg = "#050505"
        border = "#262626"
        text_color = "#EAEAEA"
        dot_color = "#B8B8B8"
        # Opacity tiers for dithered background dots
        opacities = {
            "lg": 0.90,
            "md": 0.62,
            "sm": 0.38,
        }
    else:
        bg = "#FAFAFA"
        border = "#E0E0E0"
        text_color = "#111111"
        dot_color = "#3A3A3A"
        opacities = {
            "lg": 0.85,
            "md": 0.56,
            "sm": 0.34,
        }

    # Pre-group background circles by size/opacity tier for super compact SVG
    bg_lg: list[str] = []
    bg_md: list[str] = []
    bg_sm: list[str] = []

    for r in range(ROWS):
        cy = r * CELL + CELL / 2
        bayer_row = BAYER_4X4[r % 4]
        for c in range(COLS):
            intensity = contour_intensity(c, r, COLS, ROWS, line_bboxes)
            if intensity < 0.08:
                continue
            threshold = bayer_row[c % 4]
            if intensity <= threshold * 0.90:
                continue

            cx = c * CELL + CELL / 2
            cx_s = f"{cx:g}"
            cy_s = f"{cy:g}"
            if intensity >= 0.68:
                bg_lg.append(f'<circle cx="{cx_s}" cy="{cy_s}" r="3.25"/>')
            elif intensity >= 0.38:
                bg_md.append(f'<circle cx="{cx_s}" cy="{cy_s}" r="2.4"/>')
            else:
                bg_sm.append(f'<circle cx="{cx_s}" cy="{cy_s}" r="1.5"/>')

    # Foreground dot-matrix typography
    fg_dots = [f'<circle cx="{cx:g}" cy="{cy:g}" r="{TEXT_DOT_R:g}"/>' for cx, cy in text_dots]

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="Accept. The abnormal. Make it normal.">',
        f'  <rect width="{WIDTH}" height="{HEIGHT}" fill="{bg}"/>',
        f'  <g fill="{dot_color}" opacity="{opacities["sm"]}">',
        "    " + "".join(bg_sm),
        "  </g>",
        f'  <g fill="{dot_color}" opacity="{opacities["md"]}">',
        "    " + "".join(bg_md),
        "  </g>",
        f'  <g fill="{dot_color}" opacity="{opacities["lg"]}">',
        "    " + "".join(bg_lg),
        "  </g>",
        f'  <g fill="{text_color}">',
        "    " + "".join(fg_dots),
        "  </g>",
        f'  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" fill="none" stroke="{border}" stroke-width="1"/>',
        "</svg>",
        "",
    ]
    return "\n".join(svg_parts)


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "assets"
    out_dir.mkdir(parents=True, exist_ok=True)

    text_dots, line_bboxes = build_text_dots(LINES)
    print(f"Grid: {COLS}x{ROWS} | Text dots: {len(text_dots)} | Line bboxes: {line_bboxes}")

    for theme in ("dark", "light"):
        svg = render_svg(theme, text_dots, line_bboxes)
        out_path = out_dir / f"banner-{theme}.svg"
        out_path.write_text(svg, encoding="utf-8")
        print(f"Wrote {out_path} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
