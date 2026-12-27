#!/usr/bin/env python3
"""Render the profile artwork.

Every number in the SVG comes from data/activity.txt (one "YYYY-MM-DD count"
line per day, pulled from the GitHub GraphQL contribution calendar). Nothing is
fetched at render time, so a rebuild is reproducible from the repo alone.

    uv run --no-project scripts/render.py
"""

from __future__ import annotations

import base64
import datetime as dt
import json
import pathlib
import sys
from xml.etree import ElementTree

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "activity.txt"
ASSETS = ROOT / "assets"
FONTS = pathlib.Path(__file__).resolve().parent / "fonts"

W = 1200

# --------------------------------------------------------------------------
# palette
# --------------------------------------------------------------------------

THEMES = {
    "light": {
        "paper": "#f5f1e6",
        "ink": "#17160d",
        "soft": "#6f6857",
        "faint": "#8b8474",
        "rule": "#ddd7c5",
        "accent": "#ff5100",
        "good": "#1f8a4c",
    },
    "dark": {
        "paper": "#0d0c0b",
        "ink": "#f2efe6",
        "soft": "#a9a395",
        "faint": "#85806f",
        "rule": "#35332c",
        "accent": "#ff6a2b",
        "good": "#4ec98a",
    },
}


def font_face(name: str, file: str, weight: str) -> str:
    raw = (FONTS / file).read_bytes()
    b64 = base64.b64encode(raw).decode()
    return (
        "@font-face{font-family:'%s';font-style:normal;font-weight:%s;"
        "src:url(data:font/woff2;base64,%s) format('woff2')}" % (name, weight, b64)
    )


FONT_CSS = "".join(
    [
        font_face("Anton", "Anton-400.woff2", "400"),
        font_face("DM Sans", "DMSans-400.woff2", "100 900"),
        font_face("JetBrains Mono", "JetBrainsMono-400.woff2", "100 800"),
    ]
)

ANTON_ONLY = font_face("Anton", "Anton-400.woff2", "400")
SYS_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------


def load() -> dict:
    days: dict[str, int] = {}
    for line in DATA.read_text().split("\n"):
        line = line.strip()
        if not line:
            continue
        d, n = line.split()
        days[d] = int(n)

    months: list[tuple[str, int]] = []
    cursor = dt.date(2022, 1, 1)
    end = max(dt.date.fromisoformat(d) for d in days)
    end = end.replace(day=1)
    while cursor <= end:
        key = cursor.strftime("%Y-%m")
        months.append(
            (key, sum(v for d, v in days.items() if d.startswith(key)))
        )
        cursor = (cursor.replace(day=28) + dt.timedelta(days=4)).replace(day=1)

    first = min(k for k, v in days.items() if v)
    last = max(k for k, v in days.items() if v)
    return {
        "months": months,
        "total": sum(days.values()),
        "active": sum(1 for v in days.values() if v),
        "repos": json.loads((ROOT / "data" / "profile.json").read_text())["public_repos"],
        "first": first,
        "last": last,
        "span": round((dt.date.fromisoformat(last)
                       - dt.date.fromisoformat(first)).days / 365.25),
        "n_months": len(months),
    }


# --------------------------------------------------------------------------
# svg helpers
# --------------------------------------------------------------------------


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(height: int, body: str, title: str, desc: str, css: str = FONT_CSS) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" role="img" aria-labelledby="t d">'
        f"<title id=\"t\">{esc(title)}</title><desc id=\"d\">{esc(desc)}</desc>"
        f"<style>{css}</style>"
        f"{body}</svg>"
    )


def text(x, y, s, size, fill, family="DM Sans", weight=400, anchor="start",
         spacing=0, opacity=None, extra=""):
    o = f' opacity="{opacity}"' if opacity is not None else ""
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"'
        f'{sp}{o}{extra}>{esc(s)}</text>'
    )


def mono(x, y, s, size, fill, anchor="start", spacing=1.6, weight=400, opacity=None):
    return text(x, y, s, size, fill, "JetBrains Mono", weight, anchor, spacing, opacity)


def rule(x1, y, x2, c, w=1, op=None):
    o = f' opacity="{op}"' if op else ""
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{c}" stroke-width="{w}"{o}/>'


def hairline(x1, y1, x2, y2, c, w=1, op=None, dash=None):
    o = f' opacity="{op}"' if op else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{c}" stroke-width="{w}"{o}{d}/>'
    )


def paper_noise(c: dict, height: int) -> str:
    """A barely-there grain so the background reads as stock, not a flat fill."""
    return (
        f'<filter id="grain" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" '
        f'stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/>'
        f"</filter>"
        f'<rect width="{W}" height="{height}" filter="url(#grain)" '
        f'opacity="0.028"/>'
    )


# --------------------------------------------------------------------------
# cover
# --------------------------------------------------------------------------


# record: 60 months of commits as a mirrored waveform
# --------------------------------------------------------------------------


def smooth(points: list[tuple[float, float]], tension: float = 0.42) -> str:
    if len(points) < 2:
        return ""
    p = points
    d = [f"M{p[0][0]:.1f},{p[0][1]:.1f}"]
    for i in range(len(p) - 1):
        p0 = p[i - 1] if i > 0 else p[i]
        p1, p2 = p[i], p[i + 1]
        p3 = p[i + 2] if i + 2 < len(p) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6 * tension * 2,
              p1[1] + (p2[1] - p0[1]) / 6 * tension * 2)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6 * tension * 2,
              p2[1] - (p3[1] - p1[1]) / 6 * tension * 2)
        d.append(f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d)


MILESTONES = [
    ("2023-06", "PREPZONE"),
    ("2025-02", "MEOWFI"),
    ("2026-08", "SHOTRUNNER"),
]


def record(c: dict, d: dict, theme: str) -> tuple[str, str]:
    H = 420
    M = 56
    plot_top = 152
    axis = 262
    amp = 100
    peak = max(v for _, v in d["months"])
    unit = amp / max(peak, 1)
    n = len(d["months"])
    step = (W - 2 * M) / n
    bw = step * 0.46

    b: list[str] = []
    b.append(f'<rect width="{W}" height="{H}" fill="{c["paper"]}"/>')
    b.append(paper_noise(c, H))

    # --- header -----------------------------------------------------------
    b.append(f'<rect x="{M}" y="38" width="10" height="10" fill="{c["accent"]}"/>')
    b.append(mono(M + 19, 48, f"FIG. 01 \u00b7 THE RECORD \u00b7 "
                  f"{d['n_months']} MONTHS, ONE BAR EACH", 12.5, c["soft"],
                  spacing=2.6))
    b.append(text(W - M, 56, f"{d['total']:,}", 36, c["ink"], "Anton", 400, "end", 0.4))
    b.append(mono(W - M, 71, "CONTRIBUTIONS SINCE "
                  + d["first"][:7].replace("-", "/"), 11.5, c["soft"],
                  anchor="end", spacing=2.4))
    b.append(rule(M, 86, W - M, c["rule"], 1))

    b.append(text(M, 120, "One bar per month since the first commit. "
                          "The quiet stretches are real too.", 19, c["soft"]))

    # --- year ticks --------------------------------------------------------
    for i, (key, _) in enumerate(d["months"]):
        if key.endswith("-01") and key != d["months"][0][0]:
            x = M + i * step
            b.append(hairline(x, plot_top - 6, x, axis + amp + 18, c["rule"], 1, 0.7))
            b.append(mono(x + 4, axis + amp + 38, key[:4], 13, c["soft"], spacing=1.8))
    b.append(mono(M + 2, axis + amp + 38, d["months"][0][0][:4], 13, c["soft"],
                  spacing=1.8))

    # --- bars and envelope --------------------------------------------------
    pts_top = []
    for i, (key, v) in enumerate(d["months"]):
        cx = M + i * step + step / 2
        h = max(v * unit, 1.5)
        b.append(
            f'<rect x="{cx - bw / 2:.1f}" y="{axis - h:.1f}" width="{bw:.1f}" '
            f'height="{h:.1f}" rx="{bw / 2:.1f}" fill="{c["ink"]}" opacity="0.16"/>'
        )
        pts_top.append((cx, axis - h))

    top_d = smooth(pts_top)
    ribbon = top_d + f" L{pts_top[-1][0]:.1f},{axis} L{pts_top[0][0]:.1f},{axis} Z"
    b.append(f'<path d="{ribbon}" fill="{c["accent"]}" opacity="0.065"/>')
    b.append(f'<path d="{top_d}" fill="none" stroke="{c["accent"]}" '
             f'stroke-width="1.9" stroke-linecap="round" opacity="0.95"/>')
    b.append(rule(M, axis, W - M, c["faint"], 1, 0.4))

    # --- milestone ledger ----------------------------------------------------
    index = {k: i for i, (k, _) in enumerate(d["months"])}
    for date, name in MILESTONES:
        if date not in index:
            continue
        cx = M + index[date] * step + step / 2
        b.append(hairline(cx, axis + 3, cx, 318, c["accent"], 1, 0.45, "1 4"))
        b.append(f'<rect x="{cx - 2.5:.1f}" y="{axis - 2.5:.1f}" width="5" '
                 f'height="5" fill="{c["accent"]}"/>')
        b.append(mono(cx, 334, name, 12, c["ink"], anchor="middle", spacing=1.8))
        b.append(mono(cx, 346,
                      dt.datetime.strptime(date, "%Y-%m").strftime("%b %Y").upper(),
                      12, c["faint"], anchor="middle", spacing=1.8))

    # --- peak callout ---------------------------------------------------------
    pi = max(range(n), key=lambda i: d["months"][i][1])
    px, py = pts_top[pi]
    key, val = d["months"][pi]
    month = dt.datetime.strptime(key, "%Y-%m").strftime("%b %Y").upper()
    b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{c["accent"]}"/>')
    b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="none" '
             f'stroke="{c["accent"]}" stroke-width="1" opacity="0.28"/>')
    b.append(hairline(px + 7, py + 6, px + 26, py + 16, c["accent"], 1, 0.5, "2 3"))
    b.append(mono(px + 32, py + 16, "PEAK", 11.5, c["accent"], spacing=2.2))
    b.append(mono(px + 32, py + 34, f"{val} \u00b7 {month}", 12, c["ink"], spacing=1.2))

    # --- closing dot ------------------------------------------------------------
    lx, ly = pts_top[-1]
    b.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="{c["ink"]}"/>')
    b.append(mono(lx, ly + 24, "NOW", 12, c["ink"], anchor="end", spacing=2.0))

    return (
        f"record-{theme}.svg",
        svg(H, "".join(b),
            "The record: contributions as a waveform",
            f"Monthly commit waveform from {d['first']} to {d['last']}, with "
            f"{len(MILESTONES)} milestones marked. {d['total']} contributions over "
            f"{d['active']} active days; peak month {key} with {val}."),
    )




# --------------------------------------------------------------------------
# work + bench, field notes: full plates, so the body speaks the cover's language
# --------------------------------------------------------------------------

WORK = [
    ("2025", "MeowFi",
     "Vault, pool and bribe surfaces for a live DeFi app on Monad.",
     "case study"),
    ("2023", "PrepZone",
     "Exam-aware papers and +4/\u22121 scoring. 175 commits, real students.",
     "prepzone.haroonsaifi.dev"),
    ("2025", "ReqQuest",
     "REST, GraphQL, WebSocket and SSE in one typed workbench.",
     "reqquest.haroonsaifi.dev"),
    ("2026", "ContextLens",
     "Every prompt run three ways, then grounded sentence by sentence.",
     "context-lens.haroonsaifi.dev"),
    ("2026", "ShotRunner",
     "Ten stages from topic to video. 75 videos across 13 niches.",
     "shotrunner.haroonsaifi.dev"),
]

NOTES = [
    ("2026-05", "Stop suffocating your AI agents: the context overload trap"),
    ("2026-05", "I wrote code by hand. Then AI got too good to ignore."),
    ("2026-01", "How I learned coding: from an Android phone to an internship"),
    ("2025-07", "Cursor is cool, but I\u2019m sticking with Neovim"),
]

BENCH = [
    ("language", "TypeScript \u00b7 Python \u00b7 Go \u00b7 Rust \u00b7 Solidity",
     "data", "Postgres \u00b7 MongoDB \u00b7 Redis \u00b7 Convex"),
    ("surface", "React \u00b7 Angular \u00b7 SvelteKit \u00b7 Astro",
     "chain", "Viem \u00b7 Wagmi \u00b7 Ethers \u00b7 Balancer V3"),
    ("server", "Node \u00b7 tRPC \u00b7 FastAPI \u00b7 Django \u00b7 Hono",
     "machine", "Arch Linux \u00b7 Neovim \u00b7 Docker \u00b7 Nginx"),
]


def plate_header(c: dict, idx: str, title: str, sub: str) -> list[str]:
    M = 56
    return [
        mono(M, 60, idx, 13, c["accent"], spacing=2.4),
        text(M + 46, 70, title, 56, c["ink"], "Anton", 400, "start", 1.0),
        mono(W - M, 58, sub, 11.5, c["soft"], anchor="end", spacing=2.4),
        rule(M, 86, W - M, c["rule"], 1),
    ]


def work_plate(c: dict, d: dict, theme: str) -> tuple[str, str]:
    H = 806
    M = 56
    M_ = M
    b: list[str] = [f'<rect width="{W}" height="{H}" fill="{c["paper"]}"/>',
                    paper_noise(c, H)]
    b += plate_header(c, "01", "WORK", "FIVE SYSTEMS \u00b7 FIVE DOMAINS")

    top, pitch = 132, 98
    for i, (year, name, blurb, host) in enumerate(WORK):
        y = top + i * pitch
        if i:
            b.append(rule(M_, y - 20, W - M_, c["rule"], 1, 0.8))
        b.append(mono(M_, y + 24, year, 12.5, c["faint"], spacing=1.6))
        b.append(text(M_ + 78, y + 30, name, 36, c["ink"], "Anton", 400,
                      "start", 0.4))
        b.append(text(M_ + 342, y + 26, blurb, 16, c["soft"]))
        b.append(mono(W - M_, y + 26, host, 12, c["faint"], anchor="end",
                      spacing=0.8))

    bench_y = top + len(WORK) * pitch + 8
    b.append(rule(M_, bench_y, W - M_, c["rule"], 1))
    b.append(mono(M_, bench_y + 34, "BENCH", 12.5, c["faint"], spacing=2.6))
    col2 = M_ + 620
    for i, (k1, v1, k2, v2) in enumerate(BENCH):
        y = bench_y + 34 + i * 27
        b.append(mono(M_ + 94, y, k1, 12, c["faint"], spacing=1.0))
        b.append(mono(M_ + 194, y, v1, 12.5, c["soft"], spacing=0.4))
        b.append(mono(col2, y, k2, 12, c["faint"], spacing=1.0))
        b.append(mono(col2 + 96, y, v2, 12.5, c["soft"], spacing=0.4))

    return (
        f"work-{theme}.svg",
        svg(H, "".join(b),
            "Work and bench",
            "Five systems: MeowFi, PrepZone, ReqQuest, ContextLens, ShotRunner, "
            "with the languages, surfaces, servers, data, chain and machine "
            "tooling they are built with."),
    )


def notes_plate(c: dict, d: dict, theme: str) -> tuple[str, str]:
    H = 532
    M = 56
    b: list[str] = [f'<rect width="{W}" height="{H}" fill="{c["paper"]}"/>',
                    paper_noise(c, H)]
    b += plate_header(c, "02", "FIELD NOTES", "WRITING, 2022\u20142026")

    top, pitch = 138, 84
    for i, (date, title) in enumerate(NOTES):
        y = top + i * pitch
        if i:
            b.append(rule(M, y - 20, W - M, c["rule"], 1, 0.8))
        b.append(mono(M, y + 24, date, 12.5, c["faint"], spacing=1.6))
        b.append(text(M + 120, y + 28, title, 23, c["ink"]))

    b.append(rule(M, 452, W - M, c["rule"], 1))
    b.append(mono(M, 484, "COVER: A CYCLES RENDER, PRESSED FROM 60 MONTHS OF DATA.",
                  12, c["faint"], spacing=1.4))
    b.append(mono(M, 508, "CHART + PLATES: SVG BY SCRIPTS/RENDER.PY. SET IN ANTON, "
                          "DM SANS AND JETBRAINS MONO. NO WIDGETS.",
                  12, c["faint"], spacing=1.4))

    return (
        f"notes-{theme}.svg",
        svg(H, "".join(b), "Field notes and colophon",
            "Four posts: the AI context overload trap, writing code by hand "
            "then with AI, learning to code on an Android phone, and Neovim. "
            "Set in Anton, DM Sans and JetBrains Mono; no badges or widgets."),
    )


# --------------------------------------------------------------------------


def main() -> int:
    d = load()
    ASSETS.mkdir(exist_ok=True)
    for key, c in THEMES.items():
        for fn in (record,):
            name, out = fn(c, d, key)
            ElementTree.fromstring(out)  # Reject invalid SVG before replacing an asset.
            (ASSETS / name).write_text(out, encoding="utf-8")
            print(f"{name:18s} {len(out) / 1024:7.1f} KB")
        for fn in (work_plate, notes_plate):
            name, out = fn(c, d, key)
            ElementTree.fromstring(out)  # Reject invalid SVG before replacing an asset.
            (ASSETS / name).write_text(out, encoding="utf-8")
            print(f"{name:18s} {len(out) / 1024:7.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
