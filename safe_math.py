"""A tiny calculator that recalculates numerical answers WITHOUT using eval().

eval() would run any Python code. Here we turn the text into a syntax tree (ast)
and allow only numbers, + - * / ** and a short list of math functions.
Anything else raises ValueError.
"""
import ast
import math
import operator

OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv,
}
FUNCTIONS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "log": math.log, "log10": math.log10, "log2": math.log2, "exp": math.exp,
    "radians": math.radians, "degrees": math.degrees, "abs": abs,
    "factorial": math.factorial, "comb": math.comb, "perm": math.perm,
}
CONSTANTS = {"pi": math.pi, "e": math.e}


def safe_calculate(text):
    if len(text) > 300:
        raise ValueError("Expression is too long")
    try:
        result = float(_solve(ast.parse(text.strip().replace("^", "**"), mode="eval").body))
    except ValueError:
        raise
    except Exception as error:   # bad syntax, divide by zero, overflow...
        raise ValueError(f"Cannot calculate: {error}") from error
    if not math.isfinite(result):
        raise ValueError("Result is not a normal number")
    return result


def _solve(node):
    """Solve one part of the tree. It calls itself for the smaller parts."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in CONSTANTS:
        return CONSTANTS[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = _solve(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp):
        left, right = _solve(node.left), _solve(node.right)
        if isinstance(node.op, ast.Pow):
            # Floats overflow with an error; huge whole numbers would freeze the server.
            return float(left) ** float(right)
        if type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        values = [_solve(arg) for arg in node.args]
        if node.func.id in ("factorial", "comb", "perm"):
            if any(v != int(v) or not 0 <= v <= 170 for v in values):
                raise ValueError("Number is too big or not whole")
            values = [int(v) for v in values]
        if node.func.id in FUNCTIONS:
            return FUNCTIONS[node.func.id](*values)
    raise ValueError("This expression is not allowed")


def close_enough(a, b, tolerance=0.02):
    """True when two numbers match within 2%, so small rounding is accepted."""
    return math.isclose(a, b, rel_tol=tolerance, abs_tol=1e-9)
