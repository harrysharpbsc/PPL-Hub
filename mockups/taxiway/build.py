"""Build the "Taxiway" mock-up: python3 mockups/taxiway/build.py
Inlines the Archivo font, the app logo (from src/hub.html) and real content from src/content
(Air Law topic list, the Rules of the Air notes, and one real quiz item)."""
import base64, glob, json, os, re
d = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(d, '..', '..')
b = base64.b64encode(open(os.path.join(d, 'fonts', 'archivo-latin-wdth-normal.woff2'), 'rb').read()).decode()
css = ('@font-face{font-family:"Archivo";font-style:normal;font-display:swap;font-weight:100 900;'
       'font-stretch:62%% 125%%;src:url(data:font/woff2;base64,%s) format("woff2")}' % b)
hub = open(os.path.join(root, 'src', 'hub.html')).read()
logo = re.search(r"var LOGO='(<svg.*?</svg>)';", hub).group(1)

topics = []
for f in sorted(glob.glob(os.path.join(root, 'src', 'content', '*', '*.json'))):
    t = json.load(open(f))
    topics.append(t)
subjects = ["Air Law", "Aircraft General Knowledge", "Flight Performance and Planning",
            "Human Performance and Limitations", "Meteorology", "Navigation",
            "Operational Procedures", "Principles of Flight", "Communications"]
subj = []
for i, n in enumerate(subjects):
    ts = [t for t in topics if t['s'] == i]
    subj.append({'n': n, 'topics': len(ts), 'cards': sum(len(t['cards']) for t in ts),
                 'mcq': sum(len(t['quiz']) for t in ts)})
airlaw = [{'id': t['id'], 'n': t['topic'], 'num': t.get('num'), 'cards': len(t['cards']),
           'mcq': len(t['quiz']), 'secs': len(t['sections'])} for t in topics if t['s'] == 0]
row = next(t for t in topics if t['id'] == 'rules-of-the-air')
note = {'topic': row['topic'], 'num': row.get('num'), 'summary': row['summary'],
        'sections': [{'h': s[0], 'sum': row['sum'].get(s[0], ''), 'b': s[1]} for s in row['sections']]}
q = next(x for x in row['quiz'] if x['id'] == 'qj6e1h4')
data = {'subjects': subj, 'airlaw': airlaw, 'note': note, 'quiz': q}

s = open(os.path.join(d, 'src.html')).read()
s = s.replace('/*FONTS*/', css).replace('<!--LOGO-->', logo)
s = s.replace('/*DATA*/', 'var DATA=' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ';')
open(os.path.join(d, 'index.html'), 'w').write(s)
print('mockups/taxiway/index.html', len(s), 'bytes')
