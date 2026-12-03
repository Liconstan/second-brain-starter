---
name: codex-backup-helper
description: Use when Claude usage is near its limit, or the model a task needs refuses or is out, and a helper task can run on GPT through the Codex command line on the Mac that runs Memo. Covers the command, the sandbox, registering the helper and what is not available.
purpose: A helper task still gets done when Claude cannot run it, without waiting for usage to reset.
helper_model: opus medium
model_why: the lead agent writes the brief and checks the result; the work itself runs on GPT
created_by: agent
created: [SYNC_START_DATE]
last_used: [SYNC_START_DATE]
source: the Memo starter kit
---

# Codex as a backup helper

## Goal

When Claude is near its usage limit, or the model a task needs refuses or is unavailable, a helper task can run on GPT instead, so work does not stall.

## Settings

- Optional. This skill needs the Codex command line installed on the Mac that runs Memo (`codex --version` prints a version) and signed in with the ChatGPT account of [YOUR_FIRST_NAME]. It then uses the limits of that plan, not API billing. If it is not installed, do not install it yourself: say so in a memo.

## When to use

- Claude usage on your account is near its limit, or the model is out on both accounts, and the task cannot wait.
- A read-only research or review task, or a code task in a worktree.

## When not to use

- Browser and desktop work: that goes to the `gpt` desktop worker by memo, if there is one.
- Anything that sends, posts or pays.

## Steps

1. Write a full brief. Codex shares no context with you. No secrets in the brief. Run `memo checklist <keywords>` and paste its output in, as for any helper.
2. Register it: `memo helper --as <you> start "<label with the memo code>" codex`.
3. From a scratch folder, run `codex exec --skip-git-repo-check --sandbox read-only "<brief>"`. For code work only, in a worktree: `--sandbox workspace-write -C <dir>`.
4. Check the result yourself, as for any helper, then `memo helper --as <you> done "<label>"`.

## Done when

- The result was checked by the lead agent before it reached [YOUR_FIRST_NAME].
- The helper shows as done on the Agents page.

## Pitfalls

- Not every model of the ChatGPT account is available in the command line. If the model you want is refused, use the default and say so.
- The read-only sandbox cannot use your connectors. Give it the text it needs in the brief, or a file in the scratch folder.
