"""The PDF downloads."""
from pipeline.pdf import make_pdf, read_blocks

BLOCKS = [["h2", "Ohm’s law ₹ → √ Ω"], ["p", "First\nsecond"], ["li", "x" * 300], ["pre", "for i in range(3):\n    print(i)"], ["table", [["a", "b"], ["only one"]]], ["h4", "End"]]


def test_download(client):
    reply = client.post("/api/pdf", json={"title": "Ohm’s law", "blocks": BLOCKS})
    assert reply.status_code == 200 and reply.mimetype == "application/pdf" and reply.data.startswith(b"%PDF-") and "attachment" in reply.headers["Content-Disposition"]
    assert client.application.test_client().post("/api/pdf", json={"title": "x", "blocks": BLOCKS}).status_code == 401
    for title, blocks in (("", BLOCKS), (5, BLOCKS), ("x", []), ("x", "text"), ("x", [["script", "x"]]), ("x", [["p", 5]]), ("x", [["table", [[]]]]), ("x", [["p"]]), ("x", [["table", [[1]]]])):
        assert client.post("/api/pdf", json={"title": title, "blocks": blocks}).status_code == 400, blocks


def test_long_paper(client):
    long = [["h3", f"Question {n}"] if n % 5 == 0 else ["p", "word " * 40] for n in range(1200)]
    assert client.post("/api/pdf", json={"title": "Long", "blocks": long}).status_code == 200          # more than the 200 000 letters of other requests
    assert read_blocks([["p", "x" * 1_100_000]]) is None


def test_strange_signs_do_not_stop_it():
    assert make_pdf("x", read_blocks([["p", "a\x00b \ud800 😀 தமிழ்"], ["pre", "\x07"]])).startswith(b"%PDF-")


def test_no_print_button(client, make):
    make()
    for page in ("/sheets", "/export/1", "/topic/1"):
        text = client.get(page).text
        assert "Download PDF" in text and "Print" not in text, page
