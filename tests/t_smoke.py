"""Opens every tab, a topic in each subject and every lab in the minified download build; fails on any page error
except blocked voice/speech model downloads. Run from src/ after python3 build.py. Shared code: _smoke.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _smoke import run
run("hub_download.html")
