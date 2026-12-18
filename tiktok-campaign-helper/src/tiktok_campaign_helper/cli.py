"""Command line interface: tiktok-campaign-helper (alias: tch)."""

from __future__ import annotations

import argparse
import sys

from .core import (CHECKLIST, Campaign, PostedVideo, Store, make_caption,
                   run_checklist, script_outline)


def _store(args) -> Store:
    return Store(getattr(args, "store", None))


def cmd_add(args) -> int:
    store = _store(args)
    c = store.add_campaign(Campaign(
        name=args.name, theme=args.theme or "", deadline=args.deadline or "",
        rules=args.rules or "", hashtags=args.hashtags or [],
        game_link=args.game_link or ""))
    print(f"Added campaign: {c.name} ({c.status()})")
    return 0


def cmd_list(args) -> int:
    store = _store(args)
    if not store.campaigns:
        print("No campaigns yet. Add one: tch add \"My Campaign\" --theme \"...\"")
        return 0
    for c in sorted(store.campaigns,
                    key=lambda x: (x.days_left() is None, x.days_left() or 0)):
        print(f"- {c.name} | theme: {c.theme or '-'} | "
              f"deadline: {c.deadline or '-'} | {c.status()}")
        if c.hashtags:
            print(f"    hashtags: {' '.join(c.hashtags)}")
        if c.game_link:
            print(f"    game link: {c.game_link}")
    return 0


def cmd_remove(args) -> int:
    _store(args).remove_campaign(args.name)
    print(f"Removed: {args.name}")
    return 0


def cmd_checklist(args) -> int:
    store = _store(args)
    if args.name:
        c = store.get_campaign(args.name)
        print(f"Pre-posting checklist - {c.name} ({c.status()})")
        if c.rules:
            print(f"Rules: {c.rules}")
    else:
        print("Pre-posting checklist")
    print("Answer y/n for each. All must be YES before posting.\n")
    answers = {}
    for key, label in CHECKLIST:
        if args.yes_all:
            answers[key] = True
            print(f"  [y] {label}")
        else:
            reply = input(f"  {label} [y/n] ").strip().lower()
            answers[key] = reply in ("y", "yes")
    ok, failed = run_checklist(answers)
    if ok:
        print("\nAll good - ready to post manually in the TikTok app. ✅")
        return 0
    print("\nNot ready yet. Fix these first:")
    for label in failed:
        print(f"  ✗ {label}")
    return 1


def cmd_script(args) -> int:
    c = _store(args).get_campaign(args.name)
    print(script_outline(c, seconds=args.seconds))
    print("\n--- Caption ---")
    print(make_caption(c, hook=args.hook or ""))
    return 0


def cmd_caption(args) -> int:
    c = _store(args).get_campaign(args.name)
    print(make_caption(c, hook=args.hook or ""))
    return 0


def cmd_log(args) -> int:
    store = _store(args)
    v = store.log_video(PostedVideo(
        campaign=args.campaign, title=args.title, url=args.url or "",
        views=args.views, likes=args.likes))
    print(f"Logged: {v.title} for {v.campaign} ({v.views} views)")
    return 0


def cmd_stats(args) -> int:
    store = _store(args)
    t = store.totals()
    print(f"Campaigns: {t['campaigns']}  Videos posted: {t['videos']}  "
          f"Total views: {t['views']}  Total likes: {t['likes']}")
    for v in store.videos:
        print(f"- [{v.campaign}] {v.title} | {v.views} views | "
              f"{v.likes} likes | {v.url}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="tiktok-campaign-helper",
        description="Plan TikTok campaign videos legitimately: track "
                    "campaigns, deadlines, checklists, scripts, captions. "
                    "No login, no cookies, no fake engagement, no auto-upload.")
    p.add_argument("--store", help="JSON store file (default ~/.tiktok-campaign-helper.json)")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("add", help="Add a campaign you read in the TikTok app")
    a.add_argument("name")
    a.add_argument("--theme")
    a.add_argument("--deadline", help="YYYY-MM-DD")
    a.add_argument("--rules")
    a.add_argument("--hashtags", nargs="*", help="e.g. PUBGMOBILE FrostFestival")
    a.add_argument("--game-link")
    a.set_defaults(func=cmd_add)

    sub.add_parser("list", help="List campaigns with countdown").set_defaults(func=cmd_list)

    r = sub.add_parser("remove", help="Remove a campaign")
    r.add_argument("name")
    r.set_defaults(func=cmd_remove)

    c = sub.add_parser("checklist", help="Pre-posting checklist")
    c.add_argument("name", nargs="?")
    c.add_argument("--yes-all", action="store_true",
                   help="Print checklist only (non-interactive)")
    c.set_defaults(func=cmd_checklist)

    s = sub.add_parser("script", help="Urdu dialogue script outline + caption")
    s.add_argument("name")
    s.add_argument("--seconds", type=int, default=20)
    s.add_argument("--hook")
    s.set_defaults(func=cmd_script)

    cap = sub.add_parser("caption", help="Generate a caption")
    cap.add_argument("name")
    cap.add_argument("--hook")
    cap.set_defaults(func=cmd_caption)

    log = sub.add_parser("log", help="Log a video you posted manually")
    log.add_argument("campaign")
    log.add_argument("title")
    log.add_argument("--url")
    log.add_argument("--views", type=int, default=0)
    log.add_argument("--likes", type=int, default=0)
    log.set_defaults(func=cmd_log)

    sub.add_parser("stats", help="Totals and posted videos").set_defaults(func=cmd_stats)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except (KeyError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
