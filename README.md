<p><a href="#install"><picture><source media="(max-width: 767px)" srcset=".github/cover-phone.webp"><img src=".github/cover.webp" width="100%" alt="Where did the sale get lost? A pink thread starts at a large mouse cursor and breaks before it reaches a shopping bag with a 49 euro tag."></picture></a></p>

# Find where your affiliate tracking loses the click

A sale happened and your tracker does not show it. Give this skill the links of the ad, the page and the offer, and your AI agent tells you where the click id got lost.

<p><picture><source media="(max-width: 767px)" srcset=".github/steps-phone.webp"><img src=".github/steps.webp" width="100%" alt="Three steps: Paste the ad, page and offer links. It follows the click from one to the next. It names the step that lost the sale."></picture></p>

```bash
npx skills add Hiberius/affiliate-tracker-ops
```

Works with Claude Code, Claude Desktop, Codex, Cursor and any agent that reads a `SKILL.md`. Python 3.8 or later, no dependencies, no network calls, 25 tests, MIT.

## The problem

When a conversion does not show up, the tracker is almost never the culprit. A parameter
got lost on the way, and there are only four places where that happens:

1. the ad URL macro was never replaced
2. the lander does not forward the parameter
3. a redirect strips the query string
4. the offer expects a different parameter name

## What it does

| Command | What you get |
|---|---|
| `inspect` | Unreplaced macros, duplicate keys, empty values, unencoded nested URLs, double encoding, missing click id, http, parameters after `#` |
| `chain` | Where the click id dies across ad, lander, offer and postback |
| `postback` | Validates a postback template: click id token, payout token, https, hardcoded values |
| `macros` | Verified macro tables for Meta, TikTok, Google, Taboola and Microsoft, with links to each platform's own documentation |

## How it works inside

<p><picture><source media="(max-width: 767px)" srcset=".github/how-phone.webp"><img src=".github/how.webp" width="100%" alt="Follow the click id by value, because the key gets renamed: ad url, tracking domain, lander, offer, network, postback, attributed, back to platform"></picture></p>

## Find the break

```bash
python3 scripts/track.py chain \
  "ad=https://t.example/click?clickid=abc123" \
  "lp=https://lander.example/?x=1" \
  "offer=https://offer.example/?aff_sub=" \
  --param clickid
```

```
ad           clickid        ok        abc123
lp           -              missing
offer        -              missing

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

## Macro names that mislead

`__AID__` on TikTok is the ad **group** id, not the ad. `__CID__` is the **creative**, not
the campaign. `{campaign_item_id}` on Taboola is the creative. Getting this wrong produces
a report that looks correct and groups everything at the wrong level.

## Not in scope

Serving different content to ad reviewers than to users. That violates every major
platform's policy, it is not a tracking problem, and nothing here helps with it. Filtering
in this skill means bot and click-fraud filtering.

## Install

One skill:

```bash
npx skills add Hiberius/affiliate-tracker-ops
```

Or all ten, from inside Claude Code:

```
/plugin marketplace add Hiberius/hiberius-skills
```

## Documentation

- [`SKILL.md`](SKILL.md): the skill itself, what the agent reads
- [`references/postbacks.md`](references/postbacks.md): postback anatomy, the duplicate rule, click id integrity, server-side conversion feedback
- [`references/troubleshooting.md`](references/troubleshooting.md): decision trees ordered by how often each cause is the real one
- [`references/traffic-source-macros.md`](references/traffic-source-macros.md): verified macro tables for Meta, TikTok, Google, Taboola and Microsoft, with source links
- [`references/kpi-reconciliation.md`](references/kpi-reconciliation.md): why tracker, platform and network never match, and which gaps are normal

## Related skills

- **[cpa-profit-ops](https://github.com/Hiberius/cpa-profit-ops)**: the money side of the same work
- **[lead-delivery-reconciliation](https://github.com/Hiberius/lead-delivery-reconciliation)**: what happens to the lead after the offer page
- **[competitor-ad-intelligence](https://github.com/Hiberius/competitor-ad-intelligence)**: what to put in the campaign this chain serves

## Who makes this

[Generation L](https://generationl.agency/?utm_source=github&utm_campaign=affiliate-tracker-ops) is a lead generation agency in València, run by Christian Calabrò, in design and marketing since 2009. We draw the ads, build the pages and write the code. We set up tracking, pages and campaigns for businesses.

**[Get a proposal](https://generationl.agency/get-a-proposal?utm_source=github&utm_campaign=affiliate-tracker-ops)** or write to [christian@generationl.agency](mailto:christian@generationl.agency). Christian answers.

## Contributing

Issues and pull requests are welcome.

## License

MIT.
