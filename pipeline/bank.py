"""Built-in practice for the "web" option: questions that need no AI.

NUMBERS  - number problems. New numbers each time; our own calculator works out the answer.
CHOICES  - fixed MCQs for reasoning and English.
PROGRAMS - short Python programs. The app really runs them to get the output.
PROBLEMS - coding problems. The tests run every solution on its examples.
"""
import random
import re

from pipeline import bank_concepts
from pipeline.bank_code import MORE_PROBLEMS, MORE_PROGRAMS
from pipeline.bank_numbers import read_templates
from pipeline.bank_text import CHOICES, PROBLEMS, PROGRAMS
from safe_math import safe_calculate

R = random.randint
pick = random.choice


def n(level, question, formula, symbols, steps, expression, unit=""):
    """One number problem. symbols: 'P=principal; R=rate'."""
    value = safe_calculate(expression)
    value = round(value, 2 if abs(value) >= 1 else 4)      # small numbers need more decimals
    return {"question": question, "difficulty": level, "formula": formula,
            "symbols": [dict(zip(("symbol", "meaning"), s.split("="))) for s in symbols.split("; ")],
            "steps": [*steps, f"Answer = {value:g} {unit}".strip()],
            "expression": expression, "final_value": value, "unit": unit}


def percent_of():
    p, x = R(2, 19) * 5, R(2, 40) * 20
    return n("easy", f"What is {p}% of {x}?", "Part = P / 100 × N", "P=percentage; N=whole number", [f"{p} / 100 × {x}"], f"{p} / 100 * {x}")


def percent_change():
    a, p = R(4, 30) * 20, R(1, 9) * 5
    b = a * (100 + p) / 100
    return n("medium", f"A price rises from ₹{a} to ₹{b:g}. Find the percentage increase.", "Increase % = (New − Old) / Old × 100", "New=new price; Old=old price", [f"Increase = {b:g} − {a} = {b - a:g}", f"{b - a:g} / {a} × 100"], f"({b:g} - {a}) / {a} * 100", "%")


def percent_successive():
    a, b = R(1, 6) * 10, R(1, 5) * 10
    return n("hard", f"A salary is raised by {a}% and then by {b}%. Find the total percentage increase.", "Total % = a + b + ab / 100", "a=first increase; b=second increase", [f"{a} + {b} + {a} × {b} / 100"], f"{a} + {b} + {a} * {b} / 100", "%")


def profit():
    c, p = R(4, 40) * 25, R(2, 12) * 4
    return n("easy", f"An item costs ₹{c} and is sold at a profit of {p}%. Find the selling price.", "SP = CP × (100 + P) / 100", "SP=selling price; CP=cost price; P=profit %", [f"{c} × {100 + p} / 100"], f"{c} * (100 + {p}) / 100", "₹")


def profit_discount():
    m, d = R(4, 20) * 100, R(1, 6) * 5
    c = m * (100 - d) / 100 / 1.25
    return n("hard", f"An item marked ₹{m} is sold at a {d}% discount. Its cost price is ₹{c:g}. Find the profit percentage.", "Profit % = (SP − CP) / CP × 100", "SP=selling price; CP=cost price", [f"SP = {m} × {100 - d} / 100 = {m * (100 - d) / 100:g}", f"(SP − {c:g}) / {c:g} × 100"], f"({m} * (100 - {d}) / 100 - {c:g}) / {c:g} * 100", "%")


def simple_interest():
    p, r, t = R(5, 50) * 200, R(4, 12), R(2, 6)
    return n("easy", f"Find the simple interest on ₹{p} at {r}% a year for {t} years.", "SI = P × R × T / 100", "P=principal; R=rate per year; T=years", [f"{p} × {r} × {t} / 100"], f"{p} * {r} * {t} / 100", "₹")


def simple_rate():
    p, r, t = R(5, 40) * 100, R(4, 12), R(2, 6)
    s = p * r * t / 100
    return n("medium", f"₹{p} earns a simple interest of ₹{s:g} in {t} years. Find the yearly rate.", "R = SI × 100 / (P × T)", "SI=interest; P=principal; T=years", [f"{s:g} × 100 / ({p} × {t})"], f"{s:g} * 100 / ({p} * {t})", "%")


def compound_interest():
    p, r, t = R(1, 10) * 1000, pick([5, 10, 20]), R(2, 3)
    return n("medium", f"Find the compound interest on ₹{p} at {r}% a year for {t} years, compounded yearly.", "CI = P × (1 + R / 100)ᵀ − P", "P=principal; R=rate per year; T=years", [f"Amount = {p} × (1 + {r} / 100)^{t}", f"Subtract the principal {p}"], f"{p} * (1 + {r} / 100) ** {t} - {p}", "₹")


def ratio():
    a, b, k = R(2, 5), R(6, 9), R(5, 40) * 10
    return n("easy", f"₹{(a + b) * k} is shared in the ratio {a} : {b}. Find the larger share.", "Share = Total × part / sum of parts", "Total=money shared; part=larger number in the ratio", [f"Sum of parts = {a + b}", f"{(a + b) * k} × {b} / {a + b}"], f"{(a + b) * k} * {b} / ({a} + {b})", "₹")


def mixture():
    a, b = R(2, 6) * 10, R(8, 12) * 10
    m = R(a // 10 + 1, b // 10 - 1) * 10
    return n("hard", f"Rice at ₹{a} per kg is mixed with rice at ₹{b} per kg to get a mixture worth ₹{m} per kg. How many kg of the cheaper rice are needed for {m - a} kg of the dearer rice?", "Cheaper : Dearer = (D − M) : (M − C)", "C=cheaper price; D=dearer price; M=mean price", [f"Ratio = ({b} − {m}) : ({m} − {a}) = {b - m} : {m - a}"], f"{m - a} * ({b} - {m}) / ({m} - {a})", "kg")


def partnership():
    a, b, t = R(2, 6) * 1000, R(2, 6) * 1000, R(3, 9)
    total = (a * 12 + b * t) // 1000 * 100
    return n("medium", f"A invests ₹{a} for 12 months and B invests ₹{b} for {t} months. The profit is ₹{total}. Find A’s share.", "Share = Profit × (own money × months) / (sum of money × months)", "money=amount invested; months=time invested", [f"A : B = {a * 12} : {b * t}"], f"{total} * {a} * 12 / ({a} * 12 + {b} * {t})", "₹")


def average():
    k = R(5, 9)
    x = [R(10, 60) for _ in range(k - 1)]
    x.append(k * 35 - sum(x) if k * 35 > sum(x) else R(10, 60))
    return n("easy", f"Find the average of {', '.join(map(str, x))}.", "Average = Sum / Count", "Sum=all values added; Count=how many values", [f"Sum = {sum(x)}, Count = {k}"], f"({' + '.join(map(str, x))}) / {k}")


def average_new():
    k, a, d = R(9, 29), R(20, 50), R(1, 4)
    return n("medium", f"The average of {k} numbers is {a}. One more number is added and the average becomes {a + d}. Find the new number.", "New number = new sum − old sum", "sum=average × count", [f"New sum = {k + 1} × {a + d} = {(k + 1) * (a + d)}", f"Old sum = {k} × {a} = {k * a}"], f"({k} + 1) * {a + d} - {k} * {a}")


def ages():
    s, k, t = R(6, 20), R(3, 4), R(2, 8)
    return n("medium", f"A father is {k} times as old as his son. The sum of their ages is {s * (k + 1)}. How old will the son be after {t} years?", "Son = Sum / (k + 1)", "k=how many times older; Sum=sum of both ages", [f"Son now = {s * (k + 1)} / {k + 1} = {s}", f"After {t} years: {s} + {t}"], f"{s * (k + 1)} / ({k} + 1) + {t}", "years")


def work_two():
    a, b = pick([(6, 12), (10, 15), (12, 24), (20, 30), (15, 30), (8, 24), (12, 36), (18, 36), (9, 18), (30, 60), (21, 28), (24, 40)])
    return n("easy", f"A can finish a job in {a} days and B in {b} days. How many days do they need together?", "T = ab / (a + b)", "a=days for A alone; b=days for B alone; T=days together", [f"One day’s work = 1/{a} + 1/{b}", f"T = {a} × {b} / {a + b}"], f"{a} * {b} / ({a} + {b})", "days")


def work_men():
    m, d, x = R(4, 12) * 2, R(5, 15), R(2, 8)
    k = m * d
    more = pick([f for f in range(2, k + 1) if k % f == 0 and f != m])
    return n("medium", f"{m} workers finish a job in {d} days. In how many days will {more} workers finish it?", "M₁ × D₁ = M₂ × D₂", "M=number of workers; D=number of days", [f"Total work = {m} × {d} = {k} worker-days", f"{k} / {more}"], f"{m} * {d} / {more}", "days")


def pipes():
    a, b = pick([(10, 15), (12, 20), (6, 12), (8, 12), (20, 30), (15, 20), (4, 6), (5, 20), (9, 18), (12, 18)])
    return n("medium", f"A pipe fills a tank in {a} hours and another pipe empties it in {b} hours. Both are open. How many hours does the empty tank take to fill?", "T = ab / (b − a)", "a=hours to fill; b=hours to empty", [f"Filled in one hour = 1/{a} − 1/{b}", f"T = {a} × {b} / ({b} − {a})"], f"{a} * {b} / ({b} - {a})", "hours")


def pipes_fill():
    a, b = pick([(3, 6), (10, 15), (12, 24), (20, 30), (6, 12), (4, 12), (30, 60), (18, 36), (5, 20)])
    return n("easy", f"Two pipes fill a tank in {a} and {b} minutes. How many minutes do they take together?", "T = ab / (a + b)", "a=minutes for pipe 1; b=minutes for pipe 2", [f"{a} × {b} / ({a} + {b})"], f"{a} * {b} / ({a} + {b})", "minutes")


def speed():
    s, t = R(6, 18) * 5, R(2, 8)
    return n("easy", f"A car covers {s * t} km in {t} hours. Find its speed.", "Speed = Distance / Time", "Distance=km covered; Time=hours taken", [f"{s * t} / {t}"], f"{s * t} / {t}", "km/h")


def speed_average():
    a, b = pick([(40, 60), (30, 60), (20, 30), (60, 90), (30, 45), (40, 120), (50, 75), (24, 40)])
    return n("medium", f"A man goes to a town at {a} km/h and returns the same way at {b} km/h. Find his average speed.", "Average speed = 2ab / (a + b)", "a=speed going; b=speed returning", [f"2 × {a} × {b} / ({a} + {b})", "Do not simply average the two speeds."], f"2 * {a} * {b} / ({a} + {b})", "km/h")


def train_pole():
    v, t = pick([36, 54, 72, 90, 108]), R(6, 20)
    return n("easy", f"A train running at {v} km/h passes a pole in {t} seconds. Find its length.", "Length = Speed × Time", "Speed=in m/s; Time=in seconds", [f"{v} km/h = {v} × 5 / 18 = {v * 5 // 18} m/s", f"{v * 5 // 18} × {t}"], f"{v} * 5 / 18 * {t}", "m")


def train_bridge():
    v, l, b = pick([36, 54, 72, 90]), R(5, 15) * 20, R(5, 20) * 20
    return n("medium", f"A {l} m long train runs at {v} km/h. How many seconds does it take to cross a {b} m bridge?", "Time = (Train + Bridge) / Speed", "Train=length of train; Bridge=length of bridge; Speed=in m/s", [f"Distance = {l} + {b} = {l + b} m", f"Speed = {v} × 5 / 18 = {v * 5 // 18} m/s"], f"({l} + {b}) / ({v} * 5 / 18)", "s")


def train_meet():
    a, b, x, y = R(4, 10) * 20, R(4, 10) * 20, 54, pick([36, 54, 72, 90])
    return n("hard", f"Two trains, {a} m and {b} m long, run towards each other at {x} km/h and {y} km/h. How many seconds do they take to cross?", "Time = (L₁ + L₂) / (S₁ + S₂)", "L=train lengths; S=speeds in m/s", [f"Relative speed = {x + y} km/h = {(x + y) * 5 / 18:g} m/s", f"Distance = {a + b} m"], f"({a} + {b}) / (({x} + {y}) * 5 / 18)", "s")


def boat():
    b, s, t = R(8, 20), R(2, 6), R(2, 6)
    up = pick([True, False])
    v = b - s if up else b + s
    return n("easy" if not up else "medium", f"A boat’s speed in still water is {b} km/h and the stream flows at {s} km/h. How long does it take to go {v * t} km {'upstream' if up else 'downstream'}?", "Time = Distance / (B − S)" if up else "Time = Distance / (B + S)", "B=boat speed in still water; S=stream speed", [f"Speed = {b} {'−' if up else '+'} {s} = {v} km/h"], f"{v * t} / ({b} {'-' if up else '+'} {s})", "hours")


def boat_still():
    b, s = R(8, 20), R(2, 6)
    return n("medium", f"A boat goes {b + s} km/h downstream and {b - s} km/h upstream. Find the speed of the stream.", "S = (Down − Up) / 2", "Down=downstream speed; Up=upstream speed", [f"({b + s} − {b - s}) / 2"], f"({b + s} - {b - s}) / 2", "km/h")


def number_sum():
    k = R(12, 60)
    return n("easy", f"Find the sum of the first {k} natural numbers.", "Sum = n(n + 1) / 2", "n=how many numbers", [f"{k} × {k + 1} / 2"], f"{k} * ({k} + 1) / 2")


def number_unit():
    a, p = pick([2, 3, 7, 8]), R(11, 60)
    e = p % 4 or 4
    return n("medium", f"Find the last digit of {a} raised to the power {p}.", "Last digits repeat every 4 powers", "r=remainder when the power is divided by 4", [f"{p} divided by 4 leaves {p % 4}" + (", so use 4" if p % 4 == 0 else ""), f"{a}^{e} = {a ** e}"], f"{a} ** {e} % 10")


def lcm_hcf():
    h, a, b = R(3, 15), *pick([(2, 3), (3, 4), (3, 5), (4, 5), (5, 7), (2, 7), (5, 8)])
    return n("easy", f"The HCF of two numbers is {h} and their LCM is {h * a * b}. One number is {h * a}. Find the other.", "a × b = HCF × LCM", "a, b=the two numbers", [f"{h} × {h * a * b} / {h * a}"], f"{h} * {h * a * b} / {h * a}")


def logarithm():
    b, e = pick([2, 3, 5, 10]), R(2, 5)
    f = R(1, 3)
    return n("easy", f"Find log base {b} of {b ** e} plus log base {b} of {b ** f}.", "log(m) + log(n) = log(mn)", "m, n=the two numbers", [f"{b}^{e} = {b ** e}, so the first log is {e}", f"{b}^{f} = {b ** f}, so the second log is {f}"], f"{e} + {f}")


def cylinder():
    r, h = pick([7, 14, 21]), R(5, 20)
    return n("medium", f"Find the volume of a cylinder with radius {r} cm and height {h} cm. Use π = 22/7.", "V = πr²h", "r=radius; h=height", [f"22/7 × {r}² × {h}"], f"22 / 7 * {r} ** 2 * {h}", "cm³")


def rectangle():
    a, b = R(5, 30), R(5, 30)
    return n("easy", f"A rectangular field is {a} m by {b} m. Find the cost of fencing it at ₹12 per metre.", "Cost = 2(l + b) × rate", "l=length; b=breadth", [f"Perimeter = 2 × ({a} + {b}) = {2 * (a + b)} m"], f"2 * ({a} + {b}) * 12", "₹")


def height():
    d = R(2, 15) * 10
    a, t, e = pick([(45, "1", "1"), (60, "√3", "sqrt(3)"), (30, "1/√3", "1 / sqrt(3)")])
    return n("medium", f"From a point {d} m from the foot of a tower, the angle of elevation of the top is {a}°. Find the height, to 2 decimals.", "h = d × tan θ", "d=distance from the tower; θ=angle of elevation", [f"tan {a}° = {t}", f"h = {d} × {t}"], f"{d} * ({e})", "m")


def coordinate():
    a, b, (x, y, _) = R(-5, 5), R(-5, 5), pick([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)])
    return n("easy", f"Find the distance between ({a}, {b}) and ({a + x}, {b + y}).", "d = √((x₂ − x₁)² + (y₂ − y₁)²)", "x, y=coordinates of the points", [f"Differences are {x} and {y}", f"√({x * x} + {y * y})"], f"sqrt({x} ** 2 + {y} ** 2)")


def ap():
    a, d, k = R(1, 12), R(2, 9), R(10, 40)
    return n("easy", f"Find term number {k} of the arithmetic progression {a}, {a + d}, {a + 2 * d}, …", "aₙ = a + (n − 1)d", "a=first term; d=common difference; n=term number", [f"d = {d}", f"{a} + {k - 1} × {d}"], f"{a} + ({k} - 1) * {d}")


def ap_sum():
    a, d, k = R(1, 9), R(2, 6), R(10, 30)
    return n("medium", f"Find the sum of the first {k} terms of {a}, {a + d}, {a + 2 * d}, …", "S = n/2 × (2a + (n − 1)d)", "a=first term; d=common difference; n=number of terms", [f"{k}/2 × ({2 * a} + {k - 1} × {d})"], f"{k} / 2 * (2 * {a} + ({k} - 1) * {d})")


def gp():
    a, r, k = R(1, 6), R(2, 3), R(5, 8)
    return n("easy", f"Find term number {k} of the geometric progression {a}, {a * r}, {a * r * r}, …", "aₙ = a × rⁿ⁻¹", "a=first term; r=common ratio; n=term number", [f"r = {r}", f"{a} × {r}^{k - 1}"], f"{a} * {r} ** ({k} - 1)")


def gp_sum():
    a, r, k = R(1, 5), R(2, 3), R(4, 7)
    return n("medium", f"Find the sum of the first {k} terms of {a}, {a * r}, {a * r * r}, …", "S = a(rⁿ − 1) / (r − 1)", "a=first term; r=common ratio; n=number of terms", [f"{a} × ({r}^{k} − 1) / {r - 1}"], f"{a} * ({r} ** {k} - 1) / ({r} - 1)")


def team():
    a, b, x, y = R(5, 8), R(4, 7), R(2, 3), R(1, 2)
    return n("medium", f"In how many ways can {x} men and {y} women be chosen from {a} men and {b} women?", "Ways = C(m, x) × C(w, y)", "C=combinations; m=men; w=women", [f"C({a}, {x}) × C({b}, {y})"], f"comb({a}, {x}) * comb({b}, {y})")


def letters():
    w, e = pick([("APPLE", "factorial(5) / factorial(2)"), ("LEVEL", "factorial(5) / (factorial(2) * factorial(2))"), ("BANANA", "factorial(6) / (factorial(3) * factorial(2))"), ("TRAIN", "factorial(5)"), ("SUCCESS", "factorial(7) / (factorial(3) * factorial(2))"), ("MANGO", "factorial(5)"), ("COFFEE", "factorial(6) / (factorial(2) * factorial(2))")])
    return n("medium", f"In how many ways can the letters of {w} be arranged?", "Ways = n! / (p! × q! × …)", "n=number of letters; p, q=how often each repeated letter appears", [f"{len(w)} letters: divide by the factorial of each repeat"], e)


def probability_ball():
    a, b, c = R(2, 8), R(2, 8), R(1, 6)
    return n("easy", f"A bag has {a} red, {b} blue and {c} green balls. One ball is drawn. Find the probability that it is red, to 4 decimals.", "P = favourable / total", "favourable=red balls; total=all balls", [f"{a} / ({a} + {b} + {c})"], f"{a} / ({a} + {b} + {c})")


def probability_dice():
    s, w = pick([(7, 6), (8, 5), (9, 4), (6, 5), (5, 4), (10, 3), (11, 2)])
    return n("medium", f"Two fair dice are thrown. Find the probability that the sum is {s}, to 4 decimals.", "P = favourable / total", "favourable=pairs with this sum; total=6 × 6", [f"{w} of the 36 pairs give {s}"], f"{w} / 36")


def series():
    a, d = R(2, 9), R(2, 6)
    kind = pick(["add", "times", "square"])
    if kind == "add":
        x = [a]
        for i in range(5):
            x.append(x[-1] + d + i)
        return n("medium", f"Find the next number: {', '.join(map(str, x[:5]))}, ?", "Difference grows by 1 each time", "d=difference between neighbours", [f"Differences: {', '.join(str(d + i) for i in range(4))}, so add {d + 4}"], f"{x[4]} + {d + 4}")
    if kind == "times":
        r = R(2, 3)
        x = [a * r ** i for i in range(5)]
        return n("easy", f"Find the next number: {', '.join(map(str, x))}, ?", "Each term = previous × r", "r=fixed multiplier", [f"r = {r}"], f"{x[-1]} * {r}")
    return n("hard", f"Find the next number: {', '.join(str(i * i + d) for i in range(a, a + 5))}, ?", "Term = n² + c", "n=1, 2, 3…; c=fixed number", [f"Squares of {a} to {a + 4}, plus {d}"], f"{a + 5} ** 2 + {d}")


def clock_angle():
    h, m = R(1, 12), R(0, 5) * 10
    e = abs(30 * h - 5.5 * m)
    e2 = f"360 - {e:g}" if e > 180 else f"{e:g} * 1"
    return n("medium", f"Find the smaller angle between the hands of a clock at {h}:{m:02d}.", "Angle = |30H − 5.5M|", "H=hour; M=minutes", [f"|30 × {h} − 5.5 × {m}| = {e:g}°"] + ([f"More than 180°, so use 360 − {e:g}"] if e > 180 else []), e2, "degrees")


def direction():
    x, y, z = pick([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15)])
    a, b = pick([("north", "east"), ("south", "west"), ("east", "south"), ("west", "north")])
    return n("easy", f"Ravi walks {x} km {a}, then turns and walks {y} km {b}. How far is he from the start?", "Distance = √(a² + b²)", "a, b=the two walks at right angles", [f"√({x}² + {y}²)"], f"sqrt({x} ** 2 + {y} ** 2)", "km")


def folding():
    f, h = R(2, 5), R(1, 3)
    return n("easy", f"A paper is folded in half {f} times and {h} hole(s) are punched through all layers, away from the folds. How many holes are there after it is opened?", "Holes = punches × 2ⁿ", "n=number of folds", [f"Layers = 2^{f} = {2 ** f}", f"{h} × {2 ** f}"], f"{h} * 2 ** {f}")


def cubes():
    k = R(3, 7)
    f, e, s, t = pick([("exactly 3", f"8 * 1", "The 8 corner cubes", "easy"), ("exactly 2", f"12 * ({k} - 2)", "12 edges with n − 2 cubes each", "medium"), ("exactly 1", f"6 * ({k} - 2) ** 2", "6 faces with (n − 2)² cubes each", "medium"), ("no", f"({k} - 2) ** 3", "The hidden inner cube", "hard")])
    return n(t, f"A painted cube is cut into {k ** 3} equal small cubes. How many small cubes have {f} painted face{'' if f == 'exactly 1' else 's'}?", "Cut into n per edge: 8, 12(n − 2), 6(n − 2)², (n − 2)³", "n=small cubes along one edge", [f"n = {k}", s], e)


def sales():
    y = [R(8, 40) * 5 for _ in range(4)]
    names = ["2021", "2022", "2023", "2024"]
    text = "\n".join(f"{a}: {b}" for a, b in zip(names, y))
    if pick([True, False]):
        return n("easy", f"Cars sold by a showroom each year:\n{text}\nFind the average number sold per year.", "Average = Sum / Count", "Sum=all cars; Count=number of years", [f"Sum = {sum(y)}"], f"({' + '.join(map(str, y))}) / 4", "cars")
    i = R(0, 2)
    return n("medium", f"Cars sold by a showroom each year:\n{text}\nFind the percentage change from {names[i]} to {names[i + 1]}. Use a minus sign for a fall. Give 2 decimals.", "Change % = (New − Old) / Old × 100", "New=later year; Old=earlier year", [f"({y[i + 1]} − {y[i]}) / {y[i]} × 100"], f"({y[i + 1]} - {y[i]}) / {y[i]} * 100", "%")


def pie():
    p, t = R(2, 9) * 5, R(4, 40) * 200
    if pick([True, False]):
        return n("easy", f"In a pie chart, rent takes {p}% of the spending. Find the angle of its slice.", "Angle = P / 100 × 360", "P=percentage", [f"{p} / 100 × 360"], f"{p} / 100 * 360", "degrees")
    return n("medium", f"A pie chart shows a monthly spending of ₹{t}. The food slice is {p * 3.6:g}°. Find the money spent on food.", "Amount = Angle / 360 × Total", "Angle=slice angle; Total=all spending", [f"{p * 3.6:g} / 360 × {t}"], f"{p * 3.6:g} / 360 * {t}", "₹")


def ohm():
    i, r = R(2, 12), R(2, 30)
    return n("easy", f"A {i * r} V supply is connected to a {r} Ω resistor. Find the current.", "I = V / R", "V=voltage in volts; R=resistance in ohms; I=current in amperes", [f"{i * r} / {r}"], f"{i * r} / {r}", "A")


def ohm_parallel():
    a, b = pick([(6, 3), (12, 4), (20, 5), (10, 15), (30, 60), (12, 6)])
    return n("medium", f"Find the total resistance of {a} Ω and {b} Ω in parallel.", "R = R₁R₂ / (R₁ + R₂)", "R₁, R₂=the two resistances in ohms", [f"{a} × {b} / ({a} + {b})"], f"{a} * {b} / ({a} + {b})", "Ω")


def kirchhoff():
    a, b, c = R(2, 9), R(2, 9), R(1, 4)
    return n("easy", f"Currents of {a} A and {b} A flow into a node and {c} A flows out through one wire. Find the current in the only other wire flowing out.", "Sum in = Sum out", "in=currents entering the node; out=currents leaving", [f"{a} + {b} − {c}"], f"{a} + {b} - {c}", "A")


def transformer():
    k, s, v = R(2, 10), R(2, 9) * 20, R(5, 12) * 4
    return n("easy", f"A transformer has {s * k} primary turns and {s} secondary turns. The primary voltage is {v * k} V. Find the secondary voltage.", "Vs = Vp × Ns / Np", "V=voltage; N=number of turns", [f"{v * k} × {s} / {s * k}"], f"{v * k} * {s} / {s * k}", "V")


def opamp():
    a, k, v = R(1, 5), R(2, 10), R(1, 5) / 10
    return n("medium", f"An inverting op-amp has Rin = {a} kΩ and Rf = {a * k} kΩ. The input is {v} V. Find the output voltage.", "Vout = −(Rf / Rin) × Vin", "Rf=feedback resistor; Rin=input resistor", [f"Gain = −{k}", f"−{k} × {v}"], f"-({a * k} / {a}) * {v}", "V")


def search_steps():
    e = R(4, 12)
    return n("medium", f"At most how many comparisons does binary search need on a sorted list of {2 ** e - 1} items?", "Steps = log₂(n + 1)", "n=number of items", [f"log₂({2 ** e})"], f"log2({2 ** e})")


def tree_nodes():
    h = R(3, 8)
    return n("easy", f"What is the largest number of nodes in a binary tree with {h} levels?", "Nodes = 2ʰ − 1", "h=number of levels", [f"2^{h} − 1"], f"2 ** {h} - 1")


def graph_edges():
    k = R(5, 20)
    return n("easy", f"How many edges does a complete undirected graph with {k} vertices have?", "E = n(n − 1) / 2", "n=number of vertices", [f"{k} × {k - 1} / 2"], f"{k} * ({k} - 1) / 2")


def array_address():
    b, i, s = R(10, 40) * 100, R(3, 20), pick([2, 4, 8])
    return n("easy", f"An array starts at address {b} and each item uses {s} bytes. Find the address of the item at index {i} (the first index is 0).", "Address = Base + i × size", "Base=first address; i=index; size=bytes per item", [f"{b} + {i} × {s}"], f"{b} + {i} * {s}")


def subnet():
    p = R(24, 29)
    return n("medium", f"How many usable host addresses does an IPv4 /{p} subnet have?", "Hosts = 2^(32 − p) − 2", "p=prefix length", [f"2^{32 - p} − 2", "Two addresses are kept for the network and broadcast."], f"2 ** (32 - {p}) - 2")


def paging():
    k, p = R(4, 64), pick([1, 2, 4])
    return n("easy", f"A process needs {k * p} KB of memory. The page size is {p} KB. How many pages does it need?", "Pages = Process size / Page size", "size=in KB", [f"{k * p} / {p}"], f"{k * p} / {p}", "pages")


def waiting():
    b = [R(2, 9) for _ in range(3)]
    return n("medium", f"Processes P1, P2 and P3 arrive together with burst times {b[0]}, {b[1]} and {b[2]} ms. Find the average waiting time with First Come First Served, to 2 decimals.", "Average = (0 + B₁ + (B₁ + B₂)) / 3", "B=burst times", [f"Waits: 0, {b[0]}, {b[0] + b[1]}"], f"(0 + {b[0]} + {b[0]} + {b[1]}) / 3", "ms")


# Topic words -> makers. The first line that matches is used.
NUMBERS = [
    (r"percentage", [percent_of, percent_change, percent_successive]),
    (r"profit|discount", [profit, profit_discount]),
    (r"compound interest", [compound_interest]), (r"simple interest", [simple_interest, simple_rate]),
    (r"ratio", [ratio]), (r"mixture|alligation", [mixture]), (r"partnership", [partnership]),
    (r"average", [average, average_new]), (r"\bages?\b", [ages]),
    (r"time and work", [work_two, work_men]), (r"pipe|cistern", [pipes, pipes_fill]),
    (r"train", [train_pole, train_bridge, train_meet]), (r"boat", [boat, boat_still]),
    (r"speed", [speed, speed_average]), (r"number system", [number_sum, number_unit]),
    (r"\bhcf\b|\blcm\b", [lcm_hcf]), (r"logarithm", [logarithm]), (r"mensuration", [cylinder, rectangle]),
    (r"height and distance", [height]), (r"coordinate geometry", [coordinate]),
    (r"arithmetic progression", [ap, ap_sum]), (r"geometric progression", [gp, gp_sum]),
    (r"permutation|combination", [team, letters]), (r"probability", [probability_ball, probability_dice]),
    (r"number series|pattern completion", [series]), (r"clock", [clock_angle]), (r"direction sense", [direction]),
    (r"paper folding", [folding]), (r"cubes", [cubes]), (r"bar chart|line graph|data table", [sales]),
    (r"pie chart", [pie]), (r"ohm", [ohm, ohm_parallel]), (r"kirchhoff", [kirchhoff]),
    (r"transformer", [transformer]), (r"operational amplifier|op-?amp", [opamp]),
    (r"binary search tree|binary tree|heap data", [tree_nodes]), (r"binary search|time complexity", [search_steps]),
    (r"graph data|graph theory", [graph_edges]), (r"^arrays?$", [array_address]), (r"subnet|ip address", [subnet]),
    (r"paging|virtual memory", [paging]), (r"process scheduling|cpu scheduling", [waiting]),
]


TEMPLATES = read_templates()


def clean(topic):
    return " ".join(topic.lower().replace("&", "and").replace("’", "'").split())


def _find(table, topic):
    topic = clean(topic)
    return next((value for words, value in table if re.search(words, topic)), [])


def _all(tables, topic):
    """Everything that fits the topic, from several tables."""
    topic, found = clean(topic), []
    for table in tables:
        found += [item for words, items in table if re.search(words, topic) for item in items if item not in found]
    return found


def _makers(topic):
    return _find(NUMBERS, topic) + _find(TEMPLATES, topic)


def _programs(topic):
    return _find(PROGRAMS, topic) + _all([MORE_PROGRAMS], topic)


def _problems(topic):
    first = _find(PROBLEMS, topic)
    return first + [p for p in _all([MORE_PROBLEMS], topic) if p not in first]


def has_topic(topic):
    return any(find(topic) for find in (_makers, _programs, _problems)) or bool(_find(CHOICES, topic)) or bool(bank_concepts.find(clean(topic)))


def notes(topic):
    """Formulas to show on the topic page."""
    seen = {}
    for maker in _find(NUMBERS, topic):
        q = maker()
        seen[q["formula"]] = {"formula": q["formula"],
                              "meaning": ", ".join(f"{s['symbol']} is {s['meaning']}" for s in q["symbols"])}
    return list(seen.values())


def make(topic, section, difficulty):
    """Lists of built-in questions, one list for each kind. The caller takes from them in turn.

    May repeat; the caller removes repeats.
    """
    return _own_kinds(topic, section, difficulty) + bank_concepts.make(clean(topic), section, _choice)


def _own_kinds(topic, section, difficulty):
    if section == "quantitative":
        return [_numbers(topic, difficulty)]
    if section == "mcq":
        return [map(_choice, _mixed(_find(CHOICES, topic))), map(_as_mcq, _numbers(topic, difficulty)),
                _which_formula(topic, difficulty)]
    if section == "theory":
        return [_explain_formula(topic, difficulty)]
    if section == "output":
        return [(_program(*p) for p in _by_level(_programs(topic), difficulty, lambda p: p[0]))]
    if section == "coding":
        return [(dict(p) for p in _by_level(_problems(topic), difficulty, lambda p: p["difficulty"]))]
    return []


def _mixed(items):
    return random.sample(items, len(items))


def _by_level(items, difficulty, level):
    """Random order, but the asked difficulty comes first."""
    return sorted(_mixed(items), key=lambda item: difficulty not in ("mixed", level(item)))


def _numbers(topic, difficulty):
    """Every kind of number problem once, then again with new numbers."""
    for _ in range(4):
        yield from _by_level([maker() for maker in _makers(topic)], difficulty, lambda q: q["difficulty"])


def _explain_formula(topic, difficulty):
    for q in _numbers(topic, difficulty):
        meanings = "\n".join(f"{s['symbol']} = {s['meaning']}" for s in q["symbols"])
        yield {"question": f"Which formula solves this kind of problem? Explain each symbol.\n{q['question']}",
               "answer": f"{q['formula']}\n{meanings}", "difficulty": q["difficulty"]}


def _which_formula(topic, difficulty):
    """An MCQ about the method. Formulas for the same quantity are left out, because they could also be right."""
    quantity = lambda formula: re.split(r"[=:]", formula)[0].strip().lower()
    formulas = {q["formula"] for q in _numbers(topic, "mixed") if "=" in q["formula"]}
    for q in _numbers(topic, difficulty):
        right = q["formula"]
        wrong = {quantity(f): f for f in _mixed(sorted(formulas)) if quantity(f) != quantity(right)}
        if right not in formulas or len(wrong) < 3:
            continue
        options = random.sample([right, *random.sample(list(wrong.values()), 3)], 4)
        yield {"question": f"Which formula gives the answer directly?\n{q['question']}", "difficulty": q["difficulty"],
               "options": options, "correct_index": options.index(right),
               "option_reasons": ["\n".join(["This formula fits.", *q["steps"]]) if o == right
                                  else f"This finds something else. Use: {right}" for o in options]}


def _as_mcq(q):
    """A number problem with four options. The wrong ones are close, or a usual slip."""
    right = q["final_value"]
    whole = right == int(right)
    near = [right * f for f in (0.5, 0.8, 0.9, 1.1, 1.2, 1.25, 1.5, 2)] + ([right + d for d in (-3, -2, -1, 1, 2, 3)] if whole else [])
    limit = 1 if "robability" in q["question"] else float("inf")
    options = []
    for value in random.sample(near, len(near)):
        value = round(value) if whole else round(value, 2 if abs(right) >= 1 else 4)
        if value != right and value not in options and (value >= 0) == (right >= 0) and value < limit:
            options.append(value)
    while len(options) < 3:
        options.append(round(right + len(options) + 4, 2))
    options = random.sample([right, *options[:3]], 4)
    working = "\n".join([q["formula"], *q["steps"]])
    return {"question": q["question"], "difficulty": q["difficulty"],
            "options": [f"{v:g} {q['unit']}".strip() if abs(v) < 1e6 else f"{v:.0f} {q['unit']}".strip() for v in options],
            "correct_index": options.index(right),
            "option_reasons": [working if v == right else f"The working gives {right:g}." for v in options]}


def _choice(line):
    question, right, *wrong, reason = [part.strip() for part in line.split("|")]
    options = random.sample([right, *wrong], 4)
    return {"question": question, "options": options, "correct_index": options.index(right),
            "option_reasons": [reason if o == right else f"The answer is {right}. {reason}" for o in options]}


def run_program(code):
    """Run one of OUR programs (never code from the web) and record every line. Returns (output, trace)."""
    import sys
    printed, trace, waiting, lines = [], [], {}, code.splitlines()

    def show(*values, sep=" ", end="\n"):
        printed.append(sep.join(map(str, values)) + end)

    def watch(frame, event, arg):
        if frame.f_code.co_filename != "<practice>":
            return None
        # When the next line starts, we know the values after the line before it.
        if frame in waiting:
            values = {k: v for k, v in frame.f_locals.items() if k not in ("print", "__builtins__") and not callable(v) and not hasattr(v, "__loader__")}
            waiting.pop(frame)["values"] = ", ".join(f"{k}={v!r}" for k, v in values.items() if " at 0x" not in repr(v)) or "-"
        if event == "line" and len(trace) < 14:
            waiting[frame] = {"line": lines[frame.f_lineno - 1].strip(), "values": "-", "note": f"Line {frame.f_lineno}"}
            trace.append(waiting[frame])
        return watch

    old = sys.gettrace()
    sys.settrace(watch)
    try:
        exec(compile(code, "<practice>", "exec"), {"print": show})
    finally:
        sys.settrace(old)
    return "".join(printed).rstrip("\n"), trace


def _program(level, code, explanation):
    answer, trace = run_program(code)
    return {"question": "What does this program print?", "difficulty": level, "language": "Python", "code": code,
            "answer": answer, "explanation": explanation, "trace": trace, "verified": True}
