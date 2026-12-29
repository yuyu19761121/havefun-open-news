import json, re, datetime as dt, urllib.request as web
from pathlib import Path
from html.parser import HTMLParser
from html import escape
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

base='https://havefun.buzz/'
now=dt.datetime.now(dt.timezone.utc)
out=Path('output')
out.mkdir(exist_ok=True)
def get(url):
    with web.urlopen(web.Request(url,headers={'User-Agent':'Havefun-Exposure-Audit/1.0'}),timeout=12) as f:
        if f.url.rstrip('/')!=url.rstrip('/'): raise ValueError('redirect')
        return f.read(3000000).decode('utf8')
def save(name,data):
    (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.schema=[]; self.canon=[]; self.ld=False; self.blocked=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script':self.ld=a.get('type')=='application/ld+json'
        if tag=='link' and a.get('rel')=='canonical':self.canon.append(a.get('href','').rstrip('/'))
        if tag=='meta' and a.get('name')=='robots' and 'noindex' in a.get('content','').lower():self.blocked=True
    def handle_endtag(self,tag):
        if tag=='script':self.ld=False
    def handle_data(self,data):
        if self.ld:
            x=json.loads(data)
            self.schema.extend(x if isinstance(x,list) else x.get('@graph',[x]))
def audit(url):
    try:
        p=Page();p.feed(get(url))
        n=next((x for x in p.schema if 'NewsArticle' in str(x.get('@type'))),{})
        errors=[k for k in ('headline','author','datePublished','image','publisher') if not n.get(k)]
        if not n:errors.append('NewsArticle')
        if p.canon!=[url.rstrip('/')]:errors.append('canonical')
        if p.blocked:errors.append('noindex')
        return dict(errors=errors,section=n.get('articleSection'),checked=now.isoformat())
    except Exception as e:return dict(errors=[type(e).__name__],checked=now.isoformat())
root=ET.fromstring(get(base+'sitemap-hourly-news.xml'))
rows={};bad=0
for item in root:
    u=item.findtext('{*}loc','')
    title=item.findtext('.//{*}title','')
    stamp=item.findtext('.//{*}publication_date','')
    try:age=(now-dt.datetime.fromisoformat(stamp.replace('Z','+00:00'))).total_seconds()
    except (ValueError,TypeError):age=-1
    if not re.fullmatch(r'https://havefun\.buzz/archives/\d+/?',u) or not title or u in rows or not 0<=age<=172800:
        bad+=1;continue
    rows[u]=dict(url=u,title=title,published=stamp)
if not rows:raise ValueError('No valid news')
cache=out/'checks.json'
old=json.loads(cache.read_text()) if cache.exists() else {}
checks={k:v for k,v in old.items() if k in rows}
urls=sorted(rows,key=lambda u:rows[u]['published'],reverse=True)
retry=sorted((u for u in checks if checks[u]['errors']),key=lambda u:checks[u]['checked'])
batch=[u for u in urls if u not in checks][:20]+retry[:4]
with ThreadPoolExecutor(2) as pool:checks.update(zip(batch,pool.map(audit,batch)))
save('checks.json',checks)
llms={}
for name in ['llms.txt','llms-full.txt']:
    try:
        txt=get(base+name);llms[name]=len(txt)>100 and not txt.lstrip().startswith('<')
    except Exception:llms[name]=False
report=dict(utc=now.isoformat(),sitemap=len(root),invalid=bad,over_limit=len(root)>1000,checked=len(checks),errors=sum(bool(v['errors']) for v in checks.values()),llms=llms)
save('status.json',report)
save('news.json',[rows[u] for u in urls])
page='<!doctype html><html lang="zh-Hant"><meta charset=utf-8><title>趣事新聞健檢</title><style>body{max-width:900px;margin:3rem auto;font:17px/1.7 sans-serif;color:#163451}li{margin:1em}</style><h1>趣事新聞健檢</h1><p>新聞地圖 %d 篇 · 已檢查 %d 篇 · 異常 %d 篇</p><ol>'%(len(root),len(checks),report['errors'])
(out/'index.html').write_text(page+''.join('<li><a href="'+u+'">'+escape(rows[u]['title'])+'</a> '+escape('、'.join(checks[u]['errors']) or '通過')+'</li>' for u in urls if u in checks)+'</ol></html>',encoding='utf8')
print(json.dumps(report))
