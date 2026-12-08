#!/usr/bin/env python3
"""X desk: the accountability system for @Bhavanzim. Daily contract: 1 made + 4 quick by 21:00.

Nothing here posts, replies, likes or follows. Grok Bot scouts and drafts; Rahil posts.

Rahil (or the T3 thread for him):
  desk.py post <url> --tier made|quote|reply|opinion [--lane btc|rwa|ai] [--target @h] [--parent URL] [--bank ID] [--date D]
  desk.py replies <n> [--date D]           add n replies the log missed
  desk.py today [--date D]                 contract status
  desk.py light <YYYY-MM-DD>               mark a light day (0 made + 2 quick)
  desk.py plan [--build] [--date D]        the made-post calendar (rebuild from the bank with --build)
  desk.py card <bank-id>...                lane card PNG for a made post (spec in cards/<id>.json), with checks
  desk.py batch <start> [--days 5] [--per-day 4] [--dry-run] [--no-cards]
                                           dated posts Rahil schedules in X himself (out/batches/<start>/BATCH.md)

  desk.py promote [--date D] [--batch]     checked finds into the bank; --batch queues the next uncovered days
  desk.py projects                         every project on the box: active, quiet or excluded (and why)
  desk.py suggest [--date D] [--refresh]   post suggestions from your projects (runs inside the 07:45 morning)

Agents (run by timers or the inbox; --send delivers to Grok chat via T3 Tots, --dry-run saves to out/outbox):
  desk.py coach morning|check HH:MM|log|sunday|slot [HH:MM] [--date D] [--send|--dry-run]
  desk.py inbox scout|log|trends <file>    validate what Grok sent back; trends runs the angle writer
  desk.py analyze <export.csv>...          reach by target account, format, lane and reply speed
  desk.py week [--week-of MONDAY]          scorecard markdown
  desk.py health [--send]                  is the desk reaching Rahil? (every --send timer run also checks)
  desk.py digest                          Sunday digest to the phone (timer Sun 16:30)
  desk.py tots-filter [--dry-run]          keep new T3 projects' finished threads off the phone (daily timer)
  desk.py notify-setup < two-lines         save the Grok routine webhook URL + Authorization (private, mode 600)
"""
import argparse, datetime as dt, json, sys
from xdesk import analyst, angles, batch, card, coach, equity, health, inbox, model_facts, notify, plan, projects, promote, suggest
from xdesk.contract import TIERS, add_post, add_replies, status_text
from xdesk.core import CFG, HERE, day, now


def _emit(ev, a):
    if ev is None: return                      # on track: say nothing
    if a.send or a.dry_run: print(notify.send(ev, dry_run=a.dry_run))
    else: print(ev['text'] if 'text' in ev else json.dumps(ev, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('post'); p.add_argument('url'); p.add_argument('--tier', default='opinion', choices=TIERS)
    for o in ('--lane', '--target', '--parent', '--bank', '--note', '--date'): p.add_argument(o, default='')
    r = sp.add_parser('replies'); r.add_argument('n', type=int); r.add_argument('--date')
    sp.add_parser('today').add_argument('--date')
    sp.add_parser('light').add_argument('date')
    pl = sp.add_parser('plan'); pl.add_argument('--build', action='store_true'); pl.add_argument('--date')
    c = sp.add_parser('coach'); c.add_argument('what', choices=['morning', 'check', 'log', 'sunday', 'slot', 'trends']); c.add_argument('at', nargs='?')
    c.add_argument('--date'); g = c.add_mutually_exclusive_group(); g.add_argument('--send', action='store_true'); g.add_argument('--dry-run', action='store_true')
    i = sp.add_parser('inbox'); i.add_argument('kind', choices=['scout', 'log', 'trends']); i.add_argument('file')
    i.add_argument('--send', action='store_true'); i.add_argument('--dry-run', action='store_true')
    sp.add_parser('notify-setup', help='save the X desk routine webhook (2 lines on stdin)')
    sp.add_parser('tots-filter', help='skip finishes from new T3 projects').add_argument('--dry-run', action='store_true')
    sp.add_parser('digest', help='start the Sunday digest run (its reply goes to the phone)')
    an = sp.add_parser('analyze'); an.add_argument('csv', nargs='+')
    w = sp.add_parser('week'); w.add_argument('--week-of')
    cd = sp.add_parser('card'); cd.add_argument('ids', nargs='+'); cd.add_argument('--style'); cd.add_argument('--out')
    b = sp.add_parser('batch'); b.add_argument('start'); b.add_argument('--days', type=int, default=5)
    b.add_argument('--per-day', type=int); b.add_argument('--dry-run', action='store_true'); b.add_argument('--no-cards', action='store_true')
    hp = sp.add_parser('health'); hp.add_argument('--send', action='store_true'); hp.add_argument('--dry-run', action='store_true')
    pr = sp.add_parser('promote'); pr.add_argument('--date'); pr.add_argument('--batch', action='store_true')
    sp.add_parser('projects')
    eq = sp.add_parser('equity', help='equity desk facts for posts'); eq.add_argument('--date'); eq.add_argument('--refresh', action='store_true')
    models = sp.add_parser('models', help='read model exports and show sourced draft candidates')
    models.add_argument('--date'); models.add_argument('--refresh', action='store_true', help='read the exports again (also the default)')
    models.add_argument('--current-affairs', action='store_true', help='preview model-backed angles on the latest fresh desk scan')
    model_delivery = models.add_mutually_exclusive_group()
    model_delivery.add_argument('--send', action='store_true', help='send live model drafts to your T3 Tots phone route')
    model_delivery.add_argument('--dry-run', action='store_true', help='save the live draft messages locally')
    sg = sp.add_parser('suggest'); sg.add_argument('--date'); sg.add_argument('--refresh', action='store_true')
    a = ap.parse_args(argv)

    if a.cmd == 'models' and (a.send or a.dry_run) and not (a.refresh and a.current_affairs):
        ap.error('model delivery requires --current-affairs --refresh')

    try:
        if a.cmd == 'post':
            d = day(a.date or None)
            r = add_post(a.url, a.tier, d, lane=a.lane, target=a.target, parent_url=a.parent, bank_id=a.bank, note=a.note)
            print('Already logged.' if r == 'duplicate' else f'Logged {a.tier}.'); print(status_text(d))
        elif a.cmd == 'replies': d = day(a.date); add_replies(a.n, d); print(status_text(d))
        elif a.cmd == 'today': print(status_text(day(a.date)))
        elif a.cmd == 'light':
            iso = dt.date.fromisoformat(a.date).isoformat(); CFG['light_days'] = sorted(set(CFG['light_days']) | {iso})   # store YYYY-MM-DD (contract.py compares that form)
            (HERE / 'config.json').write_text(json.dumps(CFG, indent=2) + '\n'); print(f'{iso} is a light day: 0 made + 2 quick.')
        elif a.cmd == 'plan':
            days = plan.build() if a.build else plan.days()
            for e in days:
                if a.date and e['date'] != a.date: continue
                m = plan.made_for(day(e['date'])); print(f'{e["date"]} {e["lane"] or "-":4} {m["title"]}')
        elif a.cmd == 'coach':
            d = day(a.date)
            if a.what == 'morning': ev = coach.morning(d)
            elif a.what == 'check':
                if not a.at: raise ValueError(f'which checkpoint? {", ".join(CFG["checks"])}')
                ev = coach.check(d, a.at)
            elif a.what == 'log': ev = coach.log_request(d)
            elif a.what == 'trends': ev = angles.trend_request(d, a.at or now().strftime('%H:%M'))
            elif a.what == 'slot':
                t = dt.datetime.combine(d, dt.time.fromisoformat(a.at), tzinfo=now().tzinfo) if a.at else now()
                ev = coach.slot(t)
            else: ev = coach.sunday(d)
            _emit(ev, a)
            if a.send: _emit(health.alert(), a)    # every timer run also checks the desk is reaching Rahil
        elif a.cmd == 'inbox':
            obj = json.loads(open(a.file).read())
            health.heard(a.kind, obj.get('date', ''))
            if a.kind == 'trends':
                _emit({'event': 'xdesk.nudge', 'title': 'X desk fresh angles', 'text': angles.card(angles.run(obj))}, a)
            elif a.kind == 'scout':
                rec = inbox.ingest_scout(obj)
                event = {'event': 'xdesk.nudge', 'title': 'X desk quick candidates', 'text': inbox.scout_card(rec)}
                links = [f'{c["kind"].title()}: {c["post_url"]}' for c in rec['accepted']
                         if c['kind'] in ('reply', 'quote')]
                if links:
                    event['phone_summary'] = '\n'.join(links)
                _emit(event, a)
            else:
                res = inbox.ingest_log(obj); nm = inbox.ingest_metrics(obj)
                if nm: print(f'metrics for {nm} posts')
                print(f'logged {len(res["logged"])}, duplicate {len(res["duplicate"])}, refused {len(res["refused"])}')
                for x in res['refused']: print(f'  refused {x["url"]}: {x["why"]}')
                d = max((day(x['date']) for x in [obj] if obj.get('date')), default=day())
                print(status_text(d))
        elif a.cmd == 'health':
            if a.send or a.dry_run: _emit(health.alert(), a) if health.problems() else print('Desk health: OK')
            else: print(health.line())
        elif a.cmd == 'promote':
            d = day(a.date); r = promote.bank_in(d); print(f'banked {len(r)}: {", ".join(r) or "none"}')
            if a.batch: print(promote.autobatch(d) or 'next days already queued')
        elif a.cmd == 'projects': print(projects.table(projects.census()))
        elif a.cmd == 'suggest':
            rec = suggest.run(day(a.date), refresh=a.refresh); print(suggest.menu(rec))
            if rec['error'] and not rec['accepted']: sys.exit(1)
        elif a.cmd == 'models':
            at = now()
            date = day(a.date) if a.date else at.date()
            if a.current_affairs and date != at.date():
                ap.error('--current-affairs uses today’s desk date')
            if a.current_affairs and a.refresh:
                from xdesk import live_models
                stories, skipped = live_models.preview(at)
                if a.send or a.dry_run:
                    deliveries = [notify.send(event, dry_run=a.dry_run)
                                  for event in live_models.delivery_events(stories, skipped)]
                    print('\n'.join(deliveries))
                    sys.exit(int(a.send and any(not message.startswith('sent ') for message in deliveries)))
                print(live_models.menu(stories, skipped))
                sys.exit(int(bool(skipped)))
            rec = model_facts.refresh(date)
            if a.current_affairs and rec['facts']:
                preview = angles.current_affairs(rec, at)
                print(angles.card(preview, preview=True))
                if preview['error']: sys.exit(1)
            else:
                print(model_facts.menu(rec))
                if not rec['facts']: sys.exit(1)
        elif a.cmd == 'equity':
            rec = equity.refresh(day(a.date), force=a.refresh); print(equity.menu(rec))
            if rec['error']: sys.exit(1)
        elif a.cmd == 'notify-setup': print(notify.setup())
        elif a.cmd == 'tots-filter':
            from xdesk import totsfilter; print(totsfilter.run(a.dry_run))
        elif a.cmd == 'digest':
            from xdesk import digest; print(digest.run())
        elif a.cmd == 'analyze': print(analyst.analyze(a.csv))
        elif a.cmd == 'week':
            d = day(a.week_of); print(coach.week(d - dt.timedelta(days=d.weekday())))
        elif a.cmd == 'batch':
            st = dt.date.fromisoformat(a.start)
            if a.dry_run:
                for x in batch.plan(st, a.days, a.per_day):
                    print(x['date'], x['time'], f"{x['lane'] or '-':4}", 'LIVE ' + x['title'] if x.get('live') else x['id'],
                          f"(stale after {x['expires']})" if x.get('expires') else '')
            else:
                folder, slots = batch.build(st, a.days, a.per_day, cards=not a.no_cards)
                bad = [x['id'] for x in slots if x.get('preflight') not in (None, 'PASS')]
                held = sum(bool(x.get('held')) for x in slots)   # same counts as BATCH.md: held slots are not scheduled
                print(f"{folder / 'BATCH.md'}: {sum(not x.get('live') and not x.get('held') for x in slots)} to schedule, "
                      f"{sum(bool(x.get('live')) for x in slots)} LIVE" + (f", {held} HELD" if held else '')
                      + (f"; preflight not PASS: {', '.join(bad)}" if bad else ''))
        elif a.cmd == 'card':
            bad = 0
            for i in a.ids:
                r = card.render(i, a.out, a.style)
                print(f"{i}: {r['png']}" + ('' if not r['problems'] else '\n  ' + '\n  '.join(r['problems'])))
                bad += bool(r['problems'])
            if bad: sys.exit(1)
    except ValueError as e:
        sys.exit(f'desk: {e}')


if __name__ == '__main__':
    main()
