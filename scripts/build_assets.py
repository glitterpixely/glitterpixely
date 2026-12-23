#!/usr/bin/env python3
"""Generate light and dark pastel stationery SVG plates for the Glitter Pixely GitHub profile."""

from __future__ import annotations

from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

# ---------------------------------------------------------------- 5x7 pixel font
FONT = {
    "G": [".###.", "#...#", "#....", "#..##", "#...#", "#...#", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "W": ["#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "J": ["..###", "....#", "....#", "....#", "....#", "#...#", ".###."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..##", ".####"],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "#.#.#", "##..#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def astroid(R: int, e: float = 0.6) -> list[str]:
    """4-point sparkle: (|dx|/R)^e + (|dy|/R)^e <= 1."""
    out = []
    for dy in range(-R, R + 1):
        row = ""
        for dx in range(-R, R + 1):
            a, b = (abs(dx) / R) ** e, (abs(dy) / R) ** e
            row += "#" if a + b <= 1.0000001 else "."
        out.append(row)
    return out


STAR_LG = astroid(7)  # 15x15 primary
STAR_MD = astroid(4)  # 9x9 secondary
STAR_SM = [".#.", "###", ".#."]  # 3x3 glint
ICON_ANCHOR = (7, 12)


class Grid:
    def __init__(self) -> None:
        self.on: set[tuple[int, int]] = set()
        self.w = 0
        self.h = 0

    def blit(self, rows: list[str], ox: int, oy: int) -> "Grid":
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == "#":
                    self.on.add((ox + x, oy + y))
        return self

    def text(self, s: str, ox: int, oy: int, gap: int = 1) -> "Grid":
        x = ox
        for ch in s.upper():
            self.blit(FONT[ch], x, oy)
            x += 5 + gap
        return self

    @staticmethod
    def text_w(s: str, gap: int = 1) -> int:
        n = len(s)
        return n * 5 + (n - 1) * gap if n else 0

    def bbox(self) -> tuple[int, int, int, int]:
        xs = [p[0] for p in self.on]
        ys = [p[1] for p in self.on]
        return min(xs), min(ys), max(xs), max(ys)

    def normalized(self, pad: int = 0) -> "Grid":
        x0, y0, x1, y1 = self.bbox()
        g = Grid()
        g.on = {(x - x0 + pad, y - y0 + pad) for x, y in self.on}
        g.w = x1 - x0 + 1 + 2 * pad
        g.h = y1 - y0 + 1 + 2 * pad
        return g


def merge_rects(points: set[tuple[int, int]], w: int, h: int) -> list[tuple[int, int, int, int]]:
    """Merge contiguous horizontal pixel runs, then identical vertical slices."""
    rects: list[tuple[int, int, int, int]] = []
    seen: set[tuple[int, int]] = set()
    for y in range(h):
        x = 0
        while x < w:
            if (x, y) in points and (x, y) not in seen:
                run = 0
                while (x + run, y) in points:
                    seen.add((x + run, y))
                    run += 1
                rects.append((x, y, run, 1))
                x += run
            else:
                x += 1

    merged: list[tuple[int, int, int, int]] = []
    by_key: dict[tuple[int, int], int] = {}
    for x, y, rw, rh in rects:
        key = (x, rw)
        prev = by_key.get(key)
        if prev is not None and merged[prev][1] + merged[prev][3] == y:
            mx, my, mw, mh = merged[prev]
            merged[prev] = (mx, my, mw, mh + 1)
        else:
            by_key[key] = len(merged)
            merged.append((x, y, rw, rh))
    return merged


def rect_elements(
    rects: list[tuple[int, int, int, int]],
    ox: int | float,
    oy: int | float,
    scale: int,
) -> str:
    return "".join(
        f'<rect x="{ox + x * scale}" y="{oy + y * scale}" width="{rw * scale}" height="{rh * scale}"/>'
        for x, y, rw, rh in rects
    )


def build_lockup_layers() -> tuple[
    int,
    int,
    list[tuple[int, int, int, int]],
    list[tuple[int, int, int, int]],
    list[tuple[int, int, int, int]],
    list[tuple[int, int, int, int]],
]:
    """Build horizontal lockup (68x20 units), split into lg star, md star, sm glint, and wordmark."""
    g_lg = Grid().blit(STAR_LG, 0, 5)
    g_md = Grid().blit(STAR_MD, 13, 0)
    g_sm = Grid().blit(STAR_SM, 16, 11)

    ic_full = Grid()
    ic_full.on = g_lg.on | g_md.on | g_sm.on
    ic_full = ic_full.normalized()

    wm = Grid()
    wm.text("GLITTER", 0, 0, gap=1)
    w2 = Grid.text_w("PIXELY", gap=1)
    wm.text("PIXELY", (Grid.text_w("GLITTER", gap=1) - w2) // 2, 9, gap=1)
    wm = wm.normalized()

    gap = 5
    _, cy = ICON_ANCHOR
    dy = round(wm.h / 2 - cy)

    combined = Grid()
    for x, y in ic_full.on:
        combined.on.add((x, y + dy))
    for x, y in wm.on:
        combined.on.add((x + ic_full.w + gap, y))

    x0, y0, x1, y1 = combined.bbox()
    w = x1 - x0 + 1
    h = y1 - y0 + 1

    lg_pts = {(x - x0, y + dy - y0) for x, y in g_lg.on}
    md_pts = {(x - x0, y + dy - y0) for x, y in g_md.on}
    sm_pts = {(x - x0, y + dy - y0) for x, y in g_sm.on}
    wm_pts = {(x + ic_full.w + gap - x0, y - y0) for x, y in wm.on}

    return (
        w,
        h,
        merge_rects(lg_pts, w, h),
        merge_rects(md_pts, w, h),
        merge_rects(sm_pts, w, h),
        merge_rects(wm_pts, w, h),
    )


THEMES = {
    "light": {
        "card": "#FFFDFB",
        "cream": "#FFF9F2",
        "outline": "#68535B",
        "ink": "#4E3D44",
        "body": "#78636C",
        "muted": "#98828B",
        "dash": "#DECBD4",
        # Dot grids
        "dot_pink": "#ECD6DF",
        "dot_lav": "#DFD8EE",
        "dot_mint": "#D3E9DC",
        "dot_butter": "#EFE3BE",
        # Sakura Blush (Video / Cinema)
        "pink_tab": "#F9D8E2",
        "pink_shadow": "#F4DCE3",
        "pink_soft": "#FDF2F5",
        "pink_fill": "#FCE5EC",
        "pink_stroke": "#ECCAD4",
        "pink_dot": "#F19EB9",
        "pink_ink": "#5A444D",
        # Dreamy Lavender (Music / Sound)
        "lav_tab": "#E5DCF9",
        "lav_shadow": "#E3DBF5",
        "lav_soft": "#F6F2FD",
        "lav_fill": "#EDE6FC",
        "lav_stroke": "#DDD3F2",
        "lav_dot": "#B7A2EA",
        "lav_ink": "#4F4363",
        # Matcha Mint (Worlds / Visuals)
        "mint_tab": "#D7EFE2",
        "mint_shadow": "#D8ECE1",
        "mint_soft": "#EFF9F3",
        "mint_fill": "#E2F4EA",
        "mint_stroke": "#C5E6D2",
        "mint_dot": "#8BCFA9",
        "mint_ink": "#3F594B",
        # Butter Cream (Sparkles / Ethos)
        "butter_tab": "#FCECB7",
        "butter_shadow": "#F3E6BE",
        "butter_soft": "#FFF9E6",
        "butter_fill": "#FDF0C4",
        "butter_stroke": "#ECE0B9",
        "butter_dot": "#EBC65E",
        "butter_ink": "#5E4F32",
        # Peach accent (Washi & details)
        "peach_fill": "#FCE9DD",
        "peach_stroke": "#EFCDB8",
        "peach_dot": "#F1AE8B",
        # Strawberry matcha vignette accents
        "matcha_top": "#C9E4B8",
        "berry_bot": "#F5A8B8",
        "berry_dot": "#D86D84",
        "pot_fill": "#F7D9D2",
        "leaf_fill": "#B5D8A7",
        # CTA button
        "cta_bg": "#ECE6FA",
        "cta_shadow": "#DCD1F2",
        "cta_stroke": "#68535B",
        "cta_circle": "#FFFDF9",
        "cta_ink": "#4F4363",
    },
    "dark": {
        "card": "#1E1926",
        "cream": "#262030",
        "outline": "#9A86A6",
        "ink": "#FBF3F6",
        "body": "#D3C6D6",
        "muted": "#A393A8",
        "dash": "#574863",
        # Dot grids
        "dot_pink": "#3A2C3B",
        "dot_lav": "#312A42",
        "dot_mint": "#253835",
        "dot_butter": "#3B3427",
        # Sakura Blush
        "pink_tab": "#4A2E3E",
        "pink_shadow": "#2C1D28",
        "pink_soft": "#2B202A",
        "pink_fill": "#3D2735",
        "pink_stroke": "#6F485E",
        "pink_dot": "#F8ADC6",
        "pink_ink": "#FDE3EC",
        # Dreamy Lavender
        "lav_tab": "#3D3258",
        "lav_shadow": "#231D34",
        "lav_soft": "#262137",
        "lav_fill": "#352C4E",
        "lav_stroke": "#635389",
        "lav_dot": "#CBB6FA",
        "lav_ink": "#EFE8FF",
        # Matcha Mint
        "mint_tab": "#2B443C",
        "mint_shadow": "#1A2A26",
        "mint_soft": "#1F2E2A",
        "mint_fill": "#283D36",
        "mint_stroke": "#4B7366",
        "mint_dot": "#9CE0BA",
        "mint_ink": "#DFF7EA",
        # Butter Cream
        "butter_tab": "#4B3F24",
        "butter_shadow": "#2B2418",
        "butter_soft": "#2D271C",
        "butter_fill": "#423721",
        "butter_stroke": "#79673E",
        "butter_dot": "#F7DC82",
        "butter_ink": "#FFF2C7",
        # Peach accent
        "peach_fill": "#3E2C27",
        "peach_stroke": "#775549",
        "peach_dot": "#F6BC9C",
        # Strawberry matcha vignette accents
        "matcha_top": "#77A97C",
        "berry_bot": "#D57891",
        "berry_dot": "#F7B3C5",
        "pot_fill": "#6B4C54",
        "leaf_fill": "#86B889",
        # CTA button
        "cta_bg": "#3D3258",
        "cta_shadow": "#231D34",
        "cta_stroke": "#CBB6FA",
        "cta_circle": "#1E1926",
        "cta_ink": "#FBF3F6",
    },
}

COMMON_CSS = (
    ".serif{font-family:'Iowan Old Style','Palatino Linotype','Book Antiqua',Georgia,ui-serif,serif;}"
    ".sans{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Hiragino Sans','Helvetica Neue',Arial,sans-serif;}"
    ".mono{font-family:ui-monospace,'SFMono-Regular',Menlo,Consolas,monospace;}"
)


def cute_clapperboard(t: dict[str, str], tx: float, ty: float, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({tx},{ty}) scale({scale})">'
        f'<rect x="2" y="13" width="40" height="28" rx="6" fill="{t["pink_shadow"]}"/>'
        f'<rect x="0" y="11" width="40" height="28" rx="6" fill="{t["pink_fill"]}" stroke="{t["outline"]}" stroke-width="1.5"/>'
        f'<path d="M0 11 L40 11 L37 3 L3 3 Z" fill="{t["lav_tab"]}" stroke="{t["outline"]}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<line x1="10" y1="3" x2="14" y2="11" stroke="{t["outline"]}" stroke-width="1.4"/>'
        f'<line x1="23" y1="3" x2="27" y2="11" stroke="{t["outline"]}" stroke-width="1.4"/>'
        f'<path d="M16 19 L16 31 L27 25 Z" fill="{t["butter_fill"]}" stroke="{t["outline"]}" stroke-width="1.3" stroke-linejoin="round"/>'
        f'</g>'
    )


def cute_cassette(t: dict[str, str], tx: float, ty: float, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({tx},{ty}) scale({scale})">'
        f'<rect x="2" y="8" width="42" height="28" rx="6" fill="{t["lav_shadow"]}"/>'
        f'<rect x="0" y="6" width="42" height="28" rx="6" fill="{t["lav_fill"]}" stroke="{t["outline"]}" stroke-width="1.5"/>'
        f'<rect x="6" y="11" width="30" height="12" rx="4" fill="{t["butter_soft"]}" stroke="{t["outline"]}" stroke-width="1.2"/>'
        f'<circle cx="14" cy="17" r="3" fill="{t["pink_dot"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'<circle cx="28" cy="17" r="3" fill="{t["pink_dot"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'<line x1="17" y1="17" x2="25" y2="17" stroke="{t["outline"]}" stroke-width="1"/>'
        f'<path d="M9 34 L13 27 L29 27 L33 34" fill="{t["pink_soft"]}" stroke="{t["outline"]}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'</g>'
    )


def cute_polaroid(t: dict[str, str], tx: float, ty: float, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({tx},{ty}) scale({scale})">'
        f'<rect x="2" y="10" width="40" height="29" rx="7" fill="{t["mint_shadow"]}"/>'
        f'<rect x="0" y="8" width="40" height="29" rx="7" fill="{t["mint_fill"]}" stroke="{t["outline"]}" stroke-width="1.5"/>'
        f'<path d="M10 8 L13 3 L27 3 L30 8 Z" fill="{t["lav_tab"]}" stroke="{t["outline"]}" stroke-width="1.4" stroke-linejoin="round"/>'
        f'<rect x="5" y="13" width="8" height="5" rx="2" fill="{t["pink_tab"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'<circle cx="23" cy="22" r="8" fill="{t["butter_soft"]}" stroke="{t["outline"]}" stroke-width="1.4"/>'
        f'<circle cx="23" cy="22" r="4.2" fill="{t["lav_tab"]}" stroke="{t["outline"]}" stroke-width="1.2"/>'
        f'<circle cx="21.5" cy="20.5" r="1.3" fill="{t["card"]}"/>'
        f'<rect x="9" y="31" width="22" height="3" rx="1.5" fill="{t["outline"]}" opacity="0.45"/>'
        f'</g>'
    )


def cute_matcha_cup(t: dict[str, str], tx: float, ty: float) -> str:
    return (
        f'<g transform="translate({tx},{ty})">'
        # Striped straw
        f'<path d="M27 0 L22 24 L26 24 L31 0 Z" fill="{t["pink_fill"]}" stroke="{t["outline"]}" stroke-width="1.3" stroke-linejoin="round"/>'
        f'<line x1="26" y1="5" x2="30" y2="7" stroke="{t["pink_dot"]}" stroke-width="1.3"/>'
        f'<line x1="25" y1="11" x2="29" y2="13" stroke="{t["pink_dot"]}" stroke-width="1.3"/>'
        # Cup body clip layers
        f'<path d="M6 18 L36 18 L33 52 C32.7 55 30.2 57 27.2 57 L14.8 57 C11.8 57 9.3 55 9 52 Z" '
        f'fill="{t["cream"]}" stroke="{t["outline"]}" stroke-width="1.5" stroke-linejoin="round"/>'
        # Matcha layer
        f'<path d="M7.5 22 L34.5 22 L33.5 36 L8.5 36 Z" fill="{t["matcha_top"]}"/>'
        # Strawberry layer
        f'<path d="M9 44 L33 44 L32.2 52 C32 54.4 30 56 27.2 56 L14.8 56 C12 56 10 54.4 9.8 52 Z" fill="{t["berry_bot"]}"/>'
        # Ice cubes
        f'<rect x="12" y="24" width="6" height="6" rx="1.5" fill="{t["card"]}" opacity="0.7" stroke="{t["outline"]}" stroke-width="0.9"/>'
        f'<rect x="22" y="26" width="6" height="6" rx="1.5" fill="{t["card"]}" opacity="0.7" stroke="{t["outline"]}" stroke-width="0.9"/>'
        # Tiny strawberry slices
        f'<circle cx="15" cy="49" r="2.6" fill="{t["berry_dot"]}"/>'
        f'<circle cx="25" cy="48" r="2.4" fill="{t["berry_dot"]}"/>'
        # Re-stroke cup rim & body crisp
        f'<path d="M6 18 L36 18 L33 52 C32.7 55 30.2 57 27.2 57 L14.8 57 C11.8 57 9.3 55 9 52 Z" '
        f'fill="none" stroke="{t["outline"]}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<ellipse cx="21" cy="18" rx="15" ry="3.2" fill="{t["card"]}" stroke="{t["outline"]}" stroke-width="1.4"/>'
        f'</g>'
    )


def cute_potted_sprout(t: dict[str, str], tx: float, ty: float) -> str:
    return (
        f'<g transform="translate({tx},{ty})">'
        # Leaves
        f'<path d="M18 22 C18 12 8 10 6 14 C8 19 14 22 18 22 Z" fill="{t["leaf_fill"]}" stroke="{t["outline"]}" stroke-width="1.4" stroke-linejoin="round"/>'
        f'<path d="M18 20 C18 9 28 7 30 12 C28 17 22 20 18 20 Z" fill="{t["leaf_fill"]}" stroke="{t["outline"]}" stroke-width="1.4" stroke-linejoin="round"/>'
        f'<path d="M18 24 L18 11" stroke="{t["outline"]}" stroke-width="1.4" stroke-linecap="round"/>'
        # Pot
        f'<path d="M7 26 L29 26 L26 44 C25.8 45.8 24.3 47 22.5 47 L13.5 47 C11.7 47 10.2 45.8 10 44 Z" '
        f'fill="{t["pot_fill"]}" stroke="{t["outline"]}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<rect x="5" y="23" width="26" height="5" rx="2.5" fill="{t["butter_fill"]}" stroke="{t["outline"]}" stroke-width="1.4"/>'
        # Cute sleepy face on pot
        f'<circle cx="14.5" cy="36" r="1.2" fill="{t["outline"]}"/>'
        f'<circle cx="21.5" cy="36" r="1.2" fill="{t["outline"]}"/>'
        f'<path d="M16.8 38.2 Q18 39.6 19.2 38.2" fill="none" stroke="{t["outline"]}" stroke-width="1.1" stroke-linecap="round"/>'
        f'<circle cx="12" cy="37.5" r="1.5" fill="{t["pink_dot"]}" opacity="0.7"/>'
        f'<circle cx="24" cy="37.5" r="1.5" fill="{t["pink_dot"]}" opacity="0.7"/>'
        f'</g>'
    )


def build_hero(theme_name: str, t: dict[str, str]) -> str:
    lw, lh, lg_rects, md_rects, sm_rects, wm_rects = build_lockup_layers()
    assert (lw, lh) == (68, 20), f"Unexpected lockup dims {(lw, lh)}"
    scale = 5

    css = (
        COMMON_CSS
        + "@media (prefers-reduced-motion:no-preference){"
        + ".glint{animation:glint 4.4s steps(1,end) infinite;}"
        + "}"
        + "@keyframes glint{0%,82%,100%{opacity:1;}86%,94%{opacity:0.3;}}"
    )

    # Bottom-left pastel studio pills
    pills = [
        ("AI Cinema", t["pink_soft"], t["pink_stroke"], t["pink_dot"], t["pink_ink"]),
        ("Songcraft", t["lav_soft"], t["lav_stroke"], t["lav_dot"], t["lav_ink"]),
        ("3D & Worlds", t["mint_soft"], t["mint_stroke"], t["mint_dot"], t["mint_ink"]),
        ("DaVinci Resolve", t["butter_soft"], t["butter_stroke"], t["butter_dot"], t["butter_ink"]),
    ]
    px = 46
    pills_svg: list[str] = []
    for label, pbg, pstroke, pdot, pink in pills:
        pw = round(len(label) * 6.4 + 38)
        pills_svg.append(
            f'<rect x="{px}" y="244" width="{pw}" height="28" rx="14" fill="{pbg}" stroke="{pstroke}" stroke-width="1.2"/>'
            f'<circle cx="{px + 14}" cy="258" r="4" fill="{pdot}"/>'
            f'<text x="{px + 25}" y="262" class="sans" font-size="11.5" font-weight="600" fill="{pink}">{escape(label)}</text>'
        )
        px += pw + 10

    # Tiny pixel glints inside the cozy desk vignette
    sm_grid = Grid().blit(STAR_SM, 0, 0).normalized()
    sm_px = merge_rects(sm_grid.on, sm_grid.w, sm_grid.h)
    md_grid = Grid().blit(STAR_MD, 0, 0).normalized()
    md_px = merge_rects(md_grid.on, md_grid.w, md_grid.h)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 318" width="880" height="318" '
        f'role="img" aria-label="Glitter Pixely cozy pastel studio hero ({theme_name})">'
        f'<title>Glitter Pixely — Cozy Creative AI Studio</title>'
        f'<defs>'
        f'<pattern id="heroDots" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<circle cx="4" cy="4" r="1" fill="{t["dot_pink"]}"/>'
        f'</pattern>'
        f'<pattern id="deskDots" width="14" height="14" patternUnits="userSpaceOnUse">'
        f'<circle cx="4" cy="4" r="0.9" fill="{t["dot_lav"]}"/>'
        f'</pattern>'
        f'</defs>'
        f'<style>{css}</style>'
        # Folder tab top-left
        f'<path d="M30 8 L234 8 C240 8 245 12 248 18 L255 32 L30 32 Z" '
        f'fill="{t["pink_tab"]}" stroke="{t["outline"]}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<text x="46" y="24" class="sans" font-size="10.5" font-weight="700" letter-spacing="0.9" fill="{t["pink_ink"]}">✦  GLITTER PIXELY STUDIO</text>'
        # Cute handle pill top-right
        f'<rect x="676" y="6" width="144" height="22" rx="11" fill="{t["lav_tab"]}" stroke="{t["outline"]}" stroke-width="1.3"/>'
        f'<circle cx="690" cy="17" r="3.5" fill="{t["pink_dot"]}"/>'
        f'<text x="701" y="21" class="mono" font-size="10.5" font-weight="600" fill="{t["lav_ink"]}">@glitterpixely</text>'
        # Offset flat pastel card shadow & main stationery body
        f'<rect x="13" y="37" width="858" height="272" rx="20" fill="{t["pink_shadow"]}"/>'
        f'<rect x="8" y="32" width="858" height="272" rx="20" fill="{t["card"]}" stroke="{t["outline"]}" stroke-width="1.6"/>'
        f'<rect x="18" y="42" width="838" height="252" rx="14" fill="url(#heroDots)"/>'
        # Washi tape accents on card corners
        f'<g transform="translate(848,50) rotate(36)">'
        f'<rect x="-22" y="-7" width="44" height="13" rx="2" fill="{t["mint_tab"]}" opacity="0.9" stroke="{t["mint_stroke"]}" stroke-width="1"/>'
        f'</g>'
        f'<g transform="translate(36,288) rotate(-22)">'
        f'<rect x="-22" y="-7" width="44" height="13" rx="2" fill="{t["butter_tab"]}" opacity="0.88" stroke="{t["butter_stroke"]}" stroke-width="1"/>'
        f'</g>'
        # Color-blocked authentic Glitter Pixely pixel-sparkle lockup (68x20 @ scale=5)
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(lg_rects, 46, 66, scale)}</g>'
        f'<g fill="{t["pink_dot"]}" shape-rendering="crispEdges">{rect_elements(md_rects, 46, 66, scale)}</g>'
        f'<g class="glint" fill="{t["lav_dot"]}" shape-rendering="crispEdges">{rect_elements(sm_rects, 46, 66, scale)}</g>'
        f'<g fill="{t["ink"]}" shape-rendering="crispEdges">{rect_elements(wm_rects, 46, 66, scale)}</g>'
        # Friendly editorial studio tagline
        f'<text x="46" y="196" class="sans" font-size="15.5" font-weight="700" fill="{t["ink"]}">Directing cozy AI cinema, expressive motion &amp; original songcraft.</text>'
        f'<text x="46" y="219" class="sans" font-size="13" fill="{t["body"]}">Miniature worlds, continuous-action scenes, structured sound &amp; quiet craft.</text>'
        # Bottom-left studio discipline pills
        f'{"".join(pills_svg)}'
        # Right cozy illustrated studio desk vignette window
        f'<rect x="576" y="64" width="254" height="212" rx="16" fill="{t["lav_shadow"]}"/>'
        f'<rect x="572" y="60" width="254" height="212" rx="16" fill="{t["cream"]}" stroke="{t["outline"]}" stroke-width="1.5"/>'
        f'<rect x="580" y="68" width="238" height="196" rx="11" fill="url(#deskDots)"/>'
        # Little pastel window header bar inside vignette
        f'<line x1="572" y1="86" x2="826" y2="86" stroke="{t["outline"]}" stroke-width="1.2"/>'
        f'<circle cx="588" cy="73" r="3.5" fill="{t["pink_dot"]}" stroke="{t["outline"]}" stroke-width="1"/>'
        f'<circle cx="600" cy="73" r="3.5" fill="{t["butter_dot"]}" stroke="{t["outline"]}" stroke-width="1"/>'
        f'<circle cx="612" cy="73" r="3.5" fill="{t["mint_dot"]}" stroke="{t["outline"]}" stroke-width="1"/>'
        f'<text x="812" y="76.5" text-anchor="end" class="mono" font-size="9.5" fill="{t["muted"]}">studio desk</text>'
        # Cozy desk shelf line
        f'<line x1="590" y1="234" x2="808" y2="234" stroke="{t["outline"]}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<rect x="594" y="235" width="210" height="7" rx="3.5" fill="{t["peach_fill"]}"/>'
        # Cute studio items on desk
        f'{cute_clapperboard(t, 598, 114, 1.15)}'
        f'{cute_cassette(t, 604, 192, 1.1)}'
        f'{cute_potted_sprout(t, 682, 187)}'
        f'{cute_matcha_cup(t, 756, 177)}'
        # Floating pastel pixel sparkles & music notes above desk items
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(md_px, 694, 110, 2)}</g>'
        f'<g fill="{t["pink_dot"]}" shape-rendering="crispEdges">{rect_elements(sm_px, 728, 134, 3)}</g>'
        f'<g class="glint" fill="{t["lav_dot"]}" shape-rendering="crispEdges">{rect_elements(sm_px, 668, 138, 3)}</g>'
        # Tiny music note above strawberry matcha
        f'<g transform="translate(768,118)" fill="none" stroke="{t["outline"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M6 18 L6 4 L18 1 L18 15"/>'
        f'<circle cx="3.5" cy="18.5" r="2.8" fill="{t["pink_dot"]}"/>'
        f'<circle cx="15.5" cy="15.5" r="2.8" fill="{t["lav_dot"]}"/>'
        f'</g>'
        # Caption under shelf
        f'<text x="699" y="257" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="0.6" fill="{t["muted"]}">picture · music · matcha</text>'
        f'</svg>'
    )


def build_divider(theme_name: str, t: dict[str, str]) -> str:
    star = Grid().blit(STAR_MD, 0, 0).normalized()
    star_rects = merge_rects(star.on, star.w, star.h)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 30" width="880" height="30" '
        f'role="img" aria-label="Pastel sparkle divider ({theme_name})">'
        f'<title>Divider</title>'
        f'<line x1="48" y1="15" x2="368" y2="15" stroke="{t["pink_stroke"]}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="6 5"/>'
        f'<line x1="512" y1="15" x2="832" y2="15" stroke="{t["mint_stroke"]}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="6 5"/>'
        f'<circle cx="390" cy="15" r="4" fill="{t["pink_tab"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'<circle cx="410" cy="15" r="3" fill="{t["lav_tab"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(star_rects, 431, 6, 2)}</g>'
        f'<circle cx="470" cy="15" r="3" fill="{t["lav_tab"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'<circle cx="490" cy="15" r="4" fill="{t["mint_tab"]}" stroke="{t["outline"]}" stroke-width="1.1"/>'
        f'</svg>'
    )


DESK_SPECS = [
    {
        "x0": 8,
        "tab_label": "DESK 01 · CINEMA",
        "title": "AI Cinema & Edit",
        "sub1": "Continuous-action blocking,",
        "sub2": "coverage & Resolve polish.",
        "theme_key": "pink",
        "dot_pat": "dotP",
        "icon": "clapper",
        "rows": [
            ("pink", "Seedance 2.5", "30s & Long Video"),
            ("lav", "MiniMax H3", "Audiovisual scenes"),
            ("mint", "Kling · Resolve", "Motion & grade"),
        ],
    },
    {
        "x0": 302,
        "tab_label": "DESK 02 · SOUND",
        "title": "Sound & Songcraft",
        "sub1": "Original songwriting, prosody",
        "sub2": "& rhythm-locked score cues.",
        "theme_key": "lav",
        "dot_pat": "dotL",
        "icon": "cassette",
        "rows": [
            ("lav", "Suno", "Original songs & cues"),
            ("butter", "MiniMax Music", "Bilingual captions"),
            ("pink", "ElevenLabs", "Voice & tactile SFX"),
        ],
    },
    {
        "x0": 596,
        "tab_label": "DESK 03 · WORLDS",
        "title": "Worlds & Visuals",
        "sub1": "Whimsical style palettes, 3D",
        "sub2": "staging & prompt tooling.",
        "theme_key": "mint",
        "dot_pat": "dotM",
        "icon": "polaroid",
        "rows": [
            ("mint", "Midjourney", "Curated sref worlds"),
            ("butter", "Blender", "3D staging & cel look"),
            ("peach", "Workflows", "Prompt kits & checks"),
        ],
    },
]


def build_practice(theme_name: str, t: dict[str, str]) -> str:
    cards_svg: list[str] = []
    card_w = 272
    card_h = 212

    for desk in DESK_SPECS:
        x0 = desk["x0"]
        tk = desk["theme_key"]
        tab_fill = t[f"{tk}_tab"]
        shadow_fill = t[f"{tk}_shadow"]
        tab_ink = t[f"{tk}_ink"]

        if desk["icon"] == "clapper":
            icon_svg = cute_clapperboard(t, x0 + 18, 46, 0.95)
        elif desk["icon"] == "cassette":
            icon_svg = cute_cassette(t, x0 + 18, 48, 0.92)
        else:
            icon_svg = cute_polaroid(t, x0 + 18, 46, 0.95)

        rows_svg: list[str] = []
        for idx, (rk, name, desc) in enumerate(desk["rows"]):
            ry = 114 + idx * 38
            if rk == "peach":
                r_fill = t["peach_fill"]
                r_stroke = t["peach_stroke"]
                r_dot = t["peach_dot"]
                r_ink = t["ink"]
            else:
                r_fill = t[f"{rk}_soft"]
                r_stroke = t[f"{rk}_stroke"]
                r_dot = t[f"{rk}_dot"]
                r_ink = t[f"{rk}_ink"]

            rows_svg.append(
                f'<rect x="{x0 + 16}" y="{ry}" width="{card_w - 32}" height="30" rx="9" '
                f'fill="{r_fill}" stroke="{r_stroke}" stroke-width="1"/>'
                f'<circle cx="{x0 + 29}" cy="{ry + 15}" r="4" fill="{r_dot}"/>'
                f'<text x="{x0 + 40}" y="{ry + 19}" class="mono" font-size="11" font-weight="600" fill="{r_ink}">{escape(name)}</text>'
                f'<text x="{x0 + card_w - 24}" y="{ry + 19}" text-anchor="end" class="sans" font-size="10.5" fill="{t["body"]}">{escape(desc)}</text>'
            )

        cards_svg.append(
            # Folder tab
            f'<path d="M{x0 + 18} 8 L{x0 + 156} 8 C{x0 + 162} 8 {x0 + 166} 12 {x0 + 169} 18 L{x0 + 175} 30 L{x0 + 18} 30 Z" '
            f'fill="{tab_fill}" stroke="{t["outline"]}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<text x="{x0 + 30}" y="23" class="sans" font-size="10" font-weight="700" letter-spacing="0.7" fill="{tab_ink}">{desk["tab_label"]}</text>'
            # Flat pastel offset shadow + card body
            f'<rect x="{x0 + 4}" y="34" width="{card_w}" height="{card_h}" rx="16" fill="{shadow_fill}"/>'
            f'<rect x="{x0}" y="30" width="{card_w}" height="{card_h}" rx="16" fill="{t["card"]}" stroke="{t["outline"]}" stroke-width="1.5"/>'
            f'<rect x="{x0 + 8}" y="38" width="{card_w - 16}" height="{card_h - 16}" rx="11" fill="url(#{desk["dot_pat"]})"/>'
            # Icon + heading + subtitle
            f'{icon_svg}'
            f'<text x="{x0 + 68}" y="62" class="sans" font-size="14.5" font-weight="700" fill="{t["ink"]}">{escape(desk["title"])}</text>'
            f'<text x="{x0 + 68}" y="79" class="sans" font-size="11.2" fill="{t["body"]}">{escape(desk["sub1"])}</text>'
            f'<text x="{x0 + 68}" y="94" class="sans" font-size="11.2" fill="{t["body"]}">{escape(desk["sub2"])}</text>'
            f'{"".join(rows_svg)}'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 254" width="880" height="254" '
        f'role="img" aria-label="Three studio desks: AI Cinema, Sound and Songcraft, Worlds and Visuals ({theme_name})">'
        f'<title>Studio Desks — Glitter Pixely</title>'
        f'<defs>'
        f'<pattern id="dotP" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="0.9" fill="{t["dot_pink"]}"/></pattern>'
        f'<pattern id="dotL" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="0.9" fill="{t["dot_lav"]}"/></pattern>'
        f'<pattern id="dotM" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="0.9" fill="{t["dot_mint"]}"/></pattern>'
        f'</defs>'
        f'<style>{COMMON_CSS}</style>'
        f'{"".join(cards_svg)}'
        f'</svg>'
    )


def build_notes(theme_name: str, t: dict[str, str]) -> str:
    sm = Grid().blit(STAR_SM, 0, 0).normalized()
    sm_rects = merge_rects(sm.on, sm.w, sm.h)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 132" width="880" height="132" '
        f'role="img" aria-label="Studio notes and colophon ({theme_name})">'
        f'<title>Studio Notes — Glitter Pixely</title>'
        f'<defs>'
        f'<pattern id="noteDots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="0.9" fill="{t["dot_butter"]}"/></pattern>'
        f'</defs>'
        f'<style>{COMMON_CSS}</style>'
        # Flat butter offset shadow + stationery memo card
        f'<rect x="12" y="10" width="858" height="114" rx="16" fill="{t["butter_shadow"]}"/>'
        f'<rect x="8" y="6" width="858" height="114" rx="16" fill="{t["card"]}" stroke="{t["outline"]}" stroke-width="1.5"/>'
        f'<rect x="16" y="14" width="842" height="98" rx="11" fill="url(#noteDots)" stroke="{t["butter_stroke"]}" stroke-width="1" stroke-dasharray="4 3"/>'
        # Dashed vertical divider
        f'<line x1="590" y1="22" x2="590" y2="104" stroke="{t["dash"]}" stroke-width="1.3" stroke-dasharray="4 4"/>'
        # Left ethos note
        f'<rect x="34" y="24" width="114" height="22" rx="11" fill="{t["butter_fill"]}" stroke="{t["butter_stroke"]}" stroke-width="1"/>'
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(sm_rects, 44, 32, 2)}</g>'
        f'<text x="58" y="39" class="sans" font-size="10" font-weight="700" letter-spacing="0.8" fill="{t["butter_ink"]}">STUDIO NOTES</text>'
        f'<text x="34" y="72" class="serif" font-style="italic" font-size="15.5" fill="{t["ink"]}">“Connected momentum over fast montage. Flat editorial craft</text>'
        f'<text x="34" y="95" class="serif" font-style="italic" font-size="15.5" fill="{t["ink"]}">over synthetic gloss — every cut, cue, and frame placed with care.”</text>'
        # Right cozy ledger pills
        f'<circle cx="614" cy="36" r="4" fill="{t["pink_dot"]}"/>'
        f'<text x="626" y="40" class="mono" font-size="10" letter-spacing="0.9" fill="{t["muted"]}">STUDIO</text>'
        f'<text x="842" y="40" text-anchor="end" class="sans" font-size="12" font-weight="600" fill="{t["ink"]}">Glitter Pixely</text>'
        f'<circle cx="614" cy="64" r="4" fill="{t["lav_dot"]}"/>'
        f'<text x="626" y="68" class="mono" font-size="10" letter-spacing="0.9" fill="{t["muted"]}">CHANNEL</text>'
        f'<text x="842" y="68" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{t["lav_ink"]}">x.com/GlitterPixely</text>'
        f'<circle cx="614" cy="92" r="4" fill="{t["mint_dot"]}"/>'
        f'<text x="626" y="96" class="mono" font-size="10" letter-spacing="0.9" fill="{t["muted"]}">FOCUS</text>'
        f'<text x="842" y="96" text-anchor="end" class="sans" font-size="12" fill="{t["body"]}">Film · Motion · Sound</text>'
        f'</svg>'
    )


def build_cta_x(theme_name: str, t: dict[str, str]) -> str:
    sm = Grid().blit(STAR_SM, 0, 0).normalized()
    sm_rects = merge_rects(sm.on, sm.w, sm.h)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 232 42" width="232" height="42" '
        f'role="img" aria-label="Follow @GlitterPixely on X ({theme_name})">'
        f'<title>Follow @GlitterPixely on X</title>'
        f'<style>{COMMON_CSS}</style>'
        f'<rect x="4" y="5" width="224" height="34" rx="17" fill="{t["cta_shadow"]}"/>'
        f'<rect x="2" y="2" width="224" height="34" rx="17" fill="{t["cta_bg"]}" stroke="{t["cta_stroke"]}" stroke-width="1.4"/>'
        f'<circle cx="22" cy="19" r="9" fill="{t["cta_circle"]}" stroke="{t["cta_stroke"]}" stroke-width="1.2"/>'
        f'<path d="M18.6 15.6 L25.4 22.4 M25.4 15.6 L18.6 22.4" stroke="{t["cta_ink"]}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<text x="119" y="23" text-anchor="middle" class="sans" font-size="12.5" font-weight="700" letter-spacing="0.3" fill="{t["cta_ink"]}">X · @GlitterPixely ↗</text>'
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(sm_rects, 206, 16, 2)}</g>'
        f'</svg>'
    )


def build_footer(theme_name: str, t: dict[str, str]) -> str:
    star = Grid().blit(STAR_MD, 0, 0).normalized()
    star_rects = merge_rects(star.on, star.w, star.h)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 344 44" width="344" height="44" '
        f'role="img" aria-label="Crafted with care · glitter pixely studio ({theme_name})">'
        f'<title>Crafted with care · glitter pixely studio</title>'
        f'<style>{COMMON_CSS}</style>'
        f'<rect x="2" y="4" width="340" height="36" rx="18" fill="{t["card"]}" stroke="{t["dash"]}" stroke-width="1.3" stroke-dasharray="4 3"/>'
        # Cute little smiling pastel blush charm on left
        f'<circle cx="26" cy="22" r="8" fill="{t["pink_tab"]}" stroke="{t["outline"]}" stroke-width="1.2"/>'
        f'<circle cx="23.5" cy="21" r="1.1" fill="{t["outline"]}"/>'
        f'<circle cx="28.5" cy="21" r="1.1" fill="{t["outline"]}"/>'
        f'<path d="M24.8 23.6 Q26 24.8 27.2 23.6" fill="none" stroke="{t["outline"]}" stroke-width="1" stroke-linecap="round"/>'
        f'<text x="172" y="26" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" letter-spacing="0.3" fill="{t["body"]}">crafted with care · glitter pixely studio</text>'
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(star_rects, 309, 13, 2)}</g>'
        f'</svg>'
    )


def build_nav_button(label: str, pal_prefix: str, icon_kind: str):
    def _builder(theme_name: str, t: dict[str, str]) -> str:
        w = max(116, int(len(label) * 7.2 + 48))
        bg = t[f"{pal_prefix}_fill"]
        shadow = t[f"{pal_prefix}_shadow"]
        stroke = t[f"{pal_prefix}_stroke"] if theme_name == "dark" else t["outline"]
        ink = t[f"{pal_prefix}_ink"]
        dot = t[f"{pal_prefix}_dot"]
        if icon_kind == "spark":
            sm = Grid().blit(STAR_SM, 0, 0).normalized()
            sm_rects = merge_rects(sm.on, sm.w, sm.h)
            glyph = f'<g fill="{dot}" shape-rendering="crispEdges">{rect_elements(sm_rects, 15, 13, 2)}</g>'
        elif icon_kind == "x":
            glyph = (
                f'<circle cx="18" cy="16" r="7" fill="{t["card"]}" stroke="{stroke}" stroke-width="1.1"/>'
                f'<path d="M15.4 13.4 L20.6 18.6 M20.6 13.4 L15.4 18.6" stroke="{ink}" stroke-width="1.3" stroke-linecap="round"/>'
            )
        elif icon_kind == "ig":
            glyph = (
                f'<rect x="12" y="10" width="12" height="12" rx="3.5" fill="{t["card"]}" stroke="{stroke}" stroke-width="1.1"/>'
                f'<circle cx="18" cy="16" r="2.6" fill="none" stroke="{ink}" stroke-width="1.2"/>'
                f'<circle cx="21.1" cy="12.9" r="0.8" fill="{ink}"/>'
            )
        else:  # tt
            glyph = (
                f'<circle cx="18" cy="16" r="7" fill="{t["card"]}" stroke="{stroke}" stroke-width="1.1"/>'
                f'<path d="M18.6 12.2 V17.5 A1.8 1.8 0 1 1 16.8 15.7" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M18.6 12.2 C19.5 12.2 20.5 12.9 21 13.8" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linecap="round"/>'
            )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 34" width="{w}" height="34" '
            f'role="img" aria-label="{escape(label)} ({theme_name})">'
            f'<title>{escape(label)}</title>'
            f'<style>{COMMON_CSS}</style>'
            f'<rect x="3" y="4" width="{w - 6}" height="28" rx="14" fill="{shadow}"/>'
            f'<rect x="1.5" y="1.5" width="{w - 6}" height="28" rx="14" fill="{bg}" stroke="{stroke}" stroke-width="1.3"/>'
            f'{glyph}'
            f'<text x="{(w + 20) // 2}" y="20" text-anchor="middle" class="sans" font-size="11" font-weight="700" letter-spacing="0.6" fill="{ink}">{escape(label)}</text>'
            f'</svg>'
        )
    return _builder


def build_section_icon(kind: str):
    def _builder(theme_name: str, t: dict[str, str]) -> str:
        if kind == "hi":
            bg, sh, st = t["pink_fill"], t["pink_shadow"], t["outline"]
            art = (
                f'<ellipse cx="11" cy="8.5" rx="2.1" ry="4.5" fill="{t["card"]}" stroke="{st}" stroke-width="1.2"/>'
                f'<ellipse cx="17" cy="8.5" rx="2.1" ry="4.5" fill="{t["card"]}" stroke="{st}" stroke-width="1.2"/>'
                f'<circle cx="14" cy="16.5" r="6.2" fill="{t["card"]}" stroke="{st}" stroke-width="1.2"/>'
                f'<circle cx="12" cy="16" r="0.9" fill="{st}"/>'
                f'<circle cx="16" cy="16" r="0.9" fill="{st}"/>'
                f'<circle cx="10.2" cy="17.6" r="1.2" fill="{t["pink_dot"]}"/>'
                f'<circle cx="17.8" cy="17.6" r="1.2" fill="{t["pink_dot"]}"/>'
            )
        elif kind == "skills":
            bg, sh, st = t["lav_fill"], t["lav_shadow"], t["outline"]
            art = (
                f'<rect x="6" y="10" width="16" height="11" rx="2.5" fill="{t["pink_fill"]}" stroke="{st}" stroke-width="1.2"/>'
                f'<path d="M6 10 L22 10 L20.8 6.5 L7.2 6.5 Z" fill="{t["butter_fill"]}" stroke="{st}" stroke-width="1.2" stroke-linejoin="round"/>'
                f'<path d="M12.5 13 L12.5 18 L17 15.5 Z" fill="{st}"/>'
            )
        elif kind == "desks":
            bg, sh, st = t["mint_fill"], t["mint_shadow"], t["outline"]
            art = (
                f'<rect x="6" y="7" width="7" height="6" rx="1.6" fill="{t["pink_tab"]}" stroke="{st}" stroke-width="1.1"/>'
                f'<rect x="15" y="7" width="7" height="6" rx="1.6" fill="{t["lav_tab"]}" stroke="{st}" stroke-width="1.1"/>'
                f'<rect x="6" y="15" width="7" height="6" rx="1.6" fill="{t["butter_tab"]}" stroke="{st}" stroke-width="1.1"/>'
                f'<rect x="15" y="15" width="7" height="6" rx="1.6" fill="{t["card"]}" stroke="{st}" stroke-width="1.1"/>'
            )
        else:  # sayhi
            bg, sh, st = t["butter_fill"], t["butter_shadow"], t["outline"]
            art = (
                f'<rect x="6" y="8" width="16" height="12" rx="3" fill="{t["card"]}" stroke="{st}" stroke-width="1.2"/>'
                f'<path d="M6.5 9.5 L14 15 L21.5 9.5" fill="none" stroke="{st}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28" width="28" height="28" '
            f'role="img" aria-label="{kind} icon ({theme_name})">'
            f'<rect x="2.5" y="3" width="24" height="24" rx="7" fill="{sh}"/>'
            f'<rect x="1" y="1" width="24" height="24" rx="7" fill="{bg}" stroke="{st}" stroke-width="1.2"/>'
            f'{art}'
            f'</svg>'
        )
    return _builder


def build_skill_badge(num: str, pal_prefix: str):
    def _builder(theme_name: str, t: dict[str, str]) -> str:
        g = Grid().text(num, 0, 0, gap=1).normalized()
        rects = merge_rects(g.on, g.w, g.h)
        scale = 1.6
        ox = round((36 - g.w * scale) / 2, 2)
        oy = round((22 - g.h * scale) / 2, 2)
        bg = t[f"{pal_prefix}_fill"]
        sh = t[f"{pal_prefix}_shadow"]
        st = t[f"{pal_prefix}_stroke"] if theme_name == "dark" else t["outline"]
        ink = t[f"{pal_prefix}_ink"]
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 38 24" width="38" height="24" '
            f'role="img" aria-label="Skill {num} ({theme_name})">'
            f'<rect x="2.5" y="2.5" width="34" height="20" rx="6" fill="{sh}"/>'
            f'<rect x="1" y="1" width="34" height="20" rx="6" fill="{bg}" stroke="{st}" stroke-width="1.2"/>'
            f'<g fill="{ink}" shape-rendering="crispEdges">{rect_elements(rects, ox, oy, scale)}</g>'
            f'</svg>'
        )
    return _builder


def build_coming_soon(theme_name: str, t: dict[str, str]) -> str:
    sm = Grid().blit(STAR_SM, 0, 0).normalized()
    sm_rects = merge_rects(sm.on, sm.w, sm.h)
    stroke = t["butter_stroke"] if theme_name == "dark" else t["butter_stroke"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 104 20" width="104" height="20" '
        f'role="img" aria-label="Coming soon ({theme_name})">'
        f'<title>Coming soon</title>'
        f'<style>{COMMON_CSS}</style>'
        f'<rect x="1" y="1" width="102" height="18" rx="9" fill="{t["butter_fill"]}" stroke="{stroke}" stroke-width="1"/>'
        f'<g fill="{t["butter_dot"]}" shape-rendering="crispEdges">{rect_elements(sm_rects, 9, 7, 2)}</g>'
        f'<text x="58" y="13.5" text-anchor="middle" class="sans" font-size="9.2" font-weight="700" letter-spacing="0.6" fill="{t["butter_ink"]}">COMING SOON</text>'
        f'</svg>'
    )


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "hero": build_hero,
        "divider": build_divider,
        "practice": build_practice,
        "notes": build_notes,
        "cta-x": build_cta_x,
        "footer": build_footer,
        "nav-skills": build_nav_button("MY SKILLS", "pink", "spark"),
        "nav-x": build_nav_button("X · @GLITTERPIXELY", "lav", "x"),
        "nav-ig": build_nav_button("INSTAGRAM", "mint", "ig"),
        "badge-soon": build_coming_soon,
        "icon-hi": build_section_icon("hi"),
        "icon-skills": build_section_icon("skills"),
        "icon-desks": build_section_icon("desks"),
        "icon-sayhi": build_section_icon("sayhi"),
        "skill-01": build_skill_badge("01", "pink"),
        "skill-02": build_skill_badge("02", "lav"),
        "skill-03": build_skill_badge("03", "mint"),
        "skill-04": build_skill_badge("04", "butter"),
        "skill-05": build_skill_badge("05", "lav"),
        "skill-06": build_skill_badge("06", "butter"),
    }
    generated: list[Path] = []
    for name, fn in builders.items():
        for theme_name, tokens in THEMES.items():
            out_path = ASSETS_DIR / f"{name}-{theme_name}.svg"
            svg_text = fn(theme_name, tokens)
            out_path.write_text(svg_text, encoding="utf-8")
            generated.append(out_path)

    for path in generated:
        ET.parse(path)
        raw = path.read_text(encoding="utf-8")
        cleaned = raw.replace("http://www.w3.org/2000/svg", "")
        for forbidden in ("http://", "https://", "@import"):
            assert forbidden not in cleaned, f"Forbidden {forbidden!r} found in {path.name}"

    print(f"Generated and validated {len(generated)} SVG assets in {ASSETS_DIR.name}/")


if __name__ == "__main__":
    main()
