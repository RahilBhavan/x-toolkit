# Scorecards

One file per week, `YYYY-MM-DD.md` named for the Monday the week starts. Written by the x-series editor
after the Sunday finalize run. Sections, in order:

1. **Published.** Each post with its X link, series and slot. No link means not published.
2. **Numbers.** 48-hour impressions, replies, profile visits and follows from hub
   `exports/content-weekly/metrics/posts.csv`. Blank means unknown, never zero.
3. **Stop rule.** Median impressions vs the previous two weeks; mutes. State "insufficient data" honestly.
4. **Targets.** Per target: published this week and in total, next slot (hub `/api/ops/targets`).
5. **Backlog depth.** Ready (R/D) episodes per series; flag any series under 4.
6. **Next two weeks.** Planned anchors vs readiness; posts at risk.
7. **Decisions for Rahil.**
