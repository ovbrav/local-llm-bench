"""Coding suite: write one Python function, graded by hidden unit tests.

The tasks were written for this benchmark (not copied from HumanEval or
MBPP). Each has a reference solution; tests/test_suites.py checks that every
reference passes its own tests, so a broken test can't silently fail a model.
"""

from __future__ import annotations

TASKS = [
    # ---- easy ---------------------------------------------------------------
    {
        "name": "run_length_encode", "level": "easy",
        "signature": "def run_length_encode(s: str) -> str:",
        "spec": "Compress runs of the same character as <count><char>, e.g. 'aaabcc' -> '3a1b2c'. "
                "Empty string gives ''.",
        "tests": ["run_length_encode('aaabcc') == '3a1b2c'", "run_length_encode('') == ''",
                  "run_length_encode('z') == '1z'", "run_length_encode('aaaaaaaaaaaa') == '12a'",
                  "run_length_encode('abab') == '1a1b1a1b'"],
        "reference": """
def run_length_encode(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append(f"{j - i}{s[i]}")
        i = j
    return "".join(out)
""",
    },
    {
        "name": "is_balanced", "level": "easy",
        "signature": "def is_balanced(s: str) -> bool:",
        "spec": "Return True if every (), [] and {} in s is correctly matched and nested. Ignore other characters.",
        "tests": ["is_balanced('a(b[c]{d}e)f') is True", "is_balanced('(]') is False", "is_balanced('') is True",
                  "is_balanced('(((') is False", "is_balanced('{[()()]}') is True", "is_balanced('())(') is False"],
        "reference": """
def is_balanced(s):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for ch in s:
        if ch in '([{':
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack
""",
    },
    {
        "name": "to_roman", "level": "easy",
        "signature": "def to_roman(n: int) -> str:",
        "spec": "Convert an integer 1..3999 to a Roman numeral using subtractive notation (4 -> 'IV').",
        "tests": ["to_roman(4) == 'IV'", "to_roman(9) == 'IX'", "to_roman(14) == 'XIV'", "to_roman(1994) == 'MCMXCIV'",
                  "to_roman(3999) == 'MMMCMXCIX'", "to_roman(40) == 'XL'"],
        "reference": """
def to_roman(n):
    vals = [(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),
            (10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]
    out = ''
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out
""",
    },
    {
        "name": "feet_to_meters_rounded", "level": "easy",
        "signature": "def feet_to_meters_rounded(feet: list) -> list:",
        "spec": "Convert each altitude in feet to meters (1 ft = 0.3048 m), rounded to 1 decimal place. "
                "Skip None values.",
        "tests": ["feet_to_meters_rounded([400]) == [121.9]", "feet_to_meters_rounded([]) == []",
                  "feet_to_meters_rounded([0, None, 100]) == [0.0, 30.5]", "feet_to_meters_rounded([-10]) == [-3.0]"],
        "reference": """
def feet_to_meters_rounded(feet):
    return [round(f * 0.3048, 1) for f in feet if f is not None]
""",
    },
    {
        "name": "second_largest", "level": "easy",
        "signature": "def second_largest(nums: list):",
        "spec": "Return the second largest DISTINCT value in nums, or None if there isn't one.",
        "tests": ["second_largest([3, 1, 4, 4]) == 3", "second_largest([5]) is None", "second_largest([2, 2]) is None",
                  "second_largest([-1, -5, -3]) == -3", "second_largest([]) is None"],
        "reference": """
def second_largest(nums):
    vals = sorted(set(nums), reverse=True)
    return vals[1] if len(vals) > 1 else None
""",
    },
    {
        "name": "word_frequencies", "level": "easy",
        "signature": "def word_frequencies(text: str) -> list:",
        "spec": "Count words case-insensitively (a word is a run of letters a-z or apostrophes). Return a list of "
                "(word, count) tuples sorted by count descending, then word ascending.",
        "tests": ["word_frequencies('The cat and the hat.') == [('the', 2), ('and', 1), ('cat', 1), ('hat', 1)]",
                  "word_frequencies('') == []", "word_frequencies(\"don't stop, DON'T\") == [(\"don't\", 2), ('stop', 1)]",
                  "word_frequencies('a1b a') == [('a', 2), ('b', 1)]"],
        "reference": """
import re
from collections import Counter
def word_frequencies(text):
    c = Counter(re.findall(r"[a-z']+", text.lower()))
    return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
""",
    },
    {
        "name": "chunk", "level": "easy",
        "signature": "def chunk(items: list, size: int) -> list:",
        "spec": "Split items into lists of length size (the last one may be shorter). Raise ValueError if size < 1.",
        "tests": ["chunk([1,2,3,4,5], 2) == [[1,2],[3,4],[5]]", "chunk([], 3) == []", "chunk([1,2], 5) == [[1,2]]",
                  "raises(ValueError, chunk, [1], 0)"],
        "reference": """
def chunk(items, size):
    if size < 1:
        raise ValueError('size must be >= 1')
    return [items[i:i + size] for i in range(0, len(items), size)]
""",
    },
    {
        "name": "caesar", "level": "easy",
        "signature": "def caesar(text: str, shift: int) -> str:",
        "spec": "Shift letters by shift positions (wrapping, negative allowed), keep case, leave other characters.",
        "tests": ["caesar('abc', 1) == 'bcd'", "caesar('XyZ', 3) == 'AbC'", "caesar('Hello, World!', -1) == 'Gdkkn, Vnqkc!'",
                  "caesar('abc', 52) == 'abc'", "caesar('', 5) == ''"],
        "reference": """
def caesar(text, shift):
    out = []
    for ch in text:
        if 'a' <= ch <= 'z':
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        elif 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        else:
            out.append(ch)
    return ''.join(out)
""",
    },
    {
        "name": "flatten", "level": "easy",
        "signature": "def flatten(nested: list) -> list:",
        "spec": "Flatten arbitrarily nested lists into one list, keeping order. Tuples and strings are NOT flattened.",
        "tests": ["flatten([1, [2, [3, [4]]], 5]) == [1, 2, 3, 4, 5]", "flatten([]) == []",
                  "flatten([[], [[]]]) == []", "flatten(['ab', (1, 2), [3]]) == ['ab', (1, 2), 3]"],
        "reference": """
def flatten(nested):
    out = []
    for x in nested:
        if isinstance(x, list):
            out.extend(flatten(x))
        else:
            out.append(x)
    return out
""",
    },
    {
        "name": "parse_duration", "level": "easy",
        "signature": "def parse_duration(s: str) -> int:",
        "spec": "Parse strings like '1h30m', '45s', '2h5s', '3m' into total seconds. Units h, m, s appear at most "
                "once each, in that order. Raise ValueError for anything else, including ''.",
        "tests": ["parse_duration('1h30m') == 5400", "parse_duration('45s') == 45", "parse_duration('2h5s') == 7205",
                  "raises(ValueError, parse_duration, '')", "raises(ValueError, parse_duration, '5x')",
                  "raises(ValueError, parse_duration, '3m2h')"],
        "reference": """
import re
def parse_duration(s):
    m = re.fullmatch(r'(?:(\\d+)h)?(?:(\\d+)m)?(?:(\\d+)s)?', s)
    if not s or not m:
        raise ValueError(s)
    h, mi, se = (int(g) if g else 0 for g in m.groups())
    return h * 3600 + mi * 60 + se
""",
    },
    # ---- medium -------------------------------------------------------------
    {
        "name": "merge_intervals", "level": "medium",
        "signature": "def merge_intervals(intervals: list) -> list:",
        "spec": "Merge overlapping or touching [start, end] intervals (any order). Return sorted merged intervals "
                "as lists. [1,3] and [3,5] touch and merge.",
        "tests": ["merge_intervals([[1,3],[2,6],[8,10]]) == [[1,6],[8,10]]", "merge_intervals([]) == []",
                  "merge_intervals([[5,7],[1,3],[3,4]]) == [[1,4],[5,7]]", "merge_intervals([[1,10],[2,3]]) == [[1,10]]"],
        "reference": """
def merge_intervals(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out
""",
    },
    {
        "name": "haversine_km", "level": "medium",
        "signature": "def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:",
        "spec": "Great-circle distance in km between two lat/lon points in degrees, Earth radius 6371 km.",
        "tests": ["abs(haversine_km(0, 0, 0, 1) - 111.195) < 0.01", "haversine_km(10, 20, 10, 20) == 0",
                  "abs(haversine_km(51.5007, -0.1246, 40.6892, -74.0445) - 5574.84) < 1",
                  "abs(haversine_km(90, 0, -90, 0) - 20015.09) < 0.1"],
        "reference": """
import math
def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))
""",
    },
    {
        "name": "spiral_order", "level": "medium",
        "signature": "def spiral_order(matrix: list) -> list:",
        "spec": "Return the elements of a rectangular matrix in clockwise spiral order starting top-left.",
        "tests": ["spiral_order([[1,2,3],[4,5,6],[7,8,9]]) == [1,2,3,6,9,8,7,4,5]", "spiral_order([]) == []",
                  "spiral_order([[1,2,3,4]]) == [1,2,3,4]", "spiral_order([[1],[2],[3]]) == [1,2,3]",
                  "spiral_order([[1,2],[3,4],[5,6]]) == [1,2,4,6,5,3]"],
        "reference": """
def spiral_order(matrix):
    out = []
    m = [row[:] for row in matrix]
    while m:
        out += m.pop(0)
        m = [list(r) for r in zip(*m)][::-1]
    return out
""",
    },
    {
        "name": "word_wrap", "level": "medium",
        "signature": "def word_wrap(text: str, width: int) -> list:",
        "spec": "Greedily wrap words (split on whitespace) into lines of at most width characters, words joined by "
                "single spaces. A word longer than width goes on its own line unbroken.",
        "tests": ["word_wrap('the quick brown fox', 10) == ['the quick', 'brown fox']", "word_wrap('', 5) == []",
                  "word_wrap('a supercalifragilistic b', 5) == ['a', 'supercalifragilistic', 'b']",
                  "word_wrap('  one   two ', 7) == ['one two']"],
        "reference": """
def word_wrap(text, width):
    lines, cur = [], ''
    for w in text.split():
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines
""",
    },
    {
        "name": "nmea_to_decimal", "level": "medium",
        "signature": "def nmea_to_decimal(value: str, hemisphere: str) -> float:",
        "spec": "Convert an NMEA coordinate like '4807.038' (ddmm.mmm) or '01131.000' (dddmm.mmm) plus hemisphere "
                "N/S/E/W to signed decimal degrees, rounded to 6 decimals. S and W are negative.",
        "tests": ["nmea_to_decimal('4807.038', 'N') == 48.1173", "nmea_to_decimal('01131.000', 'E') == 11.516667",
                  "nmea_to_decimal('3345.600', 'S') == -33.76", "nmea_to_decimal('11800.000', 'W') == -118.0"],
        "reference": """
def nmea_to_decimal(value, hemisphere):
    dot = value.index('.')
    deg = int(value[:dot - 2])
    minutes = float(value[dot - 2:])
    d = deg + minutes / 60
    if hemisphere in 'SW':
        d = -d
    return round(d, 6)
""",
    },
    {
        "name": "top_k_frequent", "level": "medium",
        "signature": "def top_k_frequent(items: list, k: int) -> list:",
        "spec": "Return the k most frequent items, most frequent first; ties broken by first appearance in items.",
        "tests": ["top_k_frequent(['a','b','a','c','b','a'], 2) == ['a','b']", "top_k_frequent([], 3) == []",
                  "top_k_frequent(['x','y','z'], 2) == ['x','y']", "top_k_frequent([3,1,1,3,2], 3) == [3,1,2]"],
        "reference": """
def top_k_frequent(items, k):
    counts, first = {}, {}
    for i, x in enumerate(items):
        counts[x] = counts.get(x, 0) + 1
        first.setdefault(x, i)
    return sorted(counts, key=lambda x: (-counts[x], first[x]))[:k]
""",
    },
    {
        "name": "valid_ipv4", "level": "medium",
        "signature": "def valid_ipv4(s: str) -> bool:",
        "spec": "True if s is a dotted IPv4 address: exactly 4 decimal parts 0-255, no leading zeros "
                "(except '0' itself), no spaces or signs.",
        "tests": ["valid_ipv4('192.168.1.1') is True", "valid_ipv4('0.0.0.0') is True", "valid_ipv4('256.1.1.1') is False",
                  "valid_ipv4('01.2.3.4') is False", "valid_ipv4('1.2.3') is False", "valid_ipv4('1.2.3.-4') is False",
                  "valid_ipv4('1.2.3.4 ') is False", "valid_ipv4('1..2.3') is False"],
        "reference": """
def valid_ipv4(s):
    parts = s.split('.')
    if len(parts) != 4:
        return False
    for p in parts:
        if not p.isdigit() or not p.isascii() or (len(p) > 1 and p[0] == '0') or int(p) > 255:
            return False
    return True
""",
    },
    {
        "name": "moving_average", "level": "medium",
        "signature": "def moving_average(values: list, window: int) -> list:",
        "spec": "Simple moving average over each full window, rounded to 3 decimals. Return [] if window > len. "
                "Raise ValueError if window < 1.",
        "tests": ["moving_average([1,2,3,4,5], 2) == [1.5, 2.5, 3.5, 4.5]", "moving_average([1,2], 3) == []",
                  "moving_average([1,1,2], 3) == [1.333]", "raises(ValueError, moving_average, [1], 0)"],
        "reference": """
def moving_average(values, window):
    if window < 1:
        raise ValueError('window')
    return [round(sum(values[i:i + window]) / window, 3) for i in range(len(values) - window + 1)]
""",
    },
    {
        "name": "group_anagrams", "level": "medium",
        "signature": "def group_anagrams(words: list) -> list:",
        "spec": "Group words that are anagrams (case-insensitive). Each group keeps input order; groups are ordered "
                "by the position of their first word.",
        "tests": ["group_anagrams(['eat','tea','tan','ate','nat','bat']) == [['eat','tea','ate'],['tan','nat'],['bat']]",
                  "group_anagrams([]) == []", "group_anagrams(['Listen','silent','x']) == [['Listen','silent'],['x']]"],
        "reference": """
def group_anagrams(words):
    groups = {}
    for w in words:
        groups.setdefault(''.join(sorted(w.lower())), []).append(w)
    return list(groups.values())
""",
    },
    {
        "name": "bearing_deg", "level": "medium",
        "signature": "def bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:",
        "spec": "Initial great-circle bearing from point 1 to point 2 in degrees, 0 = north, clockwise, "
                "normalized to [0, 360), rounded to 1 decimal.",
        "tests": ["bearing_deg(0, 0, 1, 0) == 0.0", "bearing_deg(0, 0, 0, 1) == 90.0", "bearing_deg(0, 0, -1, 0) == 180.0",
                  "bearing_deg(0, 0, 0, -1) == 270.0", "bearing_deg(51.5, 0, 52.2, 0.12) == 6.0"],
        "reference": """
import math
def bearing_deg(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return round(math.degrees(math.atan2(x, y)) % 360, 1)
""",
    },
    # ---- hard ---------------------------------------------------------------
    {
        "name": "eval_expression", "level": "hard",
        "signature": "def eval_expression(expr: str) -> int:",
        "spec": "Evaluate an integer expression with + - * / ( ) and spaces, normal precedence, unary minus "
                "allowed, '/' is integer division truncating toward zero. Do NOT use eval() or exec().",
        "tests": ["eval_expression('2 + 3 * 4') == 14", "eval_expression('(2+3)*4') == 20", "eval_expression('7 / -2') == -3",
                  "eval_expression('-(3 - 5) * 2') == 4", "eval_expression('10 - 2 - 3') == 5",
                  "eval_expression('100/10/5') == 2", "'eval(' not in SOURCE and 'exec(' not in SOURCE"],
        "reference": """
def eval_expression(expr):
    toks = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            toks.append(int(expr[i:j]))
            i = j
            continue
        if c in '+-*/()':
            toks.append(c)
        i += 1
    pos = 0
    def peek():
        return toks[pos] if pos < len(toks) else None
    def take():
        nonlocal pos
        pos += 1
        return toks[pos - 1]
    def atom():
        t = take()
        if t == '-':
            return -atom()
        if t == '(':
            v = add()
            take()
            return v
        return t
    def mul():
        v = atom()
        while peek() in ('*', '/'):
            op = take()
            r = atom()
            if op == '*':
                v *= r
            else:
                q = abs(v) // abs(r)
                v = q if (v >= 0) == (r >= 0) else -q
        return v
    def add():
        v = mul()
        while peek() in ('+', '-'):
            op = take()
            r = mul()
            v = v + r if op == '+' else v - r
        return v
    return add()
""",
    },
    {
        "name": "shortest_path_grid", "level": "hard",
        "signature": "def shortest_path_grid(grid: list) -> int:",
        "spec": "grid is a list of strings with '.' open, '#' wall, 'S' start, 'E' end. Moves are 4-directional. "
                "Return the fewest moves from S to E, or -1 if unreachable.",
        "tests": ["shortest_path_grid(['S.E']) == 2", "shortest_path_grid(['S#E']) == -1",
                  "shortest_path_grid(['S..', '##.', 'E..']) == 6",
                  "shortest_path_grid(['S.#.', '.##.', '...E']) == 5"],
        "reference": """
from collections import deque
def shortest_path_grid(grid):
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == 'S':
                start = (r, c)
    q = deque([(start, 0)])
    seen = {start}
    while q:
        (r, c), d = q.popleft()
        if grid[r][c] == 'E':
            return d
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] != '#' and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append(((nr, nc), d + 1))
    return -1
""",
    },
    {
        "name": "lru_simulate", "level": "hard",
        "signature": "def lru_simulate(capacity: int, ops: list) -> list:",
        "spec": "Simulate an LRU cache. ops is a list of ('put', key, value) or ('get', key). Return the results of "
                "every get in order (-1 if missing). get and put both mark a key most recently used; putting into "
                "a full cache evicts the least recently used key first.",
        "tests": ["lru_simulate(2, [('put',1,1),('put',2,2),('get',1),('put',3,3),('get',2),('get',3)]) == [1,-1,3]",
                  "lru_simulate(1, [('get',5)]) == [-1]",
                  "lru_simulate(2, [('put',1,1),('put',2,2),('put',1,10),('put',3,3),('get',1),('get',2)]) == [10,-1]"],
        "reference": """
from collections import OrderedDict
def lru_simulate(capacity, ops):
    cache, out = OrderedDict(), []
    for op in ops:
        if op[0] == 'get':
            if op[1] in cache:
                cache.move_to_end(op[1])
                out.append(cache[op[1]])
            else:
                out.append(-1)
        else:
            _, k, v = op
            if k in cache:
                cache.move_to_end(k)
            elif len(cache) >= capacity:
                cache.popitem(last=False)
            cache[k] = v
    return out
""",
    },
    {
        "name": "longest_increasing_subsequence", "level": "hard",
        "signature": "def longest_increasing_subsequence(nums: list) -> int:",
        "spec": "Length of the longest strictly increasing subsequence. Must handle 10,000 numbers in under a second.",
        "tests": ["longest_increasing_subsequence([10,9,2,5,3,7,101,18]) == 4", "longest_increasing_subsequence([]) == 0",
                  "longest_increasing_subsequence([7,7,7]) == 1", "longest_increasing_subsequence(list(range(10000))) == 10000",
                  "longest_increasing_subsequence([(i * 7919) % 10007 for i in range(10000)]) == "
                  "_ref_lis([(i * 7919) % 10007 for i in range(10000)])"],
        "reference": """
import bisect
def longest_increasing_subsequence(nums):
    tails = []
    for x in nums:
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)
""",
    },
    {
        "name": "track_associate", "level": "hard",
        "signature": "def track_associate(tracks: dict, detections: list, max_dist: float) -> dict:",
        "spec": "Greedy tracking step. tracks maps track id -> (x, y); detections is a list of (x, y). Repeatedly "
                "pair the closest remaining (track, detection) pair by Euclidean distance (ties: lower track id, "
                "then lower detection index) while the distance is <= max_dist. Return {track_id: detection_index} "
                "for the pairs made.",
        "tests": ["track_associate({1: (0, 0), 2: (10, 0)}, [(9, 0), (1, 0)], 3) == {1: 1, 2: 0}",
                  "track_associate({1: (0, 0)}, [(5, 5)], 3) == {}",
                  "track_associate({1: (0, 0), 2: (2, 0)}, [(1, 0)], 5) == {1: 0}",
                  "track_associate({}, [(1, 1)], 5) == {}",
                  "track_associate({1: (0, 0), 2: (3, 0)}, [(2, 0), (6, 0)], 3.5) == {2: 0}"],
        "reference": """
import math
def track_associate(tracks, detections, max_dist):
    pairs = []
    for tid, (tx, ty) in tracks.items():
        for j, (dx, dy) in enumerate(detections):
            d = math.hypot(tx - dx, ty - dy)
            if d <= max_dist:
                pairs.append((d, tid, j))
    pairs.sort()
    out, used_t, used_d = {}, set(), set()
    for d, tid, j in pairs:
        if tid not in used_t and j not in used_d:
            out[tid] = j
            used_t.add(tid)
            used_d.add(j)
    return out
""",
    },
    {
        "name": "decode_nested", "level": "hard",
        "signature": "def decode_nested(s: str) -> str:",
        "spec": "Decode strings like '3[a2[c]]' -> 'accaccacc' where k[...] repeats the bracket content k times "
                "(k may have several digits, nesting allowed, plain letters may appear anywhere).",
        "tests": ["decode_nested('3[a]2[bc]') == 'aaabcbc'", "decode_nested('3[a2[c]]') == 'accaccacc'",
                  "decode_nested('2[abc]3[cd]ef') == 'abcabccdcdcdef'", "decode_nested('10[x]') == 'x' * 10",
                  "decode_nested('') == ''"],
        "reference": """
def decode_nested(s):
    stack, cur, num = [], '', 0
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)
        elif ch == '[':
            stack.append((cur, num))
            cur, num = '', 0
        elif ch == ']':
            prev, k = stack.pop()
            cur = prev + cur * k
        else:
            cur += ch
    return cur
""",
    },
    {
        "name": "schedule_rooms", "level": "hard",
        "signature": "def schedule_rooms(meetings: list) -> int:",
        "spec": "meetings is a list of (start, end) with start < end. Return the minimum number of rooms so no two "
                "overlapping meetings share a room. A meeting ending at t and one starting at t can share.",
        "tests": ["schedule_rooms([(0,30),(5,10),(15,20)]) == 2", "schedule_rooms([]) == 0",
                  "schedule_rooms([(1,5),(5,10)]) == 1", "schedule_rooms([(1,10),(2,9),(3,8),(9,12)]) == 3"],
        "reference": """
import heapq
def schedule_rooms(meetings):
    ends = []
    for s, e in sorted(meetings):
        if ends and ends[0] <= s:
            heapq.heapreplace(ends, e)
        else:
            heapq.heappush(ends, e)
    return len(ends)
""",
    },
    {
        "name": "parse_csv_line", "level": "hard",
        "signature": "def parse_csv_line(line: str) -> list:",
        "spec": "Split one CSV line on commas. Fields may be wrapped in double quotes; inside quotes commas are "
                "literal and \"\" means one \" character. Do not use the csv module.",
        "tests": ["parse_csv_line('a,b,c') == ['a','b','c']", "parse_csv_line('') == ['']",
                  "parse_csv_line('\"x,y\",z') == ['x,y','z']", "parse_csv_line('\"he said \"\"hi\"\"\",2') == ['he said \"hi\"','2']",
                  "parse_csv_line('a,,') == ['a','','']", "'import csv' not in SOURCE"],
        "reference": """
def parse_csv_line(line):
    out, cur, i, quoted = [], '', 0, False
    while i < len(line):
        c = line[i]
        if quoted:
            if c == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur += '"'
                    i += 1
                else:
                    quoted = False
            else:
                cur += c
        elif c == '"':
            quoted = True
        elif c == ',':
            out.append(cur)
            cur = ''
        else:
            cur += c
        i += 1
    out.append(cur)
    return out
""",
    },
    {
        "name": "count_islands", "level": "hard",
        "signature": "def count_islands(grid: list) -> int:",
        "spec": "grid is a list of equal-length strings of '1' (land) and '0' (water). Count islands of land "
                "connected 4-directionally. Must not hit Python's recursion limit on a 200x200 all-land grid.",
        "tests": ["count_islands(['110','010','001']) == 2", "count_islands([]) == 0", "count_islands(['000']) == 0",
                  "count_islands(['1' * 200] * 200) == 1", "count_islands(['101','010','101']) == 5"],
        "reference": """
def count_islands(grid):
    seen, n = set(), 0
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            if grid[r][c] == '1' and (r, c) not in seen:
                n += 1
                stack = [(r, c)]
                seen.add((r, c))
                while stack:
                    y, x = stack.pop()
                    for ny, nx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                        if 0 <= ny < len(grid) and 0 <= nx < len(grid[ny]) and grid[ny][nx] == '1' and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            stack.append((ny, nx))
    return n
""",
    },
    {
        "name": "build_order", "level": "hard",
        "signature": "def build_order(deps: dict) -> list:",
        "spec": "deps maps each task name to a list of tasks that must come before it (a task may only appear as a "
                "dependency). Return an order containing every task once that respects all dependencies; when "
                "several tasks are ready, take the alphabetically smallest first. Return [] if there is a cycle.",
        "tests": ["build_order({'b': ['a'], 'c': ['a'], 'd': ['b', 'c']}) == ['a', 'b', 'c', 'd']",
                  "build_order({}) == []", "build_order({'a': ['b'], 'b': ['a']}) == []",
                  "build_order({'z': [], 'y': ['x']}) == ['x', 'y', 'z']",
                  "build_order({'c': [], 'b': [], 'a': ['c']}) == ['b', 'c', 'a']"],
        "reference": """
import heapq
def build_order(deps):
    nodes = set(deps)
    for pre in deps.values():
        nodes.update(pre)
    indeg = {n: 0 for n in nodes}
    after = {n: [] for n in nodes}
    for task, pre in deps.items():
        for p in set(pre):
            indeg[task] += 1
            after[p].append(task)
    ready = [n for n in nodes if indeg[n] == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for m in after[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(ready, m)
    return out if len(out) == len(nodes) else []
""",
    },
]

# Helpers available to test expressions (never shown to the model).
TEST_PRELUDE = '''
def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    except Exception:
        return False
    return False

def _ref_lis(nums):
    import bisect
    tails = []
    for x in nums:
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)
'''

SYSTEM = ("You are an expert Python programmer. Write the requested function in Python 3. Use only the standard "
          "library. Reply with the complete function (and any imports it needs) in a single ```python code block.")


def build() -> list:
    return [{"id": f"code/{t['name']}", "kind": t["level"], **t} for t in TASKS]


def messages(item: dict) -> list:
    user = f"{item['signature']}\n\n{item['spec']}"
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
