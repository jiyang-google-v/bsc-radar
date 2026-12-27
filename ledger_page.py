from pathlib import Path
def attach(page):
    p=Path('history.json')
    data=p.read_text().replace('<','\\u003c') if p.exists() else 'null'
    return page.replace('/*HISTORY_JS*/',Path('history.js').read_text().replace('/*LEDGER*/',data))
