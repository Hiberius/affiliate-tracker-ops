# Reconciling tracker, ad platform and network

## They will never match, and that is correct

Three systems count three different things:

| System | Counts | Timestamp |
|---|---|---|
| Ad platform | Clicks it charged you for, conversions it can attribute | Its own attribution window, often 7-day click |
| Tracker | Visits that reached your redirect | Server time, at the moment of the click |
| Network | Leads it accepted, and later, leads it paid for | Delivery time, then settlement time, days later |

A perfect setup still shows gaps. The job is knowing which gaps are normal.

## Normal gaps

| Gap | Typical size | Cause |
|---|---|---|
| Platform clicks vs tracker visits | 5-15% fewer visits | Users leaving before the redirect completes, bot filtering, ad blockers |
| Tracker conversions vs network leads | small, both directions | Postback timing across a midnight boundary, timezone mismatch |
| Network leads vs network **paid** leads | 0-40% fewer paid | Rejection: duplicates, invalid numbers, out-of-scope, quality |

The third one is the one that decides whether you made money, and it is the only one
platform dashboards cannot see at all.

## Timezones, the quiet killer

The platform reports in the ad account's timezone. The tracker reports in the server's.
The network settles in its own market timezone. A campaign compared across a day
boundary in three different zones produces three different truths and hours of pointless
debugging.

Fix it once: **pick one reporting timezone, convert everything into it, and store the
converted date as a column** rather than converting at query time.

There is a second, subtler date problem. When a lead is queued and delivered the next
day, two dates exist: when you received it and when you sent it. Daily caps must be
counted on the **sent** date, otherwise queued leads do not consume the slot of the day
they actually land in, and the cap silently overshoots.

## Reconciliation, weekly, in this order

1. Pull platform spend by day, campaign and account, in the account currency.
2. Pull tracker visits and conversions by day and campaign.
3. Pull network delivered and **paid** leads by day and campaign, with payouts.
4. Join on the campaign or offer id in the campaign name, never on the name itself.
5. Compute the acceptance rate: paid / delivered, per campaign and per geo.
6. Recompute profit on paid leads only.

Step 6 is the point of the whole exercise. Profit computed on delivered leads is a
forecast; profit computed on paid leads is a fact.

## When the acceptance rate moves

A rate that drops from 78% to 61% in a week is not a tracking problem. In order of
likelihood: a new creative or audience bringing lower-intent traffic, a form change that
made a field optional, a competitor sending the same leads first so yours are flagged as
duplicates, or the network tightening its own criteria. Ask the network for the rejection
reasons before changing the campaign; they have them and usually will share them.
