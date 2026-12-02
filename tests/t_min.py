"""The minified single-file build (hub_download.html) loads and runs without errors (same walk as t_smoke.py).
Kept as its own name for TESTING.md's "Build / minifier" row. Shared code: _smoke.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _smoke import run
run("hub_download.html")
