"""Run a numbered check or explicitly apply one repair."""
import argparse
import sys
if not __package__: raise SystemExit("Run from project root: python -m agent_army.orchestrator")
from .specialists import AGENTS


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args and (args[0] == 'daemon' or '--act' in args or '--notify' in args):
        from .legacy_orchestrator import main as legacy
        return legacy(args)
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('list','run','fix','all'), nargs='?', default='list')
    parser.add_argument('number', nargs='?')
    opts = parser.parse_args(args)
    if opts.action == 'list':
        for i, agent in enumerate(AGENTS,1):
            print(i,agent.__name__)
        return 0
    if opts.action=='all' or (opts.action=='run' and opts.number=='all'):
        indexes = range(1,len(AGENTS)+1)
    elif opts.number in {str(i) for i in range(1,len(AGENTS)+1)}:
        indexes = [int(opts.number)]
    else:
        parser.error('expected 1..12 or run all')
    failed = 0
    for i in indexes:
        agent = AGENTS[i-1]
        try:
            detail = agent(opts.action=='fix')
            print(i,agent.__name__,'OK',detail,flush=True)
        except Exception as e:
            failed = 1
            print(i,agent.__name__,'FAIL',str(e) if type(e)==ValueError else type(e).__name__,flush=True)
    return failed


if __name__ == '__main__':
    sys.exit(main())
