#!/usr/bin/env python3
"""Generate light and dark editorial SVG plates for the Glitter Pixely GitHub profile."""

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
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".....", ".....", ".....", ".....", "....."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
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


def build_lockup_parts() -> tuple[int, int, list[tuple[int, int, int, int]], list[tuple[int, int, int, int]]]:
    """Build horizontal lockup (68x20 units), splitting base pixels from the 3x3 glint."""
    ic_base = Grid().blit(STAR_LG, 0, 5).blit(STAR_MD, 13, 0)
    ic_glint = Grid().blit(STAR_SM, 16, 11)
    ic_full = Grid()
    ic_full.on = ic_base.on | ic_glint.on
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

    glint_pts = {(x - x0, y + dy - y0) for x, y in ic_glint.on}
    all_pts = {(x - x0, y - y0) for x, y in combined.on}
    base_pts = all_pts - glint_pts

    return w, h, merge_rects(base_pts, w, h), merge_rects(glint_pts, w, h)


THEMES = {
    "light": {
        "bg": "#F6F2E9",
        "bg_alt": "#EAE3D3",
        "ink": "#141311",
        "body": "#3E3A34",
        "muted": "#746E62",
        "rule": "#CEC7B7",
        "rule_soft": "#DFD8C8",
        "btn_bg": "#141311",
        "btn_fg": "#F6F2E9",
        "btn_rule": "#35322D",
    },
    "dark": {
        "bg": "#131312",
        "bg_alt": "#1D1C19",
        "ink": "#F3EFE6",
        "body": "#C4BEB2",
        "muted": "#857F73",
        "rule": "#2D2B27",
        "rule_soft": "#22201D",
        "btn_bg": "#F3EFE6",
        "btn_fg": "#131312",
        "btn_rule": "#CFC8B8",
    },
}

COMMON_CSS = (
    ".serif{font-family:'Iowan Old Style','Palatino Linotype','Book Antiqua',Georgia,ui-serif,serif;}"
    ".sans{font-family:-apple-system,BlinkMacSystemFont,'Inter','Helvetica Neue',Arial,sans-serif;}"
    ".mono{font-family:ui-monospace,'SFMono-Regular',Menlo,Consolas,monospace;}"
)


def build_hero(theme_name: str, t: dict[str, str]) -> str:
    lw, lh, base_rects, glint_rects = build_lockup_parts()
    assert (lw, lh) == (68, 20), f"Unexpected lockup dims {(lw, lh)}"
    scale = 5

    # Pixel-astroid blueprint study: astroid(11, e=0.6) -> 23x23 units at scale=4 (92x92 px)
    R = 11
    study_rows = astroid(R, e=0.6)
    lit = {(x, y) for y, row in enumerate(study_rows) for x, ch in enumerate(row) if ch == "#"}
    contour: set[tuple[int, int]] = set()
    interior: set[tuple[int, int]] = set()
    for x, y in lit:
        if x == R and y == R:
            continue
        neighbors = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        if any(n not in lit for n in neighbors):
            contour.add((x, y))
        else:
            interior.add((x, y))

    study_ox = 733 - ((2 * R + 1) * 4) // 2  # 733 - 46 = 687
    study_oy = 128 - ((2 * R + 1) * 4) // 2  # 128 - 46 = 82
    contour_rects = merge_rects(contour, 2 * R + 1, 2 * R + 1)
    contour_svg = rect_elements(contour_rects, study_ox, study_oy, 4)
    origin_svg = f'<rect x="{study_ox + R * 4}" y="{study_oy + R * 4}" width="4" height="4"/>'
    interior_svg = "".join(
        f'<rect x="{study_ox + x * 4 + 1}" y="{study_oy + y * 4 + 1}" width="2" height="2"/>'
        for x, y in sorted(interior)
    )

    sm_grid = Grid().blit(STAR_SM, 0, 0).normalized()
    sm_rects = merge_rects(sm_grid.on, sm_grid.w, sm_grid.h)
    satellite_svg = rect_elements(sm_rects, 780, 74, 3)

    css = (
        COMMON_CSS
        + "@media (prefers-reduced-motion:no-preference){"
        + ".glint{animation:glint 4.8s steps(1,end) infinite;}"
        + "}"
        + "@keyframes glint{0%,84%,100%{opacity:1;}88%,94%{opacity:0.25;}}"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 312" width="880" height="312" '
        f'role="img" aria-label="Glitter Pixely studio header ({theme_name})">'
        f'<title>Glitter Pixely — AI Cinema, Motion &amp; Generative Sound</title>'
        f'<style>{css}</style>'
        f'<rect x="0.5" y="0.5" width="879" height="311" rx="2" fill="{t["bg"]}" stroke="{t["rule"]}"/>'
        # Top meta bar
        f'<line x1="0.5" y1="38.5" x2="879.5" y2="38.5" stroke="{t["rule"]}"/>'
        f'<line x1="293.5" y1="0.5" x2="293.5" y2="38.5" stroke="{t["rule"]}"/>'
        f'<text x="28" y="24" class="mono" font-size="10.5" letter-spacing="1.5" fill="{t["muted"]}">GLITTER PIXELY // STUDIO</text>'
        f'<text x="316" y="24" class="mono" font-size="10.5" letter-spacing="1.4" fill="{t["muted"]}">AI CINEMA · MOTION · GENERATIVE SOUND</text>'
        f'<text x="852" y="24" text-anchor="end" class="mono" font-size="10.5" letter-spacing="1.4" fill="{t["ink"]}">@GLITTERPIXELY</text>'
        # Main body vertical column divider
        f'<line x1="586.5" y1="38.5" x2="586.5" y2="246.5" stroke="{t["rule"]}"/>'
        # Left field registration ticks
        f'<path d="M 22.5 60.5 V 54.5 H 28.5" fill="none" stroke="{t["rule"]}"/>'
        f'<path d="M 564.5 54.5 H 570.5 V 60.5" fill="none" stroke="{t["rule"]}"/>'
        # Pixel-sparkle lockup
        f'<g fill="{t["ink"]}" shape-rendering="crispEdges">{rect_elements(base_rects, 36, 70, scale)}</g>'
        f'<g class="glint" fill="{t["ink"]}" shape-rendering="crispEdges">{rect_elements(glint_rects, 36, 70, scale)}</g>'
        # Editorial serif bio
        f'<text x="36" y="200" class="serif" font-size="16" fill="{t["ink"]}">Directing continuous-action AI cinema, tactile motion systems,</text>'
        f'<text x="36" y="223" class="serif" font-size="16" fill="{t["ink"]}">and structured generative sound.</text>'
        # Right specimen frame
        f'<rect x="623.5" y="56.5" width="219" height="143" fill="{t["bg_alt"]}" stroke="{t["rule"]}"/>'
        f'<line x1="733" y1="57" x2="733" y2="199" stroke="{t["rule_soft"]}"/>'
        f'<line x1="624" y1="128" x2="842" y2="128" stroke="{t["rule_soft"]}"/>'
        f'<g fill="{t["muted"]}" shape-rendering="crispEdges">{interior_svg}</g>'
        f'<g fill="{t["ink"]}" shape-rendering="crispEdges">{contour_svg}{origin_svg}{satellite_svg}</g>'
        f'<text x="623" y="220" class="mono" font-size="9" letter-spacing="0.4" fill="{t["muted"]}">FIG. 01 · ASTROID (e = 0.60)</text>'
        f'<text x="843" y="220" text-anchor="end" class="mono" font-size="9" letter-spacing="0.4" fill="{t["muted"]}">1:1</text>'
        # Bottom ledger strip
        f'<line x1="0.5" y1="246.5" x2="879.5" y2="246.5" stroke="{t["rule"]}"/>'
        f'<line x1="293.5" y1="246.5" x2="293.5" y2="311.5" stroke="{t["rule"]}"/>'
        f'<line x1="586.5" y1="246.5" x2="586.5" y2="311.5" stroke="{t["rule"]}"/>'
        f'<text x="28" y="269" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t["muted"]}">01 / PICTURE</text>'
        f'<text x="28" y="291" class="sans" font-size="12.5" fill="{t["body"]}">Seedance 2.5 · MiniMax H3 · Kling</text>'
        f'<text x="316" y="269" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t["muted"]}">02 / SOUND</text>'
        f'<text x="316" y="291" class="sans" font-size="12.5" fill="{t["body"]}">Suno · MiniMax Music · ElevenLabs</text>'
        f'<text x="608" y="269" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t["muted"]}">03 / IMAGE &amp; FINISH</text>'
        f'<text x="608" y="291" class="sans" font-size="12.5" fill="{t["body"]}">Midjourney · Blender · Resolve Studio</text>'
        f'</svg>'
    )


PRACTICE_GLYPHS = {
    "01": [
        "####.......####",
        "#.............#",
        "#.............#",
        "...............",
        ".......#.......",
        "......###......",
        ".......#.......",
        "...............",
        "#.............#",
        "#.............#",
        "####.......####",
    ],
    "02": [
        ".......#.......",
        ".......#...#...",
        "...#...#...#...",
        "...#...#.#.#...",
        "...#.#.#.#.#...",
        ".#.#.#.#.#.#.#.",
        ".#.#.#.#.#.#.#.",
        ".#.#.#.#.#.#.#.",
        ".#.#.#.#.#.#.#.",
        "...............",
        "###############",
    ],
    "03": [
        "....###########",
        "....#.........#",
        "....#.........#",
        "#########.....#",
        "#.......#.....#",
        "#...#...#.....#",
        "#..###..#.....#",
        "#...#...#######",
        "#.......#......",
        "#.......#......",
        "#########......",
    ],
}


PRACTICE_COLS = [
    {
        "x0": 0.0,
        "idx": "01",
        "title": "AI Cinema & Edit",
        "lines": [
            "Single-take choreography, multi-angle",
            "coverage plates, and rhythm-locked",
            "finishing in DaVinci Resolve.",
        ],
        "tags": ["CONTINUOUS ACTION", "16:9 · 24FPS"],
    },
    {
        "x0": 293.5,
        "idx": "02",
        "title": "Sound & Songcraft",
        "lines": [
            "Structured arrangement direction,",
            "instrumental cue banks, and original",
            "songs scored tightly to picture.",
        ],
        "tags": ["SCORE & CUES", "ARRANGEMENT"],
    },
    {
        "x0": 586.5,
        "idx": "03",
        "title": "Visual Worlds & Systems",
        "lines": [
            "Curated style-reference palettes, 3D",
            "camera staging, and deterministic",
            "creative production workflows.",
        ],
        "tags": ["STYLE SYSTEMS", "3D STAGING"],
    },
]


def build_practice(theme_name: str, t: dict[str, str]) -> str:
    cols_svg: list[str] = []
    for col in PRACTICE_COLS:
        x0 = col["x0"]
        px = x0 + 28
        idx = col["idx"]
        g = Grid().blit(PRACTICE_GLYPHS[idx], 0, 0)
        g.w, g.h = 15, 11
        g_rects = merge_rects(g.on, g.w, g.h)
        glyph_svg = rect_elements(g_rects, x0 + 236, 56, 2)

        lines_svg = "".join(
            f'<text x="{px}" y="{137 + i * 19}" class="sans" font-size="12.5" fill="{t["body"]}">{escape(line)}</text>'
            for i, line in enumerate(col["lines"])
        )

        tx = px
        tags_svg: list[str] = []
        for tag in col["tags"]:
            tw = round(len(tag) * 6.4 + 20)
            tags_svg.append(
                f'<rect x="{tx}" y="202" width="{tw}" height="22" rx="2" fill="{t["bg_alt"]}" stroke="{t["rule"]}"/>'
                f'<text x="{tx + tw / 2}" y="216" text-anchor="middle" class="mono" font-size="9" '
                f'letter-spacing="0.8" fill="{t["ink"]}">{escape(tag)}</text>'
            )
            tx += tw + 8

        cols_svg.append(
            f'<text x="{px}" y="74" class="mono" font-size="11" letter-spacing="1.2" fill="{t["muted"]}">{idx}</text>'
            f'<g fill="{t["ink"]}" shape-rendering="crispEdges">{glyph_svg}</g>'
            f'<text x="{px}" y="110" class="serif" font-size="17" font-weight="600" fill="{t["ink"]}">{escape(col["title"])}</text>'
            f'{lines_svg}'
            f'{"".join(tags_svg)}'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 248" width="880" height="248" '
        f'role="img" aria-label="Selected practice disciplines ({theme_name})">'
        f'<title>Selected Practice — Glitter Pixely</title>'
        f'<style>{COMMON_CSS}</style>'
        f'<rect x="0.5" y="0.5" width="879" height="247" rx="2" fill="{t["bg"]}" stroke="{t["rule"]}"/>'
        f'<line x1="0.5" y1="36.5" x2="879.5" y2="36.5" stroke="{t["rule"]}"/>'
        f'<line x1="293.5" y1="36.5" x2="293.5" y2="247.5" stroke="{t["rule"]}"/>'
        f'<line x1="586.5" y1="36.5" x2="586.5" y2="247.5" stroke="{t["rule"]}"/>'
        f'<text x="28" y="23" class="mono" font-size="10.5" letter-spacing="1.5" fill="{t["muted"]}">SELECTED PRACTICE</text>'
        f'<text x="852" y="23" text-anchor="end" class="mono" font-size="10.5" letter-spacing="1.4" fill="{t["muted"]}">DISCIPLINES 01 — 03</text>'
        f'{"".join(cols_svg)}'
        f'</svg>'
    )


def build_notes(theme_name: str, t: dict[str, str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 126" width="880" height="126" '
        f'role="img" aria-label="Studio ethos and colophon ({theme_name})">'
        f'<title>Studio Ethos &amp; Colophon — Glitter Pixely</title>'
        f'<style>{COMMON_CSS}</style>'
        f'<rect x="0.5" y="0.5" width="879" height="125" rx="2" fill="{t["bg"]}" stroke="{t["rule"]}"/>'
        f'<line x1="586.5" y1="0.5" x2="586.5" y2="125.5" stroke="{t["rule"]}"/>'
        f'<line x1="586.5" y1="42.5" x2="879.5" y2="42.5" stroke="{t["rule"]}"/>'
        f'<line x1="586.5" y1="84.5" x2="879.5" y2="84.5" stroke="{t["rule"]}"/>'
        # Left ethos
        f'<text x="28" y="30" class="mono" font-size="10" letter-spacing="1.5" fill="{t["muted"]}">STUDIO ETHOS</text>'
        f'<text x="28" y="63" class="serif" font-style="italic" font-size="16" fill="{t["ink"]}">“Connected momentum over fast montage. Flat editorial form</text>'
        f'<text x="28" y="87" class="serif" font-style="italic" font-size="16" fill="{t["ink"]}">over synthetic gloss — every cut, cue, and frame locked by hand.”</text>'
        # Right colophon ledger
        f'<text x="608" y="27" class="mono" font-size="10" letter-spacing="1.2" fill="{t["muted"]}">STUDIO</text>'
        f'<text x="852" y="27" text-anchor="end" class="sans" font-size="12" fill="{t["ink"]}">Glitter Pixely</text>'
        f'<text x="608" y="68" class="mono" font-size="10" letter-spacing="1.2" fill="{t["muted"]}">CHANNEL</text>'
        f'<text x="852" y="68" text-anchor="end" class="mono" font-size="11.5" fill="{t["ink"]}">x.com/GlitterPixely</text>'
        f'<text x="608" y="109" class="mono" font-size="10" letter-spacing="1.2" fill="{t["muted"]}">FORMAT</text>'
        f'<text x="852" y="109" text-anchor="end" class="sans" font-size="12" fill="{t["body"]}">Picture · Motion · Sound</text>'
        f'</svg>'
    )


def build_cta_x(theme_name: str, t: dict[str, str]) -> str:
    star = Grid().blit(STAR_MD, 0, 0).normalized()
    star_rects = merge_rects(star.on, star.w, star.h)
    star_svg = rect_elements(star_rects, 13, 11, 2)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 248 40" width="248" height="40" '
        f'role="img" aria-label="Follow @GlitterPixely on X ({theme_name})">'
        f'<title>Follow @GlitterPixely on X</title>'
        f'<style>{COMMON_CSS}</style>'
        f'<rect x="0.5" y="0.5" width="247" height="39" rx="2" fill="{t["btn_bg"]}" stroke="{t["btn_rule"]}"/>'
        f'<line x1="44.5" y1="0.5" x2="44.5" y2="39.5" stroke="{t["btn_rule"]}"/>'
        f'<g fill="{t["btn_fg"]}" shape-rendering="crispEdges">{star_svg}</g>'
        f'<text x="146" y="24" text-anchor="middle" class="mono" font-size="11" font-weight="600" '
        f'letter-spacing="1.3" fill="{t["btn_fg"]}">X · @GLITTERPIXELY <tspan class="sans" font-size="11">↗</tspan></text>'
        f'</svg>'
    )


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "hero": build_hero,
        "practice": build_practice,
        "notes": build_notes,
        "cta-x": build_cta_x,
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
