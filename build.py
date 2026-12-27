from ledger_page import attach
from pathlib import Path
import json,sys
def build(paths):
    frames=[]
    for p in paths:
        d=json.loads(Path(p).read_text())
        frames.append(d)
    page=Path('dashboard.html').read_text().replace('/*DATA*/',json.dumps(frames,ensure_ascii=False).replace('<','\\u003c'))
    Path('index.html').write_text(attach(page))
if __name__=='__main__':
    build(sys.argv[1:] or ['snapshot.json'])
