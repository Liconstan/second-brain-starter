---
name: booking-availability
description: Use in the nightly sync (step 9c), or when [YOUR_FIRST_NAME] asks about bookable hours, to make the hours of the booking tool follow travel and to suggest availability changes that [YOUR_FIRST_NAME] rates, learning the rules from the verdicts.
purpose: People can only book [YOUR_FIRST_NAME] at hours that suit, wherever [YOUR_FIRST_NAME] is, with no hand edits in the booking tool.
helper_model: opus medium
model_why: reading a calendar for patterns and proposing few, well-argued changes needs judgment
created_by: agent
created: [SYNC_START_DATE]
last_used: [SYNC_START_DATE]
source: the Memo starter kit
---

# Booking availability

## Goal

The bookable hours stay right through travel and as the week changes. The agent proposes changes, [YOUR_FIRST_NAME] says yes or no and why, and the rules go into `scripts/availability-learning.md`, so the suggestions get better.

## Settings

- Optional. This skill needs a booking tool with a connector that can read and change schedules (the tool behind [BOOKING_LINK]). Without one, skip step 9c of the nightly sync.
- The main schedules that this skill may change: {names}. Every other schedule serves one purpose: suggest changes to it, never change it alone.
- Home time zone: [YOUR_TIMEZONE].
- Days of the suggestion memo: {for example the Sunday and Wednesday nightly runs; at most two a week}
- May the agent add time zone rules for trips without asking? {yes or no; ask once}
- May the agent put busy blocks for travel days on the calendar without asking? {yes or no; ask once}

## Scope

- The booking tool: schedules, date overrides, time zone rules. Never change the scheduling links themselves (durations, buffers, questions).
- The calendar: create busy events only, with no guests and notifications off, with the reason and the memo in the description, and only for a kind of block that the learning file allows. Never move or delete other events, and never move a meeting with other people.
- A new kind of block goes to [YOUR_FIRST_NAME] as a suggestion first.

## When to use

- Step 9c of the nightly sync.
- [YOUR_FIRST_NAME] asks about bookable hours or a trip.

## When not to use

- A reply that proposes a time to one person: `email-reply-drafts`.

## Steps

1. Read `scripts/availability-learning.md` first. Its "What I have learned" rules win over the defaults here.
2. **Travel.** Read the calendar for the next 45 days: all-day events, flights, conferences, retreats, and events whose place or time zone is outside the home zone. Also `conferences/` of the vault. For each trip in another time zone with known dates:
   - If no time zone rule of the booking tool covers those dates, and Settings allows it, create one: the local zone of the trip, first to last day, so the schedules apply in local time. Report each rule in the next suggestion memo.
   - Travel days themselves (a night flight, the way to the airport): busy events on the calendar, if Settings allows it, then check in the booking tool that the times are gone. Report them under Done.
   - If the dates or the zone are unclear, put it in the suggestion memo as a question, and create nothing.
3. **Suggestions.** Look for patterns in the next 14 days of the calendar and the bookings: days packed back to back, bookings at hours that were later moved, meetings booked into times usually kept clear, deadlines that need clear time, a weekend that already has plans. Propose at most 3 changes, each a concrete edit: which schedule or date, from what hours to what hours, and why in one line, with the evidence. Skip a suggestion that repeats one that got a no, unless something changed.
4. **Memo.** Only on the days of Settings, and only when there is a suggestion or a travel rule to report. One memo, impact 2, effort micro, title "Booking suggestions, <date>". Bold first line. Each suggestion is a `- [ ]` line to answer with yes or no and a reason. Rules and blocks already created go under Done, with dates and zone.
5. **The answers.** Apply each yes the same day and check the live slots. Write each verdict and its reason as a row in the Decided table of `scripts/availability-learning.md`. When a reason states a rule ("no calls before 11 on Mondays"), add or update it under "What I have learned" with the memo number. A no with no reason is still a row.

## Done when

- Every trip in the next 45 days has a time zone rule or an open question.
- Each suggestion has a row in the learning file.
- Every yes is live in the booking tool, checked on the public slots.

## Pitfalls

- Schedule hours are wall-clock times in the home zone; a time zone rule shifts them to the local zone for its dates.
- An update of a schedule can replace the whole list of hours: read the schedule first and send every interval to keep.
- Shrinking the base hours because a day has recurring meetings that [YOUR_FIRST_NAME] can move.
- Three weak suggestions a night. Few, with evidence, twice a week.
