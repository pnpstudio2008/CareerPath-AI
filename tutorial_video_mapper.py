"""
AI Career Companion - Tutorial Video Analyzer Catalog & Mistake-Based Recommendation Engine
Maps exact user mistakes (from practical mock test questions, skill breakdowns, and skill gaps)
to the specific tutorial videos in the 'Tutorial Vidoes' directory.
"""

import os
import re
from typing import List, Dict, Any, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TUTORIAL_VIDEOS_DIR = os.path.join(BASE_DIR, "Tutorial Vidoes")


# =========================================================================
# ANALYZED TUTORIAL VIDEO CATALOG (Derived from full video/audio analysis)
# Note: '08 Simple If Statement - Programming World (720p, h264).mp4' is 0 bytes on disk
# and is excluded from recommendations until replaced with a valid video file.
# =========================================================================

TUTORIAL_VIDEOS: List[Dict[str, Any]] = [
    # --- C PROGRAMMING TUTORIALS ---
    {
        "id": "c_if_else",
        "title": "C Programming: Simple If & If-Else Statements",
        "language": "C",
        "duration": "18m 19s",
        "rel_path": os.path.join("C program", "05 If Else Statement - Programming World (720p, h264).mp4"),
        "topics": [
            "Sequential vs conditional execution",
            "Simple if syntax and workflow",
            "if-else branching (header, body of if, body of else)",
            "C keyword case sensitivity (if/else lowercase)",
            "printf/scanf %d format specifiers & finding bigger of two numbers"
        ],
        "mistakes_covered": [
            "Putting a condition on else (e.g., else (n1 < n2))",
            "Writing uppercase If / ELSE keywords in case-sensitive C",
            "Mismatched %d format specifiers or missing spaces/commas in scanf",
            "Declaring unnecessary extra variables for single-value comparisons"
        ],
        "keywords": [
            "if else", "if-else", "simple if", "else condition", "else (",
            "case sensitive", "case-sensitive", "bigger of two",
            "conditional statement in c", "c conditional"
        ],
        "regex_patterns": [
            r"\belse\s*\(", r"\bif[\s\-]+else\b", r"\bsimple\s+if\b"
        ]
    },
    {
        "id": "c_nested_if_else",
        "title": "C Programming: If-Else Examples & Nested If-Else",
        "language": "C",
        "duration": "22m 40s",
        "rel_path": os.path.join("C program", "06 If Else Examples & Nested If Else Statements - Programming World (720p, h264).mp4"),
        "topics": [
            "Odd or Even using modulus (%) vs division (/)",
            "Positive vs Negative check (and 0 edge case)",
            "Leap year divisibility check",
            "Nested if-else syntax and clean indentation",
            "Finding the biggest of three numbers"
        ],
        "mistakes_covered": [
            "Confusing division (/) with modulus (%) when checking remainders",
            "Using assignment (=) instead of equality comparison (==) inside if",
            "Two-branch if-else misclassifying 0 as negative",
            "Assuming symmetric nesting is mandatory or omitting block indentation"
        ],
        "keywords": [
            "nested if", "nested if-else", "odd or even", "even or odd",
            "modulus", "remainder", "leap year", "biggest of three",
            "largest of three", "assignment vs equality", "= vs =="
        ],
        "regex_patterns": [
            r"\bnested\s+if\b", r"\bmodulus\b", r"%\s*2\s*==\s*0",
            r"\bleap\s+year\b", r"\bbiggest\s+of\s+three\b", r"=\s*vs\s*=="
        ]
    },
    {
        "id": "c_switch_case",
        "title": "C Programming: Switch Case Statement & Break Fall-Through",
        "language": "C",
        "duration": "21m 54s",
        "rel_path": os.path.join("C program", "08 Switch Case Statement in C Programming Language - Programming World (720p, h264).mp4"),
        "topics": [
            "switch-case syntax (case, break, default)",
            "Allowed switch expression types (int and char only)",
            "Direct jump lookup vs sequential else-if ladder",
            "Menu-driven calculator & RGB char selector",
            "Intentional fall-through with stacked cases (case 'R': case 'r':)"
        ],
        "mistakes_covered": [
            "Forgetting break; causing unintended fall-through across cases",
            "Using float, double, string, or range conditions in switch",
            "Putting a semicolon (;) instead of a colon (:) after case labels",
            "Putting single quotes around integer case constants (e.g., case '1':)"
        ],
        "keywords": [
            "switch", "switch case", "switch-case", "fall-through", "fall through",
            "break;", "default:", "case label", "colon", "else-if ladder"
        ],
        "regex_patterns": [
            r"\bswitch\b", r"\bfall[\s\-]?through\b", r"\bcase\b.*\bbreak\b",
            r"\bdefault\s*:"
        ]
    },
    {
        "id": "c_while_loop",
        "title": "C Programming: While Loop Fundamentals & Tracing",
        "language": "C",
        "duration": "21m 11s",
        "rel_path": os.path.join("C program", "09 While Loop in C - Programming World (720p, h264).mp4"),
        "topics": [
            "Entry-controlled while loop syntax and execution flow",
            "3 essential loop parts: initialization, condition, update (i++)",
            "Tracing control variable value after loop exit",
            "Printing repeated messages and sequences 1 to 10"
        ],
        "mistakes_covered": [
            "Forgetting the update statement (i++) causing an infinite loop",
            "Forgetting to initialize the loop control variable before while",
            "Off-by-one relational operator errors (< vs <=)",
            "Misunderstanding post-loop variable value (e.g., i becomes 6 after 1..5)"
        ],
        "keywords": [
            "while loop", "infinite loop", "control variable", "initialization",
            "off-by-one", "post-loop", "i++", "entry-controlled", "loop terminates", "iteration"
        ],
        "regex_patterns": [
            r"(?<!\}\s)\bwhile\s*\(", r"(?<!do[\s\-])\bwhile\s+loop\b", r"\bcontrol\s+variable\b",
            r"\bloop\s+(?:exits?|terminates?)\b"
        ]
    },
    {
        "id": "c_while_ranges",
        "title": "C Programming: While Loop Ranges, Summation & ASCII Alphabets",
        "language": "C",
        "duration": "17m 00s",
        "rel_path": os.path.join("C program", "10 While Loop Printing Range of Numbers & Alphabets - Programming World (720p, h264).mp4"),
        "topics": [
            "Accumulator pattern & compound assignment (sum += i)",
            "Reverse iteration with decrement (i--)",
            "Iterating char variables A-Z and z-a via ASCII comparisons",
            "%c vs %d format specifiers for char variables",
            "Tab (\\t) vs newline (\\n) console output formatting"
        ],
        "mistakes_covered": [
            "Confusing %c and %d when printing char variables (prints ASCII code 65/97)",
            "Misunderstanding how character comparisons ('A' <= 'Z') use ASCII values",
            "Mismatching uppercase ('A'..'Z') and lowercase ('a'..'z') bounds",
            "Forgetting to initialize accumulator sum = 0"
        ],
        "keywords": [
            "ascii", "char", "%c", "%d", "sum +=", "accumulator",
            "reverse iteration", "alphabet", "decrement", "compound assignment"
        ],
        "regex_patterns": [
            r"\bascii\b", r"%c\b", r"\bchar\b.*while", r"\bsum\s*\+=",
            r"\balphabet"
        ]
    },
    {
        "id": "c_do_while",
        "title": "C Programming: Do-While Loop, Factorial & Power Calculation",
        "language": "C",
        "duration": "26m 20s",
        "rel_path": os.path.join("C program", "11 Do While Loop - Programming World (720p, h264).mp4"),
        "topics": [
            "do-while syntax and mandatory trailing semicolon",
            "Entry-controlled (while) vs Exit-controlled (do-while) loops",
            "Interactive repeat-until-user-stops pattern using scanf(\" %c\", &choice)",
            "Factorial (fact *= i) & power (power *= base) with neutral init = 1"
        ],
        "mistakes_covered": [
            "Forgetting the mandatory semicolon after while (condition); in do-while",
            "Expecting do-while to execute 0 times when initial condition is false",
            "Using || instead of && in exit conditions (choice != 'n' || choice != 'N' -> infinite loop)",
            "Leftover newline in input buffer breaking scanf(\"%c\") without leading space",
            "Initializing multiplication accumulators (factorial/power) to 0 instead of 1"
        ],
        "keywords": [
            "do-while", "do while", "exit-controlled", "exit controlled",
            "semicolon", "factorial", "power", "buffer", "scanf(\" %c\"",
            "!= 'n' ||", "&& instead of ||"
        ],
        "regex_patterns": [
            r"\bdo[\s\-]*while\b", r"\bdo\s*\{", r"\bexit[\s\-]+controlled\b",
            r"\bfactorial\b", r"\bsemicolon\b.*while"
        ]
    },
    {
        "id": "c_prime_number",
        "title": "C Programming: Prime Number Check, For Loop & Block Braces",
        "language": "C",
        "duration": "8m 54s",
        "rel_path": os.path.join("C program", "13 Check for Prime Number Using C Program - Programming World (720p, h264).mp4"),
        "topics": [
            "Prime number divisibility logic using for (i = 2; i < no; i++)",
            "Flag variable pattern (flag = 1) with early break",
            "C block scoping with curly braces {} vs indentation",
            "Reading user input with scanf(\"%d\", &no)"
        ],
        "mistakes_covered": [
            "Starting prime divisor loop at i = 1 (every number is divisible by 1)",
            "Omitting curly braces {} on multi-statement if blocks (break runs unconditionally)",
            "Confusing C indentation with Python block scoping",
            "Using an uninitialized input variable without scanf"
        ],
        "keywords": [
            "prime", "prime number", "curly braces", "indentation in c",
            "flag = 1", "for (i = 2", "i = 1", "break", "block scope"
        ],
        "regex_patterns": [
            r"\bprime\b", r"\bcurly\s+braces?\b", r"\bi\s*=\s*1\b",
            r"\bflag\s*=\s*0\b"
        ]
    },

    # --- PYTHON TUTORIALS ---
    {
        "id": "py_std_library",
        "title": "Python: Standard Library (math, random, statistics)",
        "language": "Python",
        "duration": "18m 13s",
        "rel_path": os.path.join("Python", "07 Python Standard Library - Programming World (720p, h264).mp4"),
        "topics": [
            "Importing and calling standard library modules (import math, random, statistics)",
            "math.ceil, math.floor, math.sqrt, math.exp, math.fabs, math.log, math.pow, math.pi",
            "random.random() [0.0, 1.0), random.randint(a, b) inclusive, random.randrange(start, stop, step)",
            "statistics.mean, statistics.median, statistics.mode"
        ],
        "mistakes_covered": [
            "Confusing math.ceil(-1.03) (-1.0) vs math.floor(-1.03) (-2)",
            "Thinking random.random() can return 1.0 or randint(a, b) excludes b",
            "Misunderstanding random.randrange(start, stop, step) skipped values",
            "Computing median without sorting data first, or missing import/print in scripts"
        ],
        "keywords": [
            "standard library", "math.", "ceil", "floor", "sqrt", "fabs",
            "random.random", "randint", "randrange", "statistics", "median", "mode", "mean"
        ],
        "regex_patterns": [
            r"\bmath\.", r"\bceil\b", r"\bfloor\b", r"\brandint\b",
            r"\brandrange\b", r"\brandom\.random\b", r"\bstatistics\b", r"\bstandard\s+library\b"
        ]
    },
    {
        "id": "py_nested_if",
        "title": "Python: Nested If Statements & Indentation Control Flow",
        "language": "Python",
        "duration": "13m 42s",
        "rel_path": os.path.join("Python", "11 Nested If Statements - Programming World (720p, h264).mp4"),
        "topics": [
            "Nested if / if-else syntax and execution paths",
            "Outer if vs inner if evaluation & short-circuit skipping",
            "Python indentation rules pairing else with its matching if",
            "Worked example: Largest of three numbers"
        ],
        "mistakes_covered": [
            "Misaligning indentation so else binds to the wrong if",
            "Thinking inner if condition is evaluated when outer if is False",
            "Deciding largest of three after comparing only two variables"
        ],
        "keywords": [
            "nested if", "indentation", "outer if", "inner if",
            "largest of three", "else pairing", "if-elif"
        ],
        "regex_patterns": [
            r"\bnested\s+if\b", r"\bouter\s+if\b", r"\binner\s+if\b",
            r"\belse\s+pairing\b", r"\bindentation\b"
        ]
    },
    {
        "id": "py_while_loop",
        "title": "Python: While Loop, Initialization & Increment Rules",
        "language": "Python",
        "duration": "17m 25s",
        "rel_path": os.path.join("Python", "14 Python While Loop - Programming World (720p, h264).mp4"),
        "topics": [
            "while <condition>: syntax and execution cycle",
            "Control variable initialization and update (i += 1)",
            "Accumulators, squares, and odd/even sums up to n",
            "Indentation boundaries for loop body vs post-loop statements"
        ],
        "mistakes_covered": [
            "Using i++ or ++i in Python (SyntaxError; must use i += 1)",
            "Forgetting to initialize the loop variable (NameError)",
            "Forgetting i += 1 causing an infinite loop",
            "Placing final print() indented inside the while loop body"
        ],
        "keywords": [
            "while loop", "i++", "i += 1", "infinite loop", "nameerror",
            "indentation inside loop", "python while"
        ],
        "regex_patterns": [
            r"\bwhile\b", r"i\+\+", r"\+\= 1", r"\binfinite\s+loop\b"
        ]
    },
    {
        "id": "py_string_slicing",
        "title": "Python: String Slicing, Negative Indexing & Reversal",
        "language": "Python",
        "duration": "9m 15s",
        "rel_path": os.path.join("Python", "19 Python String Slicing - Programming World (720p, h264).mp4"),
        "topics": [
            "Forward (0..n-1) and negative (-n..-1) indexing",
            "Slice syntax str[start:stop:step] (stop index excluded)",
            "Default start/stop bounds ([:stop], [start:], [:])",
            "Negative step reversal (s[::-1]) & palindrome check",
            "Out-of-bounds slicing vs single-character indexing"
        ],
        "mistakes_covered": [
            "Assuming the stop index in s[start:stop] is inclusive",
            "Expecting out-of-bounds slicing s[4:8] to raise IndexError (unlike s[5])",
            "Confusion mixing positive and negative slice indices (word[3:-2])",
            "Reversing strings incorrectly instead of s[::-1]"
        ],
        "keywords": [
            "string slicing", "slicing", "slice", "[::-1]", "negative index",
            "stop index", "step", "palindrome", "indexerror", "out-of-bounds"
        ],
        "regex_patterns": [
            r"\bslic(?:e|ing)\b", r"\[\s*:\s*:\s*-1\s*\]", r"\[\d*:\d*",
            r"\bnegative\s+index", r"\bpalindrome\b"
        ]
    },
    {
        "id": "py_string_functions",
        "title": "Python: String Built-in Methods & Classification",
        "language": "Python",
        "duration": "13m 04s",
        "rel_path": os.path.join("Python", "20 Python String Functions - Programming World (720p, h264).mp4"),
        "topics": [
            "len(s) built-in vs string methods",
            "capitalize, count, find vs index, replace, strip/lstrip/rstrip",
            "Character checks: isalnum, isalpha, isdigit, isspace, islower, isupper, istitle",
            "Case conversion: lower, upper, title, startswith, endswith",
            "join(), split(), and partition()"
        ],
        "mistakes_covered": [
            "Calling s.len() instead of built-in len(s)",
            "Confusing find() (returns -1) with index() (raises ValueError)",
            "Thinking isalnum() allows spaces or isupper() fails when digits are present",
            "Passing a plain string to '*'.join(s) (inserts between every character)",
            "Confusing split() (returns list, removes sep) with partition() (returns 3-tuple, keeps sep)"
        ],
        "keywords": [
            "string function", "string method", "find()", "index()", "split()",
            "partition()", "join()", "isalnum", "isalpha", "isspace", "isupper",
            "strip()", "capitalize", "startswith", "endswith", "s.len()"
        ],
        "regex_patterns": [
            r"\bfind\s*\(\)", r"\bpartition\s*\(\)", r"\bsplit\s*\(\)",
            r"\bjoin\s*\(\)", r"\bisalnum\b", r"\bisupper\b", r"\bstring\s+(?:method|function)"
        ]
    },
    {
        "id": "py_list_functions",
        "title": "Python: List Methods, Sorting & 2D Lists",
        "language": "Python",
        "duration": "17m 40s",
        "rel_path": os.path.join("Python", "22 Python List Functions - Programming World (720p, h264).mp4"),
        "topics": [
            "list() constructor, len(), index(), count(), min(), max(), sum()",
            "Adding: append() vs extend() vs insert()",
            "Removing: pop(), remove(), clear(), and del statement",
            "Sorting: lst.sort() in-place vs sorted(lst) new list, reverse()",
            "Nested / 2D regular & irregular lists and linear search"
        ],
        "mistakes_covered": [
            "Assigning lst2 = lst.append(x) or lst.sort() (both modify in-place and return None)",
            "Passing multiple args to append() or passing non-iterable int to extend()",
            "Thinking append([12, 14]) flattens elements like extend([12, 14])",
            "Confusing clear() (empties to []) with del lst (deletes variable -> NameError)",
            "Assuming insert() raises IndexError on out-of-bounds index (it clamps to start/end)"
        ],
        "keywords": [
            "list", "append", "extend", "insert", "pop", "remove", "clear",
            "del ", "sort()", "sorted()", "2d list", "nested list"
        ],
        "regex_patterns": [
            r"\bappend\b", r"\bextend\b", r"\.sort\s*\(", r"\bsorted\s*\(",
            r"\bremove\s*\(", r"\bpop\s*\(", r"\bclear\s*\(", r"\blist\b"
        ]
    },
    {
        "id": "py_tuple_functions",
        "title": "Python: Tuple Functions, Immutability & Nested Tuples",
        "language": "Python",
        "duration": "6m 50s",
        "rel_path": os.path.join("Python", "24 Python Tuple Functions - Programming World (720p, h264).mp4"),
        "topics": [
            "len(), max(), min(), sum(), index(), count(), tuple() constructor",
            "Sorting tuples with sorted(tup) (returns a list, no tup.sort())",
            "Workarounds for modifying tuples (unpack/repack, tuple->list->tuple)",
            "Nested tuples & heterogeneous type restrictions"
        ],
        "mistakes_covered": [
            "Calling tup.sort() on an immutable tuple (AttributeError)",
            "Assuming sorted(tup) returns a tuple instead of a list",
            "Thinking t1 = tuple(sorted(t1)) mutates the original tuple in-place",
            "Calling max(), min(), or sum() on heterogeneous or nested tuples (TypeError)"
        ],
        "keywords": [
            "tuple", "immutable", "immutability", "tuple()", "nested tuple",
            "tup.sort", "t.sort", "sorted(tup", "sorted(t)", "unpack"
        ],
        "regex_patterns": [
            r"\btuple\b", r"\bimmutab", r"\bt(?:up)?\.sort\s*\(", r"\bsorted\s*\(\s*t(?:up)?\s*\)"
        ]
    }
]

VIDEO_BY_ID: Dict[str, Dict[str, Any]] = {v["id"]: v for v in TUTORIAL_VIDEOS}


def normalize_base_url(base_url: Optional[str] = None) -> str:
    """Normalizes the base URL used to build clickable video tutorial hyperlinks."""
    if not base_url:
        base_url = (
            os.environ.get("BASE_URL")
            or os.environ.get("RENDER_EXTERNAL_URL")
            or "http://127.0.0.1:5000"
        )
    if base_url.startswith("http://") and "ai-career-companion.pnpstudio.in" in base_url:
        base_url = "https://" + base_url[7:]
    return base_url.rstrip("/")


def get_tutorial_video_file(video_id: str) -> Optional[Dict[str, Any]]:
    """
    Validates video_id against the whitelisted catalog and ensures the file exists
    and is non-empty (> 0 bytes) on disk.
    """
    video = VIDEO_BY_ID.get(str(video_id or "").strip())
    if not video:
        return None

    abs_path = os.path.abspath(os.path.join(TUTORIAL_VIDEOS_DIR, video["rel_path"]))
    # Ensure resolved path stays strictly inside TUTORIAL_VIDEOS_DIR
    if not abs_path.startswith(os.path.abspath(TUTORIAL_VIDEOS_DIR) + os.sep):
        return None
    if not os.path.isfile(abs_path) or os.path.getsize(abs_path) <= 0:
        return None

    result = dict(video)
    result["abs_path"] = abs_path
    result["size_bytes"] = os.path.getsize(abs_path)
    return result


def _score_video_for_text(video: Dict[str, Any], text: str, skill_hint: str = "") -> float:
    """Scores how relevant a tutorial video is to a specific mistake/question text."""
    if not text and not skill_hint:
        return 0.0

    combined = f"{skill_hint} {text}".lower()
    hint_low = skill_hint.lower().strip()
    lang = video["language"].lower()

    # Enforce strict language separation when skill hint clearly names C or Python
    is_c_hint = bool(re.search(r'(?:^|\b)c(?:\s+programming|\s+language)?(?:\b|$)', hint_low)) and "c++" not in hint_low and "c#" not in hint_low
    is_py_hint = "python" in hint_low

    if is_c_hint and lang != "c":
        return 0.0
    if is_py_hint and lang != "python":
        return 0.0

    # Also check explicit language words in the question itself
    mentions_python = bool(re.search(r'\bpython\b', combined))
    mentions_c = bool(re.search(r'\bin\s+c\b|\bc\s+program|\bscanf\b|\bprintf\b|\bswitch\s*\(', combined))
    if mentions_python and not mentions_c and lang != "python":
        return 0.0
    if mentions_c and not mentions_python and lang != "c":
        return 0.0

    score = 0.0
    for kw in video.get("keywords", []):
        kw_low = kw.lower()
        if len(kw_low) <= 4:
            if re.search(r'(?<![a-z0-9])' + re.escape(kw_low) + r'(?![a-z0-9])', combined):
                score += 3.0
        elif kw_low in combined:
            score += 4.0

    for pat in video.get("regex_patterns", []):
        if re.search(pat, combined, re.IGNORECASE):
            score += 5.0

    # Slight boost if language matches explicitly
    if (is_c_hint and lang == "c") or (is_py_hint and lang == "python"):
        score += 1.5

    return score


def match_tutorial_videos_for_mistakes(
    mistakes: Optional[List[Dict[str, Any]]] = None,
    skill_breakdown: Optional[Dict[str, Any]] = None,
    skill_gaps: Optional[List[str]] = None,
    base_url: Optional[str] = None,
    max_videos: int = 5
) -> List[Dict[str, Any]]:
    """
    Matches ONLY the specific tutorial videos relevant to the mistakes a user actually made.
    - Never returns all videos in one report.
    - If mistakes (wrong/skipped questions) are provided, maps each mistake to its best matching video.
    - Only falls back to skill_breakdown (<60% in C/Python) when no granular question mistakes exist.
    """
    resolved_base = normalize_base_url(base_url)
    selected: Dict[str, Dict[str, Any]] = {}

    # 1. Primary: Exact per-question mistakes from detailed_review / mistakes
    if mistakes and isinstance(mistakes, list):
        for m in mistakes:
            if not isinstance(m, dict):
                continue
            if m.get("is_correct") is True:
                continue

            q_text = str(m.get("question") or "")
            expl_text = str(m.get("explanation") or "")
            skill_tag = str(m.get("skill") or m.get("skill_tag") or m.get("topic") or "")
            user_opt = str(m.get("user_option") or "Skipped")
            explicit_vid_id = m.get("tutorial_video_id")

            matched_vid = None
            match_score = 0.0

            # Direct tag match (for curated questions)
            if explicit_vid_id:
                cand = get_tutorial_video_file(explicit_vid_id)
                if cand:
                    matched_vid = cand
                    match_score = 100.0

            # Content & mistake keyword matching fallback (works for any question)
            if not matched_vid:
                best_cand = None
                best_sc = 0.0
                search_blob = f"{q_text} {expl_text}"
                for v in TUTORIAL_VIDEOS:
                    # Skip missing/0-byte files
                    if not get_tutorial_video_file(v["id"]):
                        continue
                    sc = _score_video_for_text(v, search_blob, skill_hint=skill_tag)
                    if sc > best_sc:
                        best_sc = sc
                        best_cand = v
                if best_cand and best_sc >= 5.0:
                    matched_vid = get_tutorial_video_file(best_cand["id"])
                    match_score = best_sc

            if matched_vid:
                vid_id = matched_vid["id"]
                short_q = (q_text[:82] + "...") if len(q_text) > 85 else q_text
                reason_text = f"Missed [{skill_tag}] ({'Skipped' if user_opt.lower() == 'skipped' else 'Answered ' + user_opt}): \"{short_q}\""
                if vid_id not in selected:
                    selected[vid_id] = {
                        "video_id": vid_id,
                        "title": matched_vid["title"],
                        "language": matched_vid["language"],
                        "duration": matched_vid["duration"],
                        "rel_path": matched_vid["rel_path"],
                        "watch_url": f"{resolved_base}/tutorials/watch/{vid_id}",
                        "stream_url": f"{resolved_base}/tutorials/stream/{vid_id}",
                        "reasons": [reason_text],
                        "mistakes_addressed": matched_vid["mistakes_covered"][:2],
                        "score": match_score
                    }
                elif reason_text not in selected[vid_id]["reasons"]:
                    selected[vid_id]["reasons"].append(reason_text)
                    selected[vid_id]["score"] = max(selected[vid_id]["score"], match_score)

    # 2. Secondary fallback ONLY if no granular question mistakes triggered videos
    # (e.g., legacy test records that only stored skill_breakdown)
    if not selected and isinstance(skill_breakdown, dict) and skill_breakdown and not mistakes:
        for sk_name, sk_stats in skill_breakdown.items():
            if not isinstance(sk_stats, dict):
                continue
            c = sk_stats.get("correct", 0)
            t = sk_stats.get("total", 0)
            acc = int(round((c / max(1, t)) * 100)) if t > 0 else 0
            if acc >= 60:
                continue

            sk_low = str(sk_name).lower().strip()
            # Match at most 1-2 core videos for the weak language/topic
            candidates = []
            for v in TUTORIAL_VIDEOS:
                if not get_tutorial_video_file(v["id"]):
                    continue
                sc = _score_video_for_text(v, sk_low, skill_hint=sk_name)
                if sc > 0:
                    candidates.append((sc, v))
            candidates.sort(key=lambda x: x[0], reverse=True)
            for sc, v in candidates[:2]:
                vid_id = v["id"]
                if vid_id not in selected:
                    selected[vid_id] = {
                        "video_id": vid_id,
                        "title": v["title"],
                        "language": v["language"],
                        "duration": v["duration"],
                        "rel_path": v["rel_path"],
                        "watch_url": f"{resolved_base}/tutorials/watch/{vid_id}",
                        "stream_url": f"{resolved_base}/tutorials/stream/{vid_id}",
                        "reasons": [f"Low accuracy ({acc}%) in {sk_name} practical assessment"],
                        "mistakes_addressed": v["mistakes_covered"][:2],
                        "score": sc
                    }

    # 3. Tertiary fallback ONLY if test wasn't recorded with question mistakes AND skill_gaps explicitly target C/Python subtopics
    if not selected and not mistakes and isinstance(skill_gaps, list) and skill_gaps:
        for gap in skill_gaps:
            gap_str = str(gap).strip()
            if not gap_str:
                continue
            best_v = None
            best_sc = 0.0
            for v in TUTORIAL_VIDEOS:
                if not get_tutorial_video_file(v["id"]):
                    continue
                sc = _score_video_for_text(v, gap_str, skill_hint=gap_str)
                if sc > best_sc:
                    best_sc = sc
                    best_v = v
            if best_v and best_sc >= 5.0 and best_v["id"] not in selected:
                vid_id = best_v["id"]
                selected[vid_id] = {
                    "video_id": vid_id,
                    "title": best_v["title"],
                    "language": best_v["language"],
                    "duration": best_v["duration"],
                    "rel_path": best_v["rel_path"],
                    "watch_url": f"{resolved_base}/tutorials/watch/{vid_id}",
                    "stream_url": f"{resolved_base}/tutorials/stream/{vid_id}",
                    "reasons": [f"Skill gap identified: {gap_str}"],
                    "mistakes_addressed": best_v["mistakes_covered"][:2],
                    "score": best_sc
                }
                if len(selected) >= 2:
                    break

    results = sorted(selected.values(), key=lambda x: x["score"], reverse=True)[:max_videos]
    for item in results:
        item["reason"] = item["reasons"][0] if item.get("reasons") else "Targeted remediation"
    return results
