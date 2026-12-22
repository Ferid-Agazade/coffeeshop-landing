import sys,json,importlib
from pathlib import Path
from . import cli

table=json.loads(Path(__file__).with_name('registry.json').read_text(encoding='utf8'))
if len(sys.argv)<2 or sys.argv[1]=='list':
    for row in table.values():
        print(row['id'],row['role'])
else:
    number=int(sys.argv.pop(1))
    if number not in range(13,30):
        raise SystemExit('Expected 13..29')
    module=next(row['module'] for row in table.values() if row['id']==number)
    raise SystemExit(cli(importlib.import_module(module).run))
