"""Build the Confidence Intervals Practice workbooks (practice and answers).

Run from this folder: python3 make_confidence_intervals_practice.py

These are the problems from the Confidence Intervals for Proportions slides,
one worksheet each, laid out like SampleProportionsPractice. The interval
pictures are the slides' own SVGs, saved as PNGs for the sheet: the practice
sheet shows the "?" picture, the answer sheet the one with the numbers.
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
TOP = "These are the problems from the Confidence Intervals for Proportions slides"
BOLD = Font(bold=True)

# (sheet name, short title, count, n, level, situation, question, proportion of all ..., practice picture, answer picture)
PROBLEMS = [
    ("Prob A Fashion Brand", "Fashion Brand", 132, 200, 0.95,
     "In a sample of n = 200 FIT students, 132 follow a fashion brand on Instagram.",
     "Find a 95% confidence interval for the proportion of all FIT students who follow that brand.",
     "FIT students who follow that brand", "ci-problem-A.svg", "ci-problem-A-values.svg"),
    ("Prob B Online Carts", "Online Carts", 45, 150, 0.90,
     "In a sample of n = 150 online shoppers, 45 left items in their cart without buying.",
     "Find a 90% confidence interval for the proportion of all online shoppers who leave items in their cart.",
     "online shoppers who leave items in their cart", "ci-problem-B.svg", "ci-problem-B-values.svg"),
    ("Prob C Satisfied Customers", "Satisfied Customers", 168, 240, 0.99,
     "In a sample of n = 240 of a store's customers, 168 say they are satisfied.",
     "Find a 99% confidence interval for the proportion of all the store's customers who are satisfied.",
     "the store's customers who are satisfied", "ci-problem-C.svg", "ci-problem-C-values.svg"),
    ("Prob D Website Visitors", "Website Visitors", 36, 120, 0.95,
     "In a sample of n = 120 visitors to a store's website, 36 bought something.",
     "Find a 95% confidence interval for the proportion of all website visitors who buy something.",
     "website visitors who buy something", "ci-problem-D.svg", "ci-problem-D-values.svg"),
    ("Prob E Online Classes", "Online Classes", 117, 180, 0.90,
     "In a sample of n = 180 students, 117 prefer online classes.",
     "Find a 90% confidence interval for the proportion of all students who prefer online classes.",
     "students who prefer online classes", "ci-problem-E.svg", "ci-problem-E-values.svg"),
    ("Ex 1 Online Shoppers", "Online Shoppers", 210, 250, 0.95,
     "In a sample of n = 250 shoppers, 210 say they shop online at least once a month.",
     "Find a 95% confidence interval for the proportion of all shoppers who shop online at least once a month.",
     "shoppers who shop online at least once a month", "ci-ex1.svg", "ci-ex1-answer.svg"),
    ("Ex 2 Sale Items 90%", "Sale Items, 90%", 50, 125, 0.90,
     "In a sample of n = 125 customers, 50 bought something on sale.",
     "Find a 90% confidence interval for the proportion of all customers who buy something on sale.",
     "customers who buy something on sale", "ci-ex2.svg", "ci-ex2-answer.svg"),
    ("Ex 3 Sale Items 99%", "Sale Items, 99%", 50, 125, 0.99,
     "Same sample: 50 out of n = 125 customers bought something on sale.",
     "Now find a 99% confidence interval for the proportion of all customers who buy something on sale.",
     "customers who buy something on sale", "ci-ex3.svg", "ci-ex3-answer.svg"),
    ("Ex 4 Shopping App", "Shopping App", 78, 300, 0.90,
     "A department store thinks 40% of its customers would use a shopping app in the store. "
     "In a poll of n = 300 customers, 78 said they would use the app.",
     "Find a 90% confidence interval. Is the store right about 40%?",
     "customers who would use the app", "ci-ex4.svg", "ci-ex4-answer.svg"),
]


# Written out under the picture on every sheet
FORMULAS = [
    ("phat", "count / n"),
    ("stderr", "SQRT(phat * (1 - phat) / n)"),
    ("z*", "NORMSINV((1 + confidence) / 2)"),
    ("E", "z* * stderr"),
    ("phat - E", "phat - E"),
    ("phat + E", "phat + E"),
]


def pct(v):
    """A proportion as a whole percent, rounding halves up as Excel does (0.795 -> 80)."""
    return math.floor(v * 100 + 0.5 + 1e-9)


def png(svg_name):
    out = os.path.join(HERE, "ConfidenceIntervalsPractice-" + svg_name.replace(".svg", ".png"))
    subprocess.run(["rsvg-convert", "-w", "480", "-o", out, os.path.join(LECTURE_IMAGES, svg_name)], check=True)
    return out


def build(with_answers):
    wb = Workbook()
    wb.remove(wb.active)
    for sheet, title, count, n, level, situation, question, who, svg_q, svg_a in PROBLEMS:
        ws = wb.create_sheet(sheet)
        ws.column_dimensions["A"].width = 16
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["H"].width = 67.38
        ws["A1"] = TOP
        ws["A1"].font = BOLD
        ws["A2"] = f"Confidence Interval Problem ({title})"
        ws["H2"] = "The Situation:"
        ws["H2"].font = BOLD
        ws["A3"] = "count"
        ws["B3"] = count
        ws["A4"] = "n"
        ws["B4"] = n
        ws["A5"] = "confidence"
        ws["B5"] = level
        ws["B5"].number_format = "0.00"
        for c in ("B3", "B4", "B5"):
            ws[c].font = BOLD
        ws["H3"] = situation
        ws["H4"] = "We do not know p, the proportion for the whole population. We use the sample proportion phat to estimate it."
        ws["A7"] = "Calculations here"
        ws["H8"] = question
        ws["H8"].font = BOLD
        ws.add_image(Image(png(svg_a if with_answers else svg_q)), "H10")
        ws.column_dimensions["I"].width = 34
        ws["H20"] = "Formulas:"
        ws["H20"].font = BOLD
        for i, (label, formula) in enumerate(FORMULAS):
            ws[f"H{21 + i}"] = label
            ws[f"I{21 + i}"] = formula
        if with_answers:
            rows = [
                ("phat", "=B3/B4", "0.000"),
                ("stderr", "=SQRT(C8*(1-C8)/B4)", "0.0000000"),
                ("z*", "=NORMSINV((1+B5)/2)", "0.000"),
                ("E", "=ROUND(C10*C9,3)", "0.000"),
                ("phat - E", "=C8-C11", "0.000"),
                ("phat + E", "=C8+C11", "0.000"),
            ]
            for i, (label, formula, fmt) in enumerate(rows):
                r = 8 + i
                ws[f"B{r}"] = label
                ws[f"C{r}"] = formula
                ws[f"C{r}"].number_format = fmt
            ws["D12"] = '="or about "&TEXT(C12,"0%")'
            ws["D13"] = '="or about "&TEXT(C13,"0%")'
            for c in ("D12", "D13"):
                ws[c].font = BOLD

            # The slides' answer: z* from the table, E rounded to 3 places
            ph = count / n
            zstar = {0.90: 1.645, 0.95: 1.960, 0.99: 2.576}[level]
            e = round(zstar * math.sqrt(ph * (1 - ph) / n), 3)
            lo, hi = ph - e, ph + e
            # The sheet uses NORMSINV and rounds E to 3 places, as the slides do: check it gets the same E
            e_sheet = round(NormalDist().inv_cdf((1 + level) / 2) * math.sqrt(ph * (1 - ph) / n), 3)
            assert e_sheet == e, sheet
            text = (f"E = {e:.3f}, so the interval is ({lo:.3f}, {hi:.3f}). We are {round(level * 100)}% confident p is between "
                    f"{pct(lo)}% and {pct(hi)}%. That is the proportion of all {who}.")
            if sheet.startswith("Ex 4"):
                text += " 40% is not in the interval, so the store is probably overestimating."
            ws["H28"] = text
            ws["H28"].font = BOLD
            print(f"{sheet}: {text}")
    name = "ConfidenceIntervalsPractice" + ("-Answers" if with_answers else "") + ".xlsx"
    wb.save(os.path.join(DATA, name))
    return name


if __name__ == "__main__":
    print(build(with_answers=False))
    print(build(with_answers=True))
