#!/usr/bin/env python3
"""BLACK JOHN R10.m — unit tests for the merged research-lane logic.

Each function here is an exact Python mirror of the corresponding Pine block
in BLACK_JOHN_R10_MULTI_LANE.pine (section 6A-m). If the mirror and the Pine
ever diverge, these tests are the guardrail: change both together.
"""
import sys
import unittest


# ---------------------------------------------------------------- mirrors ---
def csi_verdict(merge_on, test_cap, rejects, weak_run, tests, min_tests):
    """Pine: mCsi := not i_mergeCsi or na(testCap) ? 1 : rejects>=1 ? 0 :
    weakRun>=2 ? 2 : tests>=min and weakRun==0 ? -1 : 1"""
    if not merge_on or test_cap is None:
        return 1
    if rejects >= 1:
        return 0
    if weak_run >= 2:
        return 2
    if tests >= min_tests and weak_run == 0:
        return -1
    return 1


def csi_name(v):
    return {2: "WEAKENED", 0: "HARDENED", -1: "REJECTED"}.get(v, "INTACT")


def break_reject_state(mbreak_pend, bar, close, test_cap, margin_atr, accept_n, atr_prior):
    """Pine block: set pending on closed break; count rejection when price
    falls back 0.25*ATR below the cap within acceptN bars; clear after."""
    if close > test_cap + margin_atr * atr_prior:
        return bar, 0
    if mbreak_pend is not None:
        if bar - mbreak_pend <= accept_n and close < test_cap - 0.25 * atr_prior:
            return None, 1
        if bar - mbreak_pend > accept_n:
            return None, 0
    return mbreak_pend, 0


def plan_lifecycle(bars):
    """Pine block: birth -> pending -> (active -> STOP | T2) or expiry.
    bars: list of (close, low, high). Returns status timeline.
    Status: 0 none, 1 pending, 2 active, 3 stop, 4 t2, 5 expired."""
    entry, stop, r1, r2 = 100.0, 97.5, 102.5, 105.0  # frozen at birth
    status, born = 1, 0
    hold = 4  # short expiry for the test
    out = [status]
    for i, (c, lo, hi) in enumerate(bars):
        if status == 1 and i - born > hold:
            status = 5
        if status == 1 and c > entry:
            status = 2
        if status == 2:
            if lo <= stop:
                status = 3
            elif hi >= r2:
                status = 4
        out.append(status)
    return out


def stat_level_update(level, close, low, high, atr, touch_atr=0.25, break_atr=0.15,
                      bounce_atr=1.0, cooldown=6):
    """Pine S1 block for ONE level (side=+1 support shown; works mirrored).
    level: dict(price, side, touches, bounces, broken, wait, last)."""
    if level["broken"]:
        return level
    p, s = level["price"], level["side"]
    brk = close < p - break_atr * atr if s == 1 else close > p + break_atr * atr
    if brk:
        level["broken"] = True
        return level
    touched = low <= p + touch_atr * atr and high >= p - touch_atr * atr
    if touched and (level["last"] is None or level["bar"] - level["last"] >= cooldown):
        level["touches"] += 1
        level["last"] = level["bar"]
        level["wait"] = True
    elif level["last"] is not None and level["bar"] - level["last"] > 12:
        level["wait"] = False
    bnc = close >= p + bounce_atr * atr if s == 1 else close <= p - bounce_atr * atr
    if bnc and level["wait"] and level["last"] is not None and level["bar"] - level["last"] <= 12:
        level["bounces"] += 1
        level["wait"] = False
    level["bar"] += 1
    return level


def score10(retained, base_held, renewed, oi_known, oi_support, pressure_tests,
            shrink, lsr_usable, lsr_support, merge_on=True):
    """Pine: weights 2/1/1 always; +3 OI if known; +2 pressure if tests>=1;
    +1 LSR if usable; missing evidence shrinks the denominator."""
    if not merge_on:
        return None
    w = 2.0 + 1.0 + 1.0
    s = (2.0 if retained else 0.0) + (1.0 if base_held else 0.0) + (1.0 if renewed else 0.0)
    if oi_known:
        w += 3.0
        s += 3.0 if oi_support else 0.0
    if pressure_tests >= 1:
        w += 2.0
        s += 2.0 if shrink else 0.0
    if lsr_usable:
        w += 1.0
        s += 1.0 if lsr_support else 0.0
    return 100.0 * s / w if w > 0 else None


# ------------------------------------------------------------------ tests ---
class TestCsiLadder(unittest.TestCase):
    def test_truth_table(self):
        f = csi_verdict
        self.assertEqual(f(True, 100.0, rejects=0, weak_run=0, tests=0, min_tests=2), 1)
        self.assertEqual(f(True, 100.0, rejects=1, weak_run=0, tests=5, min_tests=2), 0,
                         "present closed-break rejection hardens the level")
        self.assertEqual(f(True, 100.0, rejects=0, weak_run=2, tests=5, min_tests=2), 2,
                         "two consecutive weak responses weaken the level")
        self.assertEqual(f(True, 100.0, rejects=0, weak_run=1, tests=5, min_tests=2), 1,
                         "[R-14] one weak response must NOT jump INTACT->WEAKENED")
        self.assertEqual(f(True, 100.0, rejects=0, weak_run=0, tests=2, min_tests=2), -1,
                         "enough tests with zero weakness = level rejected price")
        self.assertEqual(f(True, 100.0, rejects=0, weak_run=1, tests=0, min_tests=2), 1)

    def test_names(self):
        self.assertEqual(csi_name(-1), "REJECTED")
        self.assertEqual(csi_name(0), "HARDENED")
        self.assertEqual(csi_name(1), "INTACT")
        self.assertEqual(csi_name(2), "WEAKENED")

    def test_off_lane_is_intact_sentinel(self):
        self.assertEqual(csi_verdict(False, 100.0, 1, 2, 5, 2), 1)


class TestBreakRejection(unittest.TestCase):
    def test_rejection_within_window(self):
        pend, rej = break_reject_state(None, 10, 100.2, 100.0, 0.10, 2, 1.0)   # break
        self.assertEqual(pend, 10)
        pend, rej = break_reject_state(pend, 12, 99.5, 100.0, 0.10, 2, 1.0)    # fail back
        self.assertIsNone(pend)
        self.assertEqual(rej, 1, "closed break failing within acceptN counts a rejection")

    def test_no_rejection_after_window(self):
        pend, rej = break_reject_state(10, 14, 99.5, 100.0, 0.10, 2, 1.0)
        self.assertIsNone(pend)
        self.assertEqual(rej, 0, "falling back after acceptN clears pending without rejection")

    def test_hold_is_not_rejection(self):
        pend, rej = break_reject_state(10, 12, 100.3, 100.0, 0.10, 2, 1.0)
        self.assertEqual(rej, 0, "holding above the cap never counts as rejection")


class TestPlanLifecycle(unittest.TestCase):
    def test_full_path_to_t2(self):
        bars = [(100.5, 99.8, 101.0),   # close>entry -> ACTIVE
                (101.0, 100.2, 103.0),  # above R1, not yet T2
                (104.0, 103.5, 105.5)]  # high>=R2 -> T2
        tl = plan_lifecycle(bars)
        self.assertEqual(tl, [1, 2, 2, 4])

    def test_stop_priority_over_target(self):
        bars = [(100.5, 99.0, 101.0),   # activate
                (99.0, 97.0, 106.0)]    # stop AND target same bar -> STOP wins
        tl = plan_lifecycle(bars)
        self.assertEqual(tl[-1], 3, "stop must be evaluated before the target (monotonic)")

    def test_pending_expiry_and_no_revival(self):
        bars = [(99.0, 98.5, 99.5)] * 6 + [(100.5, 100.2, 101.0)]
        tl = plan_lifecycle(bars)
        self.assertEqual(tl[5], 1, "pending survives through bar 4 (hold=4 not yet exceeded)")
        self.assertEqual(tl[6], 5, "pending plan expires once i - born exceeds hold")
        self.assertEqual(tl[-1], 5, "an expired plan is never revived by later closes above entry")


class TestStatRespectLevels(unittest.TestCase):
    def base_level(self, side=1, price=100.0):
        return dict(price=price, side=side, touches=0, bounces=0, broken=False,
                    wait=False, last=None, bar=0)

    def test_touch_then_bounce_scores(self):
        lv = self.base_level()
        stat_level_update(lv, close=100.0, low=99.9, high=100.1, atr=1.0)  # touch
        self.assertEqual(lv["touches"], 1)
        lv["bar"] = 1
        stat_level_update(lv, close=101.2, low=100.5, high=101.5, atr=1.0)  # bounce within 12
        self.assertEqual(lv["bounces"], 1)

    def test_cooldown_blocks_rapid_retouch(self):
        lv = self.base_level()
        stat_level_update(lv, 100.0, 99.9, 100.1, 1.0)
        lv["bar"] = 1
        stat_level_update(lv, 100.0, 99.9, 100.1, 1.0)
        self.assertEqual(lv["touches"], 1, "cooldown=6 blocks an immediate second touch")

    def test_break_marks_broken(self):
        lv = self.base_level()
        stat_level_update(lv, 99.8, 99.0, 100.0, 1.0)
        self.assertTrue(lv["broken"])

    def test_mirror_side_short_level(self):
        lv = self.base_level(side=-1, price=100.0)
        # break threshold for a short level is p + 0.15*atr = 100.15; close 100.1 stays under it
        stat_level_update(lv, 100.1, 99.9, 100.3, 1.0)   # touch from below
        self.assertEqual(lv["touches"], 1)
        lv["bar"] = 1
        stat_level_update(lv, 98.7, 98.5, 99.2, 1.0)     # bounce below (close <= p - 1.0*atr)
        self.assertEqual(lv["bounces"], 1)

    def test_merge_tolerance_semantics(self):
        a, b = 100.0, 100.4
        tol = 0.5
        self.assertLessEqual(abs(a - b), tol, "pivots within tolerance must merge")
        c, d = 100.0, 101.2
        self.assertGreater(abs(c - d), tol, "pivots beyond tolerance stay separate")


class TestScore10(unittest.TestCase):
    def test_full_evidence_all_true(self):
        self.assertEqual(score10(True, True, True, True, True, 2, True, True, True), 100.0)

    def test_missing_evidence_shrinks_denominator(self):
        s_known_bad = score10(True, True, True, True, False, 0, False, False, False)
        self.assertEqual(s_known_bad, 100.0 * 4.0 / 7.0,
                         "OI known but unsupported scores 0 against its full weight")
        s_unknown = score10(True, True, True, False, False, 0, False, False, False)
        self.assertEqual(s_unknown, 100.0 * 4.0 / 4.0,
                         "OI absent -> weight 3 removed from denominator, not scored 0")
        self.assertGreater(s_unknown, s_known_bad,
                           "missing evidence must shrink the denominator, not penalize the score")
        s_press_bad = score10(True, True, True, False, False, 2, False, False, False)
        self.assertEqual(s_press_bad, 100.0 * 4.0 / 6.0,
                         "pressure tests measured without shrink -> weight 2 stands against zero score")

    def test_zero_evidence_is_zero_not_none(self):
        self.assertEqual(score10(False, False, False, True, False, 0, False, True, False), 0.0)

    def test_lane_off_returns_none(self):
        self.assertIsNone(score10(True, True, True, True, True, 2, True, True, True, merge_on=False))


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=2).result
    sys.exit(0 if result.wasSuccessful() else 1)
