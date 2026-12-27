"""Generate checkout table, static page and Cloudflare module from v4 sources."""
from pathlib import Path
import base64
import csv
from decimal import Decimal
import json
import markdown
from budget import check_budget, WING_CAP, BASE_CAP

root = Path(__file__).resolve().parent
repo = root.parent
with (repo / 'parts.csv').open(encoding='utf-8') as f:
    rows = list(csv.DictReader(f))


lines = [
    '## Parts list', '',
    'TinyTronics.nl · 27 December 2026 · Dutch prices including 21% VAT. '
    'Each link opens the exact listing. Prices and stock can change. Shipping excluded.',
    '', '| Item | Stock at check | Buy | Unit | Line |',
    '|---|---|---:|---:|---:|'
]
if not rows:
    raise ValueError('No purchase lines')
for r in rows:
    price, qty = Decimal(r['eur']), int(r['qty'])
    path = r['path']
    if (price <= 0 or qty < 1 or price != price.quantize(Decimal('.01'))
            or not path or ':' in path or path.startswith('/') or not r['stock']):
        raise ValueError(r)
    subtotal = qty * price

    lines.append(f"| [{r['item']}](https://www.tinytronics.nl/en/{path}) | "
                 f"{r['stock']} | {qty} | €{price:.2f} | €{subtotal:.2f} |")
total, addon = check_budget(rows)
cap = WING_CAP if addon else BASE_CAP
lines += ['', f'**Total €{total:.2f}** including complete packs. '
          f'€{cap-total:.2f} remains under the €{cap} cap.', '',
          f'Base €{total-addon:.2f} · Wing upgrade €{addon:.2f}. The upgrade includes a second '
          'SS22G08 switch to disconnect the solar feed before USB use. The €25 exception '
          'applies only to this twin-wing build. The general limit stays €20.', '',
          '**Reused at €0** — a bamboo skewer, a thin wooden crossbar, a scrap of wood, insulated wire from a spare cable, '
          'insulating tape, solder and glue. Use an existing USB-A to USB-C data cable and 5 V supply. '
          'No printer required. If buying any of these, count the full additional price against the cap.']
(repo / 'BOM.md').write_text('\n'.join(lines)+'\n')

page = (root / 'template.html').read_text().replace('@PRICE@', f'€{total:.2f}')
for doc in ('BOM', 'WIRING', 'BUILD'):
    page = page.replace('@'+doc+'@', markdown.markdown(
        (repo / (doc+'.md')).read_text(), extensions=['tables','fenced_code']))
(root / 'index.html').write_text(page)
img = base64.b64encode((root / 'satellite.webp').read_bytes()).decode()
(root/'worker.mjs').write_text('const html='+json.dumps(page)+', img="'+img+'";'+'''
export default {async fetch(req){
 const path=new URL(req.url).pathname;
 if(path==='/satellite.webp')return new Response(Uint8Array.from(atob(img),c=>c.charCodeAt(0)),{headers:{'Content-Type':'image/webp','Cache-Control':'public,max-age=3600'}});
 if(path==='/robots.txt')return new Response('User-agent: *\\nAllow: /');
 if(!['/','/index.html'].includes(path))return new Response('Not found',{status:404});
 return new Response(html,{headers:{'Content-Type':'text/html;charset=UTF-8','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'}});
}}''')
