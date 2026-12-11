"""Reasoning suite: freshly generated puzzles with answers computed by code.

Every question is built from a fixed random seed, so the set is identical on
every run, but it is not copied from any public benchmark, so a model can't
have memorized it. The answer key is computed, never typed by hand.
"""

from __future__ import annotations

import datetime as dt
import itertools
import math
import random

NAMES = ["Ava", "Ben", "Cara", "Dev", "Eli", "Fay", "Gus", "Hana", "Ivan", "Jade", "Kai", "Lena"]
WORDS = ["strawberry", "raspberry", "propeller", "mississippi", "bookkeeper", "committee", "parallel",
         "assessment", "occurrence", "barrel", "letter", "coffee", "balloon", "referee", "access"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def shop(rng: random.Random) -> tuple:
    a, b = rng.randint(3, 9), rng.randint(2, 7)
    pa, pb = rng.randint(2, 15), rng.randint(5, 25)
    discount = rng.choice([10, 20, 25])
    total = a * pa + b * pb
    paid_total = total * (100 - discount) / 100
    bill = 100 * math.ceil(paid_total / 100) if paid_total > 50 else 50
    if paid_total != int(paid_total):
        return shop(rng)
    change = bill - int(paid_total)
    q = (f"A store sells pens for ${pa} each and notebooks for ${pb} each. Maya buys {a} pens and {b} notebooks. "
         f"At checkout she gets {discount}% off her whole order. She pays with ${bill} in cash. "
         f"How many dollars of change does she get?")
    return q, str(change), "number"


def weekday(rng: random.Random) -> tuple:
    start = dt.date(2026, 1, 1) + dt.timedelta(days=rng.randint(0, 364))
    n = rng.randint(40, 900)
    end = start + dt.timedelta(days=n)
    q = (f"{start.strftime('%B')} {start.day}, {start.year} is a {WEEKDAYS[start.weekday()]}. "
         f"What day of the week is it {n} days later?")
    return q, WEEKDAYS[end.weekday()], "text"


def letters(rng: random.Random) -> tuple:
    w1, w2 = rng.sample(WORDS, 2)
    phrase = f"{w1} {w2}"
    letter = rng.choice(sorted(set(phrase.replace(" ", ""))))
    q = f'How many times does the letter "{letter}" appear in the phrase "{phrase}"?'
    return q, str(phrase.count(letter)), "number"


def knights(rng: random.Random) -> tuple:
    """Knights always tell the truth, knaves always lie. Keep only puzzles with one solution."""
    people = rng.sample(NAMES, 3)
    for _ in range(200):
        statements = []
        for speaker in people:
            other = rng.choice([p for p in people if p != speaker])
            kind = rng.choice(["is_knight", "is_knave", "same", "different"])
            statements.append((speaker, kind, other))
        solutions = []
        for roles in itertools.product([True, False], repeat=3):
            truth = dict(zip(people, roles))
            ok = True
            for speaker, kind, other in statements:
                claim = {
                    "is_knight": truth[other],
                    "is_knave": not truth[other],
                    "same": truth[speaker] == truth[other],
                    "different": truth[speaker] != truth[other],
                }[kind]
                if claim != truth[speaker]:
                    ok = False
            if ok:
                solutions.append(truth)
        if len(solutions) == 1:
            break
    else:  # pragma: no cover - 200 tries always finds one in practice
        return knights(rng)
    said = {
        "is_knight": "{o} is a knight.",
        "is_knave": "{o} is a knave.",
        "same": "{o} and I are the same kind.",
        "different": "{o} and I are different kinds.",
    }
    lines = " ".join(f'{s} says: "{said[k].format(o=o)}"' for s, k, o in statements)
    knights_list = sorted(p for p, is_knight in solutions[0].items() if is_knight)
    q = (f"On an island, knights always tell the truth and knaves always lie. You meet {', '.join(people)}. "
         f"{lines} Which of them are knights? Answer with their names in alphabetical order separated by "
         f"commas, or 'none' if there are no knights.")
    return q, ", ".join(knights_list) if knights_list else "none", "list"


def sequence(rng: random.Random) -> tuple:
    kind = rng.choice(["arith", "geom", "quad", "fib"])
    if kind == "arith":
        a, d = rng.randint(-20, 30), rng.choice([x for x in range(-9, 13) if x])
        seq = [a + d * i for i in range(7)]
    elif kind == "geom":
        a, r = rng.randint(1, 6), rng.choice([2, 3, -2])
        seq = [a * r ** i for i in range(7)]
    elif kind == "quad":
        a, b, c = rng.randint(1, 3), rng.randint(-4, 5), rng.randint(-5, 10)
        seq = [a * i * i + b * i + c for i in range(1, 8)]
    else:
        x, y = rng.randint(1, 5), rng.randint(1, 7)
        seq = [x, y]
        while len(seq) < 7:
            seq.append(seq[-1] + seq[-2])
    q = f"What is the next number in this sequence: {', '.join(map(str, seq[:6]))}, ...?"
    return q, str(seq[6]), "number"


def ordering(rng: random.Random) -> tuple:
    people = rng.sample(NAMES, 5)  # tallest first
    pairs = [(people[i], people[i + 1]) for i in range(4)]
    rng.shuffle(pairs)
    facts = " ".join(f"{a} is taller than {b}." for a, b in pairs)
    pos = rng.randint(2, 4)
    ordinal = {2: "second", 3: "third", 4: "fourth"}[pos]
    q = f"{facts} Who is the {ordinal} tallest?"
    return q, people[pos - 1], "text"


def clock(rng: random.Random) -> tuple:
    h, m = rng.randint(0, 23), rng.choice(range(0, 60, 5))
    add = rng.randint(100, 2000)
    total = (h * 60 + m + add) % (24 * 60)
    q = (f"A drone battery swap starts at {h:02d}:{m:02d} (24-hour clock). The job takes {add} minutes. "
         f"What time does it end? Answer in HH:MM 24-hour format.")
    return q, f"{total // 60:02d}:{total % 60:02d}", "text"


def combos(rng: random.Random) -> tuple:
    n, k = rng.randint(6, 12), rng.randint(2, 4)
    must = rng.choice([True, False])
    if must:
        ans = math.comb(n - 1, k - 1)
        q = (f"A team of {k} people is picked from {n} volunteers, and Sam (one of the {n}) must be on it. "
             f"How many different teams are possible?")
    else:
        ans = math.comb(n, k) - math.comb(n - 2, k - 2)
        q = (f"A team of {k} people is picked from {n} volunteers. Two of the volunteers, Lee and Max, refuse "
             f"to be on the same team. How many different teams are possible?")
    return q, str(ans), "number"


GENERATORS = [shop, weekday, letters, knights, sequence, ordering, clock, combos]


def build(per_kind: int = 5, seed: int = 2026) -> list:
    """Return the reasoning items: [{id, kind, question, answer, match}]."""
    by_gen = []
    for gen in GENERATORS:
        rng = random.Random(f"{seed}-{gen.__name__}")
        rows = []
        for i in range(per_kind):
            question, answer, match = gen(rng)
            rows.append({"id": f"reason/{gen.__name__}-{i + 1}", "kind": gen.__name__,
                         "question": question, "answer": answer, "match": match})
        by_gen.append(rows)
    # Interleave the puzzle types so `--limit N` still covers every type.
    return [rows[i] for i in range(per_kind) for rows in by_gen]


SYSTEM = ("Solve the problem. You may think step by step. End your reply with one final line in exactly "
          "this form:\nANSWER: <your answer>")


def messages(item: dict) -> list:
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": item["question"]}]
