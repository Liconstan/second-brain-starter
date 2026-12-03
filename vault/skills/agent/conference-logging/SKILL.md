---
name: conference-logging
description: Use when [YOUR_FIRST_NAME] sends a conference attendee list or agenda (a link from a conference app, an export, a spreadsheet), at the end of each conference day, and three months after a conference. Stores the lists, logs the people seen or met, runs the daily debrief and the three-month check.
purpose: A record of every conference, so [YOUR_FIRST_NAME] can decide which ones are worth the time.
helper_model: sonnet medium
model_why: mapping columns and matching names is mechanical; the debrief memo is written by the lead agent
created_by: agent
created: [SYNC_START_DATE]
last_used: [SYNC_START_DATE]
source: the Memo starter kit
---

# Conference logging

## Goal

Keep a record of every conference: who was there, who [YOUR_FIRST_NAME] met, what was learned, and whether it paid off.

## Settings

- How the value of a day is measured: {for example "a multiple of a normal work day, such as 1-3x"; ask once and write the answer here}
- Workstream code of the debrief memos: {code}

## Where things live

- `conferences/<YYYY-MM>-<slug>/`: the source files exactly as downloaded (`attendees.csv`, `agenda.csv`), and a README. The README has frontmatter for name, dates, place and `source` (how the list was obtained, the memo, the pull date), plus a Debriefs section and the three-month check.
- `people/_sightings.csv`: one row per person per event. Columns: event, event_dates, source, pulled, name, person_file, headline, bio, tags, contact, profile_url, profile_updated, met, notes. Copy the bio and any contact details into the row, because profile links expire. Never store photos.
- People files: a file is made only when [YOUR_FIRST_NAME] has met the person (closeness 2 or more). Someone seen only on a list stays a row in the sightings table.

## When to use

- A list or an agenda of a conference arrives.
- Each evening of a conference, and three months after its last day.

## When not to use

- Guest lists of your own events for the CRM: `guest-list-crm-match`.

## Steps

1. **Import.** Download each list into the conference folder unchanged. Map its columns onto the sightings columns; every export names them differently, so map by meaning. Match names to people files with `memo who <name>`, and link full-name matches only. Append the rows. Write the README.
2. **Daily debrief.** On each conference evening, send one memo. Ask: who did you meet, with a line on each; which ideas were interesting; the value of the day in the measure of Settings; and any notes taken in the conference app, pasted in.
3. **From the reply:**
   - Set `met` to `yes` and fill `notes` on the rows of those people.
   - Make a people file for anyone met who has none. Use the sightings row for role, bio and contact.
   - Add an interaction log line to each person met: `- <date> — conference — <event>: <what happened> — [[conferences/<folder>/README]]`.
   - Write the debrief into the conference README under Debriefs. For talks attended: look up the notes of that day in [MEETING_NOTES_TOOL], take the speaker names from them, and add the speakers as sightings rows with `met` set to `talk`.
4. **Three-month check.** At the import, send a memo with `--due` three months after the last day and postpone it to that date. It lists the people met and the ideas from the debriefs, and asks which grew into something (a grant, a hire, a collaboration, a changed plan) and the overall value of the conference. Write the answer into the README.

## Closeness score

`closeness: 1-5` in the frontmatter of a people file, with `closeness_basis`:

- 5: your own team, with recent contact
- 4: 4 or more direct touchpoints in the last 90 days
- 3: 3 or more direct touchpoints in all
- 2: at least 1 direct touchpoint
- 1: mentions only

A direct touchpoint is an interaction log line of the type chat, email, meeting, call, note, conference or memo; not a mention, a second-hand report, a list entry or a cc. A score that [YOUR_FIRST_NAME] gives goes in as `closeness_basis: [YOUR_FIRST_NAME], <memo>`, and no later run changes that file's score.

## Done when

- The source files are in the folder unchanged, and each person has one row for the event.
- Each debrief answer is in the README and on the rows.
- The three-month memo exists with its due date.

## Pitfalls

- A people file for everyone on a list of 800: the vault fills with strangers.
- A profile link with no copy of the bio: the link is dead in a year.
- Linking a row to a people file on the first name alone.
