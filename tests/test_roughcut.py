from roughcut import tc, sentences, clean, select, edl

W = lambda w, s, e: {"w": w, "start": s, "end": e}

def test_timecode():
    assert tc(3600) == "01:00:00:00"
    assert tc(1.48) == "00:00:01:12"

def test_sentence_split_on_pause():
    ws = [W("hello", 0, .5), W("there", 2.0, 2.4)]
    assert len(sentences(ws)) == 2

def test_filler_trimmed():
    s, e, text = clean([W("Um,", 0, .3), W("yes.", .5, .8)])
    assert s == .5 and text == "yes."

def test_select_orders_by_keyword_and_respects_length():
    clips = [{"name": "c", "reel": "R1", "words": [W("cats.", 0, 1), W("dogs.", 2, 3)]}]
    ev = select(clips, ["dogs", "cats"], pad=0)
    assert [e["text"] for e in ev] == ["dogs.", "cats."]
    assert len(select(clips, ["dogs", "cats"], pad=0, max_len=1.0)) == 1

def test_edl_format():
    out = edl("T", [{"reel": "R1", "clip": "c", "in": 0, "out": 2, "text": "x"}])
    assert "001  R1" in out and "01:00:00:00 01:00:02:00" in out
