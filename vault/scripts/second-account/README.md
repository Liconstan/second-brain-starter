# Files of the agent `second` on the Mac

A reference copy, kept in the vault so it is in the backup. The live files are in `local/` of the Memo app ([MEMO_APP_PATH]/local/). Git ignores that folder, so the live copies never enter a repository. `npm run setup` of memo-starter writes them; the playbook `../second-account.md` says how to check them.

| File here | The live file | What it does |
|---|---|---|
| `agents.json` | `local/agents.json` | Both long agents: `main` on the first account, `second` on the second account (its `env` names the folder of its sign-in). |
| (none) | `local/charters/team.md` | The one charter of both agents: what they do alone and what they ask. Its sections `## main` and `## second` say what each one takes. The nightly sync copies it to `charters/live/team.md` in this vault (step 10b). |

`local/agent-settings.json` holds the permission rules of every agent session, so `second` gets the same allow and deny lists as `main`.

If the live `agents.json` is lost, copy this one back, restart the Memo server, and press "Start" on the Agents page. When you change the live file (a model, a third agent), copy the change here.
