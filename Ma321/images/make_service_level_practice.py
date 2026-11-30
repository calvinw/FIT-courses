"""Build the Service Level Practice workbooks (practice and answers).

Run from this folder: python3 make_service_level_practice.py

These are the problems from the Service Level, Lost Sales, Safety Stock slides,
one worksheet each, laid out like the Ma222 ConfidenceIntervalsPractice sheets.
The pictures are the slides' own SVGs, saved as PNGs for the sheet.
"""
import math
import os
import subprocess
from statistics import NormalDist

from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Font

HERE = os.path.dirname(os.path.abspath(__file__))
LECTURE_IMAGES = os.path.join(HERE, "..", "lectures", "images")
DATA = os.path.join(HERE, "..", "data")
TOP = "These are the problems from the Service Level, Lost Sales, Safety Stock slides"
BOLD = Font(bold=True)
Z = NormalDist()

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"] * 2
DEMAND = [57, 52, 89, 67, 76, 41, 64, 70, 82, 68, 102, 54, 111, 97, 72, 70, 73, 79, 88, 64, 98, 90, 81, 75]

FORMULA_ROW = 22   # formulas start here, under the picture
ANSWER_ROW = 30    # answer sentence (answer sheet only)


def png(svg_name):
    out = os.path.join(HERE, "ServiceLevelPractice-" + svg_name.replace(".svg", ".png"))
    subprocess.run(["rsvg-convert", "-w", "480", "-o", out, os.path.join(LECTURE_IMAGES, svg_name)], check=True)
    return out


def pct(v):
    return math.floor(v * 100 + 0.5 + 1e-9)


# Each problem: sheet name, title, inputs [(label, value, format)], situation lines, question,
# picture for the practice sheet, picture for the answer sheet,
# answer rows [(label, formula, format, "or about" percent?)], formulas text [(label, formula)], answer text
PROBLEMS = []

# 1. Attained service level from the 24 months
lost = sum(d > 95 for d in DEMAND)
PROBLEMS.append(dict(
    sheet="Attained Service Level", title="Attained Service Level",
    inputs=[("Q", 95, "0"), ("months", 24, "0")],
    situation=["A store restocks to Q = 95 units at the start of each month.",
               "The demand for the next 24 months is in column F."],
    question="Find the proportion of the 24 months with lost sales, and the attained service level.",
    pic_q="sl-demand-bars.svg", pic_a="sl-demand-bars-95.svg",
    rows=[("lost sales months", '=COUNTIF(F4:F27,">"&B3)', "0", False),
          ("lost sales proportion", "=C8/B4", "0.000", True),
          ("attained service level", "=1-C9", "0.000", True)],
    formulas=[("lost sales months", 'COUNTIF(demand, ">" & Q)'),
              ("lost sales proportion", "lost sales months / months"),
              ("attained service level", "1 - lost sales proportion")],
    answer=f"{lost} of the 24 months have demand above 95, so lost sales in {lost}/24 = {lost / 24:.3f} or about {pct(lost / 24)}% of the months. "
           f"The attained service level is {24 - lost}/24 = {(24 - lost) / 24:.3f} or about {pct((24 - lost) / 24)}%.",
    data=True,
))

# 2. Predicted service level for Q = 95
z = round((95 - 76) / 16, 2)
PROBLEMS.append(dict(
    sheet="Predicted Service Level", title="Predicted Service Level",
    inputs=[("mean", 76, "0"), ("sigma", 16, "0"), ("Q", 95, "0")],
    situation=["Monthly demand is normal with mean 76 and standard deviation 16.",
               "The store restocks to Q = 95 units at the start of each month."],
    question="What is the predicted service level? What is the chance of lost sales? How much safety stock is this?",
    pic_q="sl-curve-95.svg", pic_a="sl-curve-95-left.svg",
    rows=[("z", "=ROUND((B5-B3)/B4,2)", "0.00", False),
          ("service level", "=NORMSDIST(C8)", "0.0000", True),
          ("chance of lost sales", "=1-NORMSDIST(C8)", "0.0000", True),
          ("safety stock", "=B5-B3", "0", False)],
    formulas=[("z", "ROUND((Q - mean) / sigma, 2)"),
              ("service level", "NORMSDIST(z)"),
              ("chance of lost sales", "1 - NORMSDIST(z)"),
              ("safety stock", "Q - mean")],
    answer=f"z = {z:.2f}, so the predicted service level is {Z.cdf(z):.4f} or about {pct(Z.cdf(z))}%, "
           f"the chance of lost sales is {1 - Z.cdf(z):.4f} or about {pct(1 - Z.cdf(z))}%, and the safety stock is 95 - 76 = 19.",
))

# 3 and 4. Service factors
for level, pic in ((0.98, "sl-z-98.svg"), (0.90, "sl-z-90.svg")):
    zz = Z.inv_cdf(level)
    PROBLEMS.append(dict(
        sheet=f"Service Factor {level:.0%}", title=f"Service Factor {level:.0%}",
        inputs=[("service level", level, "0.00")],
        situation=[f"Suppose we wish to maintain a {level:.0%} service level."],
        question="What service factor do we need?",
        pic_q=pic, pic_a=pic,
        rows=[("z", "=NORMSINV(B3)", "0.00", False)],
        formulas=[("z", "NORMSINV(service level)")],
        answer=f"The service factor is z = NORMSINV({level:.2f}) = {zz:.2f}.",
    ))

# 5. Choose Q for 98%; 6. safety stock for 90% with mean 105, sigma 12
for sheet, title, mean, sigma, level, sit, pq, pa in (
        ("Ex 1 98% Service Level", "98% Service Level", 76, 16, 0.98,
         ["Monthly demand is normal with mean 76 and standard deviation 16.",
          "The store must have a 98% service level."], "sl-curve-98-q.svg", "sl-curve-98-answer.svg"),
        ("Ex 2 Safety Stock 90%", "Safety Stock for 90%", 105, 12, 0.90,
         ["In the past, mean demand for an item was 105 with a standard deviation of 12.",
          "The store wants a 90% service level."], "sl-curve-105-90-q.svg", "sl-curve-105-90-answer.svg")):
    zz = Z.inv_cdf(level)
    ss = math.ceil(zz * sigma)
    assert ss == math.ceil(round(zz, 2) * sigma), sheet   # same as the slides' 2-place z
    PROBLEMS.append(dict(
        sheet=sheet, title=title,
        inputs=[("mean", mean, "0"), ("sigma", sigma, "0"), ("service level", level, "0.00")],
        situation=sit,
        question="What Q should the store stock to? How much safety stock is this?",
        pic_q=pq, pic_a=pa,
        rows=[("z", "=NORMSINV(B5)", "0.00", False),
              ("safety stock", "=ROUNDUP(C8*B4,0)", "0", False),
              ("Q", "=B3+C9", "0", False)],
        formulas=[("z", "NORMSINV(service level)"),
                  ("safety stock", "ROUNDUP(z * sigma, 0)"),
                  ("Q", "mean + safety stock")],
        answer=f"z = {zz:.4f}, the safety stock is {zz:.4f} x {sigma} = {zz * sigma:.2f}, rounded up to {ss}, "
               f"so stock to Q = {mean} + {ss} = {mean + ss} at the start of each month.",
    ))

# 7. Service level from 20 units of safety stock
z = round(20 / 12, 2)
PROBLEMS.append(dict(
    sheet="Ex 3 Safety Stock 20", title="Service Level from Safety Stock",
    inputs=[("mean", 105, "0"), ("sigma", 12, "0"), ("safety stock", 20, "0")],
    situation=["Mean demand for an item is 105 with a standard deviation of 12.",
               "The store keeps 20 units of safety stock."],
    question="What service level does this give?",
    pic_q="sl-curve-105-ss20.svg", pic_a="sl-curve-105-ss20-answer.svg",
    rows=[("z", "=ROUND(B5/B4,2)", "0.00", False),
          ("service level", "=NORMSDIST(C8)", "0.0000", True),
          ("Q", "=B3+B5", "0", False)],
    formulas=[("z", "ROUND(safety stock / sigma, 2)"),
              ("service level", "NORMSDIST(z)"),
              ("Q", "mean + safety stock")],
    answer=f"z = 20/12 = {z:.2f}, so the service level is {Z.cdf(z):.4f} or about {pct(Z.cdf(z))}%. The store stocks to Q = 125.",
))


def build(with_answers):
    wb = Workbook()
    wb.remove(wb.active)
    for p in PROBLEMS:
        ws = wb.create_sheet(p["sheet"])
        ws.column_dimensions["A"].width = 16
        ws.column_dimensions["B"].width = 22
        ws.column_dimensions["H"].width = 67.38
        ws.column_dimensions["I"].width = 34
        ws["A1"] = TOP
        ws["A1"].font = BOLD
        ws["A2"] = f"Problem ({p['title']})"
        ws["H2"] = "The Situation:"
        ws["H2"].font = BOLD
        for i, (label, value, fmt) in enumerate(p["inputs"]):
            ws[f"A{3 + i}"] = label
            ws[f"B{3 + i}"] = value
            ws[f"B{3 + i}"].number_format = fmt
            ws[f"B{3 + i}"].font = BOLD
        for i, line in enumerate(p["situation"]):
            ws[f"H{3 + i}"] = line
        ws["A7"] = "Calculations here"
        ws["H8"] = p["question"]
        ws["H8"].font = BOLD
        if p.get("data"):
            ws["E3"], ws["F3"] = "Month", "Demand"
            ws["E3"].font = ws["F3"].font = BOLD
            for i, (m, d) in enumerate(zip(MONTHS, DEMAND)):
                ws[f"E{4 + i}"] = m
                ws[f"F{4 + i}"] = d
        ws.add_image(Image(png(p["pic_a"] if with_answers else p["pic_q"])), "H10")
        ws[f"H{FORMULA_ROW}"] = "Formulas:"
        ws[f"H{FORMULA_ROW}"].font = BOLD
        for i, (label, formula) in enumerate(p["formulas"]):
            ws[f"H{FORMULA_ROW + 1 + i}"] = label
            ws[f"I{FORMULA_ROW + 1 + i}"] = formula
        if with_answers:
            for i, (label, formula, fmt, about) in enumerate(p["rows"]):
                r = 8 + i
                ws[f"B{r}"] = label
                ws[f"C{r}"] = formula
                ws[f"C{r}"].number_format = fmt
                if about:
                    ws[f"D{r}"] = f'="or about "&TEXT(C{r},"0%")'
                    ws[f"D{r}"].font = BOLD
            ws[f"H{ANSWER_ROW}"] = p["answer"]
            ws[f"H{ANSWER_ROW}"].font = BOLD
            print(f"{p['sheet']}: {p['answer']}")
    name = "ServiceLevelPractice" + ("-Answers" if with_answers else "") + ".xlsx"
    os.makedirs(DATA, exist_ok=True)
    wb.save(os.path.join(DATA, name))
    return name


if __name__ == "__main__":
    print(build(with_answers=False))
    print(build(with_answers=True))
