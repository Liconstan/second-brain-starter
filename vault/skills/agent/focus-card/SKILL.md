---
name: focus-card
description: Use when a "Focus card refresh" memo arrives (the launchd job memo.focus-refresh, 10:00 to 18:00 every 2 hours), or when [YOUR_FIRST_NAME] asks what today's time went to. Writes data/focus-today.json for the card "Today's focus" of the Memo Inbox: what is planned for today and the minutes [TIME_TRACKER] tracked on each item.
purpose: One card that answers "what am I supposed to do today, and am I doing it?"
helper_model: sonnet low
model_why: a short match of task names, run five times a day; keep it cheap
created_by: agent
created: [SYNC_START_DATE]
last_used: [SYNC_START_DATE]
source: the Memo starter kit
---

# The card "Today's focus"

## Goal

[YOUR_FIRST_NAME] opens the Inbox and sees the 3 to 6 things of today, with the time already spent on each, and the time that went elsewhere.

## Settings

- Optional. The time part needs [TIME_TRACKER] with a connector. With no time tracker, write the plan with no minutes; the card still shows it.
- The files: `[MEMO_APP_PATH]/data/focus-today.json` (this skill writes it) and `[MEMO_APP_PATH]/data/asana-mine.json` (the nightly sync and the daily review write it).

## When to use

- The memo "Focus card refresh" arrives.
- [YOUR_FIRST_NAME] asks what the day went to.

## When not to use

- A weekly report of hours by project: the Monday section of `scripts/daily-review.md`.

## Steps

1. **Plan for today.** Set it once per day, on the first refresh. Later refreshes reuse the items already in the file when its `date` is today. Pick 3 to 6 items:
   - Tasks: due today or overdue, from `data/asana-mine.json`.
   - Memos: the open memos to [YOUR_FIRST_NAME] with the highest impact that need real work (`memo list --to [MEMO_OWNER]`). Skip the ones that need one tap.
   - Calendar: a meeting needs no item unless it needs prep.
   - Each item gets `title`, `why` (a few words, for example "due today" or "OPS-14: answer the venue"), `url` (the link of the task, or `/inbox#memo-<id>`), and `source` (`asana`, `memo` or `calendar`).
2. **Time.** Ask the time tracker for today's time by task, in its shortest form. It names its own tasks. Match each tracked task to the plan item it is plainly about: put its name in the `matched` list of that item and add its minutes to `spent_min`. Unmatched tasks go in `other`. Never stretch a match. `tracked_min` is the total.
3. **Write** `data/focus-today.json` in the shape that `[MEMO_APP_PATH]/README.md` gives under "Today's focus", with `updated` set to now in UTC and `date` set to today in the time zone of [YOUR_FIRST_NAME] (`memo tz`). Write it whole: to a temporary file, then move it over the old one.
4. **Close** the refresh memo with one line and `--routine`, for example `memo close <id> --routine "4 items; 2 h 10 m on plan, 1 h 05 m other"`. Send no memo to [YOUR_FIRST_NAME]. The card is the output.

## Done when

- The file has today's date and a fresh `updated`.
- No tracked task is matched to an item it is not plainly about.

## Pitfalls

- The numbers of a time tracker arrive with a delay. A refresh that finds nothing new still rewrites `updated`.
- More than a few tool calls per refresh: this runs five times a day.
- A new plan at each refresh: the card then never shows progress.
