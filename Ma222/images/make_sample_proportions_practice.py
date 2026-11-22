"""Build the Sample Proportions Practice workbooks (practice and answers).

Run from this folder: python3 make_sample_proportions_practice.py

These are the problems from the Sampling Distribution of Sample Proportions
slides, one worksheet each, laid out like NormalApplicationsAndBackwardsPractice.
The curve pictures are the slides' own SVGs, saved as PNGs for the sheet.
"""
import math
import os
import random
import subprocess

from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Font

HERE = os.path.dirname(os.path.abspath(__file__))
LECTURE_IMAGES = os.path.join(HERE, "..", "lectures", "images")
DATA = os.path.join(HERE, "..", "data")
TOP = "These are the problems from the Sampling Distribution of Sample Proportions slides"
BOLD = Font(bold=True)

# (sheet name, short title, p, n, p-hat, tail, situation, sampled things, question, slide picture)
PROBLEMS = [
    ("Prob A Fashion Brand", "Fashion Brand", 0.58, 30, 0.45, "left",
     "58% of all FIT students follow a fashion brand on Instagram.", "FIT students",
     "If we sample n = 30 FIT students, what is the chance that 45% or less follow that fashion brand in that sample?",
     "phat-problem-A.svg"),
    ("Prob B Online Carts", "Online Carts", 0.40, 50, 0.30, "left",
     "40% of all online shoppers leave items in their cart without buying.", "online shoppers",
     "If we sample n = 50 online shoppers, what is the chance that 30% or less leave items in their cart in that sample?",
     "phat-problem-B.svg"),
    ("Prob C Satisfied Customers", "Satisfied Customers", 0.82, 60, 0.88, "right",
     "82% of all of a store's customers say they are satisfied.", "customers",
     "If we sample n = 60 customers, what is the chance that 88% or more say they are satisfied in that sample?",
     "phat-problem-C.svg"),
    ("Prob D Website Visitors", "Website Visitors", 0.25, 80, 0.30, "right",
     "25% of all visitors to a store's website buy something.", "website visitors",
     "If we sample n = 80 website visitors, what is the chance that 30% or more buy something in that sample?",
     "phat-problem-D.svg"),
    ("Prob E Online Classes", "Online Classes", 0.55, 36, 0.45, "left",
     "55% of all students prefer online classes.", "students",
     "If we sample n = 36 students, what is the chance that 45% or less prefer online classes in that sample?",
     "phat-problem-E.svg"),
    ("Ex 1 Coke vs Pepsi", "Coke vs Pepsi", 0.65, 25, 0.52, "left",
     "65% of students prefer Coke.", "students",
     "If we sample n = 25 students, what is the chance that 52% or less prefer Coke in that sample?",
     "phat-left-0.52.svg"),
    ("Ex 2 Loyalty Cards", "Loyalty Cards", 0.70, 40, 0.60, "left",
     "At a large store, 70% of shoppers use the store's loyalty card.", "shoppers",
     "If we sample n = 40 shoppers, what is the chance of a sample proportion of 0.60 or less?",
     "phat-left-0.6.svg"),
]


def area_left(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def example_list(p, n, seed):
    """Ten sample proportions from samples of n, as percents, to show what the p-hat list looks like."""
    rng = random.Random(seed)
    return ", ".join(f"{round(100 * sum(rng.random() < p for _ in range(n)) / n)}%" for _ in range(10)) + ", ..."


def png(svg_name):
    out = os.path.join(HERE, "SampleProportionsPractice-" + svg_name.replace(".svg", ".png"))
    subprocess.run(["rsvg-convert", "-w", "480", "-o", out, os.path.join(LECTURE_IMAGES, svg_name)], check=True)
    return out


def answer(p, n, ph, tail):
    """The slides' answer: z rounded to two places, then the table area."""
    z = round((ph - p) / math.sqrt(p * (1 - p) / n), 2)
    area = area_left(z) if tail == "left" else 1 - area_left(z)
    return z, area


def build(with_answers):
    wb = Workbook()
    wb.remove(wb.active)
    for i, (sheet, title, p, n, ph, tail, situation, who, question, svg) in enumerate(PROBLEMS):
        ws = wb.create_sheet(sheet)
        ws.column_dimensions["A"].width = 16
        ws.column_dimensions["B"].width = 15
        ws.column_dimensions["H"].width = 67.38
        ws["A1"] = TOP
        ws["A1"].font = BOLD
        ws["A2"] = f"Sample Proportion Problem ({title})"
        ws["H2"] = "The Situation:"
        ws["H2"].font = BOLD
        ws["A3"] = "p"
        ws["B3"] = p
        ws["B3"].font = BOLD
        ws["A4"] = "n"
        ws["B4"] = n
        ws["B4"].font = BOLD
        ws["H3"] = situation
        ws["H4"] = f"If we take many samples of {n} {who}, the sample proportions are a list of numbers like this:"
        ws["H5"] = example_list(p, n, 222 + i)
        ws["H6"] = f"Each number is the sample proportion for one sample of {n} {who}."
        ws["A7"] = "Calculations here"
        ws["H8"] = question
        ws["H8"].font = BOLD
        ws.add_image(Image(png(svg)), "H10")
        if with_answers:
            ws["B8"] = "p-hat"
            ws["C8"] = ph
            ws["C8"].font = BOLD
            ws["B9"] = "stdev"
            ws["C9"] = "=SQRT(B3*(1-B3)/B4)"
            ws["C9"].number_format = "0.0000000"
            ws["B10"] = "z"
            ws["C10"] = "=(C8-B3)/C9"
            ws["C10"].number_format = "0.00"
            ws["B11"] = "left tail area"
            ws["C11"] = "=NORMSDIST(C10)"
            ws["C11"].number_format = "0.0000"
            last = "C11"
            if tail == "right":
                ws["B12"] = "right tail area"
                ws["C12"] = "=1-C11"
                ws["C12"].number_format = "0.0000"
                last = "C12"
            ws["D" + last[1:]] = f'="or about "&TEXT({last},"0%")'
            ws["D" + last[1:]].font = BOLD
            z, area = answer(p, n, ph, tail)
            amount = f"{round(ph * 100)}%" if "%" in question else f"{ph:.2f}"
            more_less = "or less" if tail == "left" else "or more"
            ws["H20"] = (f"z = {z:.2f}, so the {tail} tail area is {area:.4f}. If we sample {n} {who}, "
                         f"there is about {'an' if str(round(area * 100)).startswith(('8', '11', '18')) else 'a'} {round(area * 100)}% chance of a sample proportion of {amount} {more_less}.")
            ws["H20"].font = BOLD
            print(f"{sheet}: z = {z:.2f}, {tail} tail {area:.4f}")
    name = "SampleProportionsPractice" + ("-Answers" if with_answers else "") + ".xlsx"
    wb.save(os.path.join(DATA, name))
    return name


if __name__ == "__main__":
    print(build(with_answers=False))
    print(build(with_answers=True))
