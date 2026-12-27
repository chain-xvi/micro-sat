from pathlib import Path
import base64,json,markdown
root=Path(__file__).resolve().parent
page=(root/'template.html').read_text()
for doc in ('BOM','WIRING','BUILD'):
    page=page.replace('@'+doc+'@',markdown.markdown((root.parent/(doc+'.md')).read_text(),extensions=['tables','fenced_code']))
(root/'index.html').write_text(page)
img=base64.b64encode((root/'satellite.webp').read_bytes()).decode()
(root/'worker.mjs').write_text('const html='+json.dumps(page)+', img="'+img+'";'+'''
export default {async fetch(req){
 const path=new URL(req.url).pathname;
 if(path==='/satellite.webp')return new Response(Uint8Array.from(atob(img),c=>c.charCodeAt(0)),{headers:{'Content-Type':'image/webp','Cache-Control':'public,max-age=3600'}});
 if(path==='/robots.txt')return new Response('User-agent: *\\nAllow: /');
 if(!['/','/index.html'].includes(path))return new Response('Not found',{status:404});
 return new Response(html,{headers:{'Content-Type':'text/html;charset=UTF-8','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'}});
}}''')
