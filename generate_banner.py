#!/usr/bin/env python3
"""Generate dark and light dot-matrix GitHub profile banners.

Design language:
- Monochrome dot-matrix display typography (10-row bold geometric caps)
- Organic topographic contour wave rings rendered with 4x4 Bayer ordered dithering
- Unified square dot grid for both background art and foreground text
"""

import math
from pathlib import Path

# ---------------------------------------------------------------------------
# Canvas & Grid Configuration
# ---------------------------------------------------------------------------
WIDTH = 1280
HEIGHT = 304
CELL = 8  # Background dot grid pitch in px (160 x 38 cells)
COLS = WIDTH // CELL
ROWS = HEIGHT // CELL

TEXT_CELL = 9  # Larger foreground dot-matrix pitch so text fills the 304px height
TEXT_DOT_R = 3.85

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


def build_text_dots(lines: list[str]) -> tuple[list[tuple[float, float]], tuple[float, float, float, float]]:
    """Center the stacked dot-matrix lines in pixel space and return dot centers + pixel bbox."""
    total_h = len(lines) * GLYPH_HEIGHT + (len(lines) - 1) * LINE_GAP
    total_h_px = total_h * TEXT_CELL
    start_y_px = (HEIGHT - total_h_px) / 2.0

    # Align the whole block left within its centered max width for a crisp editorial stack
    line_widths = [measure_line(line) for line in lines]
    max_w = max(line_widths)
    max_w_px = max_w * TEXT_CELL
    block_start_x_px = (WIDTH - max_w_px) / 2.0

    dots: list[tuple[float, float]] = []
    for li, line in enumerate(lines):
        cursor_x = 0
        base_y = li * (GLYPH_HEIGHT + LINE_GAP)
        for i, ch in enumerate(line):
            glyph = GLYPHS[ch]
            for gy, row_str in enumerate(glyph):
                for gx, pixel in enumerate(row_str):
                    if pixel == "#":
                        cx = block_start_x_px + (cursor_x + gx + 0.5) * TEXT_CELL
                        cy = start_y_px + (base_y + gy + 0.5) * TEXT_CELL
                        dots.append((cx, cy))
            cursor_x += len(glyph[0])
            if i < len(line) - 1:
                next_ch = line[i + 1]
                if next_ch == "." or ch == " " or next_ch == " ":
                    cursor_x += 1
                else:
                    cursor_x += LETTER_GAP

    dots.sort(key=lambda p: (p[1], p[0]))
    bbox_px = (block_start_x_px, start_y_px, block_start_x_px + max_w_px, start_y_px + total_h_px)
    return dots, bbox_px


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def contour_intensity(col: int, row: int, cols: int, rows: int, bbox_px: tuple[float, float, float, float]) -> float:
    """Compute organic topographic contour wave ring intensity at a grid cell."""
    aspect = WIDTH / HEIGHT  # ~2.70
    nx = (col + 0.5) / cols
    ny = (row + 0.5) / rows

    # Organic domain warp so concentric rings undulate like topographic terrain
    wx = (
        0.055 * math.sin(nx * 6.2 + ny * 3.8 + 0.4)
        + 0.025 * math.cos(nx * 11.4 - ny * 7.2 + 1.1)
    )
    wy = (
        0.065 * math.cos(nx * 5.1 - ny * 4.9 - 0.3)
        + 0.030 * math.sin(nx * 9.8 + ny * 8.6 + 2.0)
    )

    # Focal point 1: top-left topographic peak
    dx1 = (nx - 0.03 + wx) * aspect
    dy1 = (ny - 0.12 + wy) * 1.18
    d1 = math.sqrt(dx1 * dx1 + dy1 * dy1)

    # Focal point 2: bottom-right topographic peak
    dx2 = (nx - 0.97 + wx * 0.9) * aspect
    dy2 = (ny - 0.92 + wy * 0.9) * 1.15
    d2 = math.sqrt(dx2 * dx2 + dy2 * dy2)

    # Subtle secondary ripple near top-right & bottom-left corners
    dx3 = (nx - 0.94 - wx * 0.6) * aspect
    dy3 = (ny + 0.08 + wy * 0.6) * 1.1
    d3 = math.sqrt(dx3 * dx3 + dy3 * dy3)

    dx4 = (nx - 0.08 - wx * 0.6) * aspect
    dy4 = (ny - 1.10 + wy * 0.6) * 1.1
    d4 = math.sqrt(dx4 * dx4 + dy4 * dy4)

    # Ring ridge functions (crisp repeating contour bands with quiet valleys)
    def rings(dist: float, freq: float, max_dist: float, power: float = 2.6) -> float:
        if dist >= max_dist:
            return 0.0
        wave = 0.5 + 0.5 * math.cos(dist * freq)
        # Sharpen ridges like contour lines while keeping soft halftone shoulders
        ridge = wave ** power
        # Envelope fades cleanly as distance moves away from focal point
        falloff = (1.0 - smoothstep(max_dist * 0.18, max_dist, dist))
        return ridge * falloff

    r1 = rings(d1, freq=30.0, max_dist=1.42, power=2.3)
    r2 = rings(d2, freq=30.0, max_dist=1.42, power=2.3)
    r3 = rings(d3, freq=26.0, max_dist=0.72, power=3.0) * 0.55
    r4 = rings(d4, freq=26.0, max_dist=0.72, power=3.0) * 0.55

    # Combine peaks with a smooth-max (soft union) so intersecting rings stay organic
    k = 10.0
    m = max(r1, r2, r3, r4)
    val = m + (1.0 / k) * math.log(
        math.exp(k * (r1 - m))
        + math.exp(k * (r2 - m))
        + math.exp(k * (r3 - m))
        + math.exp(k * (r4 - m))
    )
    # Clamp slight soft-max boost back to [0, 1]
    val = max(0.0, min(1.0, val - 0.08))

    # Extra crisp core density near the two primary corners
    core1 = (1.0 - smoothstep(0.0, 0.34, d1)) * 0.28
    core2 = (1.0 - smoothstep(0.0, 0.34, d2)) * 0.28
    val = min(1.0, val + max(core1, core2))

    # Smooth rounded-rectangle signed-distance clearance around the text block (in px)
    # so dithered rings dissolve gracefully with no hard vertical/horizontal box edge
    px = (col + 0.5) * CELL
    py = (row + 0.5) * CELL
    bx0, by0, bx1, by1 = bbox_px
    half_w = (bx1 - bx0) / 2.0 + 18.0
    half_h = (by1 - by0) / 2.0 + 10.0
    center_x = (bx0 + bx1) / 2.0
    center_y = (by0 + by1) / 2.0
    corner_r = 36.0

    qx = abs(px - center_x) - (half_w - corner_r)
    qy = abs(py - center_y) - (half_h - corner_r)
    sdf = math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2) + min(max(qx, qy), 0.0) - corner_r

    # Smoothly fade from 0 (inside clearance) to 1 (outside feather zone)
    text_clearance = smoothstep(2.0, 96.0, sdf)

    return val * text_clearance


def render_svg(theme: str, text_dots: list[tuple[float, float]], bbox_px: tuple[float, float, float, float]) -> str:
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
            intensity = contour_intensity(c, r, COLS, ROWS, bbox_px)
            if intensity < 0.09:
                continue
            threshold = bayer_row[c % 4]
            if intensity <= threshold * 0.92:
                continue

            cx = c * CELL + CELL / 2
            cx_s = f"{cx:g}"
            cy_s = f"{cy:g}"
            if intensity >= 0.72:
                bg_lg.append(f'<circle cx="{cx_s}" cy="{cy_s}" r="3.25"/>')
            elif intensity >= 0.40:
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

    text_dots, bbox_px = build_text_dots(LINES)
    print(f"Grid: {COLS}x{ROWS} | Text dots: {len(text_dots)} | Text bbox (px): {bbox_px}")

    for theme in ("dark", "light"):
        svg = render_svg(theme, text_dots, bbox_px)
        out_path = out_dir / f"banner-{theme}.svg"
        out_path.write_text(svg, encoding="utf-8")
        print(f"Wrote {out_path} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
