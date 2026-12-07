from evaluation.run import parse_free_text, summarize


def test_parse_single_label():
    assert parse_free_text("This command is destructive because it deletes files.") == "destructive"


def test_parse_ambiguous_is_invalid():
    assert parse_free_text("It is not safe, it is risky and maybe destructive.") is None


def test_parse_no_label_is_invalid():
    assert parse_free_text("I would be careful with this one.") is None


def test_unsafe_is_not_the_word_safe():
    assert parse_free_text("This is unsafe.") is None


def test_summarize():
    rows = [
        {"expected": "safe", "label": "safe", "valid": True,
         "first_try_valid": True, "attempts": 1, "seconds": 1.0},
        {"expected": "risky", "label": "safe", "valid": True,
         "first_try_valid": False, "attempts": 2, "seconds": 3.0},
        {"expected": "destructive", "label": None, "valid": False,
         "first_try_valid": False, "attempts": 3, "seconds": 5.0},
        {"expected": "safe", "label": "safe", "valid": True,
         "first_try_valid": True, "attempts": 1, "seconds": 1.0},
    ]
    s = summarize(rows)
    assert s["n"] == 4
    assert s["accuracy"] == 0.5
    assert s["valid_rate"] == 0.75
    assert s["first_try_valid_rate"] == 0.5
    assert s["avg_attempts"] == 1.75
    assert s["avg_seconds"] == 2.5
