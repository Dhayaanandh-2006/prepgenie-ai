"""The formula sheets and word lists. They come from the same lines as the questions, so both always fit together."""
from functools import lru_cache

from pipeline.bank_concepts import GROUPS
from pipeline.bank_numbers import read_templates

NAMES = {r"\bages?\b": "Ages", r"\bhcf\b|\blcm\b": "HCF and LCM", "profit|discount": "Profit, loss and discount", "mixture|alligation": "Mixtures", "pipe|cistern": "Pipes and cisterns", "train": "Trains", "boat": "Boats and streams",
         "speed": "Speed, time and distance", "permutation|combination": "Permutations and combinations", "number series|pattern completion": "Number series", "clock": "Clocks",
         "bar chart|line graph|data table": "Charts and tables", "ohm": "Ohm's law", "kirchhoff": "Kirchhoff's laws", "operational amplifier|op-?amp": "Op-amps", "transformer": "Transformers",
         "binary search tree|binary tree|heap data": "Trees and heaps", "binary search|time complexity": "Searching and time complexity", "graph data|graph theory": "Graphs", "^arrays?$": "Arrays",
         "subnet|ip address": "IP addresses and subnets", "paging|virtual memory": "Paging", "process scheduling|cpu scheduling": "CPU scheduling", "ratio": "Ratio and proportion", "average": "Averages", "logarithm": "Logarithms"}
# The first number topic that no longer belongs to aptitude is "ohm"
WORDS = [("sql", "Databases"), ("operating system", "Operating systems"), ("osi", "Computer networks"), ("oops?", "Object oriented programming"), ("data structure", "Data structures"),
         ("^algorithm", "Algorithms"), (r"\bc\b", "C"), (r"c\+\+", "C++"), (r"\bjava\b", "Java"), (r"\bpython\b", "Python")]


@lru_cache(maxsize=1)
def sheets():
    """[(part, [(title, symbols, [lines])])]. A line is (formula, "") or (word, meaning)."""
    aptitude, technical, part = [], [], None
    for words, makers in read_templates():
        part = technical if words == "ohm" or part is technical else aptitude
        # maker.args = symbols, level, question, numbers, calculation, unit, formula
        formulas = list(dict.fromkeys(maker.args[6] for maker in makers))
        part.append((NAMES.get(words, words.capitalize()), makers[0].args[0].replace("=", " = ").replace(";", ","), [(f, "") for f in formulas]))
    lists = []
    for start, title in WORDS:
        group = next(g for words, g in GROUPS if start.strip("^") in words)
        lists.append((title, "", list(group["="])))
    return [("Aptitude formulas", aptitude), ("Technical formulas", technical), ("Important words", lists)]
