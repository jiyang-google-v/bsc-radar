"""Build an atomic, timestamp-matched public read-only feed."""
import json
from pathlib import Path
def build():
    frames=json.loads(Path('latest.json').read_text())
    history=json.loads(Path('history.json').read_text())
    assert frames and history['asof']==max(f['timestamp'] for f in frames), 'Snapshot/ledger timestamp mismatch'
    assert all(f.get('excludeLaunchMinutes')==60 for f in frames), 'Unexpected strategy version'
    Path('radar.json').write_text(json.dumps(dict(frames=frames,history=history),ensure_ascii=False,separators=(',',':'),allow_nan=False))
if __name__=='__main__':build()
