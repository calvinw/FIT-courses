"""Make a printable handout of a rendered revealjs lecture: 8 slides per letter page.

Usage: python3 tools/make-handout.py Ma222/lectures/ConfidenceIntervalsProportions.html
Writes <lecture>-Handout.pdf next to the HTML.

Each slide is screenshotted with headless Google Chrome (menu and progress bar
hidden), then laid out 2 across and 4 down. The pages are pictures, so the text
is not selectable. Needs Chrome, Pillow, pypdf and macOS's sips.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

import pypdf
from PIL import Image, ImageDraw, ImageFont

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HIDE = "<style>.slide-menu-button,.progress,.slide-number,.controls{display:none !important}</style>"


def main(html):
    html = os.path.abspath(html)
    text = open(html, encoding="utf-8").read()
    count = len(re.findall(r"<section\b", text))   # the title slide plus one per slide
    title = re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip()
    tmp_html = os.path.join(os.path.dirname(html), "_handout_tmp.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(text.replace("</head>", HIDE + "</head>", 1))
    work = tempfile.mkdtemp(prefix="handout-")
    try:
        for i in range(count):
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                            "--window-size=1050,700", "--virtual-time-budget=8000", f"--screenshot={work}/s{i:03d}.png",
                            f"file://{tmp_html}#/{i}"], capture_output=True, check=True)
    finally:
        os.remove(tmp_html)
    slides = sorted(glob.glob(f"{work}/s*.png"))

    W, H = 1700, 2200                      # letter at 200 dpi
    top, bottom, gap_x, gap_y = 110, 60, 50, 30
    ch = (H - top - bottom - 3 * gap_y) // 4
    cw = ch * 3 // 2
    mx = (W - 2 * cw - gap_x) // 2
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 30)
    pages = (len(slides) + 7) // 8
    out = pypdf.PdfWriter()
    for p in range(pages):
        page = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(page)
        d.text((mx, 45), title, fill="#333", font=font)
        d.text((W - mx - 190, 45), f"Page {p + 1} of {pages}", fill="#333", font=font)
        for k, f in enumerate(slides[p * 8:p * 8 + 8]):
            r, c = divmod(k, 2)
            x, y = mx + c * (cw + gap_x), top + r * (ch + gap_y)
            page.paste(Image.open(f).convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y))
            d.rectangle([x - 1, y - 1, x + cw, y + ch], outline="#999", width=2)
        png, pdf = f"{work}/page{p}.png", f"{work}/page{p}.pdf"
        page.save(png, dpi=(200, 200))
        subprocess.run(["sips", "-s", "format", "pdf", png, "--out", pdf], capture_output=True, check=True)
        out.append(pdf)
    target = html[:-len(".html")] + "-Handout.pdf"
    out.write(target)
    print(f"{target}: {len(slides)} slides on {pages} pages")


if __name__ == "__main__":
    main(sys.argv[1])
