"""Says in simple words what each line of a C, C++, Java or Python program does. No AI: it knows common patterns."""
import re

V = r"[\w.\[\]*&>()+-]+?"
PATTERNS = [(re.compile(p), words) for p, words in [
    (r"^#include\s*[<\"]([\w./]+)", "Brings in the library {0}, so its functions can be used."),
    (r"^(?:import|from)\s+([\w.*]+)", "Brings in {0}, so it can be used."),
    (r"^using namespace std", "Lets you write cout instead of std::cout."),
    (r"\b(?:int|void)\s+main\s*\(", "The program starts here."),
    (r"^(?:public |private |static |final )*class\s+(\w+)", "Starts the class {0}. In Java, all code lives in a class."),
    (r"^def\s+(\w+)\((.*?)\)", "Starts the function {0}. It gets: {1}."),
    (r"^for\s*\(\s*(?:int |long |size_t )?(.*?);(.*?);(.*?)\)\s*\{?(.*)", "A loop. First: {0}. It goes on while {1}. After each round: {2}."),
    (r"^for\s*\(\s*[\w<>]+\s*&?\s*(\w+)\s*:\s*(.*?)\)", "Takes each value of {1}, one after the other, as {0}."),
    (r"^for\s+(.+?)\s+in\s+range\((.+)\):", "A loop. {0} counts through range({1}). The end value itself is not used."),
    (r"^for\s+(.+?)\s+in\s+(.+):", "Takes each value of {1}, one after the other, as {0}."),
    (r"^while\s*\(?(.*?)\)?\s*[:{]?$", "Repeats the block as long as this is true: {0}."),
    (r"^(?:\}\s*)?(?:else if|elif)\s*\(?(.*?)\)?\s*[:{]?$", "Otherwise, if this is true: {0}, does the block."),
    (r"^if\s*\(?(.*?)\)?\s*[:{]?$", "Does the block only if this is true: {0}."),
    (r"^if\s*\((.*)\)\s*(.+)", "If this is true: {0}, does this: {1}"),
    (r"^(?:\}\s*)?else\b", "Does this block if the condition above was false."),
    (r"\bscanf\s*\((.*)\)", "Reads input from the keyboard: {0}. The & means “store it at the place of this variable”."),
    (r"\bcin\s*>>\s*(.*?);", "Reads input into {0}."),
    (r"^(.+?)\s*=\s*map\(\s*(\w+)\s*,\s*input\(\)\.split\(\)\s*\)", "Reads one line, splits it at the spaces, changes each part with {1}() and saves the parts in {0}."),
    (r"^(\w+)\s*=\s*(?:list\(map\(\s*(\w+)|\[\s*(\w+)\().*\binput\(\)\.split\(", "Reads one line, splits it at the spaces and saves all the parts as the list {0}."),
    (r"^(\w+(?:\s*,\s*\w+)+)\s*=\s*(.+)$", "Puts several values at once: {1} go into {0}, in the same order."),
    (r"^(\w+)\s*=\s*.*\binput\(", "Reads a line of input and saves it in {0}."),
    (r"\bprintf\s*\((.*)\)", "Prints: {0}. Parts like %d are replaced by the values after the text."),
    (r"\bcout\s*<<\s*(.*?);", "Prints {0}."),
    (r"\bSystem\.out\.print(?:ln|f)?\s*\((.*)\)", "Prints: {0}"),
    (r"^print\((.*)\)", "Prints: {0}"),
    (r"^return\s*(.*?);?$", "Ends the function and gives back {0}."),
    (r"^break;?$", "Leaves the loop now."),
    (r"^continue;?$", "Skips the rest and starts the next round of the loop."),
    (rf"^({V})\+\+;$|^\+\+({V});$", "Adds 1 to {0}."),
    (rf"^({V})--;$|^--({V});$", "Takes 1 away from {0}."),
    (rf"^({V})\s*([-+*/%])=\s*(.+?);?$", "Changes {0}: {0} = {0} {1} {2}."),
    (r"^(?:const |static |final )*(int|long long|long|char|float|double|bool|boolean|String|string|unsigned int|var|auto)\s*(\*?\s*\w+)\s*((?:\[.*?\])+)\s*(?:=\s*(.*?))?;", "Makes the array {1} with places {2}. Positions start at 0."),
    (r"^(?:const |static |final )*(int|long long|long|char|float|double|bool|boolean|String|string|unsigned int|var|auto)\s*\*\s*(\w+)\s*=\s*(.*?);", "{1} is a pointer. It stores a place in memory: {2}."),
    (r"^(?:const |static |final )*(int|long long|long|char|float|double|bool|boolean|String|string|unsigned int|var|auto)\s+(.*?);", "Makes variables of type {0}: {1}."),
    (r"^(?:static |public |private )*[\w<>\[\]*]+\s+\*?(\w+)\s*\((.*?)\)\s*\{$", "Starts the function {0}. It gets: {1}."),
    (rf"^({V})\s*=\s*([^=].*?);?$", "Puts {1} into {0}."),
    (r"^([\w.]+)\((.*)\);?$", "Calls {0} with: {1}."),
]]


def explain_code(code, most=40):
    rows = []
    for number, line in enumerate(code.split("\n"), 1):
        plain = re.sub(r"//.*|/\*.*?\*/|^\s*#(?!include).*", "", line).strip()
        if not re.search(r"\w", plain):
            continue
        for pattern, words in PATTERNS:
            if match := pattern.search(plain):
                parts = [(g or "").strip().rstrip("{").strip() or "nothing" for g in match.groups() if g is not None or not plain.startswith(("++", "--"))]
                rows.append(f"Line {number}: {plain}\n   {words.format(*parts)}")
                break
        else:
            rows.append(f"Line {number}: {plain}\n   I do not know this kind of line.")
        if len(rows) == most:
            rows.append("… The rest of the code is not explained here.")
            break
    return "\n".join(rows)
