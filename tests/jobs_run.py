"""Run every job start to finish (tests/jobs.js) and print the log hash.
Run: python3 -I tests/jobs_run.py [index.html] [--dump out.json]"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright

def job_log(src=None):
    H.SRC = os.path.abspath(src) if src else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
    qa = H.make_qa_copy()
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs.js')).read()
    with sync_playwright() as pw:
        g = H.Game(pw, qa)
        late = g.q(H.LATE_GAME_JS)
        g.close()
        g = H.Game(pw, qa, seed=4242, preload=late)
        log = g.q(js)
        errs = g.errors
        g.close()
    return log, errs

if __name__ == '__main__':
    argv = sys.argv[1:]
    dump = None
    if '--dump' in argv:
        i = argv.index('--dump'); dump = argv[i + 1]; del argv[i:i + 2]
    args = argv
    log, errs = job_log(args[0] if args else None)
    h = hashlib.sha1(json.dumps(log, sort_keys=True).encode()).hexdigest()[:12]
    if dump:
        json.dump(log, open(dump, 'w'), indent=1)
    print('JOBS', h, 'steps', len(log), 'errors', errs[:3])
