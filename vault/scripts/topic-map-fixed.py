#!/usr/bin/env python3
"""Copies the fixed homes into summaries/topic-map.md, section "Fixed homes".

Run from the vault folder:  python3 -I scripts/topic-map-fixed.py

The fixed homes are kept in two lists that the owner chose on purpose. Edit those lists, never the section:
  - skills/slack-announcement/references/channel-map.md: the rows "| what belongs there | #channel | channel ID |"
    (a row with no channel ID yet is left out);
  - scripts/meeting-followups.md, section "Routing list, one place per meeting": the rows "| meeting | place |"
    (an example row in curly brackets is left out).
Standard library only. Prints the two counts.
"""
import re
import sys

CHANNEL_MAP = 'skills/slack-announcement/references/channel-map.md'
FOLLOWUPS = 'scripts/meeting-followups.md'
TOPIC_MAP = 'summaries/topic-map.md'
ROUTING_HEADING = '## Routing list, one place per meeting'
# The web address of the chat workspace, for channel links. Setup fills it in; with no value there is no link.
WORKSPACE_URL = '[SLACK_WORKSPACE_URL]'


def read(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def main():
    rows = []
    for line in read(CHANNEL_MAP).split('\n'):
        m = re.match(r'\| (.+?) \| (#[\w-]+) \| ([A-Z][A-Z0-9]{5,}) \|', line)
        if m:
            rows.append(m.groups())
    meeting_rows = []
    followups = read(FOLLOWUPS)
    if ROUTING_HEADING in followups:
        section = followups.split(ROUTING_HEADING)[1].split('\n## ')[0]
        for line in section.split('\n'):
            if line.startswith('| ') and not line.startswith('| Meeting') and not line.startswith('|---'):
                cells = [x.strip() for x in line.strip('|').split('|')]
                if len(cells) >= 2 and not cells[0].startswith('{'):
                    meeting_rows.append(cells)
    base = WORKSPACE_URL.rstrip('/') if WORKSPACE_URL.startswith('http') else ''
    out = ['## Fixed homes', '',
           'Copied each night by `scripts/topic-map-fixed.py` from two lists that were chosen on purpose; edit those lists, not this section. Sources: %s and the routing list of %s.' % (CHANNEL_MAP, FOLLOWUPS),
           '', '### Community announcements (skill slack-announcement)', '- Places:']
    for what, channel, channel_id in rows:
        link = '%s/archives/%s' % (base, channel_id) if base else 'channel ID %s' % channel_id
        out.append('  - Chat (fixed) | %s, for: %s | %s | community | fixed' % (channel, what, link))
    out += ['', '### Meeting follow-ups (%s)' % FOLLOWUPS, '- Places:']
    for cells in meeting_rows:
        out.append('  - Chat (fixed) | follow-up for %s: %s | see the routing list | | fixed' % (cells[0], cells[1]))
    block = '\n'.join(out) + '\n'
    text = read(TOPIC_MAP)
    if not text:
        print('topic-map-fixed: %s is not there. Nothing written.' % TOPIC_MAP, file=sys.stderr)
        return 1
    if '\n## Fixed homes' in text:
        text = re.sub(r'\n## Fixed homes\n.*?(?=\n## |\Z)', lambda m: '\n' + block.rstrip('\n') + '\n', text, count=1, flags=re.S)
    else:
        start = text.index('# Topic map') if '# Topic map' in text else 0
        at = text.find('\n## ', start)
        text = text + '\n' + block if at < 0 else text[:at + 1] + block + '\n' + text[at + 1:]
    with open(TOPIC_MAP, 'w', encoding='utf-8') as f:
        f.write(text)
    print('topic-map-fixed: %d announcement channels, %d meeting follow-up places.' % (len(rows), len(meeting_rows)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
