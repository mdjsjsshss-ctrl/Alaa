#!/usr/bin/env python3
"""BLACK JOHN — static TradingView/Pine limits audit for a .pine file.

Counts resource-consuming calls and compares against TradingView
documented limits (Pine v6, free Basic plan). Writes JSON + summary.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LIMITS = {
    "plot_count": 64,
    "request_security": 40,
    "max_lines_count": 500,
    "max_labels_count": 500,
    "max_boxes_count": 500,
}


def audit(path):
    src = open(path, encoding="utf-8").read()
    lines = src.splitlines()

    def count(pat):
        return sum(len(re.findall(pat, ln)) for ln in lines)

    res = {
        "file": os.path.basename(path),
        "lines": len(lines),
        "plot_calls": count(r"(?<![\w.])plot\s*\("),
        "plotchar_calls": count(r"plotchar\s*\("),
        "plotshape_calls": count(r"plotshape\s*\("),
        "plotcandle_calls": count(r"plotcandle\s*\("),
        "request_security": count(r"request\.security(_lower_tf)?\s*\("),
        "request_security_lower_tf": count(r"request\.security_lower_tf\s*\("),
        "line_new": count(r"line\.new\s*\("),
        "label_new": count(r"label\.new\s*\("),
        "box_new": count(r"box\.new\s*\("),
        "table_new": count(r"table\.new\s*\("),
        "barstate_isconfirmed_uses": count(r"barstate\.isconfirmed"),
        "varip_uses": count(r"(?<![\w.])varip\s"),
        "alert_calls": count(r"(?<![\w.])alert\s*\("),
        "alertcondition_calls": count(r"alertcondition\s*\("),
        "max_lines_declared": None,
        "max_labels_declared": None,
        "max_boxes_declared": None,
    }
    for key, pat in (("max_lines_declared", r"max_lines_count\s*=\s*(\d+)"),
                     ("max_labels_declared", r"max_labels_count\s*=\s*(\d+)"),
                     ("max_boxes_declared", r"max_boxes_count\s*=\s*(\d+)")):
        m = re.search(pat, src)
        if m:
            res[key] = int(m.group(1))

    res["plot_count_total"] = (res["plot_calls"] + res["plotchar_calls"] +
                               res["plotshape_calls"] + res["plotcandle_calls"])
    checks = {
        "plot_count": (res["plot_count_total"], LIMITS["plot_count"]),
        "request_security": (res["request_security"], LIMITS["request_security"]),
        "max_lines_count": (res["max_lines_declared"], LIMITS["max_lines_count"]),
        "max_labels_count": (res["max_labels_declared"], LIMITS["max_labels_count"]),
        "max_boxes_count": (res["max_boxes_declared"], LIMITS["max_boxes_count"]),
    }
    res["limit_checks"] = {k: {"used": u, "limit": l, "within": (u is not None and u <= l)}
                           for k, (u, l) in checks.items()}
    return res


def main():
    paths = sys.argv[1:] or [os.path.join(ROOT, "BLACK_JOHN_R10_MULTI_LANE.pine")]
    out = [audit(p) for p in paths if os.path.exists(p)]
    with open(os.path.join(ROOT, "data", "tv_limits_audit.json"), "w") as f:
        json.dump(out, f, indent=1)
    for r in out:
        print(json.dumps(r, indent=1))


if __name__ == "__main__":
    main()
