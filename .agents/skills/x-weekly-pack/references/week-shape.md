# Week shape

Source: `docs/specs/x-weekly-pack.md`. America/Detroit. US DST ends Sunday 2026-11-01 at 02:00, so Oct 31 is
-04:00 and every slot from Nov 1 is -05:00. `build_week.py` computes offsets with `zoneinfo`.

| Slot | Weekdays | Weekends | Kind | Media |
| --- | --- | --- | --- | --- |
| `am` | 09:30 | 10:30 | anchor | card |
| `pm` | 18:00 | 17:00 | note | text |

`slot_id` is `<date>-am` or `<date>-pm`. Weekday gap is 8.5 h. The weekend cadence itself is 6.5 h, so
`check_week.py` requires 8.5 h on weekdays and 6.5 h on weekends.

## Anchors

Each weekday has a fixed anchor series (`RHYTHM` in `hub/x_series.py`, from the spec's weekday table): Mon
Sat Math, Tue Wei Math, Wed Receipts, Thu Requested, Fri Held Out, Sat One Lever,
Sun Receipts. `--event-day` marks one day `event` for the week's strongest primary-source event. An event that matches a series replaces that series'
episode. An anchor carries a measured number with a source and date.

## Notes

One fact, its source in reply 1, no bait. A note covers a different `project` than that day's anchor. Usually a
current event with Rahil's own number on it, or a build update. Text only, with no image.

## Rules checked by `check_week.py`

- 14 unique slot ids, 7 days, am and pm.
- Start times and offsets match the cadence.
- No project twice on one date.
- Anchor media is `card`, note media is `text`.
- Drafted slots pass `preflight.py`, have sources, and every source id is in `sources.json`.
- `ready` is never true. Only the release owner sets it.
- A skipped slot has a `skip_reason`.
- A `planned` slot is a warning.

## States

`planned`, `drafted`, `source_hold`, `design_pending`, `ready_for_package`, `skipped`.

## Stop rule

Return to three a week if median impressions per post fall in two consecutive weekly reviews, or if mutes or
"not interested" rise. With no logged metrics there is no verdict and two a day continues. Changing the end
date or slot times is Rahil's decision.
