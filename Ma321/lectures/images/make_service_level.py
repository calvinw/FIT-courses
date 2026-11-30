"""Draw the SVGs for the Service Level and Safety Stock lecture.

Run from this folder: python3 make_service_level.py
Uses the normal-curve helpers from the Ma222 lecture images.
"""
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Ma222", "lectures", "images"))
from make_normal import AXIS_Y, CENTER, COLOR, SHADE, area_left, normal_svg, px, write  # noqa: E402

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"] * 2
DEMAND = [57, 52, 89, 67, 76, 41, 64, 70, 82, 68, 102, 54, 111, 97, 72, 70, 73, 79, 88, 64, 98, 90, 81, 75]
MU, SIGMA, Q = 76, 16, 95


def bars_svg(q=None):
    """The 24 months of demand as bars, with the stocking level q as a line and months over it in red."""
    width, height = 900, 380
    left, right, axis_y, top = 60, 880, 320, 30
    hi = 120
    bw = (right - left) / len(DEMAND)

    def y(v):
        return axis_y - v / hi * (axis_y - top)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
    ]
    for v in range(0, hi + 1, 20):
        parts.append(f'<line x1="{left - 6}" y1="{y(v):.1f}" x2="{left}" y2="{y(v):.1f}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{left - 10}" y="{y(v) + 6:.1f}" font-size="18" text-anchor="end" fill="#333">{v}</text>')
    for i, (m, d) in enumerate(zip(MONTHS, DEMAND)):
        x = left + i * bw
        over = q is not None and d > q
        parts.append(f'<rect x="{x + 3:.1f}" y="{y(d):.1f}" width="{bw - 6:.1f}" height="{axis_y - y(d):.1f}" '
                     f'fill="{"#e8a0a4" if over else SHADE}" stroke="{COLOR if over else "#333"}" stroke-width="{2.5 if over else 1.5}"/>')
        parts.append(f'<text x="{x + bw / 2:.1f}" y="{axis_y + 22}" font-size="14" text-anchor="middle" fill="#333">{m}</text>')
        if over:
            parts.append(f'<text x="{x + bw / 2:.1f}" y="{y(d) - 8:.1f}" font-size="16" font-weight="bold" text-anchor="middle" fill="{COLOR}">{d}</text>')
    parts.append(f'<line x1="{left}" y1="{axis_y}" x2="{right}" y2="{axis_y}" stroke="#333" stroke-width="2"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{axis_y}" stroke="#333" stroke-width="2"/>')
    parts.append(f'<text x="{left + 6 * bw:.1f}" y="{axis_y + 50}" font-size="18" text-anchor="middle" fill="#333">Year 1</text>')
    parts.append(f'<text x="{left + 18 * bw:.1f}" y="{axis_y + 50}" font-size="18" text-anchor="middle" fill="#333">Year 2</text>')
    if q is not None:
        parts.append(f'<line x1="{left}" y1="{y(q):.1f}" x2="{right}" y2="{y(q):.1f}" stroke="{CENTER}" stroke-width="3" stroke-dasharray="10 6"/>')
        parts.append(f'<rect x="{left + 8}" y="{y(q) - 38:.1f}" width="110" height="30" rx="5" fill="white" stroke="{CENTER}" stroke-width="1.5"/>')
        parts.append(f'<text x="{left + 63}" y="{y(q) - 16:.1f}" font-size="20" font-weight="bold" text-anchor="middle" fill="{CENTER}">Q = {q}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def hist_svg():
    """Histogram of the 24 demands in bins of 10, with the normal curve (MU, SIGMA) on top."""
    width, height = 900, 370
    left, right, axis_y, top = 60, 860, 300, 30
    lo, hi, bw = 20, 140, 10
    counts = Counter((d // bw) * bw for d in DEMAND)
    tallest = 8

    def x(v):
        return left + (v - lo) / (hi - lo) * (right - left)

    def y(c):
        return axis_y - c / tallest * (axis_y - top)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
    ]
    for b, c in counts.items():
        parts.append(f'<rect x="{x(b):.1f}" y="{y(c):.1f}" width="{x(b + bw) - x(b):.1f}" height="{axis_y - y(c):.1f}" fill="{SHADE}" stroke="#333" stroke-width="1.5"/>')
        parts.append(f'<text x="{(x(b) + x(b + bw)) / 2:.1f}" y="{y(c) - 6:.1f}" font-size="16" text-anchor="middle" fill="#333">{c}</text>')
    pts = []
    for i in range(241):
        v = lo + (hi - lo) * i / 240
        dens = math.exp(-((v - MU) / SIGMA) ** 2 / 2) / (SIGMA * math.sqrt(2 * math.pi))
        pts.append(f"{x(v):.1f},{y(len(DEMAND) * bw * dens):.1f}")
    parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{COLOR}" stroke-width="3"/>')
    parts.append(f'<line x1="{left}" y1="{axis_y}" x2="{right}" y2="{axis_y}" stroke="#333" stroke-width="2"/>')
    for v in range(lo, hi + 1, 20):
        parts.append(f'<line x1="{x(v):.1f}" y1="{axis_y}" x2="{x(v):.1f}" y2="{axis_y + 6}" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{x(v):.1f}" y="{axis_y + 28}" font-size="18" text-anchor="middle" fill="{CENTER}">{v}</text>')
    parts.append(f'<text x="{(left + right) / 2}" y="{axis_y + 54}" font-size="20" text-anchor="middle" fill="#333">monthly demand</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def curve(mu, sigma, q, label=None, tail="left", area=None, safety=False):
    """Demand curve shaded left (service level) or right (lost sales) of q.

    area writes that text in the shaded part. safety marks the safety stock from mu to q.
    """
    shade = {"hi": q} if tail == "left" else {"lo": q}
    svg = normal_svg(mu=mu, sigma=sigma, ticks=(q,), labels=(label or f"Q = {q:g}",), **shade)
    zq = (q - mu) / sigma
    extra = ""
    if area:
        ax = px(min(zq, 0) - 0.9) if tail == "left" else px(zq + 1.1)
        ay = AXIS_Y - 55 if tail == "left" else AXIS_Y - 75
        extra += f'<text x="{ax:.1f}" y="{ay}" font-size="28" font-weight="bold" text-anchor="middle" fill="#333">{area}</text>'
    if safety:
        y = AXIS_Y - 80
        extra += (f'<line x1="{px(0):.1f}" y1="{y}" x2="{px(zq):.1f}" y2="{y}" stroke="{COLOR}" stroke-width="3"/>'
                  f'<line x1="{px(0):.1f}" y1="{y - 10}" x2="{px(0):.1f}" y2="{y + 10}" stroke="{COLOR}" stroke-width="3"/>'
                  f'<line x1="{px(zq):.1f}" y1="{y - 10}" x2="{px(zq):.1f}" y2="{y + 10}" stroke="{COLOR}" stroke-width="3"/>'
                  f'<text x="{(px(0) + px(zq)) / 2:.1f}" y="{y - 14}" font-size="22" font-weight="bold" text-anchor="middle" fill="{COLOR}">safety stock</text>')
    return svg.replace("</svg>", extra + "</svg>")


def pointer(svg, text, to_z, to_y, side="left"):
    """Add a caption at the top left (or right) with an arrow down to (z, y) on the curve picture."""
    tx, ty = (20, -24) if side == "left" else (880, -24)
    anchor, sx = ("start", tx + 120) if side == "left" else ("end", tx - 120)
    # Extra room above the curve for the caption
    svg = svg.replace('viewBox="0 0 900 340" width="900" height="340"', 'viewBox="0 -64 900 404" width="900" height="404"', 1)
    svg = svg.replace('<rect width="900" height="340" fill="white"/>', '<rect y="-64" width="900" height="404" fill="white"/>', 1)
    extra = ('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
             f'<path d="M0 0 L10 5 L0 10 Z" fill="{COLOR}"/></marker></defs>'
             f'<text x="{tx}" y="{ty}" font-size="34" font-weight="bold" text-anchor="{anchor}" fill="{COLOR}">{text}</text>'
             f'<line x1="{sx}" y1="{ty + 10}" x2="{px(to_z):.1f}" y2="{to_y}" stroke="{COLOR}" stroke-width="3" marker-end="url(#arr)"/>')
    return svg.replace("</svg>", extra + "</svg>")


def zcurve(z, area):
    svg = normal_svg(hi=z, ticks=(z,), named=True)
    extra = f'<text x="{px(min(z, 0) - 0.9):.1f}" y="{AXIS_Y - 55}" font-size="28" font-weight="bold" text-anchor="middle" fill="#333">{area}</text>'
    return svg.replace("</svg>", extra + "</svg>")


if __name__ == "__main__":
    write("sl-demand-bars.svg", bars_svg())
    write("sl-demand-bars-95.svg", bars_svg(Q))
    write("sl-demand-hist.svg", hist_svg())

    # Predicted service level for Q = 95 with demand N(76, 16)
    z = round((Q - MU) / SIGMA, 2)
    write("sl-curve-95.svg", pointer(curve(MU, SIGMA, Q), "Predicted service level is a left tail area", -0.6, AXIS_Y - 70))
    write("sl-curve-95-left.svg", curve(MU, SIGMA, Q, area=f"{area_left(z):.0%}"))
    write("sl-curve-95-right.svg", pointer(curve(MU, SIGMA, Q, tail="right", area=f"{1 - area_left(z):.0%}"),
                                           "Chance of lost sales is a right tail area", z + 0.6, AXIS_Y - 28, side="right"))
    write("sl-curve-95-safety.svg", curve(MU, SIGMA, Q, safety=True))
    print(f"Q = 95: z = {z}, predicted SL {area_left(z):.4f}, lost sales {1 - area_left(z):.4f}")

    # Service factors
    write("sl-z-98.svg", zcurve(2.05, "98%"))
    write("sl-z-90.svg", zcurve(1.28, "90%"))

    # Stock for a 98% service level: z = 2.05, safety stock 2.05 x 16 = 32.8 -> 33, Q = 109
    write("sl-curve-98-q.svg", curve(MU, SIGMA, 109, label="Q = ?", area="98%"))
    write("sl-curve-98-answer.svg", curve(MU, SIGMA, 109, area="98%", safety=True))

    # Mean 105, sd 12, 90%: z = 1.28, safety stock 1.28 x 12 = 15.36 -> 16, Q = 121
    write("sl-curve-105-90-q.svg", curve(105, 12, 121, label="Q = ?", area="90%"))
    write("sl-curve-105-90-answer.svg", curve(105, 12, 121, area="90%", safety=True))
    # Safety stock 20: Q = 125, z = 20/12 = 1.67
    write("sl-curve-105-ss20.svg", curve(105, 12, 125, area="?", safety=True))
    write("sl-curve-105-ss20-answer.svg", curve(105, 12, 125, area=f"{area_left(1.67):.0%}", safety=True))
    print(f"SS 20: SL {area_left(1.67):.4f}")
