# Affiliate Tracker Ops

**An Agent Skill for the plumbing behind paid traffic: click ids, postbacks, tracking
domains and traffic-source macros. Diagnoses why a conversion did not attribute, in
three commands. Works with Zeustrack, Voluum, Binom, Keitaro and anything else built on
the same click-id model.**

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)
![Zero dependencies](https://img.shields.io/badge/dependencies-0-6E56CF)
![Trackers](https://img.shields.io/badge/Zeustrack%20·%20Voluum%20·%20Binom%20·%20Keitaro-0f766e)

```bash
npx skills add Hiberius/affiliate-tracker-ops
```

Works with Claude Code, Claude Desktop, Codex, Cursor, Windsurf, OpenClaw and anything
else that reads a `SKILL.md`.

---

## The problem

A conversion that does not show up is almost never a tracker bug. It is a broken
parameter chain, and there are only four places it can break:

1. the ad URL macro was never replaced
2. the lander does not forward the parameter
3. a redirect strips the query string
4. the offer expects a different parameter name

Every hour spent guessing between those four is an hour not spent buying traffic.

## Find the break

```bash
python3 scripts/track.py chain \
  ad=https://t.example/click?clickid=abc123 \
  lp=https://lander.example/?x=1 \
  offer=https://offer.example/?aff_sub=abc123 \
  --param clickid
```

```
ad           clickid        ok        abc123
lp           -              missing
offer        s1             ok        abc123

The chain breaks at 'lp' (missing). It was still intact at 'ad', so the problem is in
what 'ad' passes on, not upstream of it.
```

It follows the **value**, not the key name, so it keeps working while the parameter is
renamed from `clickid` to `sub1` to `aff_sub` along the way. That renaming is normal and
is exactly what makes these chains hard to read by eye.

## One malformed URL, explained

```bash
python3 scripts/track.py inspect "http://t.example/c?cid=__CID__&sub1=&sub1=x"
```

```
WARNING   http, not https: browsers and networks will drop or downgrade parameters on redirect
CRITICAL  duplicate parameter 'sub1': the receiver keeps one of them and you cannot predict which
CRITICAL  cid still contains the literal macro __CID__ (TikTok style __MACRO__): it was never
          replaced, so every click sends the same value
WARNING   sub1 is empty: the macro produced nothing or the source never filled it
```

## What it covers

| Command | What you get |
|---|---|
| `inspect` | Unreplaced macros, duplicate keys, empty values, unencoded nested URLs, double encoding, missing click id, http, parameters after `#` |
| `chain` | Where the click id dies across ad, lander, offer and postback |
| `postback` | Validates a postback template: click id token, payout token, https, hardcoded values |
| `macros` | Verified macro tables for Meta, TikTok, Google, Taboola and Microsoft, with links to each platform's docs |

## The macros lie

`__AID__` on TikTok is the ad **group** id, not the ad. `__CID__` is the **creative**,
not the campaign. `{campaign_item_id}` on Taboola is the creative. Getting this wrong
produces a report that looks correct and groups everything at the wrong level.

## Documentation

- [`SKILL.md`](SKILL.md) — the skill itself, what the agent reads
- [`references/postbacks.md`](references/postbacks.md) — postback anatomy, the duplicate-postback rule, click id integrity, server-side conversion feedback
- [`references/troubleshooting.md`](references/troubleshooting.md) — decision trees ordered by how often each cause is the real one
- [`references/traffic-source-macros.md`](references/traffic-source-macros.md) — verified macro tables with source links
- [`references/kpi-reconciliation.md`](references/kpi-reconciliation.md) — why tracker, platform and network never match, and which gaps are normal

## Not in scope

Serving different content to ad reviewers than to users. That violates every major
platform's policy, it is not a tracking problem, and nothing here helps with it.
Filtering in this skill means bot and click-fraud filtering.

For the money side of the same work — profit per country, payout reconciliation,
break-even CPL, account triage — see [cpa-profit-ops](https://github.com/Hiberius/cpa-profit-ops).

## License

MIT. No network calls, no telemetry, no dependencies.
