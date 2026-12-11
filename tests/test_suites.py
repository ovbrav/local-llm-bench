"""The benchmark must be right before it can grade a model."""

import itertools

import pytest

from llmbench import grading
from llmbench.suites import coding, prompting, reasoning


@pytest.mark.parametrize("task", coding.TASKS, ids=lambda t: t["name"])
def test_reference_solution_passes_every_test(task):
    result = grading.run_tests(task["reference"], task["tests"], prelude=coding.TEST_PRELUDE)
    assert result["passed"], result


@pytest.mark.parametrize("task", coding.TASKS, ids=lambda t: t["name"])
def test_wrong_solution_fails(task):
    name = task["name"]
    stub = f"def {name}(*args, **kwargs):\n    return None\n"
    assert not grading.run_tests(stub, task["tests"], prelude=coding.TEST_PRELUDE)["passed"]


def test_coding_tasks_unique_and_balanced():
    names = [t["name"] for t in coding.TASKS]
    assert len(names) == len(set(names)) == 30
    levels = [t["level"] for t in coding.TASKS]
    assert levels.count("easy") == 10 and levels.count("medium") == 10 and levels.count("hard") == 10


def test_reasoning_set_is_fixed_and_unique():
    a, b = reasoning.build(), reasoning.build()
    assert a == b
    assert len(a) == 40
    assert len({it["question"] for it in a}) == 40


def test_knights_puzzles_have_exactly_one_solution():
    for it in reasoning.build():
        if it["kind"] != "knights":
            continue
        q = it["question"]
        names = q.split("You meet ")[1].split(".")[0].split(", ")
        claims = []
        for s in names:
            said = q.split(f'{s} says: "')[1].split('"')[0]
            claims.append((s, said))

        def holds(truth, speaker, said):
            other = said.split(" ")[0]
            if said.endswith("is a knight."):
                return truth[other]
            if said.endswith("is a knave."):
                return not truth[other]
            if "same kind" in said:
                return truth[speaker] == truth[other]
            return truth[speaker] != truth[other]

        sols = []
        for roles in itertools.product([True, False], repeat=3):
            truth = dict(zip(names, roles))
            if all(holds(truth, s, said) == truth[s] for s, said in claims):
                sols.append(", ".join(sorted(n for n in names if truth[n])) or "none")
        assert sols == [it["answer"]], q


def test_prompt_suite_uses_prompttinker_heldout_ideas():
    items = prompting.build()
    assert len(items) == 30
    assert all(0 < prompting.baseline(it) <= 10 for it in items)
