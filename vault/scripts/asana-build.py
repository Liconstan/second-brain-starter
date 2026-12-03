#!/usr/bin/env python3
"""Builds asana/tasks.md, the nightly copy of the open tasks, from the files the fetch helpers wrote.

Run:  python3 -I scripts/asana-build.py <folder with the .tsv files>

The nightly sync (step 9) has helpers fetch the open tasks from the task manager and write them as tab-separated
files, one task per line, no header, with the columns
    gid   name   assignee   due_on (YYYY-MM-DD or empty)   projects (";" between them)   parent (the name, or empty)
into one folder:
    asana-A.tsv, asana-B.tsv, asana-C.tsv   tasks with an assignee (split the people over the helpers as you like;
                                            a file that is missing is skipped)
    asana-U.tsv                             tasks with no assignee
    asana-P.tsv                             optional: project name, count of its open tasks
The script removes duplicates, gives a subtask the project of its parent, leaves out what the settings below
exclude, and writes one section per assignee, the owner first. A task with no assignee is listed only when it is
overdue or due within 30 days; the rest are counted per project.

The task link is the Asana form (https://app.asana.com/0/0/<gid>). For another task manager, change TASK_URL and the
check of the id in load(). Standard library only.
"""
import collections
import datetime
import os
import re
import sys

# ---- Settings. Setup fills in the placeholders; the exclusions are empty until you need them. ----
OWNER = '[YOUR_NAME]'                    # this assignee's section comes first
ORG = '[YOUR_ORG]'
TASK_MANAGER = '[TASK_MANAGER]'
TASK_URL = 'https://app.asana.com/0/0/%s'
# Work to leave out of the vault copy, for example a second job or a private workspace that shares the account.
# Each is a regular expression (case ignored), or None for no exclusion.
EXCLUDE_PROJECT = None                   # by project name, for example r'\bSide Business\b|Family'
EXCLUDE_PARENT = None                    # by the name of the parent task, for a subtask whose project was not fetched
EXCLUDE_NAME = None                      # by the name of a task that has no project
EXCLUDE_ASSIGNEES = set()                # assignee names to leave out, for example {'Name Surname'}
DUE_WITHIN_DAYS = 29

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(VAULT, 'asana', 'tasks.md')
TODAY = datetime.date.today().isoformat()
UNTIL = (datetime.date.today() + datetime.timedelta(days=DUE_WITHIN_DAYS)).isoformat()


def rx(pattern):
    return re.compile(pattern, re.I) if pattern else None


EXCL_PROJ, EXCL_PARENT, EXCL_NAME = rx(EXCLUDE_PROJECT), rx(EXCLUDE_PARENT), rx(EXCLUDE_NAME)


def hit(regex, value):
    return bool(regex and regex.search(value or ''))


def load(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line.strip():
                continue
            cells = line.split('\t')
            cells += [''] * (6 - len(cells))
            gid, task, who, due, proj, parent = [x.strip() for x in cells[:6]]
            if not re.fullmatch(r'\d{10,20}', gid):
                print('bad row', name, line[:80], file=sys.stderr)
                continue
            rows.append(dict(gid=gid, name=task, who=who, due=due, proj=proj, parent=parent))
    return rows


def main(argv):
    if len(argv) != 1 or not os.path.isdir(argv[0]):
        print('Usage: python3 -I scripts/asana-build.py <folder with asana-A.tsv, asana-U.tsv, ...>', file=sys.stderr)
        return 1
    folder = argv[0]
    assigned = load(folder, 'asana-A.tsv') + load(folder, 'asana-B.tsv') + load(folder, 'asana-C.tsv')
    unassigned = load(folder, 'asana-U.tsv')
    if not assigned and not unassigned:
        print('asana-build: no task rows in %s. asana/tasks.md stays as it is.' % folder, file=sys.stderr)
        return 1
    for r in unassigned:
        r['who'] = ''
    seen, rows = set(), []
    for r in assigned + unassigned:
        if r['gid'] in seen:
            continue
        seen.add(r['gid'])
        rows.append(r)

    # A subtask with no project gets the project of its parent, by the name of the parent.
    name2proj = {}
    for r in rows:
        if r['proj'] and r['name']:
            name2proj.setdefault(r['name'], r['proj'])
    name2parent = {r['name']: r['parent'] for r in rows if r['name']}

    def effective_project(r):
        if r['proj']:
            return r['proj']
        parent, hops = r['parent'], 0
        while parent and hops < 6:
            if parent in name2proj:
                return name2proj[parent]
            parent = name2parent.get(parent, '')
            hops += 1
        return ''

    for r in rows:
        r['eproj'] = effective_project(r)

    def excluded(r):
        if r['who'] in EXCLUDE_ASSIGNEES:
            return True
        if hit(EXCL_PROJ, r['eproj']) or hit(EXCL_PROJ, r['parent']):
            return True
        if not r['proj'] and (hit(EXCL_PARENT, r['parent']) or hit(EXCL_NAME, r['name'])):
            return True
        return False

    dropped = [r for r in rows if excluded(r)]
    rows = [r for r in rows if not excluded(r)]

    def line(r):
        parts = [r['name'] or '(no name)']
        if r['due']:
            parts.append(('OVERDUE due ' if r['due'] < TODAY else 'due ') + r['due'])
        if r['parent']:
            parts.append('subtask of "%s"' % r['parent'])
        parts.append('[link](%s)' % (TASK_URL % r['gid']))
        return '- ' + ' | '.join(parts)

    by_who = collections.OrderedDict()
    for r in rows:
        if r['who']:
            by_who.setdefault(r['who'], []).append(r)
    people = sorted(by_who, key=lambda w: (w != OWNER, -len(by_who[w]), w.lower()))
    due_soon = [r for r in rows if not r['who'] and r['due'] and r['due'] <= UNTIL]

    project_counts = []
    counts_file = os.path.join(folder, 'asana-P.tsv')
    if os.path.exists(counts_file):
        with open(counts_file, encoding='utf-8') as f:
            for l in f:
                cells = l.rstrip('\n').split('\t')
                if len(cells) >= 2 and cells[1].strip().isdigit() and not hit(EXCL_PROJ, cells[0]):
                    project_counts.append((cells[0].strip(), int(cells[1])))
    listed = collections.Counter(r['eproj'].split(';')[0].strip() for r in rows)

    total = sum(len(v) for v in by_who.values()) + len(due_soon)
    out = ['---\ntype: snapshot\nupdated: %s\nsource: %s, copied by the nightly sync (step 9) with scripts/asana-build.py\n---\n' % (TODAY, TASK_MANAGER),
           '# Open tasks\n']
    summary = '; '.join('%s %d' % (w, len(by_who[w])) for w in people)
    approx = sum(max(0, n - listed.get(p, 0)) for p, n in project_counts)
    # The System page of Memo reads this first line: "<number> open tasks listed: <name> <number>; <name> <number>."
    out.append('%d open tasks listed: %s; Unassigned (overdue or due by %s) %d. About %d more unassigned tasks sit in projects (counts below, approximate).\n' % (total, summary, UNTIL, len(due_soon), approx))
    out.append('Copy of the open tasks and subtasks of %s, read on %s. Every task with an assignee is listed. A task with no assignee is listed only when it is overdue or due by %s; the rest are counted per project. A subtask is filed under the project of its parent when that can be traced, otherwise under "(no project)". Overdue means due before %s. %s is the source of truth; this file is a copy that the next sync replaces.\n' % (ORG, TODAY, UNTIL, TODAY, TASK_MANAGER))

    def section(title, tasks):
        out.append('## %s (%d)\n' % (title, len(tasks)))
        groups = collections.defaultdict(list)
        for r in tasks:
            groups[r['eproj'].split(';')[0].strip() or '(no project)'].append(r)
        for p in sorted(groups, key=lambda x: (x == '(no project)', x.lower())):
            out.append('### %s (%d)' % (p, len(groups[p])))
            for r in sorted(groups[p], key=lambda r: (r['due'] or '9999', r['name'].lower())):
                out.append(line(r))
            out.append('')

    for w in people:
        section(w, by_who[w])
    section('Unassigned, due by %s' % UNTIL, due_soon)
    out.append('## Unassigned, other: counts per project (approximate)\n')
    for p, n in sorted(project_counts, key=lambda x: x[0].lower()):
        rest = n - listed.get(p, 0)
        if rest > 0:
            out.append('- %s: about %d' % (p, rest))
    out.append('')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print('asana-build: total', total, '| people', {w: len(by_who[w]) for w in people}, '| unassigned due soon', len(due_soon), '| left out', len(dropped))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
