---
type: playbook
updated: [SYNC_START_DATE]
source: the Memo starter kit. Step 0 of scripts/nightly-sync.md in full.
---

# Context pass

Why it matters: a sync that reads a transcript cold guesses who an unnamed speaker is, when the chat or an earlier meeting already said it. Agents must look up what is already known before they interpret a new source. A guess that this pass could have settled is a bug.

## When it runs

- Nightly sync, step 0: for every new meeting in [MEETING_NOTES_TOOL], before any meeting helper starts.
- Any agent, before it interprets a meeting or answers a memo about one, reads the card of that meeting in `summaries/context-sheet.md` first.

## Steps per meeting, at most about five tool calls

1. Calendar. Find the event that matches the meeting: the same start within five minutes, or the same title. Take the guests, the organizer, the description, the location. For a meeting in person, or a note with no participants, the invite list is the best record of who came, then the description. Write "own event, no guests" when that is so: it means the transcript will likely have no names. Dates of the organisation that are on a shared team calendar, not on the primary one: list the calendars and query that calendar by its id. A calendar that a teammate shared with [YOUR_FIRST_NAME] is readable the same way; use it to name the people in a meeting [YOUR_FIRST_NAME] was not in.
2. [CHAT_TOOL]. One search: keywords from the title and from the folder of the notes tool, the seven days before the meeting. Take the messages that say who is going, where, what to ask, what was quoted. Put the message permalinks on the card.
3. Mail. One search for the words of the title, the fourteen days before the meeting, invites included. Only the sender, the subject and the date go on the card.
4. Vault. `grep -ril` the proper nouns from steps 1 to 3 across `meetings/`, `docs/`, `docs/slack/` and `email/`, newest first, at most five hits. Then look up each name with `memo who <name>` and in `people/_index.md`: slug, aliases, organisation, the `sensitive:` line.
5. Topic map. Find the topic of the meeting in `summaries/topic-map.md` and put its live places (threads, mail) on the card.
6. Tasks. Search `asana/tasks.md` for the words of the title; list the open tasks the meeting touches.

## The card

The format is the one of `summaries/context-sheet.md`:

```
## <meeting title> | <date and time, zone> | <first 8 characters of the notes id>
- Calendar: guests, or "own event, no guests"; description; location.
- Expected people: Name [[people/slug]] (source, date, permalink); Name, org, role (source). No people file yet.
- Place: (source).
- Status before the meeting: what was open or decided, each with a source.
- Open tasks: name (link).
- To cover: open rows of people/_to-cover.md for these people; private rows marked private.
- Sensitive: who is flagged, slug and flag only.
- Unknown: what the pass could not find.
```

Rules: every line has a source. An expectation is labelled as an expectation, never as attendance. Facts about who, where and what is open only, never an opinion about a person. A person whose file says `sensitive: never publish` appears only as slug and flag.

## Where the cards go

`summaries/context-sheet.md`, one rolling file, built again each run: the new meetings of tonight at the top, the calendar events of tomorrow below. `summaries/` is disposable; git keeps the history.

## How helpers use the card

Paste the card into the brief of the helper, under the line that names the meeting. The brief says: "Read the context card first. A speaker you cannot name from the transcript stays `[name unknown]` unless the card gives a candidate with a source; then write `[hypothesis: Name, from <source>]`. The transcript outranks the card. Never write an expectation of the card as attendance; put it under `expected_attendees:`."

## Writing context back

- A named counterpart with no people file gets a stub from `people/_template.md` in step 5 of the nightly sync: the name, the organisation, the role, and the source line of the card.
- Nothing is written to the calendar or to [TASK_MANAGER] from this pass.
