"""Generate checkout table, static page and Cloudflare module from v3 sources."""
from pathlib import Path
import base64
import csv
from decimal import Decimal
import json
import markdown

root = Path(__file__).resolve().parent
repo = root.parent
with (repo / 'parts.csv').open(encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

total = Decimal(0)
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
    total += subtotal
    lines.append(f"| [{r['item']}](https://www.tinytronics.nl/en/{path}) | "
                 f"{r['stock']} | {qty} | €{price:.2f} | €{subtotal:.2f} |")
if total > 20:
    raise ValueError(f'Basket exceeds €20 (€{total:.2f})')
lines += ['', f'**Total €{total:.2f}** including complete packs. '
          f'€{20-total:.2f} remains under the €20 cap.', '',
          '**Reused at €0** — a bamboo skewer, a scrap of wood, insulated wire from a spare cable, '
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
