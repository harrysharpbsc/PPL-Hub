"""Build a variant copy of the app in a temporary folder, for tests that need another version side by side
(e.g. the previous version from git, or a copy with edited content). Never touches src/ outputs or docs/.

  d = variant('old', ref='origin/main')                 # the app as on main: d/src/hub_test.html
  d = variant('renamed', edit=lambda src: ...)           # a copy of the working tree, edited before the build
  serve_dir(8790, d + '/src')                            # serve it on its own port
"""
import os, shutil, subprocess, tempfile, threading, functools, http.server, socket

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TMP = os.environ.get('PPL_VARIANT_DIR') or os.path.join(tempfile.gettempdir(), 'ppl-variants')
SKIP = shutil.ignore_patterns('hub_built.html', 'hub_download.html', 'hub_test.html', 'hub_min.html', '__pycache__', '*.png')


def variant(name, ref=None, edit=None):
    d = os.path.join(TMP, name)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    if ref:   # the src/ tree at a git ref
        tar = subprocess.run(['git', '-C', REPO, 'archive', ref, 'src'], check=True, capture_output=True).stdout
        subprocess.run(['tar', '-x', '-C', d], input=tar, check=True)
    else:     # the working tree
        shutil.copytree(os.path.join(REPO, 'src'), os.path.join(d, 'src'), ignore=SKIP)
    if edit: edit(os.path.join(d, 'src'))
    env = dict(os.environ, NODE_PATH=os.path.join(REPO, 'node_modules'))
    env.pop('PPL_CONTENT', None)
    r = subprocess.run(['python3', 'build.py'], cwd=os.path.join(d, 'src'), env=env, capture_output=True, text=True)
    if r.returncode: raise SystemExit('variant %s failed to build:\n%s%s' % (name, r.stdout, r.stderr))
    return d


def serve_dir(port, directory):
    s = socket.socket()
    try:
        s.connect(('127.0.0.1', port)); s.close(); raise SystemExit('port %d is busy' % port)
    except OSError:
        s.close()
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Q, directory=directory))
    threading.Thread(target=h.serve_forever, daemon=True).start()
    return h
