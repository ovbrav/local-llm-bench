from llmbench import grading
from llmbench.suites import prompting


def test_extract_answer_takes_last_line_and_ignores_thinking():
    text = "<think>ANSWER: 3</think>Work... ANSWER: 4\nCheck again.\nANSWER: **5**."
    assert grading.extract_answer(text) == "5"
    assert grading.extract_answer("no final line") is None
    assert grading.extract_answer("<think>never closed ANSWER: 9") is None


def test_answer_matching():
    assert grading.answer_matches("$1,234", "1234", "number")
    assert grading.answer_matches("48 dollars", "48", "number")
    assert not grading.answer_matches("49", "48", "number")
    assert grading.answer_matches("tuesday", "Tuesday", "text")
    assert grading.answer_matches("Fay and Ben", "Ben, Fay", "list")
    assert not grading.answer_matches("Ben", "Ben, Fay", "list")
    assert grading.answer_matches("None", "none", "list")


def test_extract_code_prefers_last_block_with_def():
    text = "Here:\n```python\ndef f():\n    return 1\n```\nUsage:\n```python\nprint(f())\n```"
    assert "def f" in grading.extract_code(text)
    assert grading.extract_code("```py\ndef g(): pass\n```") == "def g(): pass\n"


def test_run_tests_catches_errors_and_timeouts():
    assert grading.run_tests("def f(): return 1", ["f() == 1"])["passed"]
    bad = grading.run_tests("def f(): return 2", ["f() == 1", "f() == 2"])
    assert not bad["passed"] and bad["tests_passed"] == 1
    assert grading.run_tests("def f(:", ["f() == 1"])["error"]
    assert grading.run_tests("while True: pass", ["True"], timeout=1)["error"] == "timeout"


def test_prompt_reply_parsing():
    ok = '```json\n{"improved_prompt": "You are a chef. Task: plan dinner.", "changes": []}\n```'
    assert prompting.parse_reply(ok) == ("You are a chef. Task: plan dinner.", True)
    assert prompting.parse_reply("just some text") == (None, False)
    assert prompting.score_prompt(None) == 0.0
