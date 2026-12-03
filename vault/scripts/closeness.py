#!/usr/bin/env python3
"""Sets `closeness: 1-5` and `closeness_basis` in the frontmatter of each people file.

Run from the vault folder:
  python3 -I scripts/closeness.py .          counts only, writes nothing
  python3 -I scripts/closeness.py . write    writes the files whose score or counts changed

The rules are those of skills/agent/conference-logging/SKILL.md, section "Closeness score":
  5  your own team (the org of the file is OWN_ORG, and the role is not a participant role), with recent contact
  4  4 or more direct touchpoints in the last 90 days
  3  3 or more direct touchpoints in all
  2  at least 1 direct touchpoint
  1  mentions only
A direct touchpoint is a line of "## Interaction log" of the form "- YYYY-MM-DD — <channel> — ..." whose channel is
in CHANNELS (a comma in place of each dash also counts) and whose text is not a mention, a second-hand report, a list entry or a cc.

A file whose closeness_basis starts with OWNER is an override of the owner: the script never changes it.
Standard library only. No model: the same files always give the same scores.
"""
import collections
import datetime
import glob
import os
import re
import sys

# ---- Settings. Setup fills in the two placeholders; change the lists to fit your own log lines. ----
OWNER = '[YOUR_FIRST_NAME]'          # closeness_basis that starts with this name is never changed
OWN_ORG = '[YOUR_ORG]'               # people of this org with recent contact score 5
# Roles that are part of a program of your org, not of its team: they never score 5 by org alone.
NOT_TEAM_ROLES = r'mentee|applicant|resident|fellow|participant|volunteer|candidate'
CHANNELS = r'slack|chat|email|gmail|meeting|meeting notes|signal|call|note|conference note|conference|memo|whatsapp|text|linkedin'
NOT_DIRECT = r'mention|about (him|her|them)|[Nn]amed in|second-hand|no message|no contact|no reply|on the .{0,40}list|\bcc\b|absent|\[hypothesis'
RECENT_DAYS = 90


def main(argv):
    if not argv:
        print('Usage: python3 -I scripts/closeness.py <vault folder> [write]', file=sys.stderr)
        return 1
    vault = argv[0]
    write = len(argv) > 1
    today = datetime.date.today()
    cut = (today - datetime.timedelta(days=RECENT_DAYS)).isoformat()
    dist = collections.Counter()
    examples = collections.defaultdict(list)
    changed = 0
    line_re = re.compile(r'- \d{4}-\d\d-\d\d(?: [—–-] |, ?)(' + CHANNELS + r')(?: [—–-]|,)')
    for path in sorted(glob.glob(os.path.join(vault, 'people', '*.md'))):
        slug = os.path.basename(path)[:-3]
        if slug.startswith('_'):
            continue
        with open(path, encoding='utf-8') as f:
            text = f.read()
        if not text.startswith('---') or '\n---' not in text[3:]:
            continue
        fm, body = text[3:].split('\n---', 1)
        if ('closeness_basis: ' + OWNER) in fm:
            continue
        org = (re.search(r'^org:\s*(.*)$', fm, re.M) or [None, ''])[1]
        role = (re.search(r'^role:\s*(.*)$', fm, re.M) or [None, ''])[1]
        log = body.split('## Interaction log', 1)[1].split('\n## ', 1)[0] if '## Interaction log' in body else ''
        direct = [l for l in log.splitlines() if line_re.match(l) and not re.search(NOT_DIRECT, l)]
        recent = [l for l in direct if l[2:12] >= cut]
        team = bool(OWN_ORG) and OWN_ORG.lower() in org.lower() and not re.search(NOT_TEAM_ROLES, role, re.I)
        if team and recent:
            score = 5
        elif len(recent) >= 4:
            score = 4
        elif len(direct) >= 3:
            score = 3
        elif len(direct) >= 1:
            score = 2
        else:
            score = 1
        dist[score] += 1
        examples[score].append(slug)
        if write:
            counts = '(%d direct touchpoints, %d in the last %d days)' % (len(direct), len(recent), RECENT_DAYS)
            # The score and the counts are already there: leave the file alone (only the date would change).
            if (re.findall(r'^closeness:[ \t]*(.*?)[ \t]*$', fm, re.M) == [str(score)]
                    and re.findall(r'^closeness_basis:[ \t]*auto \d{4}-\d\d-\d\d (\(.*\))[ \t]*$', fm, re.M) == [counts]):
                continue
            fm2 = re.sub(r'^closeness(_basis)?:.*\n?', '', fm, flags=re.M)
            fm2 = fm2.rstrip('\n') + '\ncloseness: %d\ncloseness_basis: auto %s %s' % (score, today.isoformat(), counts)
            with open(path, 'w', encoding='utf-8') as f:
                f.write('---' + fm2 + '\n---' + body)
            changed += 1
    print(dict(sorted(dist.items())), 'changed %d' % changed)
    for score in (5, 4):
        print(score, examples[score][:40])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
