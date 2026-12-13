# Builds index.html from src/index.base.html:
# links model terms (and the page's own roles, layers and specs) and adds tooltips.
#   python scripts/link_terms.py
# Inputs:  src/index.base.html      the page exported from the doc, without links
#          src/mrfps-site-data.js   the term registry of https://giladkeinan.github.io/mrfps-site/
# Outputs: index.html, assets/terms.js
import json, re, html, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://giladkeinan.github.io/mrfps-site/'

base = open(os.path.join(ROOT, 'src', 'index.base.html'), encoding='utf-8').read()
raw = open(os.path.join(ROOT, 'src', 'mrfps-site-data.js'), encoding='utf-8').read()
reg = json.loads(raw[raw.find('=') + 1:].rstrip().rstrip(';'))

# Bare, very common words are not linked (they appear in almost every row).
# Compound terms that contain them still are, e.g. "כרטיס משימה", "פער מוכנות".
SKIP = set('''
משימה משימות דרישה דרישות החלטה החלטות Decision ראיה ראייה ראיות כרטיס כרטיסים כרטיסי הכרטיסים
שכבה שכבות יכולת יכולות פער פערים GAP אימות האימות Verification סוכן סוכנים הסוכנים מנוע מנועים המנועים
רכיב רכיבים הרכיבים טענה טענות הנחה הנחות לקח לקחים הלקח הלקחים תרחיש תרחישים אותות סיכון סיכונים Risk
חלופה חלופות המלצה המלצות התערבות התערבויות מחסום מחסומים מופע מופעים יעד סף ספים תלות תלויות התלויות
אמינות עדכניות Reliability E I U CON EW Neo4j Cypher AuraDB Drift Grounding Inference Unknown UNKNOWN
מרכז קליטה Template Library תבנית תבניות השערה השערות סתירה סתירות אות חלש ACH Red Team אתגור
עקיבות התיישנות מתיישנת אמינות Capability Objective
'''.split())

# Local targets inside this page: (heading text starts with, aliases)
ROLES = [
    ('נותן חסות בהנהלה', ['נותן החסות בהנהלה', 'נותן חסות בהנהלה', 'נותן החסות', 'נותן חסות']),
    ('בעל המשימה', ['בעל המשימה', 'בעלי המשימות', 'Single Accountable Owner']),
    ('הגורם המוסמך', ['הגורם המוסמך']),
    ('בעל התחום', ['בעל התחום']),
    ('מומחה מקצועי', ['המומחה המקצועי', 'מומחה מקצועי', 'מומחה']),
    ('ממונה מוכנות', ['ממונה המוכנות', 'ממונה מוכנות']),
    ('בודק ראיות', ['בודק הראיות', 'בודק ראיות']),
    ('בעלי ראיות ואחראי ראיות', ['אחראי הראיות', 'אחראי ראיות', 'בעלי הראיות', 'בעלי ראיות']),
    ('מוביל MRFPS', ['מוביל MRFPS']),
    ('צוות ההפעלה', ['צוות ההפעלה']),
    ('מנהל המוכנות ובעל ההתרעה', ['מנהל המוכנות', 'בעל ההתרעה']),
    ('מאתגר בלתי תלוי וצוות אדום', ['המאתגר הבלתי תלוי', 'מאתגר בלתי תלוי', 'הצוות האדום', 'צוות אדום', 'צוות Red Team']),
    ('בעל הפעולה', ['בעל הפעולה', 'Action Owner']),
    ('סמכות אימות בלתי תלויה', ['סמכות האימות הבלתי תלויה', 'סמכות אימות בלתי תלויה', 'סמכות האימות', 'סמכות אימות', 'Verification Authority']),
    ('מוביל התחקיר וצוות התחקיר', ['מוביל התחקיר', 'צוות התחקיר']),
    ('נמען כרטיס שאלה', ['נמען כרטיס השאלה', 'נמען כרטיס שאלה']),
    ('מומחה ארגון', ['מומחה הארגון', 'מומחה ארגון']),
    ('ועדת פרטיות עם נציגות עובדים', ['ועדת הפרטיות', 'ועדת פרטיות']),
    ('ועדת AI Governance ואחראי בכיר', ['ועדת AI Governance', 'AI Governance', 'האחראי הבכיר', 'אחראי בכיר']),
    ('מנהל AI ומידע', ['מנהל AI ומידע']),
    ('מנחה, בקר איכות והדרג המאשר', ['בקר האיכות', 'בקר איכות', 'הדרג המאשר']),
    ('מוביל הפיילוט', ['מוביל הפיילוט']),
]
SPECS = [
    ('מפרט ממשק האישור', ['מפרט ממשק האישור', 'ממשק האישור', 'ממשק אישור מומחה']),
    ('מפרט מסך ההחלטה', ['מפרט מסך ההחלטה', 'מסך ההחלטה']),
    ('מטריצת RACI', ['מטריצת ה-RACI', 'מטריצת RACI']),
]


def text(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def clip(s, n=330):
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'


# Headings of the page, with the first paragraph after each one
heads = []
for m in re.finditer(r'<h([234]) id="([^"]+)">(.*?)</h\1>', base):
    after = base[m.end():m.end() + 4000]
    p = re.search(r'<p>(.*?)</p>', after, re.S)
    nxt = re.search(r'<h[234] ', after)
    first = text(p.group(1)) if p and (not nxt or p.start() < nxt.start()) else ''
    heads.append((m.group(2), text(m.group(3)), first))


def find_head(prefix):
    for hid, t, first in heads:
        if t.startswith(prefix):
            return hid, t, first
    sys.exit('heading not found: ' + prefix)


entries = {}   # key -> {n,k,s,u,ext}
aliases = []   # (alias, key)

for name, al in ROLES:
    hid, t, first = find_head(name)
    first = re.sub(r'^הגדרה:\s*', '', first)
    key = 'r-' + hid
    entries[key] = {'n': t, 'k': 'בעל תפקיד', 's': clip(first), 'u': '#' + hid, 'x': 0}
    aliases += [(a, key) for a in al]

for name, al in SPECS:
    hid, t, first = find_head(name)
    key = 's-' + hid
    entries[key] = {'n': t, 'k': 'פרק במסמך', 's': clip(first), 'u': '#' + hid, 'x': 0}
    aliases += [(a, key) for a in al]

# Layers 1-9: link "שכבה N" to this page's section for that layer
layer_key = {}
for n in range(1, 10):
    for hid, t, first in heads:
        if re.match(r'שכבה %d\b' % n, t) and not re.match(r'שכבות', t):
            key = 'l-%d' % n
            entries[key] = {'n': t, 'k': 'שכבה', 's': clip(first or t), 'u': '#' + hid, 'x': 0}
            layer_key[n] = key
            break

for cid, c in reg['c'].items():
    key = 'c-' + cid
    entries[key] = {'n': c['n'], 'k': c['k'], 's': c.get('s', ''), 'u': SITE + c['u'], 'x': 1}
    for a in reg['terms'].get(cid, []):
        if a in SKIP or len(a) < 3:
            continue
        aliases.append((a, key))

# Phrases this page uses that the registry lists under another wording
EXTRA = {
    'תבנית משימה': 'template', 'תבנית המשימה': 'template', 'תבניות משימה': 'template', 'תבניות המשימה': 'template',
    'ממצאי AI': 'finding', 'ממצאי ה-AI': 'finding',
    'כרטיס בקשת ראיות': 'evidence-request', 'כרטיס בקשת הראיות': 'evidence-request',
}
for a, cid in EXTRA.items():
    aliases.append((a, 'c-' + cid))

# "רכיב 5" and the like -> the concept "רכיב" on the model site
COMP = 'c-component'

# One alias -> one key; the local page wins over the registry for the same words
seen = {}
for a, k in aliases:
    if a not in seen or (seen[a].startswith('c-') and not k.startswith('c-')):
        seen[a] = k
alias_list = sorted(seen.items(), key=lambda x: -len(x[0]))

HEB = 'א-ת'
PFX = '(?:[והבלמכש]{1,2})?'


def alias_re(a):
    e = re.escape(a)
    if re.match(r'[A-Za-z]', a):
        return r'(?<![A-Za-z0-9])' + e + r'(?![A-Za-z0-9])'
    return r'(?<![' + HEB + r'A-Za-z])' + PFX + e + r'(?![' + HEB + r'])'


big = re.compile('|'.join('(?:' + alias_re(a) + ')' for a, _ in alias_list))
layer_re = re.compile(r'(?<![' + HEB + r'])' + PFX + r'שכבה (\d)(?![\d–-])')
comp_re = re.compile(r'(?<![' + HEB + r'])' + PFX + r'רכיב(?:ים)? (\d{1,2})(?!\d)')

used_keys = set()
count = [0]


def link(key, label):
    used_keys.add(key)
    count[0] += 1
    e = entries[key]
    cls = 'term' + (' ext' if e['x'] else '')
    return '<a class="%s" href="%s" data-c="%s">%s</a>' % (cls, html.escape(e['u']), key, label)


# Resolve alias from a match that may carry a prefix letter
def resolve(a):
    if a in seen:
        return seen[a]
    for x, k in alias_list:
        if a.endswith(x):
            return k
    return None


def link_text2(t, done):
    spans = []
    for m in layer_re.finditer(t):
        n = int(m.group(1))
        if n in layer_key:
            spans.append((m.start(), m.end(), layer_key[n]))
    for m in comp_re.finditer(t):
        spans.append((m.start(), m.end(), COMP))
    for m in big.finditer(t):
        k = resolve(m.group(0))
        if k:
            spans.append((m.start(), m.end(), k))
    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    out, pos = [], 0
    for s, e, k in spans:
        if s < pos or k in done:
            continue
        done.add(k)
        out.append(t[pos:s])
        out.append(link(k, t[s:e]))
        pos = e
    out.append(t[pos:])
    return ''.join(out)


# Walk the body of <main>: link text inside p / li / td / th blocks, not in headings or links.
mstart = base.index('<main>')
mend = base.index('</main>')
body = base[mstart:mend]
tok = re.split(r'(<[^>]+>)', body)
out = []
stack_skip = 0      # inside h1-h4 or a
done = set()        # keys already linked in the current block
BLOCK = re.compile(r'<(p|li|td|th)\b')
for t in tok:
    if t.startswith('<'):
        tag = re.match(r'</?([a-z0-9]+)', t)
        name = tag.group(1) if tag else ''
        if name in ('h1', 'h2', 'h3', 'h4', 'a'):
            stack_skip += -1 if t.startswith('</') else 1
        if BLOCK.match(t):
            done = set()
        out.append(t)
    elif t and not stack_skip:
        # text nodes are escaped HTML; work on them as-is (aliases contain no & < >)
        out.append(link_text2(t, done))
    else:
        out.append(t)
body2 = ''.join(out)

page = base[:mstart] + body2 + base[mend:]

CSS = '''
a.term{color:inherit;text-decoration:none;border-bottom:1.5px dotted var(--accent)}
a.term:hover,a.term:focus{background:#e8effa;border-bottom-style:solid}
a.term.ext{border-bottom-color:#0f7b6c}
#tip{position:fixed;z-index:30;max-width:380px;background:#16233b;color:#fff;font-size:13.5px;line-height:1.5;
  padding:10px 12px;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.25);pointer-events:none}
#tip b{display:block;font-size:14.5px;margin-bottom:3px}
#tip small{display:block;color:#b9c4d8;margin-top:5px}
.kind{display:inline-block;font-size:11.5px;font-weight:700;color:#fff;border-radius:10px;padding:1px 8px;
  background:#1f4e9a;white-space:nowrap;margin-inline-end:6px}
.legend{font-size:14px;color:var(--muted);margin:0 0 20px}
.legend a.term{pointer-events:none}
'''
LEGEND = ('<p class="legend">מושגים מסומנים בקו מנוקד. ריחוף מציג את ההגדרה, ולחיצה מובילה אליה: '
          '<a class="term" href="#">בכחול</a> לפרק או לבעל התפקיד במסמך הזה, '
          '<a class="term ext" href="#">בירוק</a> להגדרה ב<a href="' + SITE + 'concepts.html">מפתח המושגים של MRFPS</a>.</p>')

page = page.replace('</style>', CSS + '</style>', 1)
page = page.replace('<a class="dl"', LEGEND + '\n<a class="dl"', 1)
page = page.replace('</body>', '<div id="tip" hidden></div>\n<script src="assets/terms.js"></script>\n'
                    '<script src="assets/tips.js"></script>\n</body>', 1)

data = {k: entries[k] for k in sorted(used_keys)}
open(os.path.join(ROOT, 'assets', 'terms.js'), 'w', encoding='utf-8').write(
    'window.HA_TERMS=' + json.dumps(data, ensure_ascii=False) + ';\n')
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('links:', count[0], 'distinct terms:', len(used_keys),
      'local:', sum(1 for k in used_keys if not k.startswith('c-')))
