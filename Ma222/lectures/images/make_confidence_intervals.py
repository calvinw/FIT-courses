"""Draw the SVGs used in the Confidence Intervals for Proportions lecture.

Run from this folder: python3 make_confidence_intervals.py
"""
import math
import random

from make_normal import AXIS_Y, CENTER, COLOR, SHADE, area_left, normal_svg, px, write
from make_normal_table import table_svg

PHAT = "p&#770;"
ZSTAR = {80: 1.282, 90: 1.645, 95: 1.960, 99: 2.576, 99.9: 3.291}


def margin(count, n, level):
    """(p-hat, stdev, E) with E rounded to 3 places, as in the book."""
    ph = count / n
    sd = math.sqrt(ph * (1 - ph) / n)
    return ph, sd, round(ZSTAR[level] * sd, 3)


def fmt(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if v != 0 else "0"


def tag(parts, x, y, label, color):
    w = 13 * len(label.replace(PHAT, "p")) + 14
    parts.append(f'<rect x="{x - w / 2:.1f}" y="{y}" width="{w}" height="30" rx="5" fill="white" stroke="{color}" stroke-width="1.5"/>')
    parts.append(f'<text x="{x:.1f}" y="{y + 23}" font-size="22" font-weight="bold" text-anchor="middle" fill="{color}">{label}</text>')


def line_svg(ph, e, unknown=False, show_e=False, p=None, lo_v=None, hi_v=None, values=False):
    """A number line with the interval (p-hat - E, p-hat + E) as a shaded bar.

    unknown=True labels the ends "?" (before we compute them) with p-hat - E and p-hat + E under them;
    values=True adds each end's value after them (p-hat - E = 0.594).
    show_e=True marks each half of the bar with its length E.
    p puts a dashed red line at a claimed population proportion.
    lo_v, hi_v set the window of the axis (default p-hat +- 2.5 E, to tenths).
    """
    width, height = 900, 305 if unknown else 270
    left, right, axis_y = 60, 840, 185
    bar_y = axis_y - 60   # center of the interval bar, above the axis
    lo_v = lo_v if lo_v is not None else math.floor((ph - 2.5 * e) * 20) / 20
    hi_v = hi_v if hi_v is not None else math.ceil((ph + 2.5 * e) * 20) / 20

    def x(v):
        return left + (v - lo_v) / (hi_v - lo_v) * (right - left)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<line x1="{left - 20}" y1="{axis_y}" x2="{right + 20}" y2="{axis_y}" stroke="#333" stroke-width="2"/>',
    ]
    step = 0.05 if hi_v - lo_v <= 0.6 else 0.1
    k = math.ceil(lo_v / step - 1e-9)
    while k * step <= hi_v + 1e-9:
        v = k * step
        parts.append(f'<line x1="{x(v):.1f}" y1="{axis_y - 6}" x2="{x(v):.1f}" y2="{axis_y + 6}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{x(v):.1f}" y="{axis_y + 30}" font-size="20" text-anchor="middle" fill="{CENTER}">{v:.2f}</text>')
        k += 1
    a, b = ph - e, ph + e
    for v in (a, b):
        parts.append(f'<line x1="{x(v):.1f}" y1="{bar_y}" x2="{x(v):.1f}" y2="{axis_y}" stroke="{COLOR}" stroke-width="2" stroke-dasharray="5 4"/>')
    parts.append(f'<line x1="{x(ph):.1f}" y1="{bar_y}" x2="{x(ph):.1f}" y2="{axis_y}" stroke="{CENTER}" stroke-width="2" stroke-dasharray="5 4"/>')
    parts.append(f'<rect x="{x(a):.1f}" y="{bar_y - 18}" width="{x(b) - x(a):.1f}" height="36" fill="{SHADE}" stroke="#333" stroke-width="2"/>')
    if p is not None:
        parts.append(f'<line x1="{x(p):.1f}" y1="{bar_y - 40}" x2="{x(p):.1f}" y2="{axis_y}" stroke="{COLOR}" stroke-width="3" stroke-dasharray="8 5"/>')
        tag(parts, x(p), bar_y - 72, f"{round(p * 100)}%?", COLOR)
    parts.append(f'<circle cx="{x(ph):.1f}" cy="{bar_y}" r="7" fill="{CENTER}"/>')
    parts.append(f'<circle cx="{x(ph):.1f}" cy="{axis_y}" r="5" fill="{CENTER}"/>')
    if show_e:
        for s, t in ((a, ph), (ph, b)):
            mid = (x(s) + x(t)) / 2
            parts.append(f'<line x1="{x(s) + 4:.1f}" y1="{bar_y - 30}" x2="{x(t) - 4:.1f}" y2="{bar_y - 30}" stroke="#333" stroke-width="2"/>')
            parts.append(f'<text x="{mid:.1f}" y="{bar_y - 38}" font-size="22" font-weight="bold" text-anchor="middle" fill="#333">E</text>')
    else:
        tag(parts, x(ph), bar_y - 62, f"{PHAT} = {fmt(ph)}", CENTER)
    end = (lambda v: "?") if unknown else fmt
    tag(parts, x(a), axis_y + 42, end(a), COLOR)
    tag(parts, x(b), axis_y + 42, end(b), COLOR)
    if unknown:
        for v, text in ((a, f"{PHAT} &#8722; E"), (b, f"{PHAT} + E")):
            if values:
                text += f" = {fmt(v)}"
            parts.append(f'<text x="{x(v):.1f}" y="{axis_y + 100}" font-size="22" font-weight="bold" text-anchor="middle" fill="{COLOR}">{text}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def compare_svg(ph, rows):
    """Several intervals around the same p-hat, one per row: rows = ((label, E), ...)."""
    width, row_h = 900, 90
    height = 70 + row_h * len(rows)
    left, right = 200, 860
    lo_v, hi_v = 0.25, 0.55

    def x(v):
        return left + (v - lo_v) / (hi_v - lo_v) * (right - left)

    axis_y = height - 50
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<line x1="{left - 10}" y1="{axis_y}" x2="{right + 10}" y2="{axis_y}" stroke="#333" stroke-width="2"/>',
        f'<line x1="{x(ph):.1f}" y1="20" x2="{x(ph):.1f}" y2="{axis_y}" stroke="{CENTER}" stroke-width="2" stroke-dasharray="6 5"/>',
    ]
    for i in range(6):
        v = lo_v + 0.05 * i + 1e-9
        parts.append(f'<line x1="{x(v):.1f}" y1="{axis_y - 6}" x2="{x(v):.1f}" y2="{axis_y + 6}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{x(v):.1f}" y="{axis_y + 30}" font-size="20" text-anchor="middle" fill="{CENTER}">{v:.2f}</text>')
    for i, (label, e) in enumerate(rows):
        y = 40 + i * row_h
        parts.append(f'<text x="20" y="{y + 8}" font-size="24" font-weight="bold" fill="#333">{label}</text>')
        parts.append(f'<rect x="{x(ph - e):.1f}" y="{y - 14}" width="{x(ph + e) - x(ph - e):.1f}" height="28" fill="{SHADE}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<circle cx="{x(ph):.1f}" cy="{y}" r="6" fill="{CENTER}"/>')
        for v in (ph - e, ph + e):
            parts.append(f'<text x="{x(v):.1f}" y="{y + 40}" font-size="18" font-weight="bold" text-anchor="middle" fill="{COLOR}">{fmt(v)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


# Coke vs Pepsi again: p = 0.65, samples of n students, a 95% interval from each
P, N_MANY, COUNT_MANY = 0.65, 100, 20


def many_intervals(seed):
    rng = random.Random(seed)
    out = []
    for _ in range(COUNT_MANY):
        ph = sum(rng.random() < P for _ in range(N_MANY)) / N_MANY
        e = 1.96 * math.sqrt(ph * (1 - ph) / N_MANY)
        out.append((ph, e))
    return out


def many_svg(intervals):
    width, row_h = 900, 22
    top = 50
    height = top + row_h * len(intervals) + 60
    left, right = 60, 840
    lo_v, hi_v = 0.40, 0.90

    def x(v):
        return left + (v - lo_v) / (hi_v - lo_v) * (right - left)

    axis_y = top + row_h * len(intervals) + 10
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<line x1="{x(P):.1f}" y1="{top - 20}" x2="{x(P):.1f}" y2="{axis_y}" stroke="#333" stroke-width="3"/>',
        f'<text x="{x(P):.1f}" y="{top - 26}" font-size="22" font-weight="bold" text-anchor="middle" fill="#333">p = 0.65</text>',
        f'<line x1="{left - 10}" y1="{axis_y}" x2="{right + 10}" y2="{axis_y}" stroke="#333" stroke-width="2"/>',
    ]
    for i in range(6):
        v = lo_v + 0.1 * i
        parts.append(f'<line x1="{x(v):.1f}" y1="{axis_y - 6}" x2="{x(v):.1f}" y2="{axis_y + 6}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{x(v):.1f}" y="{axis_y + 30}" font-size="20" text-anchor="middle" fill="{CENTER}">{v:.2f}</text>')
    for i, (ph, e) in enumerate(intervals):
        y = top + i * row_h
        hit = ph - e <= P <= ph + e
        color = CENTER if hit else COLOR
        parts.append(f'<line x1="{x(ph - e):.1f}" y1="{y}" x2="{x(ph + e):.1f}" y2="{y}" stroke="{color}" stroke-width="{4 if hit else 5}"/>')
        parts.append(f'<circle cx="{x(ph):.1f}" cy="{y}" r="4" fill="{color}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def zstar_svg(level, z):
    """Standard normal curve with the middle level% shaded between -z* and z*."""
    svg = normal_svg(lo=-z, hi=z, ticks=(-z, z), named=True, labels=(f"-z* = -{z:g}", f"z* = {z:g}"))
    tail = (100 - level) / 200
    extra = (f'<text x="{px(0):.1f}" y="{AXIS_Y - 60}" font-size="30" font-weight="bold" text-anchor="middle" fill="#333">{level:g}%</text>'
             f'<text x="{px(-z) - 55:.1f}" y="{AXIS_Y - 25}" font-size="20" font-weight="bold" text-anchor="middle" fill="#333">{tail:g}</text>'
             f'<text x="{px(z) + 55:.1f}" y="{AXIS_Y - 25}" font-size="20" font-weight="bold" text-anchor="middle" fill="#333">{tail:g}</text>')
    return svg.replace("</svg>", extra + "</svg>")


# The worked examples: (name, count, n, level)
EXAMPLES = (
    ("ex1", 210, 250, 95),
    ("ex2", 50, 125, 90),
    ("ex3", 50, 125, 99),
    ("ex4", 78, 300, 90),
)

# Where We Are Going: (letter, count, n, level)
PROBLEMS = (
    ("A", 132, 200, 95),
    ("B", 45, 150, 90),
    ("C", 168, 240, 99),
    ("D", 36, 120, 95),
    ("E", 117, 180, 90),
)


if __name__ == "__main__":
    # The idea: p-hat = 0.41 and E = 0.03 (the book's Example 21-1)
    write("ci-idea.svg", line_svg(0.41, 0.03, unknown=True, show_e=True))
    write("ci-idea-answer.svg", line_svg(0.41, 0.03))

    # 20 intervals with 95% confidence: pick a seed where exactly one misses p
    for seed in range(1000):
        intervals = many_intervals(seed)
        if sum(not (ph - e <= P <= ph + e) for ph, e in intervals) == 1:
            break
    print(f"many intervals: seed {seed}")
    write("ci-many.svg", many_svg(intervals))

    # z* for 95%: the middle 95% has 0.025 in each tail, so left tail 0.975
    write("ci-zstar-95.svg", zstar_svg(95, 1.96))
    write("ci-zstar-90.svg", zstar_svg(90, 1.645))
    write("ci-zstar-99.svg", zstar_svg(99, 2.576))
    write("ztable-1.96-answer.svg", table_svg(("1.8", "1.9", "2.0"), "1.9", 6, show_answer=True))
    print(f"left of 1.96: {area_left(1.96):.4f}")

    for name, count, n, level in EXAMPLES + tuple((f"problem-{l}", c, n, lv) for l, c, n, lv in PROBLEMS):
        ph, sd, e = margin(count, n, level)
        print(f"{name}: phat {ph:.4f} n*phat {n * ph:g} n*(1-phat) {n * (1 - ph):g} "
              f"(1-phat)(phat)/n {(1 - ph) * ph / n:.7f} sqrt {sd:.7f} z* {ZSTAR[level]} E {e} "
              f"({ph - e:.3f}, {ph + e:.3f}) = ({round((ph - e) * 100)}%, {round((ph + e) * 100)}%)")
        write(f"ci-{name}.svg", line_svg(ph, e, unknown=True))
        if name.startswith("problem"):
            write(f"ci-{name}-values.svg", line_svg(ph, e, unknown=True, values=True))
        write(f"ci-{name}-answer.svg", line_svg(ph, e, p=0.40 if name == "ex4" else None,
                                                lo_v=0.15 if name == "ex4" else None, hi_v=0.45 if name == "ex4" else None))

    # 90% vs 99% for the same sample, 50 out of 125
    write("ci-compare-90-99.svg", compare_svg(0.4, (("90%", margin(50, 125, 90)[2]), ("99%", margin(50, 125, 99)[2]))))
