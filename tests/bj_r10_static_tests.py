#!/usr/bin/env python3
"""BLACK JOHN R10 — static Pine source tests.

Verifies the structural contracts of BLACK_JOHN_R10_MULTI_LANE.pine that are
checkable without the TradingView compiler: budgets, no-repaint discipline,
merge-lane markers and defaults, JSON payload well-formedness, and the event
taxonomy. These are the same checks used for the Basic-limits audit.
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINE = ROOT / "BLACK_JOHN_R10_MULTI_LANE.pine"
SRC = PINE.read_text(encoding="utf-8")
LINES = SRC.splitlines()

# Canonical event taxonomy issued by the engine (single `event` variable).
KNOWN_EVENTS = {
    "LOSS", "RECLAIM", "LATE RECLAIM", "RECLAIM FAILED", "FAILURE",
    "PRICE FAILURE", "LIVE", "NEAR", "ARMED", "REARM", "BUILD", "EXPIRED",
    "ACCEPT", "CONT", "DEGRADED",
}


def strip_line_comment(line: str) -> str:
    i = line.find("//")
    return line if i < 0 else line[:i]


class TestPineBasics(unittest.TestCase):
    def test_file_present_and_v6(self):
        self.assertTrue(PINE.exists(), "indicator file missing")
        self.assertTrue(LINES[0].strip().startswith("//@version=6"))

    def test_indicator_declaration_budgets(self):
        m = re.search(r"indicator\(.*\)", SRC)
        self.assertIsNotNone(m, "indicator() declaration not found")
        decl = m.group(0)
        for arg in ("max_lines_count", "max_labels_count", "max_boxes_count",
                    "max_bars_back", "calc_bars_count"):
            self.assertIn(arg, decl, f"missing {arg} in indicator()")

    def test_no_varip(self):
        self.assertNotIn("varip", SRC, "varip breaks the closed-bar contract")


class TestPlotBudget(unittest.TestCase):
    def count(self, fn):
        return sum(1 for l in LINES if re.match(rf"\s*{fn}\(", l))

    def test_plot_count_within_basic_limit(self):
        total = self.count("plot") + self.count("plotchar") + self.count("plotshape")
        self.assertLessEqual(total, 64, f"plot budget exceeded: {total}/64")

    def test_plot_titles_unique(self):
        titles = []
        for l in LINES:
            m = re.match(r"\s*plot(?:char)?\(", l)
            if m:
                tm = re.search(r'"([^"]+)"', l[m.end():])
                if tm:
                    titles.append(tm.group(1))
        self.assertEqual(len(titles), len(set(titles)),
                         f"duplicate plot titles: {[t for t in titles if titles.count(t) > 1]}")


def user_function_bodies(src: str) -> dict:
    """Map top-level Pine user-function names to their full definition text,
    including the indented body until the first non-indented statement."""
    lines = src.splitlines()
    bodies = {}
    i = 0
    while i < len(lines):
        m = re.match(r"^(\w+)\s*\([^)]*\)\s*=>", lines[i])
        if m:
            name = m.group(1)
            chunk = [lines[i]]
            j = i + 1
            while j < len(lines) and (lines[j].startswith(("    ", "\t")) or not lines[j].strip()):
                chunk.append(lines[j])
                j += 1
            bodies[name] = "\n".join(chunk)
            i = j
        else:
            i += 1
    return bodies


FUNC_BODIES = user_function_bodies(SRC)


class TestNoRepaintDiscipline(unittest.TestCase):
    def test_lookahead_on_requires_confirmed_offset(self):
        """Every lookahead_on call must evaluate a [1]-offset series. When the
        security expression is a user function (the documented safe pattern),
        the [1] offsets live inside that function's body, not at the call site."""
        for i, l in enumerate(LINES):
            code = strip_line_comment(l)
            if "lookahead_on" not in code:
                continue
            called = [fn for fn in FUNC_BODIES if re.search(rf"\b{fn}\s*\(", code)]
            if called:
                for fn in called:
                    self.assertIn(
                        "[1]", FUNC_BODIES[fn],
                        f"lookahead_on expression {fn}() has no [1] confirmed offset "
                        f"in its body (call near line {i+1})")
            else:
                seg = "\n".join(LINES[max(0, i - 2):i + 3])
                self.assertRegex(
                    seg.replace(" ", ""), r"\[1\]",
                    f"lookahead_on without [1] confirmed offset near line {i+1}")

    def test_realtime_only_in_alert_and_lastbar_paths(self):
        for i, l in enumerate(LINES):
            code = strip_line_comment(l)
            if "barstate.isrealtime" in code:
                seg = "\n".join(LINES[max(0, i - 3):i + 1])
                self.assertIn("alert(", "\n".join(LINES[i:i + 12]),
                              f"barstate.isrealtime outside alert path at line {i+1}")


class TestMergeLanes(unittest.TestCase):
    def test_merge_sections_present(self):
        self.assertIn("R10.m MERGE LAYER", SRC)
        self.assertIn("R10.m merged-lane", SRC)
        self.assertIn("statistical respect levels", SRC.lower() or SRC)

    def test_drawing_lanes_default_off(self):
        self.assertRegex(SRC, r'i_mergePlan\s*=\s*input\.bool\(false')
        self.assertRegex(SRC, r'i_mergeStat\s*=\s*input\.bool\(false')

    def test_research_lane_never_gates(self):
        """Merge-lane outputs must not appear in canonical decision expressions."""
        # Extract the decision lines that assign state/readiness/risk.
        decision_zone = SRC[SRC.index("    // Diagnostics are committed only here."):
                            SRC.index("6A-m. R10.m MERGE LAYER")]
        for out in ("mCsi", "mScore", "mSeq", "mProbesUp", "mProbesDn",
                    "mRejects", "planState", "pStatus"):
            self.assertNotIn(out, decision_zone,
                             f"merged-lane output {out} leaked into canonical diagnostics")

    def test_json_payload_balanced_and_valid(self):
        line = next(l for l in LINES if "string payload" in l)
        sq = state = 0
        for c in line:
            if state == 0:
                if c == "'":
                    sq += 1; state = 1
                elif c == '"':
                    state = 2
            elif state == 1:
                if c == "'":
                    sq += 1; state = 0
            else:
                if c == '"':
                    state = 0
        self.assertEqual(state, 0, "unterminated string in JSON payload line")
        self.assertEqual(sq % 2, 0, "odd number of single quotes in payload line")
        ob, cb = line.count("{"), line.count("}")
        self.assertEqual(ob, cb, f"payload braces unbalanced: {ob} vs {cb}")
        self.assertIn('"merge"', line)


class TestEventTaxonomy(unittest.TestCase):
    def test_literal_events_known(self):
        used = set()
        for l in LINES:
            code = strip_line_comment(l)
            m = re.search(r'event\s*:?=\s*"([A-Z][A-Z ]+)"', code)
            if m:
                used.add(m.group(1).strip())
        for m in re.finditer(r'event := "CONT " \+', SRC):
            used.add("CONT")
        unknown = used - KNOWN_EVENTS
        self.assertFalse(unknown, f"events outside the taxonomy: {unknown}")


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=2).result
    summary = {"tests": result.testsRun, "failures": len(result.failures),
               "errors": len(result.errors)}
    (ROOT / "data" / "r10_static_tests.json").write_text(json.dumps(summary, indent=1))
    sys.exit(0 if result.wasSuccessful() else 1)
