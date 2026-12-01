"""Content coverage report: topics, sections, cards, questions and diagrams per subject.
Reads src/content/**/*.json directly (stdlib only, no build needed) so it is fast enough for the
SessionStart hook.

  python3 syllabus.py            short table, one line per subject
  python3 syllabus.py --topics   one line per topic as well
  python3 syllabus.py --md       the Markdown tables for docs-dev/SYLLABUS.md
  python3 syllabus.py --write    replace the generated block in docs-dev/SYLLABUS.md (between the markers)

"Diagrams" says whether a topic has style B figures: its name is registered with DSEC['...']=, add('...', ...) or S('...', ...)
in a labs84*/85*/86* file. (Exact figure counts need the built page: window.__T.DSEC in hub_test.html.)
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, 'content')
SUBJECTS = ['Air Law', 'Aircraft General Knowledge', 'Flight Performance and Planning',
            'Human Performance and Limitations', 'Meteorology', 'Navigation', 'Operational Procedures',
            'Principles of Flight', 'Communications']


def subjects():
    """Subject names from data.js when readable, else the fallback list above."""
    try:
        s = open(os.path.join(HERE, 'data.js'), encoding='utf-8').read()
        m = re.search(r'SUBJECTS\s*=\s*(\[.*?\])', s, re.S)
        if m:
            v = json.loads(m.group(1).replace("'", '"'))
            if len(v) == 9: return v
    except Exception:
        pass
    return SUBJECTS


def figures():
    """{topic name: 1} for every topic that has style B figures registered."""
    n = {}
    for f in glob.glob(os.path.join(HERE, 'labs8[4-9]*.js')):
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r"""(?:\b(?:add|S)\(\s*|DSEC\[\s*)(?:'([^']+)'|"([^"]+)")""", s):
            n[m.group(1) or m.group(2)] = 1
    return n


def load():
    ts = []
    for f in sorted(glob.glob(os.path.join(CONTENT, '*', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        ts.append(d)
    return ts


def report():
    names, figs, ts = subjects(), figures(), load()
    rows = []
    for i, name in enumerate(names):
        tt = [t for t in ts if t['s'] == i]
        rows.append(dict(
            s=i, name=name, topics=len(tt), notes=sum(1 for t in tt if 'num' in t),
            sections=sum(len(t['sections']) for t in tt), cards=sum(len(t['cards']) for t in tt),
            quiz=sum(len(t['quiz']) for t in tt), figs=sum(figs.get(t['topic'], 0) for t in tt),
            tlist=[dict(topic=t['topic'], num=t.get('num'), src='note %02d' % t['num'] if 'num' in t else 'CAA guidance',
                        sections=len(t['sections']), cards=len(t['cards']), quiz=len(t['quiz']),
                        figs=figs.get(t['topic'], 0)) for t in sorted(tt, key=lambda t: t['order'])]))
    return rows


def short(rows):
    out = ['%-36s %6s %5s %5s %5s %5s' % ('Subject', 'topics', 'secs', 'cards', 'MCQs', 'diag')]
    for r in rows:
        out.append('%d %-34s %3d/%-2d %5d %5d %5d %5d' % (r['s'] + 1, r['name'], r['notes'], r['topics'],
                                                          r['sections'], r['cards'], r['quiz'], r['figs']))
    tot = {k: sum(r[k] for r in rows) for k in ['topics', 'notes', 'sections', 'cards', 'quiz', 'figs']}
    out.append('  %-34s %3d/%-2d %5d %5d %5d %5d' % ('Total', tot['notes'], tot['topics'], tot['sections'],
                                                    tot['cards'], tot['quiz'], tot['figs']))
    out.append('(topics = from Harry\'s notes / all; diag = topics with diagrams)')
    return out


def md(rows):
    out = ['| # | Subject | Topics (from notes / all) | Sections | Cards | MCQs | Topics with diagrams |', '|---|---|---|---|---|---|---|']
    for r in rows:
        out.append('| %d | %s | %d / %d | %d | %d | %d | %d |' % (r['s'] + 1, r['name'], r['notes'], r['topics'],
                                                                  r['sections'], r['cards'], r['quiz'], r['figs']))
    tot = {k: sum(r[k] for r in rows) for k in ['topics', 'notes', 'sections', 'cards', 'quiz', 'figs']}
    out.append('| | **Total** | **%d / %d** | **%d** | **%d** | **%d** | **%d** |' % (
        tot['notes'], tot['topics'], tot['sections'], tot['cards'], tot['quiz'], tot['figs']))
    for r in rows:
        out += ['', '### %d. %s' % (r['s'] + 1, r['name']), '',
                '| Topic | Source | Sections | Cards | MCQs | Diagrams |', '|---|---|---|---|---|---|']
        for t in r['tlist']:
            out.append('| %s | %s | %d | %d | %d | %s |' % (t['topic'], t['src'], t['sections'], t['cards'],
                                                            t['quiz'], 'yes' if t['figs'] else '**no**'))
    return out


START, END = '<!-- syllabus.py --md: start -->', '<!-- syllabus.py --md: end -->'


def write(rows):
    p = os.path.join(HERE, '..', 'docs-dev', 'SYLLABUS.md')
    s = open(p, encoding='utf-8').read()
    a, b = s.index(START) + len(START), s.index(END)
    open(p, 'w', encoding='utf-8').write(s[:a] + '\n' + '\n'.join(md(rows)) + '\n' + s[b:])
    print('updated', os.path.normpath(p))


if __name__ == '__main__':
    rows = report()
    if '--write' in sys.argv:
        write(rows)
    elif '--md' in sys.argv:
        print('\n'.join(md(rows)))
    else:
        print('\n'.join(short(rows)))
        if '--topics' in sys.argv:
            for r in rows:
                for t in r['tlist']:
                    print('  %d %-55s %-12s %3d %4d %4d %3d' % (r['s'] + 1, t['topic'][:55], t['src'], t['sections'],
                                                               t['cards'], t['quiz'], t['figs']))
