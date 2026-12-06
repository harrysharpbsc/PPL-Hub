"""Study content: one JSON file per topic in src/content/<NN-subject>/<seq>-<slug>.json.

load()       -> topics sorted by seq (seq = position in NOTES, so n.id and progress stay stable)
check(ts)    -> schema problems (always fatal)
lint(ts)     -> (errors, warnings), each a list of (code, where, message)
to_js(ts)    -> the NOTES / SUM / MN block build.py inserts at /*DATA*/
gate()       -> what build.py runs: schema + lint, fails on any error not in lint_baseline.json

Shape of a topic file (see content/schema.md):
  seq, id, s, topic, [num], order, conf, status, summary, [src], [note], sections, sum, cards, quiz
  section = [heading, [bullets], sid]
  card = {id, q, a, [m], [ref]}   quiz = {id, q, o:[4 options, correct one usually first], a, why, [ref]}
  ref  = {sec: heading prefix in this topic, [rule]: "SERA.3210", [p]: "p.46"}
Progress is keyed on topicId/itemId (stable ids, Dec 2026). Ids are frozen: never edit or reuse one.
  H(text)          -> 6-char base-36 hash (FNV-1a 32-bit over UTF-8, low-order 6 digits); same in hub.html
  assign_ids()     -> fill missing ids (python3 content.py --assign-ids), recording them in ids_lock.json
"""
import json, os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('PPL_CONTENT') or os.path.join(HERE, 'content')  # override for tests

TOPIC_KEYS = {'seq': int, 'id': str, 's': int, 'topic': str, 'num': int, 'order': int, 'conf': str, 'status': str,
              'summary': str, 'src': list, 'note': dict, 'sections': list, 'sum': dict, 'cards': list, 'quiz': list}
REQUIRED = ['seq', 'id', 's', 'topic', 'order', 'conf', 'status', 'summary', 'sections', 'sum', 'cards', 'quiz']
LONG_RATIO = 1.3        # correct option this much longer than the average wrong one gives the answer away
SUBJECT_LONGEST = 0.35  # at most this share of a subject's questions may have the correct option longest
SUBJECT_LONGEST_MIN = 0.15  # below this, 'never pick the longest' becomes the trick (chance is 25%)
CARD_MAX = 160          # longer card answers are rarely one fact
TOPIC_ID = re.compile(r'^[a-z0-9][a-z0-9-]{1,47}$')
ITEM_ID = {'c': re.compile(r'^c[0-9a-z]{6}$'), 'q': re.compile(r'^q[0-9a-z]{6}$'), 's': re.compile(r'^s[0-9a-z]{6}$'),
           'l': re.compile(r'^l[0-9a-z]{6}$')}
KEY_ORDER = ['seq', 'id', 's', 'topic', 'num', 'order', 'conf', 'status', 'summary', 'src', 'note', 'sections', 'sum',
             'cards', 'quiz']


# ---------- stable ids ----------
def H(text):
    """FNV-1a 32-bit over the UTF-8 bytes, then the low-order 6 base-36 digits (H mod 36**6), zero-padded.
    hub.html has the same function (idH); tests/t_ids.py checks both agree on every old key."""
    h = 0x811c9dc5
    for b in text.encode('utf-8'):
        h ^= b
        h = (h * 0x01000193) & 0xffffffff
    v, d = h % 36 ** 6, ''
    for _ in range(6):
        v, r = divmod(v, 36)
        d = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + d
    return d


def _jload(name, default):
    f = os.path.join(ROOT, name)
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else default


def _jsave(name, v):
    open(os.path.join(ROOT, name), 'w', encoding='utf-8').write(json.dumps(v, ensure_ascii=False, indent=1) + '\n')


def lock():        return _jload('ids_lock.json', {'migrated': {}, 'added': []})
def retired():     return set(_jload('retired_ids.json', []))
def exceptions():  return _jload('id_exceptions.json', {})
def topic_map():   return _jload('topic_map.json', {})


def write_topic(t):
    tt = {k: v for k, v in t.items() if not k.startswith('_')}
    tt = {k: tt[k] for k in KEY_ORDER if k in tt}
    open(os.path.join(ROOT, t['_file']), 'w', encoding='utf-8').write(json.dumps(tt, ensure_ascii=False, indent=1) + '\n')


def _item_id(kind, old, used, exc):
    """kind c/q/s; old = the old progress key ('Topic|question' or 'Topic|sectionIndex').
    Collisions in a topic retry with old+'#1', '#2'... and are recorded in id_exceptions.json."""
    i, cand = 0, kind + H(old)
    while cand in used:
        i += 1; cand = kind + H(old + '#%d' % i)
    if i: exc[kind + '|' + old] = cand
    return cand


def assign_ids(ts=None, migrate=False):
    """Give every topic, section, card and MCQ without an id a frozen one.
    migrate=True (used once, Dec 2026) also writes topic_map.json and records every old key -> id in
    ids_lock.json 'migrated'. Later runs only append new ids to ids_lock.json 'added'."""
    ts = ts or load()
    L, ret, exc, tmap = lock(), retired(), exceptions(), topic_map()
    tids = {t.get('id') for t in ts} | {r for r in ret if '/' not in r}
    changed = 0
    for t in ts:
        dirty = False
        name = t['topic']
        if not t.get('id'):
            base = re.sub(r'^\d+-', '', os.path.splitext(os.path.basename(t['_file']))[0])
            if len(base) > 40: base = base[:41].rsplit('-', 1)[0]   # cut at a word boundary
            cand, i = base, 1
            while cand in tids: i += 1; cand = '%s-%d' % (base, i)
            t['id'] = cand; tids.add(cand); dirty = True
            if migrate: tmap[name] = cand; L['migrated']['t|' + name] = cand
            else: L['added'].append(cand)
        tid = t['id']
        used = {x.get('id') for x in t['cards'] + t['quiz'] if isinstance(x, dict)}
        used |= {s[2] for s in t['sections'] if len(s) > 2}
        used |= {r.split('/', 1)[1] for r in ret if r.startswith(tid + '/')}
        for i, sec in enumerate(t['sections']):
            if len(sec) < 3:
                sid = _item_id('s', '%s|%d' % (name, i), used, exc); used.add(sid); sec.append(sid); dirty = True
                (L['migrated'].__setitem__('s|%s|%d' % (name, i), tid + '/' + sid) if migrate else L['added'].append(tid + '/' + sid))
        for kind, items in (('c', t['cards']), ('q', t['quiz'])):
            for x in items:
                if not x.get('id'):
                    iid = _item_id(kind, name + '|' + x['q'], used, exc); used.add(iid)
                    x2 = {'id': iid}; x2.update(x); x.clear(); x.update(x2); dirty = True
                    (L['migrated'].__setitem__(kind + '|' + name + '|' + x['q'], tid + '/' + iid) if migrate
                     else L['added'].append(tid + '/' + iid))
        if dirty: write_topic(t); changed += 1
    for ls in load_lessons():   # lesson questions: 'l' + H(lessonId|question); locked as lesson/<lessonId>/<id>
        used = {x.get('id') for x in ls.get('quiz', [])} | {r.rsplit('/', 1)[1] for r in ret if r.startswith('lesson/%s/' % ls.get('id'))}
        dirty = False
        if ('lesson/' + ls.get('id', '')) not in L['added'] and ls.get('id'):
            L['added'].append('lesson/' + ls['id'])
        for x in ls.get('quiz', []):
            if not x.get('id'):
                iid = _item_id('l', ls['id'] + '|' + x['q'], used, exc); used.add(iid)
                x2 = {'id': iid}; x2.update(x); x.clear(); x.update(x2); dirty = True
                L['added'].append('lesson/%s/%s' % (ls['id'], iid))
        for sec in ls.get('sections', []):   # a check may be written as the question's index until ids exist
            if isinstance(sec, dict) and isinstance(sec.get('check'), int) and 0 <= sec['check'] < len(ls.get('quiz', [])):
                sec['check'] = ls['quiz'][sec['check']]['id']; dirty = True
        if dirty: write_lesson(ls); changed += 1
    _jsave('ids_lock.json', L); _jsave('id_exceptions.json', exc)
    if migrate: _jsave('topic_map.json', tmap)
    if not os.path.exists(os.path.join(ROOT, 'retired_ids.json')): _jsave('retired_ids.json', [])
    return changed


def check_ids(ts):
    """Id errors (never baselined): missing/malformed/duplicate ids, retired ids reused, the lock broken."""
    E = []
    ret, exc, L = retired(), exceptions(), lock()
    tids, have = {}, set()
    for t in ts:
        w = t.get('_file', '?'); tid = t.get('id', '')
        if not TOPIC_ID.match(tid): E.append(('id', w, 'topic id missing or malformed (run python3 content.py --assign-ids)')); continue
        if tid in tids: E.append(('id', w, 'topic id %s also used by %s' % (tid, tids[tid])))
        if tid in ret: E.append(('id', w, 'topic id %s is retired and must not be reused' % tid))
        tids[tid] = w; have.add(tid)
        seen = set()
        for kind, xs in (('s', [{'id': s[2] if len(s) > 2 else ''} for s in t['sections']]), ('c', t['cards']), ('q', t['quiz'])):
            for x in xs:
                iid = x.get('id', '')
                if not ITEM_ID[kind].match(iid): E.append(('id', w, '%s item without a valid id (run python3 content.py --assign-ids): %r' % (kind, x.get('q', iid)))); continue
                if iid in seen: E.append(('id', w, 'id %s used twice in this topic' % iid))
                if tid + '/' + iid in ret: E.append(('id', w, 'id %s/%s is retired and must not be reused' % (tid, iid)))
                seen.add(iid); have.add(tid + '/' + iid)
    lids = set()
    for ls in load_lessons():
        w = 'lessons/' + ls.get('_file', '?'); lid = ls.get('id', '')
        if not TOPIC_ID.match(lid): E.append(('id', w, 'lesson id missing or malformed')); continue
        if lid in lids: E.append(('id', w, 'lesson id %s used twice' % lid))
        if 'lesson/' + lid in ret: E.append(('id', w, 'lesson id %s is retired and must not be reused' % lid))
        lids.add(lid); have.add('lesson/' + lid); seen = set()
        for x in ls.get('quiz', []):
            iid = x.get('id', '')
            if not ITEM_ID['l'].match(iid): E.append(('id', w, 'lesson question without a valid id (run python3 content.py --assign-ids): %r' % x.get('q', iid)[:60])); continue
            if iid in seen: E.append(('id', w, 'id %s used twice in this lesson' % iid))
            if 'lesson/%s/%s' % (lid, iid) in ret: E.append(('id', w, 'id lesson/%s/%s is retired and must not be reused' % (lid, iid)))
            seen.add(iid); have.add('lesson/%s/%s' % (lid, iid))
    for old, new in L.get('migrated', {}).items():
        if new not in have and new not in ret: E.append(('id-lock', old[:80], 'locked id %s is missing: restore it, or add it to retired_ids.json if the item was deleted' % new))
        kind, rest = old.split('|', 1)
        if kind in 'cqs':
            want = exc.get(old) or kind + H(rest)
            if new.split('/', 1)[1] != want: E.append(('id-lock', old[:80], 'id %s should be %s (H of its old key)' % (new, want)))
    for new in L.get('added', []):
        if new not in have and new not in ret: E.append(('id-lock', new, 'locked id is missing: restore it, or add it to retired_ids.json'))
    for name, tid in topic_map().items():
        if tid not in have and tid not in ret: E.append(('id-lock', name, 'topic_map target %s is missing' % tid))
    return E


def load(root=None):
    root = root or ROOT   # read ROOT at call time, so tests can point it at a copy
    ts = []
    for f in sorted(glob.glob(os.path.join(root, '*', '*.json'))):
        t = json.load(open(f, encoding='utf-8'))
        t['_file'] = os.path.relpath(f, root)
        ts.append(t)
    ts.sort(key=lambda t: t.get('seq', 1e9))
    return ts


# ---------- lessons (Dec 2026): src/lessons/<NN>-<lessonId>.json, written with the teach skill ----------
LESSONS = os.environ.get('PPL_LESSONS') or os.path.join(HERE, 'lessons')
LESSON_KEYS = ['id', 'topic', 'part', 'title', 'win', 'why', 'minutes', 'sections', 'quiz', 'primary']
LESSON_REQUIRED = ['id', 'topic', 'title', 'win', 'why', 'minutes', 'sections', 'quiz']
LESSON_MIN_QUIZ = 3     # lesson-check questions (not counting quick checks)


def load_lessons(root=None):
    root = root or LESSONS
    out = []
    for f in sorted(glob.glob(os.path.join(root, '*.json'))):
        x = json.load(open(f, encoding='utf-8'))
        x['_file'] = os.path.basename(f)
        out.append(x)
    return out


def write_lesson(x):
    xx = {k: x[k] for k in LESSON_KEYS if k in x}
    open(os.path.join(LESSONS, x['_file']), 'w', encoding='utf-8').write(json.dumps(xx, ensure_ascii=False, indent=1) + '\n')


def _nwords(s):
    return len(_strip(s).split())


def lint_lessons(ts, LS=None):
    """Lesson problems (all errors, never baselined): shape, links to the topic (sections, refs, note sids),
    quick checks, at least 3 lesson-check questions, four distinct options with the same number of words."""
    LS = load_lessons() if LS is None else LS
    E, W = [], []
    errata = [(re.compile(e['re'], re.I), e.get('unless') and re.compile(e['unless'], re.I), e['msg']) for e in _errata()]
    by = {t['id']: t for t in ts}
    seen_id, seen_part = {}, {}
    for x in LS:
        w = 'lessons/' + x.get('_file', '?')
        bad = [k for k in LESSON_REQUIRED if k not in x] + ['unknown key ' + k for k in x if not k.startswith('_') and k not in LESSON_KEYS]
        if bad: E.append(('lesson-shape', w, ', '.join(bad))); continue
        t = by.get(x['topic'])
        if not t: E.append(('lesson-topic', w, 'no topic with id ' + x['topic'])); continue
        if x['id'] in seen_id: E.append(('lesson-dup', w, 'lesson id also in ' + seen_id[x['id']]))
        seen_id[x['id']] = w
        part = (x['topic'], x.get('part', 1))
        if part in seen_part: E.append(('lesson-dup', w, 'part %d of %s also in %s' % (part[1], part[0], seen_part[part])))
        seen_part[part] = w
        if not (isinstance(x['minutes'], int) and 1 <= x['minutes'] <= 30): E.append(('lesson-shape', w, 'minutes should be 1..30'))
        for k in ('title', 'win', 'why'):
            if not isinstance(x[k], str) or not x[k].strip(): E.append(('lesson-shape', w, k + ' should be text'))
        hl = [s[0] for s in t['sections']]; sids = {s[2] for s in t['sections'] if len(s) > 2}
        qids = {q.get('id') for q in x['quiz'] if isinstance(q, dict)}
        checks = []
        if not isinstance(x['sections'], list) or not x['sections']: E.append(('lesson-shape', w, 'no sections')); continue
        for i, s in enumerate(x['sections']):
            sw = '%s | section %d' % (w, i + 1)
            if not (isinstance(s, dict) and isinstance(s.get('h'), str) and isinstance(s.get('md'), str)
                    and set(s) <= {'h', 'md', 'notes', 'check'}):
                E.append(('lesson-shape', sw, 'section should be {h, md, [notes], [check]}')); continue
            if '<' in s['md'] or '<' in s['h']: E.append(('lesson-html', sw, 'no HTML in lesson text: use the lesson markup'))
            for sid in s.get('notes', []):
                if sid not in sids: E.append(('lesson-notes', sw, 'note section %s is not in topic %s' % (sid, t['id'])))
            if isinstance(s.get('check'), int): E.append(('lesson-check', sw, 'check is a question index: run python3 content.py --assign-ids')); continue
            if 'check' in s:
                if s['check'] not in qids: E.append(('lesson-check', sw, 'check %s is not one of this lesson\'s questions' % s['check']))
                if s['check'] in checks: E.append(('lesson-check', sw, 'check %s used twice' % s['check']))
                checks.append(s['check'])
        if not checks: E.append(('lesson-check', w, 'no section has a quick check'))
        if len([q for q in x['quiz'] if isinstance(q, dict) and q.get('id') not in checks]) < LESSON_MIN_QUIZ:
            E.append(('lesson-quiz', w, 'needs at least %d lesson-check questions besides the quick checks' % LESSON_MIN_QUIZ))
        apos, seenq = [], set()
        for q in x['quiz']:
            qw = '%s | %s' % (w, (q.get('q', '?') if isinstance(q, dict) else '?')[:60])
            if not (isinstance(q, dict) and isinstance(q.get('q'), str) and isinstance(q.get('o'), list) and isinstance(q.get('a'), int)
                    and isinstance(q.get('why'), str) and set(q) <= {'id', 'q', 'o', 'a', 'why', 'ref'}):
                E.append(('lesson-shape', qw, 'question should be {id, q, o, a, why, ref}')); continue
            if q['q'] in seenq: E.append(('lesson-dup', qw, 'same question twice'))
            seenq.add(q['q'])
            if len(q['o']) != 4 or len({o.strip().lower() for o in q['o']}) != 4 or not 0 <= q['a'] < 4:
                E.append(('quiz-shape', qw, 'needs 4 distinct options and a valid answer index')); continue
            apos.append(q['a'])
            if len({_nwords(o) for o in q['o']}) != 1: E.append(('lesson-words', qw, 'options should all have the same number of words: %s' % [_nwords(o) for o in q['o']]))
            if any(re.search(r'\b(all|none|both) of the (above|these)\b', o, re.I) for o in q['o']): E.append(('all-above', qw, 'options are shuffled'))
            if any('<' in v for v in [q['q'], q['why']] + q['o']): E.append(('lesson-html', qw, 'no HTML in lesson questions'))
            r = q.get('ref')
            if not r: E.append(('no-ref', qw, 'no ref to the note section it comes from'))
            elif _check_ref(r, w, 'ref'): E += _check_ref(r, w, qw)
            elif not any(h.startswith(r['sec']) for h in hl): E.append(('bad-ref', qw, 'ref.sec "%s" matches no section of %s' % (r['sec'], t['id'])))
            right = q['o'][q['a']] + ' ' + q['why']
            for rx, un, msg in errata:
                if rx.search(q['o'][q['a']]) and not (un and un.search(right)): E.append(('errata', qw, msg))
        if len(apos) >= 4 and len(set(apos)) == 1: W.append(('lesson-apos', w, 'the right answer is always option %d' % apos[0]))
        if 'primary' in x:
            p = x['primary']
            if not (isinstance(p, dict) and isinstance(p.get('title'), str) and isinstance(p.get('note'), str) and set(p) <= {'title', 'url', 'note'}
                    and (('url' not in p) or re.match(r'^https://', p['url']))):
                E.append(('lesson-shape', w, 'primary should be {title, [url https://...], note}'))
    return E, W


def lessons_js(ts, LS=None):
    """LESSONS in course order (the order of Today's reading: subject, note number, then part), numbered 1..n.
    Each: {id, n: NOTES index, tid, num, title, win, why, min, secs: [{h, md, notes: [section index], check}], quiz: [[q, o, a, why, ref, id]], primary}."""
    LS = load_lessons() if LS is None else LS
    idx = {t['id']: i for i, t in enumerate(ts)}
    rank = {t['id']: r for r, t in enumerate(sorted(ts, key=lambda t: (t['s'], 0 if t.get('num') else 1, t.get('num') or 0, t['order'])))}
    LS = sorted([x for x in LS if x.get('topic') in idx], key=lambda x: (rank[x['topic']], x.get('part', 1)))
    out = []
    for k, x in enumerate(LS):
        t = ts[idx[x['topic']]]; si = {s[2]: i for i, s in enumerate(t['sections']) if len(s) > 2}
        o = {'id': x['id'], 'n': idx[x['topic']], 'tid': x['topic'], 'num': k + 1, 'title': x['title'], 'win': x['win'], 'why': x['why'],
             'min': x['minutes'], 'secs': [dict({'h': s['h'], 'md': s['md'], 'notes': [si[i] for i in s.get('notes', []) if i in si]},
                                               **({'check': s['check']} if 'check' in s else {})) for s in x['sections']],
             'quiz': [_quiz(q) for q in x['quiz']]}
        if 'primary' in x: o['primary'] = x['primary']
        out.append(o)
    return 'var LESSONS=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'


def _strip(s):
    return re.sub(r'<[^>]+>', '', s).replace('&amp;', '&').strip()


def check(ts):
    """Schema problems: wrong types, missing keys, malformed items. These can never be baselined."""
    P = []
    seqs = {}
    for t in ts:
        w = t.get('_file', '?')
        for k in REQUIRED:
            if k not in t: P.append(('schema', w, 'missing key ' + k))
        for k, v in t.items():
            if k.startswith('_'): continue
            if k not in TOPIC_KEYS: P.append(('schema', w, 'unknown key ' + k)); continue
            if not isinstance(v, TOPIC_KEYS[k]) or (TOPIC_KEYS[k] is int and isinstance(v, bool)):
                P.append(('schema', w, '%s should be %s' % (k, TOPIC_KEYS[k].__name__)))
        if P and P[-1][1] == w: continue
        if t['seq'] in seqs: P.append(('schema', w, 'seq %d also used by %s' % (t['seq'], seqs[t['seq']])))
        seqs[t['seq']] = w
        for s in t['sections']:
            if not (isinstance(s, list) and len(s) in (2, 3) and isinstance(s[0], str) and isinstance(s[1], list)
                    and all(isinstance(b, str) for b in s[1])):
                P.append(('schema', w, 'bad section %r' % (s[:1],)))
        for i, c in enumerate(t['cards']):
            if not (isinstance(c, dict) and isinstance(c.get('q'), str) and isinstance(c.get('a'), str)
                    and set(c) <= {'id', 'q', 'a', 'm', 'ref'}):
                P.append(('schema', w, 'bad card %d' % i))
            elif 'ref' in c: P += _check_ref(c['ref'], w, 'card %d' % i)
        for i, q in enumerate(t['quiz']):
            if not (isinstance(q, dict) and isinstance(q.get('q'), str) and isinstance(q.get('o'), list)
                    and isinstance(q.get('a'), int) and isinstance(q.get('why'), str)
                    and set(q) <= {'id', 'q', 'o', 'a', 'why', 'ref'}):
                P.append(('schema', w, 'bad quiz item %d' % i))
            elif 'ref' in q: P += _check_ref(q['ref'], w, 'quiz %d' % i)
        if 'src' in t and not all(isinstance(x, list) and len(x) == 2 for x in t['src']):
            P.append(('schema', w, 'src should be [[title, url], ...]'))
    return P


def _check_ref(r, w, it):
    if not (isinstance(r, dict) and isinstance(r.get('sec'), str) and set(r) <= {'sec', 'rule', 'p'}
            and all(isinstance(v, str) for v in r.values())):
        return [('schema', w, it + ': ref should be {sec, [rule], [p]} strings')]
    return []


def _errata():
    f = os.path.join(ROOT, 'errata.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []


def longest_tell(q):
    """True when the correct option is the unique longest and clearly longer than the wrong ones."""
    L = [len(_strip(o)) for o in q['o']]
    c = L[q['a']]
    rest = [x for i, x in enumerate(L) if i != q['a']]
    return c > max(rest) and c >= LONG_RATIO * (sum(rest) / len(rest))


def unique_longest(q):
    L = [len(_strip(o)) for o in q['o']]
    return L[q['a']] > max(x for i, x in enumerate(L) if i != q['a'])


def lint(ts):
    E, W = [], []
    errata = [(re.compile(e['re'], re.I), e.get('unless') and re.compile(e['unless'], re.I), e['msg']) for e in _errata()]
    names, heads = {}, {}
    per_subject = {}
    for t in ts:
        tn = t['topic']
        if tn in names: E.append(('dup-topic', tn, 'topic name also in ' + names[tn]))
        names[tn] = t['_file']
        hl = [s[0] for s in t['sections']]
        for h in hl:
            if h in heads and heads[h] != tn:
                E.append(('dup-heading', tn + ' | ' + h, 'heading also in "%s" (SUM is shared, one summary is lost)' % heads[h]))
            heads.setdefault(h, tn)
            if not t['sum'].get(h): E.append(('no-summary', tn + ' | ' + h, 'section has no one-line summary'))
        for k in t['sum']:
            if k not in hl: E.append(('stray-summary', tn + ' | ' + k, 'summary for a heading this topic does not have'))
        used = set()

        def ref_ok(r, where):
            if not r:
                E.append(('no-ref', where, 'no ref to the note section it comes from')); return
            if not any(h.startswith(r['sec']) for h in hl):
                E.append(('bad-ref', where, 'ref.sec "%s" matches no section heading' % r['sec'])); return
            used.update(h for h in hl if h.startswith(r['sec']))
            if t['s'] == 0 and 'num' in t and not r.get('rule'):
                W.append(('no-rule', where, 'Air Law item without ref.rule (SERA/ANO/Part-FCL...)'))

        seen = set()
        for c in t['cards']:
            where = tn + ' | card: ' + c['q'][:70]
            if c['q'] in seen: E.append(('dup-question', where, 'same question twice in this topic (progress clash)'))
            seen.add(c['q'])
            ref_ok(c.get('ref'), where)
            a = _strip(c['a'])
            if len(a) > CARD_MAX or a.count(';') >= 3:
                W.append(('card-long', where, '%d chars: probably more than one fact' % len(a)))
            for rx, un, msg in errata:
                if rx.search(a) and not (un and un.search(a)): E.append(('errata', where, msg))
        seenq = set()
        ps = per_subject.setdefault(t['s'], [0, 0])
        for q in t['quiz']:
            where = tn + ' | quiz: ' + q['q'][:70]
            if q['q'] in seenq: E.append(('dup-question', where, 'same question twice in this topic (progress clash)'))
            seenq.add(q['q'])
            if len(q['o']) != 4 or len(set(q['o'])) != 4 or not 0 <= q['a'] < len(q['o']):
                E.append(('quiz-shape', where, 'needs 4 distinct options and a valid answer index')); continue
            if any(re.search(r'\b(all|none|both) of the (above|these)\b', o, re.I) for o in q['o']):
                E.append(('all-above', where, 'options are shuffled, so "all/none of the above" breaks'))
            ref_ok(q.get('ref'), where)
            if longest_tell(q): E.append(('longest', where, 'correct option is clearly the longest (guessable)'))
            ps[0] += 1; ps[1] += unique_longest(q)
            right = _strip(q['o'][q['a']]) + ' ' + _strip(q['why'])
            for rx, un, msg in errata:
                if rx.search(_strip(q['o'][q['a']])) and not (un and un.search(right)): E.append(('errata', where, msg))
        if t['cards'] or t['quiz']:
            for h in hl:
                if h not in used and any(x.get('ref') for x in t['cards'] + t['quiz']):
                    W.append(('uncovered', tn + ' | ' + h, 'no card or question points at this section'))
    for s, (n, l) in sorted(per_subject.items()):
        if n and l / n > SUBJECT_LONGEST:
            E.append(('subject-longest', 'subject %d' % s, '%d%% of questions have the correct option longest (max %d%%)'
                      % (round(100 * l / n), round(100 * SUBJECT_LONGEST))))
        elif n >= 12 and l / n < SUBJECT_LONGEST_MIN:
            W.append(('subject-shortest', 'subject %d' % s, 'only %d%% of questions have the correct option longest: '
                      'the longest is almost always wrong (aim for about 25%%)' % round(100 * l / n)))
    return E, W


def _card(c):
    return [c['q'], c['a'], c.get('ref'), c.get('id')]


def _quiz(q):
    return [q['q'], q['o'], q['a'], q['why'], q.get('ref'), q.get('id')]


def to_js(ts):
    """NOTES (each topic: tid = topic id; card [q, a, ref, id]; quiz [q, o, a, why, ref, id]; section
    [heading, bullets, sid]), SUM, MN, and for the one-off progress migration in hub.html: IDTMAP (frozen
    old topic name -> topic id) and IDEXC (hash collision exceptions)."""
    out = ['var NOTES=[],SUM={},MN={};',
           'var IDTMAP=' + json.dumps(topic_map(), ensure_ascii=False, separators=(',', ':')) + ',IDEXC='
           + json.dumps(exceptions(), ensure_ascii=False, separators=(',', ':')) + ';']
    for t in ts:
        n = {k: t[k] for k in ['s', 'topic', 'num', 'order', 'conf', 'status', 'summary', 'sections'] if k in t}
        n['tid'] = t.get('id')
        n['cards'] = [_card(c) for c in t['cards']]
        n['quiz'] = [_quiz(q) for q in t['quiz']]
        if 'src' in t: n['src'] = t['src']
        out.append('NOTES.push(' + json.dumps(n, ensure_ascii=False, separators=(',', ':')) + ');')
        out.append('Object.assign(SUM,' + json.dumps(t['sum'], ensure_ascii=False, separators=(',', ':')) + ');')
        mn = {c['q']: c['m'] for c in t['cards'] if c.get('m')}
        if mn: out.append('Object.assign(MN,' + json.dumps(mn, ensure_ascii=False, separators=(',', ':')) + ');')
    out.append('var RSEQ=' + json.dumps(reading_seq(ts), separators=(',', ':')) + ';')
    out.append(lessons_js(ts))
    return '\n'.join(out)


def _words(html):
    return len(re.sub(r'<[^>]+>', ' ', html).split())


def reading_seq(ts):
    """Today's reading order (Dec 2026): [noteIndex, sectionIndex, words] for every section, in course order:
    subject 1 to 9; within a subject Harry's own notes by note number, then CAA-guidance topics by `order`
    (as on the subject page); sections top to bottom. noteIndex is the topic's index in NOTES (= order of ts).
    Only positions and word counts: the app renders the section text straight from NOTES."""
    idx = sorted(range(len(ts)), key=lambda i: (ts[i]['s'], 0 if ts[i].get('num') else 1,
                                                  ts[i].get('num') or 0, ts[i]['order']))
    return [[i, si, _words(sec[0] + ' ' + ' '.join(sec[1]))] for i in idx for si, sec in enumerate(ts[i]['sections'])]


# ---------- radio.js (RB): lint only, no refs (Harry, 2 Dec 2026) ----------
RADIO = os.environ.get('PPL_RADIO') or os.path.join(HERE, 'radio.js')
WHY_MIN = 40   # a why shorter than this rarely says why the tempting option is wrong


def load_radio(path=None):
    """RB from radio.js, evaluated with node (already needed by the build)."""
    import subprocess
    js = "var fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8')+';process.stdout.write(JSON.stringify(RB))')"
    out = subprocess.run(['node', '-e', js, path or RADIO], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def lint_radio(RB):
    """(errors, warnings) for the radio drill bank. Length is only checked on the RT facts MCQs: a complete
    read-back or call is longer than the incomplete ones by design."""
    E, W = [], []
    errata = [(re.compile(e['re'], re.I), e.get('unless') and re.compile(e['unless'], re.I), e['msg']) for e in _errata()]
    allabove = re.compile(r'\b(all|none|both) of the (above|these)\b', re.I)

    def err_hit(where, right, ctx):
        for rx, un, msg in errata:
            if rx.search(_strip(right)) and not (un and un.search(_strip(right + ' ' + ctx))): E.append(('radio-errata', where, msg))

    def dups(code, items, what):
        seen = set()
        for x in items:
            if x in seen: E.append((code, 'radio | ' + x[:70], 'same %s twice' % what))
            seen.add(x)

    facts = RB.get('facts', [])
    dups('radio-dup', [f[0] for f in facts if f], 'RT facts question')
    for f in facts:
        where = 'radio facts | ' + str(f[0] if f else '')[:70]
        if not (isinstance(f, list) and len(f) == 4 and isinstance(f[1], list) and len(f[1]) == 4 and len(set(f[1])) == 4
                and isinstance(f[2], int) and 0 <= f[2] < 4 and isinstance(f[3], str) and f[3].strip()):
            E.append(('radio-shape', where, 'needs [question, 4 distinct options, answer index, why]')); continue
        if any(allabove.search(o) for o in f[1]): E.append(('radio-all-above', where, 'options are shuffled, so "all/none of the above" breaks'))
        if longest_tell({'o': f[1], 'a': f[2]}): W.append(('radio-longest', where, 'right option is clearly the longest (guessable)'))
        if len(_strip(f[3])) < WHY_MIN: W.append(('radio-why-short', where, 'why is %d chars: say why the tempting option is wrong' % len(_strip(f[3]))))
        err_hit(where, f[1][f[2]], f[3])
    dups('radio-dup', [p[0] for p in RB.get('prow', []) if p], 'standard word')
    for p in RB.get('prow', []):
        if not (isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) and x.strip() for x in p)):
            E.append(('radio-shape', 'radio prow | ' + str(p)[:60], 'needs [word, meaning]'))
    rbk = RB.get('rbk', [])
    dups('radio-dup', [r.get('atc', '') for r in rbk], 'read-back ATC line')
    for r in rbk:
        where = 'radio rbk | ' + str(r.get('atc', ''))[:70]
        bad = r.get('bad') or []
        if not (r.get('atc') and r.get('ok') and len(bad) >= 2 and r.get('why')):
            E.append(('radio-shape', where, 'needs atc, ok, 2+ bad and why')); continue
        if r['ok'] in bad or len(set(bad)) != len(bad): E.append(('radio-rbk', where, 'correct read-back repeated among the wrong ones'))
        if any(allabove.search(x) for x in bad + [r['ok']]): E.append(('radio-all-above', where, '"all/none of the above" in a read-back option'))
        err_hit(where, r['ok'], r['why'])
    for k in ('calls', 'emerg'):
        for c in RB.get(k, []):
            where = 'radio %s | %s' % (k, str(c.get('ctx', ''))[:60])
            if not (c.get('ctx') and c.get('ans') and isinstance(c.get('dis'), list) and c.get('why')):
                E.append(('radio-shape', where, 'needs ctx, ans pieces, dis pieces and why')); continue
            both = set(c['ans']) & set(c['dis'])
            if both: E.append(('radio-call', where, 'piece in both ans and dis: %s' % sorted(both)))
            if len(set(c['ans'])) != len(c['ans']): E.append(('radio-call', where, 'same piece twice in ans'))
            err_hit(where, ' '.join(c['ans']), c['why'])
    ids = [s.get('id') for s in RB.get('scen', [])]
    dups('radio-dup', [str(i) for i in ids], 'scenario id')
    for s in RB.get('scen', []):
        for i, st in enumerate(s.get('steps', [])):
            where = 'radio scen %s step %d | %s' % (s.get('id'), i + 1, str(st.get('q', ''))[:50])
            o, a = st.get('opts') or [], st.get('a')
            if not (st.get('q') and len(o) >= 2 and isinstance(a, int) and 0 <= a < len(o) and st.get('why')):
                E.append(('radio-shape', where, 'needs q, 2+ options, a valid answer index and why')); continue
            if len(set(o)) != len(o): E.append(('radio-scen', where, 'same option twice'))
            if any(allabove.search(x) for x in o): E.append(('radio-all-above', where, '"all/none of the above" in a scenario option'))
            err_hit(where, o[a], st['why'])
    return E, W


def baseline():
    f = os.path.join(ROOT, 'lint_baseline.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}


def gate(ts=None, verbose=False):
    """Fail (SystemExit) on schema problems or lint errors not listed in lint_baseline.json."""
    ts = ts if ts is not None else load()
    P = check(ts)
    P += check_ids(ts) if not P else []
    if P:
        for p in P: print('SCHEMA', *p, file=sys.stderr)
        sys.exit('content: %d schema problem(s)' % len(P))
    E, W = lint(ts)
    rE, rW = lint_radio(load_radio()); E += rE; W += rW
    lE, lW = lint_lessons(ts); E += lE; W += lW
    base = baseline()
    new = [e for e in E if e[1] not in set(base.get(e[0], []))]
    if verbose or new:
        for e in new: print('ERROR', *e, file=sys.stderr)
    if new:
        sys.exit('content: %d new lint error(s); fix them (or, only for known old debt, rerun tests/t_content.py --rebaseline)' % len(new))
    return E, W


if __name__ == '__main__':
    if '--migrate-ids' in sys.argv or '--assign-ids' in sys.argv:
        n = assign_ids(migrate='--migrate-ids' in sys.argv)
        print('ids assigned in', n, 'topic file(s)')
    E, W = gate(verbose=True)
    print(len(E), 'known errors (baseline),', len(W), 'warnings')
