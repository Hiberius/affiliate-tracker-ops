#!/usr/bin/env python3
"""track - affiliate tracking chain diagnostics.

A conversion that does not attribute is almost never a tracker bug. It is a broken
parameter chain: a macro that never got replaced, a click id that stopped being
forwarded, or a postback template pointing at the wrong token.

  track.py inspect  "<url>"                     find what is wrong with one URL
  track.py chain    ad=<url> lp=<url> offer=<url> postback=<url> --param clickid
  track.py postback "<url>" --network-tokens    validate a postback template
  track.py macros   --source tiktok             verified macro reference

Pure standard library, Python 3.8+. No network, no dependencies.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from urllib.parse import urlparse, parse_qsl, unquote

# Macro syntaxes seen in the wild, by platform family.
MACRO_PATTERNS = [
    (re.compile(r"\{\{[^{}]+\}\}"), "Meta / Snapchat / Outbrain style {{...}}"),
    (re.compile(r"__[A-Z0-9_]+__"), "TikTok style __MACRO__"),
    (re.compile(r"##[A-Za-z0-9_]+##"), "ad network style ##MACRO##"),
    (re.compile(r"\{[A-Za-z0-9_.]+\}"), "tracker / Google / Taboola style {macro}"),
    (re.compile(r"\[[A-Za-z0-9_]+\]"), "DSP style [MACRO]"),
]

# Parameters that commonly carry the click identifier, by ecosystem.
CLICK_ID_KEYS = {
    "clickid", "click_id", "cid", "subid", "sub_id", "sub1", "s1", "aff_click_id",
    "transaction_id", "txid", "tid", "gclid", "fbclid", "ttclid", "msclkid",
    "rdt_cid", "sccid", "ob_click_id", "visit_id", "external_id", "xid",
}

PAYOUT_KEYS = {"payout", "amount", "revenue", "sum", "value", "price", "commission"}


def find_macros(text):
    hits = []
    for pattern, label in MACRO_PATTERNS:
        for m in pattern.findall(text):
            hits.append((m, label))
    return hits


def inspect(url, expect_click_id=True):
    """Return a list of (severity, message) findings for a single URL."""
    out = []
    parsed = urlparse(url)

    if not parsed.scheme:
        out.append(("critical", "no scheme: this is not an absolute URL"))
    elif parsed.scheme == "http":
        out.append(("warning", "http, not https: browsers and networks will drop "
                               "or downgrade parameters on redirect"))
    if not parsed.netloc:
        out.append(("critical", "no host"))

    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    keys = [k for k, _ in pairs]
    # parse_qsl decodes once, which hides double encoding: keep the raw pairs too.
    raw_pairs = [(p.split("=", 1) + [""])[:2] for p in parsed.query.split("&") if p]

    for key in sorted({k for k in keys if keys.count(k) > 1}):
        out.append(("critical", "duplicate parameter %r: the receiver keeps one of them "
                                "and you cannot predict which" % key))

    for key, value in pairs:
        if value == "":
            out.append(("warning", "%s is empty: the macro produced nothing or the "
                                   "source never filled it" % key))
            continue
        macros = find_macros(value)
        if macros:
            token, style = macros[0]
            out.append(("critical", "%s still contains the literal macro %s (%s): it was "
                                    "never replaced, so every click sends the same value"
                        % (key, token, style)))
        decoded = unquote(value)
        if (decoded.startswith("http") and value == decoded
                and ("?" in decoded or "&" in decoded)):
            out.append(("critical", "%s carries an unencoded URL: everything after its "
                                    "first ? or & is read as a parameter of the outer "
                                    "URL, not as part of %s" % (key, key)))

    for raw_key, raw_value in raw_pairs:
        if "%25" in raw_value:
            out.append(("warning", "%s is double encoded (%%25 present): decode it once "
                                   "before forwarding, or the receiver stores the escape "
                                   "sequence instead of the value" % raw_key))

    if parsed.fragment and "=" in parsed.fragment:
        out.append(("warning", "parameters after # are never sent to the server"))

    if expect_click_id:
        found = [k for k in keys if k.lower() in CLICK_ID_KEYS]
        if not found:
            out.append(("critical", "no recognisable click id parameter: nothing ties a "
                                    "conversion back to this click"))
        else:
            out.append(("info", "click id carried in: %s" % ", ".join(sorted(set(found)))))

    return out


def chain(hops, param):
    """Follow one parameter across ordered hops and say where it dies.

    hops is a list of (label, url). The parameter may be renamed between hops, so
    the value is what is tracked, not the key.
    """
    steps = []
    carried = None
    for label, url in hops:
        pairs = dict(parse_qsl(urlparse(url).query, keep_blank_values=True))
        # exact key first, then any key holding the value we carried in
        value = pairs.get(param)
        key = param if value is not None else None
        if value is None and carried:
            for k, v in pairs.items():
                if v == carried or unquote(v) == carried:
                    key, value = k, v
                    break
        macros = find_macros(value) if value else []
        state = ("missing" if value is None
                 else "empty" if value == ""
                 else "unreplaced macro" if macros
                 else "ok")
        steps.append({"hop": label, "key": key, "value": value, "state": state})
        if state == "ok":
            carried = unquote(value)
    verdict = None
    for i, s in enumerate(steps):
        if s["state"] != "ok":
            if i == 0:
                verdict = ("Already broken at the first hop %r (%s). The traffic source "
                           "is not filling this parameter: check the macro in the ad URL, "
                           "not the tracker." % (s["hop"], s["state"]))
            else:
                prev = steps[i - 1]["hop"]
                verdict = ("The chain breaks at %r (%s). It was still intact at %r, so "
                           "the problem is in what %r passes on, not upstream of it."
                           % (s["hop"], s["state"], prev, prev))
            break
    if verdict is None:
        verdict = "The chain is intact end to end. Look at the postback template next."
    return steps, verdict


def check_postback(url):
    """A postback template must carry a click id token and, to be useful, a payout."""
    out = []
    parsed = urlparse(url)
    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    keys = {k.lower() for k, _ in pairs}
    values = " ".join(v for _, v in pairs)

    if parsed.scheme != "https":
        out.append(("warning", "postbacks should be https: some networks refuse to fire "
                               "on http and fail silently"))
    if not (keys & CLICK_ID_KEYS):
        out.append(("critical", "no click id parameter: the tracker cannot know which "
                                "click converted"))
    if not (keys & PAYOUT_KEYS):
        out.append(("warning", "no payout parameter: conversions will register with zero "
                               "revenue and every ROI figure will read -100%"))
    if not find_macros(values):
        out.append(("critical", "no macro tokens in any value: this template sends the "
                                "same literal string for every conversion"))
    for key, value in pairs:
        if key.lower() in CLICK_ID_KEYS and not find_macros(value):
            out.append(("critical", "%s is a fixed value, not a token: the network must "
                                    "substitute the click id here" % key))
    if not out:
        out.append(("info", "template looks well formed"))
    return out


MACROS = {
    "meta": {
        "syntax": "{{macro}}",
        "note": "fbclid is appended by the platform, never add it yourself.",
        "macros": {
            "{{campaign.id}}": "campaign id", "{{campaign.name}}": "campaign name",
            "{{adset.id}}": "ad set id", "{{adset.name}}": "ad set name",
            "{{ad.id}}": "ad id", "{{ad.name}}": "ad name",
            "{{placement}}": "placement", "{{site_source_name}}": "fb / ig / an / msg",
        },
        "source": "https://www.facebook.com/business/help/2360940870872492",
    },
    "tiktok": {
        "syntax": "__MACRO__",
        "note": "__AID__ is the ad GROUP id and __CID__ is the CREATIVE id. The ad id is "
                "__ADID_V2__ and it is empty on classic campaigns. ttclid is auto "
                "appended; adding it yourself creates duplicates.",
        "macros": {
            "__CAMPAIGN_ID__": "campaign id", "__CAMPAIGN_NAME__": "campaign name",
            "__AID__": "ad GROUP id", "__AID_NAME__": "ad group name",
            "__CID__": "creative id", "__CID_NAME__": "creative name",
            "__ADID_V2__": "ad id, Smart+ campaigns only", "__PLACEMENT__": "placement",
        },
        "source": "https://ads.tiktok.com/help/article/tracking-url",
    },
    "google": {
        "syntax": "{macro} (ValueTrack)",
        "note": "gclid is appended by the platform. Use the final URL suffix, not the "
                "tracking template, unless you know why you want the template.",
        "macros": {
            "{campaignid}": "campaign id", "{adgroupid}": "ad group id",
            "{creative}": "ad id", "{keyword}": "keyword", "{matchtype}": "e / p / b",
            "{network}": "g / s / d", "{device}": "m / t / c", "{loc_physical_ms}": "location id",
        },
        "source": "https://support.google.com/google-ads/answer/6305348",
    },
    "taboola": {
        "syntax": "{macro}",
        "note": "The click id macro is issued per account; ask your account manager for "
                "it rather than guessing. {campaign_item_id} is the creative.",
        "macros": {
            "{campaign_id}": "campaign id", "{campaign_name}": "campaign name",
            "{campaign_item_id}": "item / creative id", "{site}": "publisher site name",
            "{site_id}": "publisher site id", "{platform}": "Desktop / Mobile / Tablet",
            "{title}": "headline", "{thumbnail}": "image or video url",
            "{cpc}": "realtime CPC bid, encrypted", "{cachebuster}": "random per impression",
        },
        "source": "https://developers.taboola.com/pixel/docs/url-params-for-tracking",
    },
    "microsoft": {
        "syntax": "{Macro}",
        "note": "msclkid is appended by the platform when auto-tagging is on.",
        "macros": {
            "{CampaignId}": "campaign id", "{AdGroupId}": "ad group id",
            "{AdId}": "ad id", "{MatchType}": "match type", "{Device}": "device",
        },
        "source": "https://help.ads.microsoft.com/apex/index/3/en/56799",
    },
}


def cmd_inspect(args):
    findings = inspect(args.url, expect_click_id=not args.no_click_id)
    if args.json:
        print(json.dumps([{"severity": s, "message": m} for s, m in findings], indent=2))
    else:
        for sev, msg in findings:
            print("%-9s %s" % (sev.upper(), msg))
    return 1 if any(s == "critical" for s, _ in findings) else 0


def cmd_chain(args):
    hops = []
    for spec in args.hops:
        if "=" not in spec:
            sys.stderr.write("error: hops must be label=url, got %r\n" % spec)
            return 2
        label, url = spec.split("=", 1)
        hops.append((label, url))
    steps, verdict = chain(hops, args.param)
    if args.json:
        print(json.dumps({"steps": steps, "verdict": verdict}, indent=2))
        return 0
    for s in steps:
        print("%-12s %-14s %-9s %s"
              % (s["hop"], s["key"] or "-", s["state"], (s["value"] or "")[:46]))
    print("\n%s" % verdict)
    return 0 if all(s["state"] == "ok" for s in steps) else 1


def cmd_postback(args):
    findings = check_postback(args.url)
    for sev, msg in findings:
        print("%-9s %s" % (sev.upper(), msg))
    return 1 if any(s == "critical" for s, _ in findings) else 0


def cmd_macros(args):
    sources = [args.source] if args.source else sorted(MACROS)
    for name in sources:
        data = MACROS.get(name)
        if not data:
            sys.stderr.write("unknown source %r, known: %s\n" % (name, ", ".join(sorted(MACROS))))
            return 2
        print("\n%s   syntax %s" % (name.upper(), data["syntax"]))
        for macro, meaning in data["macros"].items():
            print("  %-22s %s" % (macro, meaning))
        print("  note: %s" % data["note"])
        print("  docs: %s" % data["source"])
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="track", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")

    i = sub.add_parser("inspect", help="find what is wrong with one URL")
    i.add_argument("url")
    i.add_argument("--no-click-id", action="store_true",
                   help="do not require a click id (use for a lander URL)")
    i.add_argument("--json", action="store_true")
    i.set_defaults(func=cmd_inspect)

    c = sub.add_parser("chain", help="follow a parameter across hops")
    c.add_argument("hops", nargs="+", metavar="label=url")
    c.add_argument("--param", default="clickid")
    c.add_argument("--json", action="store_true")
    c.set_defaults(func=cmd_chain)

    b = sub.add_parser("postback", help="validate a postback template")
    b.add_argument("url")
    b.set_defaults(func=cmd_postback)

    m = sub.add_parser("macros", help="verified macro reference by traffic source")
    m.add_argument("--source", choices=sorted(MACROS))
    m.set_defaults(func=cmd_macros)

    args = p.parse_args(argv)
    if not getattr(args, "func", None):
        p.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
