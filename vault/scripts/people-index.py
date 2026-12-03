#!/usr/bin/env python3
"""Rebuilds people/_index.md from every person file.

Run from the vault folder:  python3 -I scripts/people-index.py

One row per people/*.md (files that start with "_" and the _merged/ folder are left out), with the columns
slug | name | aliases | org | role | last contact | sensitive. The values come from the frontmatter of each file;
the last contact is the "- Last contact:" line of "At a glance", or the newest line of the interaction log that is
not a mention; a file with no role in its frontmatter gets the first sentence of "Who they are".

The switch: local/memory-fixes.json in the Memo app folder (MEMO_MEMORY_FIXES gives a different file). Without
"index": true the script does nothing and the old index stays. To go back: set "index" to false and restore
people/_index.md with git. Each run adds a line to local/metrics/memory-fixes.jsonl next to the switch (event
"index_build", ms, files).

Options: --vault <folder> (default: the folder above scripts/), --check (print the counts, write nothing).
Standard library only. No model: the same files always give the same index.
"""
import datetime
import json
import os
import re
import sys
import time

ROLE_MAX = 90
ORG_MAX = 70
# The Memo app folder. Setup fills it in; MEMO_APP_PATH in the environment wins.
MEMO_APP = os.environ.get('MEMO_APP_PATH') or '[MEMO_APP_PATH]'


def switch_path():
    return os.environ.get('MEMO_MEMORY_FIXES') or os.path.join(os.path.expanduser(MEMO_APP), 'local', 'memory-fixes.json')


def switch_on(path):
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        return isinstance(data, dict) and data.get('index') is True
    except (OSError, ValueError):
        return False


def log_metric(path, ms, extra):
    try:
        folder = os.path.join(os.path.dirname(path), 'metrics')
        os.makedirs(folder, exist_ok=True)
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        with open(os.path.join(folder, 'memory-fixes.jsonl'), 'a', encoding='utf-8') as f:
            f.write(json.dumps({'ts': ts, 'event': 'index_build', 'ms': round(ms, 1), 'extra': extra}) + '\n')
    except OSError:
        pass


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
        value = value[1:-1]
    return value.strip()


def frontmatter(text):
    out = {}
    m = re.match(r'---\r?\n(.*?)\r?\n---', text, re.S)
    if not m:
        return out
    for line in m.group(1).split('\n'):
        k = re.match(r'([A-Za-z_]+):\s*(.*)$', line)
        if k:
            out[k.group(1)] = k.group(2).strip()
    return out


def as_list(value):
    value = (value or '').strip()
    if value.startswith('[') and value.endswith(']'):
        value = value[1:-1]
    return [unquote(v) for v in value.split(',') if unquote(v)]


def section(text, heading):
    m = re.search(r'^## ' + re.escape(heading) + r'[^\n]*\n(.*?)(?=^## |\Z)', text, re.S | re.M)
    return m.group(1).strip() if m else ''


def last_contact(text):
    """The same rule as lastContact in src/who.js of Memo."""
    m = re.search(r'^- Last contact:\s*(\d{4}-\d{2}-\d{2})', text, re.M)
    if m:
        return m.group(1)
    newest = ''
    for m in re.finditer(r'^- (\d{4}-\d{2}-\d{2})\s+[—–-]\s+([^—–\n]*)', text, re.M):
        if 'mention' in m.group(2).lower():
            continue
        if m.group(1) > newest:
            newest = m.group(1)
    return newest or 'none'


def cell(value, limit=None):
    """One table cell: one line, no "|" (it would split the row), wiki links as their text."""
    value = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', lambda m: m.group(1).split('/')[-1], value or '')
    value = re.sub(r'\s+', ' ', value).replace('|', '/').strip()
    if limit and len(value) > limit:
        value = value[:limit - 3].rstrip() + '...'
    return value


def first_sentence(text):
    text = re.sub(r'\s+', ' ', text).strip()
    m = re.match(r'(.+?[.!?])(\s|$)', text)
    return m.group(1) if m else text


def read_person(path):
    with open(path, encoding='utf-8') as f:
        text = f.read()
    fm = frontmatter(text)
    slug = os.path.basename(path)[:-3]
    role = unquote(fm.get('role', ''))
    if not role:
        role = first_sentence(section(text, 'Who they are'))
    sensitive = unquote(fm.get('sensitive', ''))
    return {
        'slug': slug,
        'name': unquote(fm.get('name', '')) or slug,
        'aliases': as_list(fm.get('aliases')),
        'org': unquote(fm.get('org', '') or fm.get('organization', '')),
        'role': role,
        'last': last_contact(text),
        'sensitive': bool(sensitive) and sensitive.lower() not in ('false', 'no'),
    }


def build(vault, today):
    folder = os.path.join(vault, 'people')
    names = sorted(n for n in os.listdir(folder) if n.endswith('.md') and not n.startswith('_') and os.path.isfile(os.path.join(folder, n)))
    people = [read_person(os.path.join(folder, n)) for n in names]
    # The newest last contact first, the files with no contact last, then by slug.
    people.sort(key=lambda p: p['slug'])
    people.sort(key=lambda p: p['last'] if p['last'] != 'none' else '', reverse=True)
    rows = ['| [[people/%s]] | %s | %s | %s | %s | %s | %s |' % (
        p['slug'], cell(p['name']), cell(', '.join(p['aliases'])), cell(p['org'], ORG_MAX), cell(p['role'], ROLE_MAX), p['last'], 'yes' if p['sensitive'] else '',
    ) for p in people]
    body = '\n'.join([
        '# People index',
        '',
        '%d person files indexed, the newest last contact first. Made by `scripts/people-index.py` from the frontmatter of each file; do not edit this file by hand, change the person file and run the script. To find who a name can mean, run `memo who <name>`: it reads the aliases, a nickname list and `people/_settled.md`. Last contact is the "Last contact" line of the file, or the newest line of its interaction log that is not a mention. Sensitive "yes": read the `sensitive` line of the file before you use it. Merged duplicates are in [[people/_merged/merges]].' % len(people),
        '',
        '| slug | name | aliases | org | role | last contact | sensitive |',
        '|---|---|---|---|---|---|---|',
    ] + rows) + '\n'
    head = '\n'.join(['---', 'type: index', 'updated: %s' % today, 'source: generated by scripts/people-index.py from people/*.md', '---', '', ''])
    stats = {'files': len(people), 'aliases': sum(1 for p in people if p['aliases']), 'sensitive': sum(1 for p in people if p['sensitive']), 'no_contact': sum(1 for p in people if p['last'] == 'none')}
    return head, body, stats


def main(argv):
    start = time.perf_counter()
    args = list(argv)
    check = '--check' in args
    if check:
        args.remove('--check')
    vault = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if '--vault' in args:
        i = args.index('--vault')
        if i + 1 >= len(args):
            print('--vault needs a folder.', file=sys.stderr)
            return 1
        vault = os.path.abspath(args[i + 1])
        del args[i:i + 2]
    if args:
        print('Usage: python3 -I scripts/people-index.py [--vault <folder>] [--check]', file=sys.stderr)
        return 1
    sw = switch_path()
    if not switch_on(sw):
        print('people-index: off ("index" is not true in %s). Nothing done; people/_index.md stays as it is.' % sw)
        return 0
    if not os.path.isdir(os.path.join(vault, 'people')):
        print('people-index: no people/ folder in %s.' % vault, file=sys.stderr)
        return 1
    head, body, stats = build(vault, datetime.date.today().isoformat())
    target = os.path.join(vault, 'people', '_index.md')
    old = ''
    try:
        with open(target, encoding='utf-8') as f:
            old = f.read()
    except OSError:
        pass
    # The same rows as before: the file and its "updated" date stay, so a night with no change makes no commit.
    same = old.split('\n---\n', 1)[-1].lstrip('\n') == body
    wrote = False
    if not check and not same:
        tmp = target + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(head + body)
        os.replace(tmp, target)
        wrote = True
    ms = (time.perf_counter() - start) * 1000
    if not check:
        log_metric(sw, ms, {'files': stats['files'], 'bytes': len((head + body).encode('utf-8')), 'wrote': wrote})
    print('people-index: %d person files, %d with aliases, %d sensitive, %d with no contact date; %s; %.0f ms.' % (
        stats['files'], stats['aliases'], stats['sensitive'], stats['no_contact'],
        'check only, nothing written' if check else ('people/_index.md written' if wrote else 'no change, people/_index.md not rewritten'), ms))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
