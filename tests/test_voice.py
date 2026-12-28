"""The AI interview: levels, questions from the resume, and Genie's own voice and ears."""
import json

import pytest
import requests

import config
from ai import chat, live_voice, voice
from pipeline import interview

RESUME = """Mia Example, mia@example.com, +91 98765 43210, https://github.com/mia
Built a library website in Python and Flask that 200 students use every day.
Designed a line following robot with Arduino and won the second prize at the college fair.
Skills: Python, SQL, HTML, CSS. Languages: English and Tamil. Bachelor of Engineering, third year."""
SOUND = {"data": b"\0\0" * 16000, "content_type": "application/octet-stream"}


@pytest.fixture
def pretend_voice(monkeypatch):
    monkeypatch.setattr(voice, "ready", lambda: True)
    monkeypatch.setattr(voice, "speak", lambda text, speaker, speed: f"{text}|{speaker}|{speed}".encode())
    monkeypatch.setattr(voice, "listen", lambda data, topic: f"{len(data)} {topic}")


def start(client, **wishes):
    return client.post("/api/interviews", json={"kind": "hr"} | wishes)


def test_level_and_number_of_questions(client):
    hard = {q for q, *_ in interview.HR_HARD}
    for count in interview.COUNTS:
        for level in interview.LEVELS:
            asked = [q["question"] for q in start(client, level=level, count=count).json["questions"]]
            assert len(set(asked)) == count and bool(hard & set(asked)) == (level == "strict")
    for wrong in ({"level": "cruel"}, {"level": ["easy"]}, {"count": 4}, {"count": "5"}, {"count": True}):
        assert start(client, **wrong).status_code == 400


def test_resume_questions(client, monkeypatch):
    asked = []
    def pretend(rules, text, quick):
        asked.append(text)
        return json.dumps([{"question": f"Why did you choose tool {i}?", "guide": "One clear reason."} for i in range(4)])
    simple = start(client, kind="resume", resume=RESUME).json
    assert simple["title"] == "Resume interview" and len(simple["questions"]) == 5 and "library website" in simple["questions"][1]["question"]
    monkeypatch.setattr(chat, "whole_answer", pretend)
    run = start(client, kind="resume", resume=RESUME).json
    assert [q["question"] for q in run["questions"][1:]] == [f"Why did you choose tool {i}?" for i in range(4)]
    assert "library website" in asked[0] and not any(private in asked[0] for private in ("mia@example.com", "98765", "github.com/mia"))
    monkeypatch.setattr(chat, "whole_answer", lambda rules, text, quick: "sorry")
    assert len(start(client, kind="resume", resume=RESUME).json["questions"]) == 5
    for wrong in (None, 5, "too short", "word " * 4000):
        assert start(client, kind="resume", resume=wrong).status_code == 400


def test_the_ai_knows_the_level_and_the_earlier_answers(client, monkeypatch):
    rules = []
    monkeypatch.setattr(chat, "whole_answer", lambda text, answer, quick: rules.append(text) or "")
    link = f"/api/interviews/{start(client, level='strict').json['id']}/answer"
    client.post(link, json={"place": 0, "answer": "I built a robot that follows a black line on the floor."})
    client.post(link, json={"place": 1, "answer": "I like to learn new things together with a good team."})
    assert interview.LEVELS["strict"] in rules[0] and "follows a black line" not in rules[0] and "follows a black line" in rules[1]


def test_numbers_for_the_charts(client):
    link = f"/api/interviews/{start(client).json['id']}/answer"
    client.post(link, json={"place": 0, "answer": "word " * 60, "speech": {"seconds": 30, "fillers": 2}})
    client.post(f"/api/interviews/{start(client).json['id']}/answer", json={"place": 0, "answer": "I typed this answer."})
    typed, spoken = client.get("/api/interviews").json
    assert (spoken["speed"], spoken["fillers"]) == (120, 4) and typed["speed"] is typed["fillers"] is None


def test_without_the_voice_files_the_browser_speaks(client):
    assert client.get("/api/voice/status").json["ready"] is False
    assert client.post("/api/voice/speak", json={"text": "Hi.", "speaker": "heart", "speed": 100}).status_code == 503
    assert client.post("/api/voice/listen/1/0", **SOUND).status_code == 503
    assert client.get("/ai-interview").status_code == 200


def test_speak(client, pretend_voice):
    say = lambda **changes: client.post("/api/voice/speak", json={"text": " Hello  you. ", "speaker": "emma", "speed": 90} | changes)
    assert say().data == b"Hello you.|emma|0.9" and say().mimetype == "audio/wav"
    for wrong in ({"text": ""}, {"text": "a" * 401}, {"text": 5}, {"speaker": "nobody"}, {"speaker": ["emma"]}, {"speed": 300}, {"speed": "90"}):
        assert say(**wrong).status_code == 400
    assert client.post("/api/voice/speak", json={"text": "Hi"}, headers={"Origin": "https://bad.example"}).status_code == 403


def test_listen(client, pretend_voice):
    run = start(client).json
    link = f"/api/voice/listen/{run['id']}/"
    assert client.post(link + "0", **SOUND).json["text"].startswith("32000 " + run["questions"][0]["question"])
    assert client.post(link + "9", **SOUND).status_code == 404
    assert client.post(link + "0", json={}).status_code == 415
    assert client.post(link + "0", data=b"\0\0\0", content_type="application/octet-stream").status_code == 400
    assert client.post(link + "0", data=b"\0\0" * 16000 * 21, content_type="application/octet-stream").status_code == 413
    other = client.application.test_client()
    other.post("/api/signup", json={"name": "Other", "email": "other@example.com", "password": "long enough"})
    assert other.post(link + "0", **SOUND).status_code == 404
    assert client.application.test_client().post(link + "0", **SOUND).status_code == 401


def test_corrections_of_heard_words(monkeypatch):
    class Part: text, no_speech_prob, avg_logprob = "I used my sql, java script and power b i.", 0, 0
    monkeypatch.setattr(voice, "_ears", lambda: type("Ears", (), {"transcribe": lambda *a, **k: ([Part], None)}))
    pytest.importorskip("numpy")
    assert voice.listen(b"\0\0").startswith("I used MySQL, JavaScript and Power BI")


def test_pass_for_the_live_voice(client, monkeypatch):
    sent = {}
    class Reply:
        raise_for_status = lambda self: None
        json = lambda self: {"name": "auth_tokens/abc"}
    def pretend(url, headers, timeout, json):
        sent.update(url=url, headers=headers, **json)
        return Reply()
    ask = lambda **changes: client.post("/api/voice/live", json={"speaker": "clear", "manner": "hr", "speed": 100} | changes)
    assert ask().status_code == 503 and client.get("/api/voice/status").json["live"] is False           # no key
    monkeypatch.setattr(config, "SMART_AI_KEY", "secret-key")
    monkeypatch.setattr(live_voice.google, "post", pretend)
    reply = ask()
    assert reply.json["address"].endswith("access_token=auth_tokens/abc") and "secret-key" not in reply.text
    assert "called Test" in str(sent["bidiGenerateContentSetup"]) and sent["uses"] == 1
    setup = sent["bidiGenerateContentSetup"]                                                        # the page says when somebody speaks, and gets the words
    assert setup["realtimeInputConfig"]["automaticActivityDetection"]["disabled"] is True and "inputAudioTranscription" in setup
    for wrong in ({"speaker": "nobody"}, {"speaker": ["clear"]}, {"manner": "x"}, {"speed": 500}):
        assert ask(**wrong).status_code == 400
    def broken(*a, **k): raise requests.ConnectionError
    monkeypatch.setattr(live_voice.google, "post", broken)
    assert ask().status_code == 503


def test_answer_that_gemini_live_has_replied_to(client):
    link = f"/api/interviews/{start(client).json['id']}/answer"
    answer = "I built a robot that follows a black line on the floor."
    first = client.post(link, json={"place": 0, "answer": answer, "reply": "Oh, a robot. Nice! How does it see the line?"}).json["questions"][0]
    assert first["feedback"]["next"] == "How does it see the line?"
    both = client.post(link, json={"place": 0, "answer": answer, "follow": True, "reply": "Okay. So, why this job?"}).json["questions"][0]
    assert both["more"]["question"] == "How does it see the line?" and both["more"]["feedback"]["next"] == ""
    assert client.post(link, json={"place": 0, "answer": answer, "reply": 5}).status_code == client.post(link, json={"place": 0, "answer": answer, "reply": "a" * 601}).status_code == 400


def test_genie_speaks_before_the_points_are_ready(client, monkeypatch):
    pieces = ['{"say": "Oh, a rob', 'ot.", "next": "How does it \\"see\\"?", "sco', 're": 7, "good": ["Clear."], "better": ["Add a number."]}']
    rules = []
    monkeypatch.setattr(chat, "live_answer", lambda text, answer: rules.append(text) or iter(pieces))
    link = f"/api/interviews/{start(client).json['id']}/answer"
    body = {"place": 0, "answer": "I built a robot that follows a line.", "speech": {"seconds": 9, "fillers": 0}, "live": True}
    early, points, whole = [json.loads(line) for line in client.post(link, json=body).text.splitlines()]
    assert early == {"say": "Oh, a robot.", "next": 'How does it "see"?'} and whole["questions"][0]["feedback"]["score"] == 7
    assert points["points"]["score"] == 7 and points["points"]["better"] == ["Add a number."]
    whole = json.loads(client.post(link, json=body | {"follow": True}).text.splitlines()[-1])
    assert whole["questions"][1]["question"] in rules[1] and whole["questions"][0]["more"]["feedback"]["bridge"]
    monkeypatch.setattr(chat, "live_answer", lambda text, answer: iter(()))
    only, = client.post(link, json=body | {"place": 1}).text.splitlines()
    assert json.loads(only)["questions"][1]["feedback"]["by"] == "rules"
