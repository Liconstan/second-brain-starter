#!/usr/bin/env python3
"""Build the System map page from the files the agents follow. Optional.

Reads: the team charter local/charters/team.md of the Memo app (its tool
sections and its "Ask ..." section, plus the "## main" and "## second" role
sections), scripts/nightly-sync.md, scripts/daily-review.md, the jobs table
in scripts/second-account.md, scripts/cloud-agent.md (only when the jobs
table has a cloud agent row), scripts/lessons.md, the layout block in
CLAUDE.md, and scripts/system-map/config.md. Writes
summaries/system-map.html: one page that shows how the whole system works.
Change those files, run this script, and the page follows.
Usage: python3 scripts/system-map/build.py
Standard library only. The page loads its fonts from Google Fonts; with no
network it falls back to system fonts.
"""
import datetime, html, os, pathlib, re, sys

VAULT = pathlib.Path(__file__).resolve().parents[2]
# The Memo app folder. Setup fills it in; MEMO_APP_PATH in the environment wins.
MEMO_APP = pathlib.Path(os.environ.get("MEMO_APP_PATH") or "[MEMO_APP_PATH]").expanduser()
TEAM_CHARTER = MEMO_APP / "local" / "charters" / "team.md"
OUT = VAULT / "summaries" / "system-map.html"
# The private GitHub backup of the vault, as user/name, for the source links. With no value the page has no links.
VAULT_REPO = "[VAULT_GITHUB_REPO]"
GH = f"https://github.com/{VAULT_REPO}/blob/main/" if re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+", VAULT_REPO) else ""


def read(p):
    try:
        return pathlib.Path(p).read_text()
    except OSError:
        return ""


def clean(s):
    s = re.sub(r"\[\[([^\]|]+)(\|[^\]]+)?\]\]", lambda m: m.group(1).split("/")[-1], s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", s).strip()


# A period that ends one of these is not the end of a sentence: "e.g.", "i.e.",
# "a.m.", "U.S." (any letter.letter.), and the listed words.
ABBR = re.compile(r"(?:\b\w\.\w|\b(?:vs|etc|cf|approx|mr|mrs|ms|dr))\.$", re.I)


def first_sentence(s):
    """The whole first sentence, never cut."""
    s = clean(s)
    for m in re.finditer(r"[.!?](?=\s|$)", s):
        head = s[: m.end()]
        if m.group() == "." and ABBR.search(head):
            continue
        return head
    return s


def esc(s):
    return html.escape(s, quote=True)


def body_after(text, start):
    """Lines after a heading up to the next heading of level 2."""
    out = []
    for line in text[start:].split("\n")[1:]:
        if line.startswith("## "):
            break
        out.append(line)
    return out


def first_para(lines):
    for l in lines:
        l = l.strip()
        if not l or l.startswith(">") or l.startswith("```") or l.startswith("|"):
            continue
        l = re.sub(r"^[-*] |^\d+\. ", "", l)
        if l.lower().startswith("why"):
            l = re.sub(r"^why( it matters)?:\s*", "", l, flags=re.I)
        return l
    return ""


# ---------- nightly sync steps ----------
ns = read(VAULT / "scripts/nightly-sync.md")
m = re.search(r"\((\d{1,2}:\d{2}(?: ?[AP]M)?)", ns)
nightly_time = m.group(1) if m else "night"
steps = []
for h in re.finditer(r"^## (\d+[a-z]?)\. (.+)$", ns, re.M):
    num, title = h.group(1), h.group(2)
    memos = re.findall(r"memos? ([\d ,and]+)", title)
    memo_ids = sorted(set(re.findall(r"\d{2,4}", " ".join(memos))), key=int)
    monthly = "monthly" in title.lower()
    t = re.sub(r"\s*\((added|memos?|memo)[^)]*\)", "", title)
    t = re.sub(r",? monthly", "", t)
    t = clean(t)
    if "→" in t:
        src, dst = (t.split("→") + [""])[:2]
    else:
        mm = re.match(r"(.+?:.+?) to (\S+/?)$", t)  # "Meetings: <tool> to meetings/"
        src, dst = (mm.group(1), mm.group(2)) if mm else (t, "")
    lines = body_after(ns, h.start())
    mapline = next((l[4:].strip() for l in lines if l.startswith("Map:")), "")
    summary = first_sentence(mapline or first_para(lines))
    steps.append(dict(num=num, title=src.strip(), dest=dst.strip(), summary=summary, memos=memo_ids, monthly=monthly))

# ---------- jobs table ----------
sa = read(VAULT / "scripts/second-account.md")
jobs = []
sec = re.search(r"## What runs where\n(.*?)(\n## |\Z)", sa, re.S)
if sec:
    for row in sec.group(1).split("\n"):
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0] not in ("Job",) and not set(cells[0]) <= set("-: "):
            jobs.append(dict(job=clean(cells[0]), account=clean(cells[1]), where=clean(cells[2]), how=clean(cells[3])))


def job_sort(j):
    m = re.search(r"(\d{1,2}):(\d{2})(?: ?([AP]M))?", j["job"])
    if m:
        h = int(m.group(1))
        if m.group(3):
            h = h % 12 + (12 if m.group(3) == "PM" else 0)
        return (0, h * 60 + int(m.group(2)))
    if "after" in j["job"].lower():
        return (0, 4 * 60)
    return (1, 0)


jobs.sort(key=job_sort)

# ---------- daily review ----------
dr = read(VAULT / "scripts/daily-review.md")
m = re.search(r"arrives ((?:each weekday|Monday to Friday) at [^.,]+)[.,]", dr)
dr_when = clean(m.group(1)) if m else ""
dr_steps = [first_sentence(x) for x in re.findall(r"^\d+\. (.+)$", dr, re.M)]

# ---------- agents ----------
# main and second share one charter. The tool sections ("### Mail: read, draft,
# never send") and the section "## Ask <owner>" are shared rules; each agent has
# a role section "## <name>" (or "### <name>"). An agent is on the map only when
# its role section exists.
team = read(TEAM_CHARTER)
if not team.strip():
    sys.exit(f"build.py: cannot read the team charter {TEAM_CHARTER}. "
             "Agents main and second are drawn from its role sections. Nothing was written.")


def role_section(name):
    """Body of the heading '## <name>' or '### <name>', or '' when the agent has no role section."""
    m = re.search(r"^###? " + re.escape(name) + r"\n(.*?)(?=\n###? |\Z)", team, re.S | re.M)
    return m.group(1) if m else ""


intro = team.split("\n## ", 1)[0].split("\n")[1:]
shared_role = " ".join(first_sentence(l) for l in intro if l.strip().startswith(("You do", "You are"))) or ""
shared_tools = []
for h in re.finditer(r"^###? ([A-Z][\w ]+): (.+)$", team, re.M):
    if h.group(1).startswith("Rules from"):
        continue
    shared_tools.append((h.group(1), clean(h.group(2))))
shared_ask = []
a = re.search(r"^## Ask [^\n]*\n(.*?)(\n## |\n---|\Z)", team, re.S | re.M)
if a:
    shared_ask = [first_sentence(x) for x in re.findall(r"^- (.+)$", a.group(1), re.M)]

agents = []
for name in ("main", "second"):
    if not role_section(name).strip():
        print(f"build.py: no '### {name}' role section in {TEAM_CHARTER}; Agent {name} left off the map", file=sys.stderr)
        continue
    runs = next((j for j in jobs if j["job"].lower() == f"agent {name}"), None)
    agents.append(dict(name=f"Agent {name}", role=shared_role, tools=list(shared_tools), ask=list(shared_ask),
                       runs=f"{runs['where']}; {runs['account']} account" if runs else "",
                       src=f"local/charters/team.md of the Memo app, role section of {name} (on the Mac)"))
ca = read(VAULT / "scripts/cloud-agent.md")
# The cloud agent is optional: it is on the map only when the jobs table has a row for it.
if ca and any("cloud agent" in j["job"].lower() for j in jobs):
    m = re.search(r"^> (.+)$", ca, re.M)
    rules = [first_sentence(x) for x in re.findall(r"^- (Never .+)$", ca, re.M)][:2]
    agents.append(dict(name="Hourly cloud agent", role=first_sentence(m.group(1)) if m else "",
                       tools=[], ask=rules, runs="Claude Code on the web, each hour",
                       src=(GH or "") + "scripts/cloud-agent.md"))

# ---------- vault folders ----------
cm = read(VAULT / "CLAUDE.md")
folders = []
blk = re.search(r"```\n[^\n]*/\n(.*?)```", cm, re.S)
if blk:
    cur = None
    for line in blk.group(1).split("\n"):
        mm = re.match(r"\s{2,4}(\S+/?)\s+(?:← )?(\S.*)", line)
        if mm and not mm.group(1).startswith((".secrets", "inbox")):
            cur = dict(name=mm.group(1), desc=mm.group(2).strip())
            folders.append(cur)
        elif mm:
            cur = None
        elif cur and line.strip() and not re.match(r"\s{2,4}\S+/?\s*$", line):
            cur["desc"] += " " + line.strip()
for f in folders:
    f["desc"] = first_sentence(f["desc"])

# ---------- lessons and actions ----------
lessons = [(n, first_sentence(t)) for n, t in re.findall(r"^(\d+)\. (.+)$", read(VAULT / "scripts/lessons.md"), re.M)]
cfg = read(VAULT / "scripts/system-map/config.md")
def cfg_section(title):
    m = re.search(r"^## " + re.escape(title) + r"\n(.*?)(\n## |\Z)", cfg, re.S | re.M)
    return re.findall(r"^- \*\*(.+?)\*\*: (.+)$", m.group(1), re.M) if m else []
actions = cfg_section("What your actions mean")
for name, role in cfg_section("Agents"):
    for a in agents:
        if a["name"].lower() == clean(name).lower():
            a["role"] = clean(role)

# ---------- render ----------
built = datetime.datetime.now().strftime("%A %B %-d, %Y at %-I:%M %p")
P = []
P.append(f"""<title>Memo System Map</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@500&display=swap">
<style>
/* Layout: one reading column; each section is a band; timeline and steps are vertical rails. */
:root {{
  --bg: #F3F5F7; --surface: #FFFFFF; --ink: #17202B; --muted: #566273; --line: #D9DEE5;
  --accent: #0E6E6A; --accent-soft: #DDEFEE; --you: #9A4A0B; --you-soft: #FBEBDD;
  --display: "Bricolage Grotesque", "Avenir Next", system-ui, sans-serif;
  --body: "Source Sans 3", "Segoe UI", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, Menlo, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg: #11161D; --surface: #18202A; --ink: #E7ECF2; --muted: #9AA7B6; --line: #2A3542;
  --accent: #5CC8C0; --accent-soft: #163634; --you: #F2A66A; --you-soft: #3A2616; color-scheme: dark; }} }}
:root[data-theme="dark"] {{
  --bg: #11161D; --surface: #18202A; --ink: #E7ECF2; --muted: #9AA7B6; --line: #2A3542;
  --accent: #5CC8C0; --accent-soft: #163634; --you: #F2A66A; --you-soft: #3A2616; color-scheme: dark; }}
body {{ background: var(--bg); color: var(--ink); font: 17px/1.55 var(--body); }}
.wrap {{ max-width: 860px; margin: 0 auto; padding-block: 32px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: grid; gap: 44px; }}
h1, h2, h3 {{ font-family: var(--display); text-wrap: balance; margin: 0; line-height: 1.15; }}
h1 {{ font-size: clamp(2rem, 6vw, 2.9rem); }}
h2 {{ font-size: 1.5rem; }}
h3 {{ font-size: 1.1rem; }}
p {{ margin: 0; }}
/* Full sentences can be long and carry paths or links; let them wrap anywhere rather than overflow a card or cell. */
p, li, td {{ overflow-wrap: anywhere; }}
.lede {{ color: var(--muted); max-width: 62ch; }}
section {{ display: grid; gap: 16px; }}
.label {{ font: 500 .74rem/1 var(--mono); letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }}
.card {{ background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 16px; display: grid; gap: 6px; align-content: start; min-width: 0; }}
.card.you {{ background: var(--you-soft); border-color: transparent; }}
.card.you h3 {{ color: var(--you); }}
.rail {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 0; border-left: 2px solid var(--line); margin-left: 8px; }}
.rail li {{ position: relative; padding: 0 0 18px 22px; display: grid; gap: 4px; min-width: 0; }}
.rail li::before {{ content: ""; position: absolute; left: -7px; top: .45em; width: 12px; height: 12px; border-radius: 50%; background: var(--accent); }}
.when {{ font: 500 .85rem/1.3 var(--mono); color: var(--accent); }}
.meta {{ color: var(--muted); font-size: .92rem; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.chip {{ font: 500 .74rem/1 var(--mono); padding: 5px 8px; border-radius: 999px; background: var(--accent-soft); color: var(--ink); }}
.chip.month {{ background: var(--you-soft); }}
.steps {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; counter-reset: none; }}
.steps li {{ display: grid; grid-template-columns: 3.2rem 1fr; gap: 12px; align-items: start; background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; }}
.steps .n {{ font: 600 1.1rem/1.4 var(--display); color: var(--accent); font-variant-numeric: tabular-nums; }}
.steps .body {{ display: grid; gap: 4px; min-width: 0; }}
.arrow {{ color: var(--muted); font-family: var(--mono); font-size: .85rem; }}
.agents {{ display: grid; gap: 12px; }}
.agent ul {{ margin: 0; padding-left: 1.1em; }}
table {{ border-collapse: collapse; width: 100%; }}
.tablewrap {{ overflow-x: auto; }}
td {{ padding: 8px 10px; border-top: 1px solid var(--line); vertical-align: top; }}
td:first-child {{ font-family: var(--mono); font-size: .88rem; white-space: nowrap; color: var(--accent); }}
details {{ background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 12px 16px; }}
summary {{ cursor: pointer; font-weight: 600; }}
summary:focus-visible, a:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
details ol {{ margin: 12px 0 0; padding-left: 1.6em; display: grid; gap: 6px; }}
a {{ color: var(--accent); }}
footer {{ color: var(--muted); font-size: .88rem; display: grid; gap: 6px; }}
footer ul {{ margin: 0; padding-left: 1.1em; }}
</style>
<div class="wrap">
<header style="display:grid;gap:10px">
  <p class="label">Memo and the vault</p>
  <h1>How your system works</h1>
  <p class="lede">Built {esc(built)} from the files the agents actually follow. When a charter or playbook changes, this page changes with it the next night.</p>
</header>""")

if actions:
    P.append('<section aria-labelledby="h-you"><h2 id="h-you">What your actions mean</h2><div class="cards">')
    for a, meaning in actions:
        P.append(f'<div class="card you"><h3>{esc(clean(a))}</h3><p>{esc(clean(meaning))}</p></div>')
    P.append("</div></section>")

P.append('<section aria-labelledby="h-when"><h2 id="h-when">When things run</h2><ol class="rail">')
for j in jobs:
    tm = re.search(r"\d{1,2}:\d{2}(?: ?[AP]M)?[^,|]*", j["job"])
    when = tm.group(0) if tm else ("hourly" if "hourly" in j["job"].lower() else ("after the sync" if "after" in j["job"].lower() else "when you send work"))
    name = re.sub(r",?\s*(weekdays )?\d{1,2}:\d{2}( ?[AP]M)?", "", j["job"]).strip(" ,")
    name = re.sub(r",? after the nightly sync", "", name)
    P.append(f'<li><span class="when">{esc(when)}</span><h3>{esc(name)}</h3><p class="meta">{esc(j["where"])}. Started by: {esc(j["how"])}</p></li>')
P.append("</ol></section>")

P.append(f'<section aria-labelledby="h-sync"><h2 id="h-sync">The nightly sync, in order</h2><p class="lede">Runs at {esc(nightly_time)}. Each step reads what the one before it wrote.</p><ol class="steps">')
for s in steps:
    chips = "".join(f'<span class="chip">memo {esc(m)}</span>' for m in s["memos"])
    if s["monthly"]:
        chips = '<span class="chip month">monthly</span>' + chips
    dest = f'<span class="arrow">into {esc(s["dest"])}</span>' if s["dest"] else ""
    P.append(f'<li><span class="n" aria-hidden="true">{esc(s["num"])}</span><div class="body"><h3><span class="label" style="text-transform:none;letter-spacing:0">Step {esc(s["num"])}:</span> {esc(s["title"])}</h3>{dest}<p class="meta">{esc(s["summary"])}</p>{f"<div class=chips>{chips}</div>" if chips else ""}</div></li>')
P.append("</ol></section>")

if dr_steps:
    P.append(f'<section aria-labelledby="h-dr"><h2 id="h-dr">The daily review</h2><p class="lede">A memo that arrives {esc(dr_when)}.</p><ol class="rail">')
    for i, s in enumerate(dr_steps):
        P.append(f'<li><p>{esc(s)}</p></li>')
    P.append("</ol></section>")

P.append('<section aria-labelledby="h-agents"><h2 id="h-agents">Who does the work</h2><div class="agents">')
for a in agents:
    tools = "".join(f'<span class="chip" title="{esc(r)}">{esc(t)}</span>' for t, r in a["tools"])
    ask = "".join(f"<li>{esc(x)}</li>" for x in a["ask"])
    ask_label = "Asks you before" if a["tools"] else "Never does"
    P.append(f'<div class="card agent"><h3>{esc(a["name"])}</h3><p class="meta">{esc(a["runs"])}</p><p>{esc(a["role"])}</p>'
             + (f'<p class="label">Tools</p><div class="chips">{tools}</div>' if tools else "")
             + (f'<p class="label">{ask_label}</p><ul>{ask}</ul>' if ask else "") + "</div>")
P.append("</div></section>")

P.append('<section aria-labelledby="h-vault"><h2 id="h-vault">Where knowledge lives</h2><p class="lede">Folders in the vault. Agents read these before they write to you.</p><div class="tablewrap"><table>')
for f in folders:
    P.append(f'<tr><td>{esc(f["name"])}</td><td>{esc(f["desc"])}</td></tr>')
P.append("</table></div></section>")

P.append(f'<section aria-labelledby="h-rules"><h2 id="h-rules">Rules every agent follows</h2><details><summary>{len(lessons)} shared rules from your replies</summary><ol>')
for n, t in lessons:
    P.append(f'<li value="{esc(n)}">{esc(t)}</li>')
P.append("</ol></details></section>")

srcs = ["CLAUDE.md", "scripts/nightly-sync.md", "scripts/daily-review.md", "scripts/second-account.md",
        "scripts/cloud-agent.md", "scripts/lessons.md", "scripts/system-map/config.md"]
P.append('<footer><p>Built from:</p><ul>')
for s in srcs:
    P.append(f'<li><a href="{GH}{s}">{esc(s)}</a></li>' if GH else f'<li>{esc(s)}</li>')
P.append('<li>The team charter of main and second, on the Mac in local/charters/team.md of the Memo app: '
         'its tool sections, its ask-first rules, and the role section of each agent</li></ul>'
         '<p>To change what an action means, edit scripts/system-map/config.md. Everything else comes from the files above.</p></footer></div>')

OUT.write_text("\n".join(P) + "\n")
print(f"wrote {OUT} | steps {len(steps)} | jobs {len(jobs)} | agents {len(agents)} | folders {len(folders)} | lessons {len(lessons)} | actions {len(actions)}")
