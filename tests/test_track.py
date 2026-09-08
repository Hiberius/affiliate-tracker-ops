#!/usr/bin/env python3
"""Zero-dependency test suite. Run: python3 tests/test_track.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import track  # noqa: E402

FAILED = []


def check(name, cond, detail=""):
    if cond:
        print("  ok   %s" % name)
    else:
        print("  FAIL %s %s" % (name, detail))
        FAILED.append(name)


def msgs(findings, severity=None):
    return " | ".join(m for s, m in findings if severity is None or s == severity)


print("inspect")
f = track.inspect("https://t.ex/c?clickid=__CID__")
check("unreplaced tiktok macro is critical", "__CID__" in msgs(f, "critical"))
f = track.inspect("https://t.ex/c?clickid={{campaign.id}}")
check("unreplaced meta macro is critical", "{{campaign.id}}" in msgs(f, "critical"))
f = track.inspect("https://t.ex/c?clickid=abc&s1=x&s1=y")
check("duplicate parameter is critical", "duplicate parameter" in msgs(f, "critical"))
f = track.inspect("http://t.ex/c?clickid=abc")
check("http is a warning", "http, not https" in msgs(f, "warning"))
f = track.inspect("https://t.ex/c?cmp=1")
check("missing click id is critical", "no recognisable click id" in msgs(f, "critical"))
f = track.inspect("https://t.ex/c?clickid=abc")
check("clean url has no critical finding", not msgs(f, "critical"))
check("clean url reports where the click id is", "clickid" in msgs(f, "info"))
f = track.inspect("https://t.ex/c?clickid=abc&sub=")
check("empty parameter is a warning", "is empty" in msgs(f, "warning"))
f = track.inspect("https://t.ex/c?clickid=abc&url=https://o.ex/a?b=1")
check("unencoded nested url is critical", "unencoded URL" in msgs(f, "critical"))
f = track.inspect("https://t.ex/c?clickid=abc&u=https%253A%252F%252Fo.ex")
check("double encoding is a warning", "double encoded" in msgs(f, "warning"))
f = track.inspect("https://lp.ex/page", expect_click_id=False)
check("lander is not required to carry a click id", not msgs(f, "critical"))

print("chain")
steps, verdict = track.chain(
    [("ad", "https://t.ex/c?clickid=abc"), ("lp", "https://lp.ex/?clickid=abc"),
     ("offer", "https://o.ex/?s1=abc")], "clickid")
check("intact chain is reported intact", "intact end to end" in verdict)
check("renamed parameter is followed by value", steps[2]["key"] == "s1")
steps, verdict = track.chain(
    [("ad", "https://t.ex/c?clickid="), ("lp", "https://lp.ex/?clickid=abc")], "clickid")
check("break at the first hop blames the source", "first hop" in verdict)
steps, verdict = track.chain(
    [("ad", "https://t.ex/c?clickid=abc"), ("lp", "https://lp.ex/?x=1"),
     ("offer", "https://o.ex/?s1=abc")], "clickid")
check("break in the middle names the previous hop", "'ad'" in verdict)
check("missing hop is marked missing", steps[1]["state"] == "missing")
steps, _ = track.chain([("ad", "https://t.ex/c?clickid=__CID__")], "clickid")
check("unreplaced macro is not treated as a value", steps[0]["state"] == "unreplaced macro")

print("postback")
f = track.check_postback("https://t.ex/pb?clickid={clickid}&payout={payout}")
check("well formed template passes", not msgs(f, "critical"))
f = track.check_postback("https://t.ex/pb?payout={payout}")
check("missing click id is critical", "no click id" in msgs(f, "critical"))
f = track.check_postback("https://t.ex/pb?clickid={clickid}")
check("missing payout is a warning", "no payout" in msgs(f, "warning"))
f = track.check_postback("https://t.ex/pb?clickid=12345&payout=10")
check("hardcoded click id is critical", "fixed value" in msgs(f, "critical"))
f = track.check_postback("http://t.ex/pb?clickid={clickid}&payout={payout}")
check("http postback is a warning", "should be https" in msgs(f, "warning"))

print("macro reference")
check("tiktok AID is documented as the ad group",
      "GROUP" in track.MACROS["tiktok"]["macros"]["__AID__"].upper())
check("every source carries a docs link",
      all(d["source"].startswith("https://") for d in track.MACROS.values()))
check("every source carries a note",
      all(d["note"] for d in track.MACROS.values()))

print("")
if FAILED:
    print("%d test(s) failed: %s" % (len(FAILED), ", ".join(FAILED)))
    sys.exit(1)
print("all tests passed")
