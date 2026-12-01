#!/usr/bin/env python3
"""SessionStart brief for PPL Study Hub (printed into Claude's context at the start of every session).

Prints, in under ~60 lines: branch and uncommitted changes, unmerged claude/* branches, the last 3
SESSION_LOG entries (heading + Left/Questions lines), BACKLOG "Now", per-subject coverage, and the skills.

Rules: stdlib only, fast (< 3 s: the only network call is a git fetch with a 2 s timeout, skipped on
failure), and it never fails the session: every part catches its own errors and prints a warning instead,
and the script always exits 0.
Run by hand from anywhere: python3 .claude/hooks/session_start.py
"""
import os, re, subprocess, sys, time

ROOT = os.environ.get('CLAUDE_PROJECT_DIR') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEV = os.path.join(ROOT, 'docs-dev')
OUT = []


def say(s=''):
    OUT.append(s)


def warn(part, e):
    say('  (warning: %s skipped: %s)' % (part, str(e).splitlines()[0][:120] if str(e) else type(e).__name__))


def git(*a, timeout=1.5):
    r = subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, text=True, timeout=timeout)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout).strip() or 'git %s failed' % a[0])
    return r.stdout.strip()


def trunc(s, n=118):
    s = s.strip()
    return s if len(s) <= n else s[:n - 1] + '…'


def part_git():
    say('## Git')
    try:
        br = git('rev-parse', '--abbrev-ref', 'HEAD')
        st = git('status', '--porcelain')
        n = len(st.splitlines()) if st else 0
        say('- Branch: %s; %s' % (br, '%d uncommitted change(s)' % n if n else 'working tree clean'))
    except Exception as e:
        warn('git status', e); br = ''
    # Refresh remote claude/* and main refs; never wait more than 2 s.
    fetched = True
    try:
        git('fetch', '--quiet', '--no-tags', 'origin', '+refs/heads/main:refs/remotes/origin/main',
            '+refs/heads/claude/*:refs/remotes/origin/claude/*', timeout=2)
    except Exception:
        fetched = False
    try:
        base = 'origin/main'
        git('rev-parse', '--verify', '--quiet', base)
        refs = git('branch', '-r', '--no-merged', base, '--list', 'origin/claude/*').split()
        refs = [r for r in refs if r != 'origin/' + br]
        note = '' if fetched else ' (remote refs not refreshed: fetch skipped)'
        if refs:
            say('- Unmerged claude/* branches%s: %s' % (note, ', '.join(r[len('origin/'):] for r in refs[:6])
                                                        + (' +%d more' % (len(refs) - 6) if len(refs) > 6 else '')))
            say('  Check these before starting new work (one may be unfinished work waiting for Harry).')
        else:
            say('- Unmerged claude/* branches: none known%s' % note)
    except Exception as e:
        warn('unmerged branches', e)


def part_log():
    say('## Last session log entries (docs-dev/SESSION_LOG.md)')
    try:
        s = open(os.path.join(DEV, 'SESSION_LOG.md'), encoding='utf-8').read()
        body = s.split('## Entries', 1)[1]
        entries = re.split(r'\n(?=### )', body.strip())
        entries = [e for e in entries if e.startswith('### ') and not e.startswith('### Before this log')][:3]
        for e in entries:
            lines = e.splitlines()
            say('- ' + trunc(lines[0][4:]))
            for ln in lines[1:]:
                m = re.match(r'\s*- \*\*(Left|Questions|Blocked|Decided):\*\*\s*(.*)', ln)
                if m and m.group(2).strip():
                    say('  ' + trunc('%s: %s' % (m.group(1), m.group(2)), 116))
        if not entries: say('- (no entries)')
    except Exception as e:
        warn('session log', e)


def part_now():
    say('## BACKLOG "Now" (docs-dev/BACKLOG.md)')
    try:
        s = open(os.path.join(DEV, 'BACKLOG.md'), encoding='utf-8').read()
        m = re.search(r'^## Now\b.*?\n(.*?)(?=^## )', s, re.S | re.M)
        if not m: raise ValueError('no "## Now" section')
        items = [ln for ln in m.group(1).splitlines() if re.match(r'\s*(\d+\.|-) ', ln) and not ln.startswith('  ')]
        for ln in items[:8]:
            say(trunc(re.sub(r'\*\*', '', ln), 118))
    except Exception as e:
        warn('backlog', e)


def part_cov():
    say('## Content coverage (python3 src/syllabus.py)')
    try:
        sys.path.insert(0, os.path.join(ROOT, 'src'))
        import syllabus as cov
        for ln in cov.short(cov.report()): say(ln)
    except Exception as e:
        warn('coverage', e)


def part_skills():
    try:
        d = os.path.join(ROOT, '.claude', 'skills')
        names = sorted(n for n in os.listdir(d) if os.path.isfile(os.path.join(d, n, 'SKILL.md')))
        say('## Skills: ' + ', '.join(names))
        ag = os.path.join(ROOT, '.claude', 'agents')
        if os.path.isdir(ag):
            say('## Agents: ' + ', '.join(sorted(f[:-3] for f in os.listdir(ag) if f.endswith('.md'))))
    except Exception as e:
        warn('skills', e)


def main():
    t = time.time()
    say('# PPL Study Hub: session brief')
    say('Memory lives in the repo: docs-dev/SESSION_LOG.md and docs-dev/DECISIONS.md. Read CLAUDE.md first.')
    for p in (part_git, part_log, part_now, part_cov, part_skills):
        try:
            p()
        except Exception as e:  # belt and braces: no part may stop the others
            warn(p.__name__, e)
    say('(brief built in %.1f s)' % (time.time() - t))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        OUT.append('(session brief failed: %s)' % e)
    try:
        print('\n'.join(OUT))
    except Exception:
        pass
    sys.exit(0)
