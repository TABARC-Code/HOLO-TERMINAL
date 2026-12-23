#!/usr/bin/env python3
"""Build an offline editor with the original Solarify generator from a trusted checkout."""
from pathlib import Path
import argparse, hashlib, re

ROOT = Path(__file__).resolve().parent
SLOT = '<!-- SOLARIFY_GENERATOR_SLOT -->'

def build(repo, output):
    repo, output = Path(repo), Path(output)
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    if html.count(SLOT) != 1:
        raise ValueError('Expected one generator slot in the base editor')
    licence = (repo / 'LICENSE').read_text(encoding='utf-8')
    if 'MIT License' not in licence or 'TABARC-Code' not in licence:
        raise ValueError('Expected the Solarify MIT licence and attribution')
    chunks = []
    # These files are executable code. Only point this at a checkout you trust.
    for name, path in [('tables',repo/'src/tables.js'),('system',repo/'src/system.js'),('adapter',ROOT/'solarify_adapter.js')]:
        raw = path.read_bytes()
        if len(raw) > 1024*1024:
            raise ValueError(f'{name} exceeds source size limit')
        src = raw.decode('utf-8')
        if re.search(r'</script|<!--|<script',src,re.I):
            raise ValueError(f'{name} contains HTML script delimiters')
        notice = licence if name == 'tables' else 'Solarify by TABARC-Code, MIT. Licence in solarify-tables.'
        if '*/' in notice or re.search(r'</script|<!--|<script',notice,re.I):
            raise ValueError('Unsafe licence delimiter')
        chunks.append(f'<script id="solarify-{name}">\n/* {notice}\nSHA256: {hashlib.sha256(raw).hexdigest()} */\n{src}\n</script>')
    with output.open('x',encoding='utf-8') as f:
        f.write(html.replace(SLOT,'\n'.join(chunks)))
    return output

if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('checkout',type=Path)
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    try:
        print('Built',build(args.checkout,args.output))
    except (OSError,ValueError) as exc:
        ap.exit(1,f'{exc}\n')
