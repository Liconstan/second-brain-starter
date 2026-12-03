---
type: playbook
updated: [SYNC_START_DATE]
source: the Memo starter kit. Read by scripts/system-map/build.py.
---

# System map: the parts no other file states

Optional. `scripts/system-map/build.py` builds `summaries/system-map.html`, one page that shows how the whole system works, from the files the agents already follow: the charter, `scripts/nightly-sync.md`, `scripts/daily-review.md`, the jobs table in `scripts/second-account.md`, `scripts/lessons.md` and the layout in `CLAUDE.md`. Change those files and the map follows. This file holds only what they do not say: what each action of [YOUR_FIRST_NAME] means, and one plain line per agent. One line each: `- **Action**: meaning`.

## What your actions mean

- **Send a memo**: an agent picks it up, does the work, and answers with a memo to you.
- **Reply to a memo**: your answer is a decision. The agent acts on it, and the nightly sync copies the facts and rules in it into the vault (nightly sync, step 12).
- **Close a memo without replying**: you did what it asked, or you no longer need it. The agent does not ask again.
- **Say "put this on the 1:1"**: it goes on the to-cover list for that person. A private item reaches you in the daily review, never on the invite.
- **Edit a draft before sending**: when you send a different version, the agent saves it as an example of how you write to that person.

## Agents

- **Agent main**: works on what you send it, on your first Claude account. Drafts mail and messages, keeps your tasks and your calendar in order, and asks before anything others can see.
- **Agent second**: works on what you send it, on your second Claude account. Runs the nightly sync, the daily review and long jobs like backfills and research.
- **Hourly cloud agent**: checks the Memo Inbox every hour from the cloud, so work moves when your Mac is off. It cannot write to the vault; agent second records for it.
