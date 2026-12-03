---
type: index
title: Topic map
description: Where each topic lives, on every platform, so messages go to the right place. Newest places first.
updated: [SYNC_START_DATE]
source: the Memo starter kit; rebuilt by the nightly sync
---

# Topic map

Why it matters: before an agent drafts a message, a reply or a task, it reads here where that topic already lives, and puts the draft there. A message in the wrong channel, or a new thread next to an old one, costs [YOUR_FIRST_NAME] a correction each time.

Read by `skills/agent/slack-message-drafts`, `skills/agent/email-reply-drafts`, and by any agent that picks a place for a message. The nightly sync adds the new places of the day (step 6 of `scripts/nightly-sync.md`).

One line per place, with the platform first:

- `Chat | <channel or thread label> | <link to the exact message> | <people> | last <date>`
- `Email | "<subject>" | <link to the thread> | <people> | last <date>`
- `Meeting | <series title> | <link to the latest notes> | <people> | last <date>` (a recurring series is one place, with its newest date)
- `Tasks | <project name> | <project link> | |` (no date, listed last)

Within a topic, places are sorted newest first across platforms. "Older" holds places that were quiet for 30 days or more. "Dormant" holds topics that were quiet for 60 days or more. A thread label is a short title of the thread, not its first words, unless it is in quotes.

## Fixed homes

Places that [YOUR_FIRST_NAME] chose on purpose. They win over the newest place. Copied each night from the lists they are kept in (the channel map of `skills/slack-announcement`, and the routing list of `scripts/meeting-followups.md`); edit those lists, not this section.

{- Chat (fixed) | #channel, for: what belongs there | link | who reads it | fixed}

## Topics

{### Topic name
- Places:
  - Chat | #channel, thread "first words" | link | Name, Name | last YYYY-MM-DD
  - Email | "subject" | link | Name | last YYYY-MM-DD
  - Tasks | project | link | |
- Older:
  - ...}

## Dormant

{Topics with no place newer than 60 days, one line each, with the last date.}
