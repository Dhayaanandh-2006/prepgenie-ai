"""Weak Topics: predict the chance that the next answer will be WRONG.

Below 60 attempts we show plain accuracy, because a model needs data to learn from.
From 60 attempts we train a logistic regression and compare it with a simple baseline.
"""
from datetime import datetime

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MIN_ATTEMPTS = 60
LEVEL = {"easy": 0, "medium": 1, "hard": 2}
FEATURES = ["overall wrong rate", "topic wrong rate", "section wrong rate", "topic attempts",
            "last topic answer wrong", "days since topic", "difficulty"]


class History:
    """Remembers past attempts. Features are read BEFORE an attempt is added,
    so the model never sees the answer it must predict (no 'data leakage')."""

    def __init__(self):
        self.all, self.topics, self.sections, self.last_time = [], {}, {}, {}

    def features(self, topic, section, difficulty, now):
        topic_past = self.topics.get(topic, [])
        last = self.last_time.get(topic)
        days = (now - last).total_seconds() / 86400 if last else 30
        return [_wrong_rate(self.all), _wrong_rate(topic_past),
                _wrong_rate(self.sections.get(section, [])), len(topic_past),
                topic_past[-1] if topic_past else 0.5, min(days, 30), LEVEL[difficulty]]

    def add(self, topic, section, wrong, now):
        self.all.append(wrong)
        self.topics.setdefault(topic, []).append(wrong)
        self.sections.setdefault(section, []).append(wrong)
        self.last_time[topic] = now


def _wrong_rate(results):
    """Share of wrong answers. +1 and +2 pull small samples towards 50%:
    one wrong answer out of one should not mean '100% weak'."""
    return (sum(results) + 1) / (len(results) + 2)


def analyse(attempts, now):
    """attempts: list of dicts, oldest first: topic_id, topic, section, difficulty, correct, created_at."""
    history, X, y = History(), [], []
    for a in attempts:
        time = datetime.fromisoformat(a["created_at"])
        X.append(history.features(a["topic_id"], a["section"], a["difficulty"], time))
        y.append(1 - a["correct"])                       # 1 = wrong
        history.add(a["topic_id"], a["section"], y[-1], time)

    result = {"attempts": len(attempts), "needed": MIN_ATTEMPTS, "mode": "accuracy",
              "topics": _plain_accuracy(attempts), "report": None,
              "message": f"The prediction model starts at {MIN_ATTEMPTS} attempts. "
                         "Until then, topics are sorted by plain accuracy."}
    if len(attempts) < MIN_ATTEMPTS:
        return result

    # Train on the older 75%, test on the newest 25%. Never shuffle: the future must stay hidden.
    cut = int(len(X) * 0.75)
    if len(set(y[:cut])) < 2:
        result["message"] = "The model needs both right and wrong answers to learn from."
        return result
    model = _new_model().fit(X[:cut], y[:cut])
    chances = model.predict_proba(X[cut:])[:, 1]

    # Baseline: always say the average wrong rate of the training part.
    average = sum(y[:cut]) / cut
    base = [average] * len(y[cut:])
    result["report"] = {
        "tested_on": len(y) - cut,
        "model_accuracy": accuracy_score(y[cut:], chances >= 0.5),
        "baseline_accuracy": accuracy_score(y[cut:], [int(average >= 0.5)] * len(base)),
        # Brier score = average squared error of the chances. Lower is better.
        "model_brier": brier_score_loss(y[cut:], chances),
        "baseline_brier": brier_score_loss(y[cut:], base),
    }
    if result["report"]["model_brier"] >= result["report"]["baseline_brier"]:
        result["message"] = "The model did not beat the baseline, so plain accuracy is shown instead."
        return result

    # The model is useful: train again on everything and predict the next answer for each topic.
    model = _new_model().fit(X, y)
    weights = model.named_steps["logisticregression"].coef_[0]
    result["weights"] = [{"feature": f, "weight": w} for f, w in zip(FEATURES, weights.tolist())]
    for topic in result["topics"]:
        seen = {(a["section"], a["difficulty"]) for a in attempts if a["topic_id"] == topic["topic_id"]}
        rows = [history.features(topic["topic_id"], s, d, now) for s, d in seen]
        topic["wrong_chance"] = float(model.predict_proba(rows)[:, 1].mean())
    result["topics"].sort(key=lambda t: -t["wrong_chance"])
    result.update(mode="model", message="Topics are sorted by the predicted chance of a wrong answer.")
    return result


def _new_model():
    # Scaling gives every feature the same range, so the weights can be compared.
    return make_pipeline(StandardScaler(), LogisticRegression())


def _plain_accuracy(attempts):
    topics = {}
    for a in attempts:
        t = topics.setdefault(a["topic_id"], {"topic_id": a["topic_id"], "topic": a["topic"],
                                              "right": 0, "attempts": 0})
        t["attempts"] += 1
        t["right"] += a["correct"]
    for t in topics.values():
        t["accuracy"] = t["right"] / t["attempts"]
    return sorted(topics.values(), key=lambda t: t["accuracy"])
