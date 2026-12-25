"""Option C: no AI at all. Search the web, then build questions from the sentences found.

Number, reasoning and code questions come from the built-in practice (pipeline/bank.py). The other
answers are sentences or words copied from a page.
"""
import json
import random
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from ai import web_pages
from ai.errors import AIError, BadOutput
from pipeline import bank
from pipeline.bank_text import ARTICLES
from pipeline.duplicates import SAME, full_text, pattern, similarity
from pipeline.sections import COMPANY_CLAIM, SECTIONS

SMALL_WORDS = set(
    "about above after again also although always among another because been before being below "
    "between both called cannot could does doing done down during each either every example first "
    "from function given gives have having here however into itself just known like made make makes "
    "many more most much must never often only other others over same several should show shows since "
    "some such than that their them then there therefore these they this those three through thus "
    "together under unless until upon used uses using various very well were what when where whether "
    "which while will with within without would your different called means refers defined following "
    "otherwise called important common commonly usually general generally based number large small".split())
# "Ohm's law is ...", "A stack is ..."
DEFINITION = re.compile(
    r"^(?:(?:The|A|An) )?(?P<term>[A-Z a-z0-9'’()\-]{3,45}?) "
    r"(?P<verb>is|are|refers to|is defined as) (?P<rest>(?:an?|the|defined|used|known|one) .+)$")
BECAUSE = re.compile(r"^(.{25,}?),? because (?!of )([^,]{20,}.*)$")
WEAK_START = re.compile(r"used|known|one|an? (?:example|modern|basic|common|fundamental topic|special case)")
# Life stories and worked examples from the pages. They are true, but they do not teach the topic.
OFF_TOPIC = re.compile(
    r"\b(?:born|parents|father|mother|son|daughter|family|friend|advised|Rs|simulation|January|February|April|June|July|"
    r"August|September|October|November|December|century|Greek|Latin|histor(?:y|ies|ian))\b|₹|"
    r"\b\d+ (?:days?|hours?|minutes?|men|women|workers|litres|km|marks|years?)\b|"
    r"^(?:If [A-Z]|With the help|Run|See|Try|Note|Otherwise|Inside|Compare|A simple|For such|Whereas|A man|Two )")
NOT_A_TERM = re.compile(
    r"^(?:any|every|no|where|next|special case|let|to|how|why|only|simple|main|same|following|it|this|that|these|those|there|they|he|she|we|you|here|what|which|one|if|when|in|on|at|"
    r"for|as|to|by|with|so|but|and|or|its|their|our|your|another|such|some|each|all|both|first|second|third|last|latter|former|example|result|"
    r"unit|most|many|other)\b"
    r"|\b(?:that|which|where|who|can|may|will|has|have|called|example|following|below|above|and|or|of|the|is|are|not)$"
    r"|\b(?:that|which|where|who|example|next|simple)\b", re.I)


class WebOnly:
    def research(self, topic):
        # Free search engines often block programs, so Wikipedia is always used too.
        pages, failed = [], 0
        for search in (_articles, web_pages.search):
            try:
                pages += [p for p in search(topic) if p["url"] not in {q["url"] for q in pages}
                          and (search is _articles or _fits(topic, p["title"]))]
            except Exception:          # ddgs has many error types; all mean "search failed"
                failed += 1
        pages = pages[:12]
        with ThreadPoolExecutor(6) as pool:       # read 6 pages at a time
            texts = list(pool.map(lambda page: web_pages.read_page(page["url"]), pages))
        sources = []
        for page, text in zip(pages, texts):
            facts = pick_facts(topic, text)
            if len(facts) >= 3:
                sources.append({**page, "facts": facts})
        if not sources and not bank.has_topic(topic):
            raise AIError("Web search failed. Check your internet, or wait a few minutes." if failed else
                          "No good pages were found for this topic. Check the spelling or be more specific.")
        return sources[:5]

    def summarise(self, topic, sources):
        """The same shape as pipeline.research.summarise()."""
        facts = [fact for source in sources for fact in source["facts"]]
        # Sentences that define the topic itself come first.
        facts.sort(key=lambda fact: not _defines(fact, topic))
        return {
            "explanation": "\n".join(facts[:4]) or "Practise this topic with the built-in questions below.",
            "formulas": bank.notes(topic), "key_points": facts[4:10],
            "sections": {key: {"suitable": True, "reason": ""} for key in SECTIONS},
        }

    def write_questions(self, topic, section, difficulty, count, sources, old):
        """old: every saved question of this topic, so that no kind of question comes back."""
        level = "medium" if difficulty == "mixed" else difficulty
        sources = [{**s, "facts": [f for f in s["facts"] if is_clear(f)]} for s in sources if not _other_language(topic, s["title"])]   # older topics had looser rules
        here = [q for q in old if q["section"] == section]
        made, texts = [], [full_text(q) for q in here]
        used = "\n".join(json.dumps(q, ensure_ascii=False) for q in old if q["section"] != "long")
        # First only ideas that are new in the whole topic. If that is not enough, new in this section.
        openings, limit = Counter(), max(1, count // 4)       # not 8 times "Which word completes..."
        for strict in (True, False):
            patterns = {pattern(q) for q in [*(old if strict else here), *made]}
            for q in _in_turn(topic, section, difficulty, level, sources):
                if len(made) == count:
                    return made
                fact, text = q.pop("fact", None), full_text(q)
                if section == "truefalse":
                    fact = None            # few facts can be made false, so a used one is fine here
                if pattern(q) in patterns or (fact and strict and json.dumps(fact, ensure_ascii=False)[1:-1] in used):
                    continue
                if q["source_number"] and any(similarity(text, t) >= SAME for t in texts):
                    continue
                opening = " ".join(q["question"].split()[:4])
                if section == "mcq" and q["source_number"] and openings[opening] == limit:
                    continue
                openings[opening] += 1
                patterns.add(pattern(q))
                texts.append(text)
                made.append(q)
                used += "\n" + json.dumps(q, ensure_ascii=False)
        if not made:
            raise BadOutput(WHY_NOT.get(section, "The pages found have no more sentences that fit this type."))
        return made


def _other_language(topic, title):
    """'C Sharp' is found for "c program", but it is a different language."""
    return "c sharp" in title.lower() and not re.search(r"c#|sharp|\.net", topic.lower())


def _in_turn(topic, section, difficulty, level, sources):
    """One question of each kind, then a second one of each kind, and so on."""
    ready = [map(lambda q: {"source_number": 0, "difficulty": level, **q}, kind) for kind in bank.make(topic, section, difficulty)]
    found = _from_facts(topic, section, sources, level)
    random.shuffle(ready)
    random.shuffle(found)
    # Theory reads best from the pages; everywhere else the built-in questions go first.
    kinds = found + ready if section == "theory" else ready + found
    while kinds:
        for kind in list(kinds):
            q = next(kind, None)
            if q:
                yield q
            else:
                kinds.remove(kind)


WHY_NOT = {
    "quantitative": "There are no more built-in number problems for this topic.",
    "output": "There are no more built-in programs for this topic.",
    "coding": "There are no more built-in coding problems for this topic.",
}


def _articles(topic):
    """Wikipedia pages. Topics from the browser have fixed articles, so 'Boats and Streams' is not a band."""
    if bank.clean(topic) in ARTICLES:
        return [web_pages.wikipedia_page(title) for title in ARTICLES[bank.clean(topic)].split("|") if title]
    pages = web_pages.search_wikipedia(topic)
    return pages[:1] + [p for p in pages[1:] if _fits(topic, p["title"], all)]


def _fits(topic, title, how=any):
    """Does the page title share words with the topic?"""
    words = [w[:5] for w in re.findall(r"[a-z+#]+", topic.lower()) if len(w) > 3] or [topic.lower()]
    return how(w in title.lower() for w in words)


def _from_facts(topic, section, sources, level):
    """One generator for each kind of question."""
    facts = [(number, fact) for number, source in enumerate(sources, 1) for fact in source["facts"]]
    texts = [fact for _, fact in facts]
    terms = key_terms(texts) if section in ("mcq", "blanks") else []

    def run(maker):
        for number, fact in random.sample(facts, len(facts)):
            q = maker(fact, texts, terms)
            if q:
                yield {"fact": fact, "source_number": number, "difficulty": level, **q}

    kinds = [run(maker) for maker in MAKERS.get(section, [])]
    if section == "long":
        kinds.append(q | {"difficulty": level} for q in _make_long(topic, sources))
    return kinds


# --- Finding useful sentences ---
def pick_facts(topic, text):
    """Up to 20 clear sentences about the topic, definitions first."""
    topic_words = [w for w in re.findall(r"\w+", topic.lower()) if len(w) > 2] or [topic.lower()]
    found = []
    for line in text.splitlines():
        line = re.sub(r"\[[^\]]{1,20}\]", "", line)              # remove [1] and [citation needed]
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", line):
            sentence = " ".join(sentence.split())
            if (is_clear(sentence) and sentence not in found
                    and (DEFINITION.match(sentence) or any(w in sentence.lower() for w in topic_words))):
                found.append(sentence)
    found.sort(key=lambda s: (not _term(s), not any(w in s.lower() for w in topic_words)))
    return found[:20]


def is_clear(sentence):
    """Skip headings, menus, code, questions, and sentences that point at something else."""
    return (50 <= len(sentence) <= 260 and sentence[0].isupper() and sentence.endswith(".")
            and not re.search(r"[|{}<>=;\\_]|https?:|\b(?:click|subscribe|cookies?|login|sign up|"
                              r"tutorial|article|course|chapter|we|you|your|our|I|figure|above|below|"
                              r"exams?|candidates?|aspirants?|placements?|questions?|at right|at left|18\d\d|19\d\d|20\d\d)\b|\bas:",
                              sentence, re.I)
            and not re.match(r"(?:It|This|That|These|Those|They|He|She|But|And|So|However|Thus|"
                             r"Therefore|Hence|Here|Such|Also|Let|Then|Another|Its|If they|There is a way|Formally|A, B|A and B)\b", sentence)
            # A formula picture is missing: "Let be a set", "where is the number", "given by ."
            and not re.search(r"\b(?:let|where|if|when|that|of|by|and|with|for) (?:is|are|be)\b"
                              r"|\b(?:is|are|of|by|to|from|with|for|and|the|than)\s*[,.]| [,.]|\b[A-Z]\.$", sentence)
            and not OFF_TOPIC.search(sentence) and not COMPANY_CLAIM.search(sentence))


def _term(sentence):
    """The thing a sentence defines, or None."""
    match = DEFINITION.match(sentence)
    if match and not NOT_A_TERM.search(match["term"]) and len(match["term"].split()) <= 4:
        return match["term"]
    return None


def _defines(sentence, topic):
    term = _term(sentence)
    return bool(term) and term.lower().rstrip("s") == topic.lower().rstrip("s")


def key_terms(facts):
    """Longer words that several sentences use. They become blanks and options."""
    counts = Counter(w for fact in facts for w in set(re.findall(r"\b[a-z]{5,}\b", fact.lower())))
    return [w for w, n in counts.most_common(60) if n >= 2 and w not in SMALL_WORDS
            and not w.endswith(("ly", "ing", "ed"))]


# --- One maker for each question type. Each returns a question, or None if the fact does not fit. ---
def _blank(fact, terms):
    """Hide a key word that appears once. Returns (sentence with ____, word)."""
    fits = [t for t in terms if len(re.findall(rf"\b{t}\b", fact, re.I)) == 1]
    if not fits:
        return None
    word = random.choice(fits[:3])
    return re.sub(rf"\b{word}\b", "____", fact, flags=re.I), word


def _make_blank(fact, facts, terms):
    blank = _blank(fact, terms)
    return blank and {"question": blank[0], "answer": blank[1], "accepted": [], "explanation": fact}


def _choices(question, right, wrong, why_right, why_wrong):
    options = random.sample([right, *wrong], 4)
    return {"question": question, "options": options, "correct_index": options.index(right),
            "option_reasons": [why_right if o == right else why_wrong(o) for o in options]}


def _mcq_word(fact, facts, terms):
    blank = _blank(fact, terms)
    if not blank:
        return None
    question, word = blank
    # A word with the same start (resistor, resistance) could also be right, so do not offer it.
    others = [t for t in terms if t[:5] != word[:5] and t not in fact.lower()
              and t.endswith("s") == word.endswith("s")]
    wrong = []
    for other in random.sample(others, len(others)):
        if all(other[:5] != w[:5] for w in wrong):
            wrong.append(other)
    if len(wrong) < 3:
        return None
    return _choices(f"Which word completes this sentence? {question}", word, wrong[:3],
                    f"The source says: {fact}", lambda o: f"The source uses '{word}' here.")


def _definitions(facts, skip):
    """{term: (what it is, sentence)} for other things that the pages define."""
    own = set(re.findall(r"\w{4,}", _term(skip).lower()))
    found = {}
    for fact in random.sample(facts, len(facts)):
        term = _defined(fact)
        # "stack" and "call stack" are too close to be a fair wrong option
        if term and fact != skip and len(_rest(fact)) >= 25 and not own & set(re.findall(r"\w{4,}", term.lower())) and term.lower() not in map(str.lower, found):
            found[term] = (_rest(fact), fact)
    return found


def _rest(fact):
    text = DEFINITION.match(fact)["rest"].rstrip(".")
    return text[0].upper() + text[1:]


def _mcq_term(fact, facts, terms):
    """A description is given; choose the thing."""
    term = _defined(fact)
    if not term or len(_rest(fact)) < 25 or term.lower() in _rest(fact).lower():
        return None
    others = _definitions(facts, fact)
    if len(others) < 3:
        return None
    return _choices(f"Which term fits this description? “{_rest(fact)}”", term, list(others)[:3],
                    f"The source says: {fact}", lambda o: f"The source says: {others[o][1]}")


def _mcq_meaning(fact, facts, terms):
    """The thing is given; choose the description."""
    term = _defined(fact)
    others = {rest: sentence for rest, sentence in _definitions(facts, fact).values()} if term else {}
    others.pop(_rest(fact) if term else "", None)
    if len(others) < 3:
        return None
    return _choices(f"Which description fits “{term}”?", _rest(fact), list(others)[:3],
                    f"The source says: {fact}", lambda o: f"This describes something else: {others[o]}")


def _mcq_wrong_one(fact, facts, terms):
    """Three true sentences and one made false with "not"."""
    others = [f for f in facts if f != fact and _term(f) != _term(fact)]
    if not _negate(fact) or len(others) < 3:
        return None
    start = " ".join(_term(fact).split())
    return _choices(f"Three of these statements are true. Which one is not correct? (Think about: {start})", _negate(fact),
                    random.sample(others, 3), f"This one is false. The source says: {fact}", lambda o: "The source says exactly this.")


def _mcq_right_one(fact, facts, terms):
    others = [f for f in facts if f != fact and _negate(f)]
    if not _term(fact) or len(others) < 3:
        return None
    wrong = {_negate(f): f for f in random.sample(others, 3)}
    if len(wrong) < 3:
        return None
    return _choices(f"Only one of these statements is true. Which one? (Think about: {_term(fact)})", fact, list(wrong),
                    "The source says exactly this.", lambda o: f"False. The source says: {wrong[o]}")


def _mcq_two(fact, facts, terms):
    """Two statements; the student judges both."""
    other = next((f for f in random.sample(facts, len(facts)) if f != fact and _negate(f)), None)
    if not other or not _negate(fact):
        return None
    truth = (random.random() < .5, random.random() < .5)
    said = [f if true else _negate(f) for f, true in zip((fact, other), truth)]
    names = ["Only statement 1 is true", "Only statement 2 is true", "Both statements are true", "Both statements are false"]
    right = [(True, False), (False, True), (True, True), (False, False)].index(truth)
    return {"question": f"Read both statements.\nStatement 1: {said[0]}\nStatement 2: {said[1]}", "options": names, "correct_index": right,
            "option_reasons": [f"The sources say: {fact} {other}" if n == right else f"The right choice is: {names[right]}." for n in range(4)]}


def _mcq_ending(fact, facts, terms):
    """The start of a sentence is given; choose how it goes on."""
    cut = lambda f: re.match(r"^(.{25,}?) (that|which|because|by|when|to|for) (.{20,})\.$", f)
    mine = cut(fact)
    if not mine:
        return None
    ends = {f"{m[2]} {m[3]}": f for f in facts if f != fact and (m := cut(f)) and m[2] == mine[2]}
    if len(ends) < 3:
        return None
    return _choices(f"Choose the best ending: “{mine[1]} …”", f"{mine[2]} {mine[3]}", random.sample(sorted(ends), 3),
                    f"The source says: {fact}", lambda o: f"This belongs to another sentence: {ends[o]}")


def _defined(fact):
    """The term, but only if the sentence really says what it is."""
    # "X is used in ..." says something about X, but does not define it.
    term = _term(fact)
    return None if not term or WEAK_START.match(DEFINITION.match(fact)["rest"]) else term


def _named(fact):
    """'a stack' or 'overflow', ready to go inside a question."""
    article = re.match(r"(A|An|The) ", fact)
    return f"{article[1].lower()} {_term(fact)}" if article else _term(fact)


def _what_is(fact, facts, terms):
    if not _defined(fact):
        return None
    verb = "are" if DEFINITION.match(fact)["verb"] == "are" else "is"
    return {"question": f"What {verb} {_named(fact)}?", "answer": fact}


def _partner(fact, facts):
    """Another defined thing of the same family: 'A stack is a linear data structure', 'A queue is a linear ...'."""
    if not _defined(fact):
        return None
    words = lambda f: set(re.findall(r"\w{5,}", " ".join(_rest(f).lower().split()[:7]))) - SMALL_WORDS
    for other in random.sample(facts, len(facts)):
        if other != fact and _defined(other) and _defined(other).lower() != _defined(fact).lower() and len(words(fact) & words(other)) >= 2:
            return other
    return None


def _difference(fact, facts, terms):
    other = _partner(fact, facts)
    if not other:
        return None
    first, second = sorted([fact, other])              # A and B, or B and A, is the same question
    return {"question": f"What is the difference between {_named(first)} and {_named(second)}?", "answer": f"{first}\n{second}"}


def _why(fact, facts, terms):
    because = BECAUSE.match(fact)
    return because and {"question": f"Give the reason: “{because[1]}.”", "answer": f"Because {because[2]}"}


def _two_facts(fact, facts, terms):
    about = _about(_defined(fact), facts, fact) if _defined(fact) else []
    return {"question": f"Write two or three facts about {_named(fact)}.", "answer": "\n".join([fact, *about[:2]])} if about else None


def _example_of(fact, facts, terms):
    match = re.match(r"^(.{25,}?),? such as (.{8,})\.$", fact)
    if match and re.search(r"\b(?:is|are|has|have|was|were|used|can)\b", match[2]):
        return None                    # the sentence goes on after the examples
    return match and {"question": f"Give examples for this statement: “{match[1]}.”", "answer": f"Examples: {match[2]}."}


def _make_truefalse(fact, facts, terms):
    return {"question": fact, "correct": True, "explanation": "The source says exactly this."}


def _make_false(fact, facts, terms):
    # Adding "not" is safer than swapping words: a swapped sentence could still be true.
    question = _negate(fact)
    return question and {"question": question, "correct": False, "explanation": f"The source says: {fact}"}


def _about(term, facts, skip):
    """Other sentences about the same thing."""
    return [f for f in facts if f != skip and re.search(rf"\b{re.escape(term)}\b", f, re.I)]


def _interview(ask, first=_what_is):
    """Make an interview question out of a theory maker. ask: how the interviewer says it."""
    def maker(fact, facts, terms):
        theory = first(fact, facts, terms)
        if not theory:
            return None
        others = [q for q in (_what_is(f, facts, terms) for f in facts if f not in theory["answer"]) if q]
        more = _about(_term(fact), facts, fact)[:2] if first is _what_is else []
        return {"question": ask(fact, theory["question"]), "follow_ups": random.sample(others, min(2, len(others))),
                "answer": " ".join([theory["answer"], *(f for f in more if f not in theory["answer"])])}
    return maker


def _make_long(topic, sources):
    """One big question on the topic, then one for each page."""
    parts = [(number, {"heading": re.split(r" [-|–] ", s["title"])[0], "text": " ".join(s["facts"][:4])}) for number, s in enumerate(sources, 1)]
    if len(parts) > 1:
        yield {"question": f"Explain {topic} in detail.", "parts": [p for _, p in parts[:4]],
               "example": _example(sources), "source_number": 1}
    for number, part in parts:
        facts = sources[number - 1]["facts"]
        thirds = [facts[:3], facts[3:6], facts[6:9]]
        yield {"question": f"Write a detailed note on {part['heading']}.", "source_number": number,
               "parts": [{"heading": h, "text": " ".join(t)} for h, t in zip(("Main idea", "More details", "Other points"), thirds) if t],
               "example": _example([sources[number - 1]])}


def _example(sources):
    facts = [f for s in sources for f in s["facts"]]
    return next((f for f in facts if re.search(r"for example|such as|for instance", f, re.I)), "The pages gave no example. Add one of your own.")


def _negate(fact):
    """'X is ...' -> 'X is not ...', or None."""
    if not _term(fact) or re.search(r"\b(?:not|no|never)\b", fact, re.I):
        return None
    match = DEFINITION.match(fact)
    new = {"refers to": "does not refer to"}.get(match["verb"]) or re.sub(r"^(is|are)", r"\1 not", match["verb"])
    return fact[:match.start("verb")] + new + fact[match.end("verb"):]


def _make_assertion(fact, facts, terms):
    question = "Choose the correct option for this assertion and reason."
    because = BECAUSE.match(fact)
    if because:                       # the page itself says that the reason explains it
        return {"question": question, "assertion": because[1] + ".", "reason": because[2][0].upper() + because[2][1:],
                "correct_index": 0, "explanation": f"The source says: {fact}"}
    other = next((f for f in facts if f != fact and _negate(f)), None)
    if not other or not _negate(fact):
        return None
    # One of the two is made false with "not", so the right option is certain.
    if random.random() < 0.5:
        return {"question": question, "assertion": fact, "reason": _negate(other), "correct_index": 2, "explanation": f"The reason is false. The source says: {other}"}
    return {"question": question, "assertion": _negate(fact), "reason": other, "correct_index": 3, "explanation": f"The assertion is false. The source says: {fact}"}


MAKERS = {
    "mcq": [_mcq_word, _mcq_term, _mcq_meaning, _mcq_wrong_one, _mcq_right_one, _mcq_two, _mcq_ending],
    "theory": [_what_is, _difference, _why, _two_facts, _example_of],
    "blanks": [_make_blank], "truefalse": [_make_truefalse, _make_false], "assertion": [_make_assertion],
    "interview": [
        _interview(lambda fact, question: f"An interviewer asks: “{question}” How would you answer?"),
        _interview(lambda fact, question: f"How would you explain {_named(fact)} to a friend who has never heard of it?"),
        _interview(lambda fact, question: f"You wrote “{_term(fact)}” on your resume. Tell me what you know about it."),
        _interview(lambda fact, question: f"The interviewer wants a comparison: {question[0].lower()}{question[1:]}", _difference),
        _interview(lambda fact, question: f"The interviewer says: {question} Can you explain it?", _why),
    ],
}
