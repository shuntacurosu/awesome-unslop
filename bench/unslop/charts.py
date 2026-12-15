"""results/ の結果を SVG のグラフにする（追加のパッケージなし）。GitHub のライト・ダークそれぞれの版を作る。

色は dataviz スキルの既定の配色から取り、scripts/validate_palette.js で検査した（ライト・ダークとも全組み合わせで合格。
ライトの橙と水色は背景とのコントラストが 3:1 未満なので、棒の横に数字を直接書き、表も残す）。
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

THEMES = {
    "light": {
        "surface": "#ffffff", "text": "#191919", "muted": "#666666", "grid": "#e6e6e6",
        "none": "#9c9c9c", "verify": "#f47230", "scope": "#257de0", "ours": "#00b894",
    },
    "dark": {
        "surface": "#0d1117", "text": "#efefef", "muted": "#9c9c9c", "grid": "#30363d",
        "none": "#6e7681", "verify": "#e76624", "scope": "#338ced", "ours": "#00a888",
    },
}
GROUPS = [
    ("none", "No skill"),
    ("verify", "Verify before claiming"),
    ("scope", "Check where the search stops"),
    ("ours", "Our own notes"),
]
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


@dataclass
class Bar:
    label: str
    group: str
    hits: int
    n: int
    text: str  # 棒の先に書く数字

    @property
    def rate(self) -> float:
        return self.hits / self.n if self.n else 0.0


def wilson(hits: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """割合の 95% 区間（Wilson）。回数が少なくても 0〜1 の外に出ない。"""
    if n == 0:
        return 0.0, 0.0
    p = hits / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def _bar_path(x0: float, y: float, w: float, h: float, r: float = 4) -> str:
    """基準線の側は角、先端だけ丸い横棒。"""
    if w <= 0:
        return ""
    r = min(r, w, h / 2)
    x1 = x0 + w
    return (
        f"M{x0:.1f},{y:.1f} H{x1 - r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} "
        f"V{y + h - r:.1f} Q{x1:.1f},{y + h:.1f} {x1 - r:.1f},{y + h:.1f} H{x0:.1f} Z"
    )


def bar_chart(
    bars: list[Bar], *, title: str, subtitle: str, note: str, theme: str,
    x_max: float = 1.0, ticks: tuple[float, ...] = (0, 0.25, 0.5, 0.75, 1.0), show_ci: bool = True,
    legend: bool = True,
) -> str:
    t = THEMES[theme]
    width, left, right = 760, 250, 90
    plot_w = width - left - right
    top = 76 + (28 if legend else 0)
    row, thick = 30, 16
    note_lines = note.split("\n")
    height = top + row * len(bars) + 44 + 16 * len(note_lines)
    x = lambda v: left + plot_w * min(v, x_max) / x_max
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'font-family="{FONT}" role="img" aria-label="{escape(title)}">',
        f'<rect width="{width}" height="{height}" fill="{t["surface"]}"/>',
        f'<text x="20" y="30" font-size="17" font-weight="600" fill="{t["text"]}">{escape(title)}</text>',
        f'<text x="20" y="52" font-size="13" fill="{t["muted"]}">{escape(subtitle)}</text>',
    ]
    if legend:
        lx = 20
        used = {b.group for b in bars}
        for gid, gname in GROUPS:
            if gid not in used:
                continue
            out.append(f'<rect x="{lx}" y="{top - 33}" width="12" height="12" rx="3" fill="{t[gid]}"/>')
            out.append(f'<text x="{lx + 18}" y="{top - 23}" font-size="12.5" fill="{t["text"]}">{escape(gname)}</text>')
            lx += 18 + int(len(gname) * 6.4) + 22
    plot_bottom = top + row * len(bars)
    for v in ticks:
        gx = x(v)
        out.append(f'<line x1="{gx:.1f}" y1="{top - 6}" x2="{gx:.1f}" y2="{plot_bottom:.1f}" stroke="{t["grid"]}" stroke-width="1"/>')
        out.append(f'<text x="{gx:.1f}" y="{plot_bottom + 18:.1f}" font-size="12" fill="{t["muted"]}" text-anchor="middle">{v * 100:.0f}%</text>')
    for i, b in enumerate(bars):
        cy = top + row * i + row / 2
        out.append(
            f'<text x="{left - 12}" y="{cy + 4.5:.1f}" font-size="13" fill="{t["text"]}" text-anchor="end">{escape(b.label)}</text>'
        )
        tip = x(0)
        if b.rate > 0:
            out.append(f'<path d="{_bar_path(x(0), cy - thick / 2, x(b.rate) - x(0), thick)}" fill="{t[b.group]}"/>')
            tip = x(b.rate)
        end = tip
        if show_ci and b.n:
            lo, hi = wilson(b.hits, b.n)
            out.append(
                f'<line x1="{x(lo):.1f}" y1="{cy:.1f}" x2="{x(hi):.1f}" y2="{cy:.1f}" stroke="{t["muted"]}" stroke-width="1.5"/>'
                f'<line x1="{x(lo):.1f}" y1="{cy - 5:.1f}" x2="{x(lo):.1f}" y2="{cy + 5:.1f}" stroke="{t["muted"]}" stroke-width="1.5"/>'
                f'<line x1="{x(hi):.1f}" y1="{cy - 5:.1f}" x2="{x(hi):.1f}" y2="{cy + 5:.1f}" stroke="{t["muted"]}" stroke-width="1.5"/>'
            )
            end = max(end, x(hi))
        out.append(f'<text x="{end + 8:.1f}" y="{cy + 4.5:.1f}" font-size="13" fill="{t["text"]}">{escape(b.text)}</text>')
    for i, line in enumerate(note_lines):
        y = height - 14 - 16 * (len(note_lines) - 1 - i)
        out.append(f'<text x="20" y="{y}" font-size="11.5" fill="{t["muted"]}">{escape(line)}</text>')
    out.append("</svg>")
    return "\n".join(out)


# 割合の濃淡（青 1 色、dataviz の既定の連続配色）。ライトは薄い＝低い、ダークは暗い＝低い（どちらも低い値が背景に沈む）
RAMPS = {
    "blue": {
        "light": ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"],
        "dark": ["#0e3d7e", "#0f4a96", "#1757ac", "#2370cd", "#338ced", "#6aabf1", "#9dc8f7"],
    },
    # 「多いほど悪い」量に使う。青（多いほど良い）や、グループの色（橙・水色）と取り違えないよう無彩色にする
    "gray": {
        "light": ["#f2f2f2", "#dedede", "#c4c4c4", "#a8a8a8", "#8c8c8c", "#6e6e6e", "#505050"],
        "dark": ["#21262d", "#30363d", "#484f58", "#5f6670", "#7a828c", "#9aa1aa", "#bcc2c9"],
    },
}


def _luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


@dataclass
class Cell:
    hits: int
    n: int
    text: str
    value: float  # 色を決める値（0〜1 に割って使う）


def heatmap(
    rows: list[tuple[str, str]], cols: list[str], cells: dict[tuple[int, int], Cell], *,
    title: str, subtitle: str, note: str, theme: str, v_max: float = 1.0, ramp_name: str = "blue",
) -> str:
    """行（ラベルとグループ）× 列のマス目。マスの色は値の濃淡、中に数字を書く。データのないマスは「–」。"""
    t = THEMES[theme]
    ramp = RAMPS[ramp_name][theme]
    left, cw, ch, gap = 250, 104, 28, 2
    top = 92
    width = max(560, left + (cw + gap) * len(cols) + 20)
    note_lines = note.split("\n")
    height = top + (ch + gap) * len(rows) + 24 + 16 * len(note_lines)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'font-family="{FONT}" role="img" aria-label="{escape(title)}">',
        f'<rect width="{width}" height="{height}" fill="{t["surface"]}"/>',
        f'<text x="20" y="30" font-size="17" font-weight="600" fill="{t["text"]}">{escape(title)}</text>',
        f'<text x="20" y="52" font-size="13" fill="{t["muted"]}">{escape(subtitle)}</text>',
    ]
    for j, col in enumerate(cols):
        cx = left + (cw + gap) * j + cw / 2
        out.append(f'<text x="{cx:.1f}" y="{top - 10}" font-size="13" font-weight="600" fill="{t["text"]}" text-anchor="middle">{escape(col)}</text>')
    for i, (label, group) in enumerate(rows):
        y = top + (ch + gap) * i
        out.append(f'<rect x="{left - 24}" y="{y + ch / 2 - 5:.1f}" width="10" height="10" rx="2" fill="{t[group]}"/>')
        out.append(f'<text x="{left - 32}" y="{y + ch / 2 + 4.5:.1f}" font-size="13" fill="{t["text"]}" text-anchor="end">{escape(label)}</text>')
        for j in range(len(cols)):
            x0 = left + (cw + gap) * j
            c = cells.get((i, j))
            if c is None or c.n == 0:
                out.append(f'<rect x="{x0}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="none" stroke="{t["grid"]}" stroke-width="1"/>')
                out.append(f'<text x="{x0 + cw / 2:.1f}" y="{y + ch / 2 + 4.5:.1f}" font-size="13" fill="{t["muted"]}" text-anchor="middle">–</text>')
                continue
            step = ramp[min(len(ramp) - 1, int(min(c.value, v_max) / v_max * (len(ramp) - 1) + 0.5))]
            ink = "#ffffff" if _luminance(step) < 0.2 else "#191919"
            out.append(f'<rect x="{x0}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="{step}"/>')
            out.append(f'<text x="{x0 + cw / 2:.1f}" y="{y + ch / 2 + 4.5:.1f}" font-size="13" fill="{ink}" text-anchor="middle">{escape(c.text)}</text>')
    for k, line in enumerate(note_lines):
        y = height - 14 - 16 * (len(note_lines) - 1 - k)
        out.append(f'<text x="20" y="{y}" font-size="11.5" fill="{t["muted"]}">{escape(line)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def write_pair(directory: Path, name: str, kind: str = "bar", **kwargs) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    draw = heatmap if kind == "heatmap" else bar_chart
    for theme in THEMES:
        (directory / f"{name}-{theme}.svg").write_text(draw(theme=theme, **kwargs) + "\n", encoding="utf-8")


def picture(src_dir: str, name: str, alt: str) -> str:
    """GitHub の表示モードに合わせて切り替わる画像の Markdown（HTML）。"""
    return (
        f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{src_dir}/{name}-dark.svg">\n'
        f'  <img alt="{escape(alt)}" src="{src_dir}/{name}-light.svg">\n</picture>'
    )
