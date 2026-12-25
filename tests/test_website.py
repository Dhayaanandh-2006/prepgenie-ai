import html
import json

from pipeline.sections import SECTIONS


def topic_questions(client, topic_id=1):
    return {q["section"]: q for q in client.get(f"/api/topics/{topic_id}").json["questions"]}


def test_whole_flow(client, make, ai):
    job = make()
    assert job["stage"] == "ready", job
    topic = client.get("/api/topics/1").json
    assert {q["section"] for q in topic["questions"]} == set(SECTIONS) - {"coding"}
    assert topic["hidden"] == [{"section": "coding", "reason": "This topic has no programming content."}]
    # The question whose two answers disagreed was thrown away.
    assert not any("WRONG KEY" in q["question"] for q in topic["questions"])
    assert any("did not agree" in note for note in job["notes"])


def test_answers_are_hidden_until_asked(client, make):
    make()
    for q in client.get("/api/topics/1").json["questions"]:
        assert "answer" not in q and not {"correct_index", "correct", "final_value", "expression"} & set(q["public"])
    q = topic_questions(client)["quantitative"]
    reply = client.post(f"/api/questions/{q['id']}/answer", json={"given": "4/2"}).json
    assert reply["answer"]["final_value"] == 2 and reply["was_correct"] is True


def test_solver_does_not_see_the_answer(make, ai):
    make(sections=["quantitative", "mcq"])
    check = [p for purpose, p in ai.prompts if purpose.startswith("Check")]
    assert check and not any("12 / (4 + 2)" in p or "It states V" in p or "Total resistance" in p for p in check)


def test_same_topic_opens_instantly(make, ai):
    make(sections=["mcq"])
    calls = len(ai.prompts)
    assert make(topic="  OHM’S  law ", sections=["mcq", "coding"]) == {"topic_id": 1, "job_id": None}
    assert len(ai.prompts) == calls


def test_generate_more_removes_duplicates(client, make):
    make(sections=["theory"])
    job = make(sections=["theory"], more=True)
    assert "repeated" in job["notes"][0]
    assert len(client.get("/api/topics/1").json["questions"]) == 1


def test_bad_requests(client):
    good = dict(topic="Probability", difficulty="easy", sections=["mcq"], count=2)
    for change in ({"topic": ""}, {"topic": "x" * 101}, {"difficulty": "?"}, {"sections": []}, {"sections": ["x"]},
                   {"sections": [["mcq"]]}, {"count": 99}, {"count": "2"}, {"sections": list(SECTIONS), "count": 8}):
        reply = client.post("/api/generate", json=good | change)
        assert reply.status_code == 400 and reply.json["error"], change
    assert client.post("/api/generate", json=[1]).status_code == 400
    assert client.get("/api/topics/99").status_code == 404
    assert client.post("/api/questions/99/attempt", json={"correct": True}).status_code == 404


def test_missing_key_gives_clear_message(make, monkeypatch):
    import ai as ai_package
    import config
    from pipeline import jobs
    monkeypatch.setattr(config, "AI_PROVIDER", "claude")
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    monkeypatch.setattr(jobs, "get_ai", ai_package.get_ai)
    job = make()
    assert job["stage"] == "error" and "ANTHROPIC_API_KEY" in job["message"]


def test_mock_test(client, make):
    make()
    test = client.post("/api/mocks", json={"topic_id": None, "count": 50, "minutes": 10}).json
    assert "answer" not in json.dumps(list(test["questions"][0]))
    ids = {q["section"]: str(q["id"]) for q in test["questions"]}
    answers = {ids["truefalse"]: "1", ids["quantitative"]: "3", ids["theory"]: "my text"}
    results = client.post(f"/api/mocks/{test['id']}/submit", json={"answers": answers}).json["results"]
    marks = {r["section"]: r["was_correct"] for r in results}
    assert (marks["truefalse"], marks["quantitative"], marks["theory"], marks["blanks"]) == (True, False, None, None)
    assert client.post(f"/api/mocks/{test['id']}/submit", json={"answers": {}}).status_code == 409
    progress = client.get("/api/progress").json
    assert (progress["attempts"], progress["right"]) == (2, 1)      # skipped questions are not counted


def test_retry_bookmark_and_report(client, make):
    make(sections=["theory"])
    q = topic_questions(client)["theory"]["id"]
    client.post(f"/api/questions/{q}/attempt", json={"correct": False})
    client.post(f"/api/questions/{q}/bookmark", json={"saved": True})
    progress = client.get("/api/progress").json
    assert len(progress["retry"]) == len(progress["bookmarks"]) == 1
    client.post(f"/api/questions/{q}/attempt", json={"correct": True})
    assert client.get("/api/progress").json["retry"] == []
    client.post(f"/api/questions/{q}/report", json={"reason": "wrong"})
    assert client.post("/api/mocks", json={"count": 5, "minutes": 5}).status_code == 400


def test_pages_open(client, make):
    make()
    for path in ("/", "/topic/1", "/export/1", "/mock", "/progress", "/weak-topics", "/usage"):
        reply = client.get(path)
        assert reply.status_code == 200 and "script" not in reply.headers["Content-Security-Policy"].replace("default-src", "")
    assert client.get("/topic/99").status_code == 404
    page = html.unescape(client.get("/").text)
    assert json.loads(page.split('data-sections="')[1].split('">')[0]) == {k: s["name"] for k, s in SECTIONS.items()}
    assert page.index('"mcq"') < page.index('"quantitative"') < page.index('"assertion"')
