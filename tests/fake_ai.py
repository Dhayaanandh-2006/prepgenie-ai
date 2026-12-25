"""A pretend AI for tests: fixed answers, no internet, no cost."""

Q = {
    "mcq": [
        dict(question="Which law links voltage, current and resistance?", options=["Ohm's law", "Hooke's law", "Boyle's law", "Snell's law"],
             correct_index=0, option_reasons=["It states V = I × R.", "It is about springs.", "It is about gases.", "It is about light."]),
        dict(question="What is the SI unit of resistance? <img src=x onerror=alert(1)>", options=["Volt", "Ohm", "Ampere", "Watt"],
             correct_index=1, option_reasons=["Unit of voltage.", "Named after Georg Ohm.", "Unit of current.", "Unit of power."]),
        # The second solver disagrees with this one, so it must be thrown away:
        dict(question="WRONG KEY: which quantity is measured in amperes?", options=["Charge", "Voltage", "Current", "Power"],
             correct_index=0, option_reasons=["a", "b", "c", "d"]),
    ],
    "quantitative": [
        dict(question="A 12 V battery is connected to a 4 Ω and a 2 Ω resistor in series. Find the current.", formula="I = V / (R₁ + R₂)",
             symbols=[dict(symbol="I", meaning="Current in amperes (A)"), dict(symbol="V", meaning="Voltage in volts (V)"), dict(symbol="R₁, R₂", meaning="Resistances in ohms (Ω)")],
             steps=["Total resistance = 4 + 2 = 6 Ω", "I = 12 / 6 = 2 A"], expression="12 / (4 + 2)", final_value=2, unit="A"),
    ],
    "theory": [dict(question="State Ohm's law and its main condition.", answer="The current through a conductor is proportional to the voltage across it.\nThis holds when the temperature stays constant.")],
    "long": [dict(question="Explain Ohm's law with its limits.", parts=[dict(heading="Statement", text="V = I × R at constant temperature."), dict(heading="Limits", text="Diodes and filament lamps do not follow it.")], example="A 10 Ω heater on 230 V draws 23 A.")],
    "interview": [dict(question="Is a diode ohmic? Why?", answer="No. Its V-I graph is not a straight line.", follow_ups=[dict(question="What does the slope of a V-I graph show?", answer="The resistance, if V is on the vertical axis.")])],
    "output": [dict(question="What does this program print?", language="Python", code="v = 12\nr = 4\nprint(v / r)", answer="3.0", explanation="The / operator always gives a float.",
                    trace=[dict(line="v = 12", values="v=12", note="Save the voltage"), dict(line="r = 4", values="v=12, r=4", note="Save the resistance"), dict(line="print(v / r)", values="v=12, r=4", note="Prints 3.0")])],
    "coding": [dict(question="Read a list of series resistors and return the total resistance.", examples=[dict(input="[2, 3, 5]", output="10")], hints=["Series resistances add up.", "Use a running total."], language="Python",
                    solution="def total(rs):\n    # add every resistor\n    return sum(rs)", explanation="sum() visits each value once.", time_complexity="O(n), because each value is read once.", space_complexity="O(1)")],
    "blanks": [dict(question="The slope of a V-I graph gives the ____ of the conductor.", answer="resistance", accepted=[], explanation="R = V / I.")],
    "truefalse": [dict(question="Doubling the voltage across a fixed resistor halves the current.", correct=False, explanation="It doubles the current, because I = V / R.")],
    "assertion": [dict(question="Choose the correct option for this assertion and reason.", assertion="A filament lamp is non-ohmic.", reason="Its resistance changes as it heats up.", correct_index=0, explanation="Heating raises the resistance, so the graph curves.")],
}
CORRECT = {"mcq": ["Ohm's law", "Ohm", "Current"], "quantitative": ["2"], "output": ["3.0"], "blanks": ["Resistance"], "truefalse": ["False"], "assertion": ["A"]}


class FakeAI:
    def __init__(self, unsuitable=()):
        self.unsuitable, self.prompts = unsuitable, []

    def research(self, topic):
        return [dict(title=f"{topic}: page {i}", url=f"https://example.org/{i}", facts=["V = I × R", "Resistance is measured in ohms"]) for i in range(1, 5)]

    def ask_json(self, prompt, schema, purpose):
        from pipeline.sections import SECTIONS
        self.prompts.append((purpose, prompt))
        action, _, name = purpose.partition(" ")
        section = next((k for k, s in SECTIONS.items() if s["name"] == name), None)
        if purpose == "Topic summary":
            return dict(explanation="Ohm's law links voltage, current and resistance.\nMore voltage pushes more current. More resistance lets less current through.",
                        formulas=[dict(formula="V = I × R", meaning="V is voltage (V), I is current (A), R is resistance (Ω)")],
                        key_points=["The temperature must stay constant.", "The V-I graph is a straight line through zero."],
                        sections=[dict(section=k, suitable=k not in self.unsuitable, reason="This topic has no programming content.") for k in SECTIONS])
        if action == "Write":
            return dict(questions=[dict(q, difficulty="easy", source_number=1) for q in Q[section]])
        if action == "Check":
            if section not in CORRECT:
                return dict(answers=[dict(number=1, answer="A second written answer.")])
            answers = []
            for n, block in enumerate(prompt.split("Question ")[1:], 1):
                # Find which question this is, then its correct answer.
                i = next(i for i, q in enumerate(Q[section]) if q["question"] in block)
                text = CORRECT[section][i]
                if section == "mcq":            # options were shuffled: find the letter in the prompt
                    text = next(line[0] for line in block.splitlines() if line[1:] == ") " + text)
                answers.append(dict(number=n, answer=text))
            return dict(answers=answers)
        return dict(results=[dict(number=n, agree=True) for n in range(1, 9)])
