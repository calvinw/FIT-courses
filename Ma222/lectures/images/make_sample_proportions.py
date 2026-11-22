"""Draw the SVGs used in the Sampling Distribution of Sample Proportions lecture.

Run from this folder: python3 make_sample_proportions.py
"""
import math
import random
import re
from collections import Counter

from make_normal import CENTER, COLOR, SHADE, area_left, normal_svg, write
from make_normal_table import table_svg

PHAT = "p&#770;"

N = 25   # students in each Coke vs Pepsi sample
P = 0.65


def simulate(count, seed=222):
    """Sample proportions from count samples of N students, rounded to 2 places."""
    rng = random.Random(seed)
    return [round(sum(rng.random() < P for _ in range(N)) / N, 2) for _ in range(count)]


VALUES = simulate(300)
FIRST_50 = VALUES[:50]


def phat_svg(p, n, **kw):
    """A p-hat curve: an x-curve whose axis and tags say p-hat, labels rounded to 3 places."""
    sigma = math.sqrt(p * (1 - p) / n)
    svg = normal_svg(mu=p, sigma=sigma, **kw)
    svg = svg.replace(f'fill="{CENTER}">x</text>', f'fill="{CENTER}">{PHAT}</text>')
    svg = svg.replace(">x = ", f">{PHAT} = ")
    # Axis labels at each standard deviation: 3 places, dropping a final 0
    # (0.670 -> 0.67), and the center one says p = ...
    def label(m):
        v = float(m.group(2))
        if abs(v - p) < 1e-9:
            return f'{m.group(1)[:-1]} font-weight="bold">p = {v:g}{m.group(3)}'
        text = f"{v:.3f}"
        return f"{m.group(1)}{text[:-1] if text.endswith('0') else text}{m.group(3)}"
    svg = re.sub(r'(font-size="20" text-anchor="middle" fill="' + CENTER + r'">)([0-9.]+)(</text>)', label, svg)
    return svg


def tag_width(label):
    return 13 * len(label) + 14


def flow_svg(highlight=None):
    """Population p = 0.65 with arrows down to samples of N students and their p-hats.

    highlight=1, 2 or 3 shades that sample's box.
    """
    width, height = 900, 300
    samples = tuple((f"Sample {i + 1}", f"{round(v * N)}/{N} = {round(v * 100)}%") for i, v in enumerate(FIRST_50[:3])) + (("...", "..."),)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
        '<path d="M0 0 L10 5 L0 10 Z" fill="#333"/></marker></defs>',
        f'<rect x="300" y="10" width="300" height="70" rx="10" fill="{SHADE}" stroke="#333" stroke-width="2"/>',
        '<text x="450" y="40" font-size="22" font-weight="bold" text-anchor="middle" fill="#333">Population</text>',
        f'<text x="450" y="68" font-size="22" text-anchor="middle" fill="{COLOR}">p = 0.65</text>',
    ]
    box_w, gap = 200, 20
    left = (width - 4 * box_w - 3 * gap) / 2
    for i, (name, value) in enumerate(samples):
        x = left + i * (box_w + gap)
        cx = x + box_w / 2
        parts.append(f'<line x1="450" y1="80" x2="{cx:.1f}" y2="168" stroke="#333" stroke-width="2" marker-end="url(#a)"/>')
        if name == "...":
            parts.append(f'<text x="{cx:.1f}" y="215" font-size="30" font-weight="bold" text-anchor="middle" fill="#333">and so on</text>')
            continue
        lit = highlight == i + 1
        parts.append(f'<rect x="{x:.1f}" y="170" width="{box_w}" height="110" rx="10" fill="{"#f3d9a4" if lit else "white"}" '
                     f'stroke="{COLOR if lit else "#333"}" stroke-width="{4 if lit else 2}"/>')
        parts.append(f'<text x="{cx:.1f}" y="202" font-size="22" font-weight="bold" text-anchor="middle" fill="#333">{name}</text>')
        parts.append(f'<text x="{cx:.1f}" y="232" font-size="20" text-anchor="middle" fill="#333">{value.split("/")[0]} out of {N}</text>')
        parts.append(f'<text x="{cx:.1f}" y="264" font-size="20" font-weight="bold" text-anchor="middle" fill="{CENTER}">{PHAT} = {value}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def histogram_svg(values, curve=None):
    """Histogram with one bar for each possible value k/N, optionally with a normal curve (p, sd) on top."""
    width, height = 900, 380
    margin, axis_y, top = 60, 320, 30
    bin_w = 1 / N
    k_lo, k_hi = math.floor(0.3 * N), N   # bars from about 0.30 up to N/N
    lo, hi = (k_lo - 0.5) * bin_w, (k_hi + 0.5) * bin_w
    nbins = k_hi - k_lo + 1
    counts = Counter(round(v * N) - k_lo for v in values)
    tallest = max(counts.values())

    def px(v):
        return margin + (v - lo) / (hi - lo) * (width - 2 * margin)

    def py(c):
        return axis_y - c / tallest * (axis_y - top)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
    ]
    for b in range(nbins):
        c = counts.get(b, 0)
        if c:
            x0, x1 = px(lo + b * bin_w), px(lo + (b + 1) * bin_w)
            parts.append(f'<rect x="{x0:.1f}" y="{py(c):.1f}" width="{x1 - x0:.1f}" height="{axis_y - py(c):.1f}" '
                         f'fill="{SHADE}" stroke="#333" stroke-width="1.5"/>')
    if curve:
        p, sd = curve
        # Scale the density to counts: count per bin = N * bin_w * density
        pts = []
        for i in range(201):
            v = lo + (hi - lo) * i / 200
            d = math.exp(-((v - p) / sd) ** 2 / 2) / (sd * math.sqrt(2 * math.pi))
            pts.append(f"{px(v):.1f},{py(len(values) * bin_w * d):.1f}")
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{COLOR}" stroke-width="3"/>')
    parts.append(f'<line x1="{margin - 10}" y1="{axis_y}" x2="{width - margin + 10}" y2="{axis_y}" stroke="#333" stroke-width="2"/>')
    for i in range(3, 11):
        v = i / 10
        parts.append(f'<line x1="{px(v):.1f}" y1="{axis_y}" x2="{px(v):.1f}" y2="{axis_y + 6}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{px(v):.1f}" y="{axis_y + 30}" font-size="20" text-anchor="middle" fill="{CENTER}">{v:.2f}</text>')
    parts.append(f'<text x="{width - 25}" y="{axis_y + 30}" font-size="22" font-style="italic" fill="{CENTER}">{PHAT}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    write("phat-flow.svg", flow_svg())
    for i in (1, 2, 3):
        write(f"phat-flow-{i}.svg", flow_svg(highlight=i))

    # 300 sample proportions from samples of N students with p = 0.65
    values = VALUES
    sd = math.sqrt(P * (1 - P) / N)
    print("first 50:", " ".join(f"{v:.2f}" for v in FIRST_50))
    write("phat-hist-50.svg", histogram_svg(FIRST_50))
    write("phat-hist-300.svg", histogram_svg(values))
    write("phat-hist-300-curve.svg", histogram_svg(values, curve=(0.65, sd)))
    print(f"300 samples: mean {sum(values) / 300:.4f}, sd {math.sqrt(sum((v - sum(values) / 300) ** 2 for v in values) / 299):.4f}, CLT sd {sd:.4f}")

    # The general picture: centered at p with standard deviation sqrt(p(1-p)/n)
    write("phat-curve-65.svg", phat_svg(P, N))

    # Example 1: Coke vs Pepsi, p = 0.65, n = 25, p-hat = 13/25 = 0.52, left tail
    write("phat-left-0.52.svg", phat_svg(P, N, hi=0.52, ticks=(0.52,)))
    write("normal-left--1.36.svg", normal_svg(hi=-1.36, ticks=(-1.36,), named=True))
    write("ztable--1.36-answer.svg", table_svg(("-1.4", "-1.3", "-1.2"), "-1.3", 6, show_answer=True))
    print(f"Example 1: z = {(0.52 - P) / math.sqrt(P * (1 - P) / N):.4f}, area {area_left(-1.36):.4f}")

    # Example 2: loyalty cards, p = 0.70, n = 40, p-hat = 0.60, left tail
    write("phat-left-0.6.svg", phat_svg(0.70, 40, hi=0.60, ticks=(0.60,), labels=("x = 0.60",)))
    write("normal-left--1.38.svg", normal_svg(hi=-1.38, ticks=(-1.38,), named=True))
    write("ztable--1.38-answer.svg", table_svg(("-1.4", "-1.3", "-1.2"), "-1.3", 8, show_answer=True))
    print(f"Example 2: z = {(0.60 - 0.70) / math.sqrt(0.70 * 0.30 / 40):.4f}, area {area_left(-1.38):.4f}")


# Where We Are Going: Problems A-E, (letter, p, n, p-hat, tail)
PROBLEMS = (
    ("A", 0.58, 30, 0.45, "left"),
    ("B", 0.40, 50, 0.30, "left"),
    ("C", 0.82, 60, 0.88, "right"),
    ("D", 0.25, 80, 0.30, "right"),
    ("E", 0.55, 36, 0.45, "left"),
)

if __name__ == "__main__":
    for letter, p, n, ph, tail in PROBLEMS:
        shade = {"hi": ph} if tail == "left" else {"lo": ph}
        write(f"phat-problem-{letter}.svg", phat_svg(p, n, ticks=(ph,), labels=(f"x = {round(ph * 100)}%",), **shade))
