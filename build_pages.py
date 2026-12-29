import json, re, datetime as dt, urllib.request as req, urllib.parse as parse, html, csv, email.utils as mail
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import defaultdict
from html import escape as esc
site='https://havefun.buzz/'
root='https://yuyu19761121.github.io/havefun-open-news/'
now=dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
out=Path('public');out.mkdir(exist_ok=True)
def fetch(path):
    with req.urlopen(req.Request(site+path,headers={'User-Agent':'Havefun-Open-News/1.0'}),timeout=20) as r:
        return r.read(8000000)
def api(path):return json.loads(fetch('wp-json/wp/v2/'+path))
def save(path,body): (out/path).write_text(body,encoding='utf8')
def data(path,x):save(path,json.dumps(x,ensure_ascii=False,indent=1))
def batches(ids):
    ids=sorted(ids)
    for i in range(0,len(ids),60):yield ','.join(map(str,ids[i:i+60]))
rows={}
for node in ET.fromstring(fetch('sitemap-hourly-news.xml')):
    u=node.findtext('{*}loc','');m=re.fullmatch(r'https://havefun\.buzz/archives/(\d+)/?',u)
    t=node.findtext('.//{*}title','').strip();s=node.findtext('.//{*}publication_date','')
    if not m or not s or not t:continue
    when=dt.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(now.tzinfo)
    if 0<=(now-when).total_seconds()<=172800:rows[int(m[1])]=dict(title=t,url=u,date=when.isoformat())
assert rows,'Empty news sitemap'
ids={};names={}
for b in batches(rows):
    for p in api('posts?per_page=60&_fields=id,categories&include='+b):
        if p['id'] in rows:ids[p['id']]=p['categories']
for b in batches({k for v in ids.values() for k in v}):
    for c in api('categories?per_page=60&_fields=id,name&include='+b):names[c['id']]=html.unescape(c['name'])
groups=defaultdict(list);allnews=[]
for i in sorted(ids,key=lambda i:rows[i]['date'],reverse=True):
    a=rows[i];a['categories']=[names[k] for k in ids[i] if k in names] or ['未分類'];allnews.append(a)
    for k in ids[i] or [0]:groups[k].append(a)
assert len(allnews)>=len(rows)*0.90 and names,'Category mapping incomplete'
data('news.json',allnews)
nav={str(k):dict(name=names.get(k,'未分類'),count=len(v),file='category-%s.json'%k) for k,v in groups.items()}
data('categories.json',nav)
with (out/'news.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['台灣時間','分類','新聞標題','原文網址'])
    for a in allnews:w.writerow([("'"+s if s.lstrip().startswith(('=','+','-','@')) else s) for s in [a['date'],'、'.join(a['categories']),a['title'],a['url']]])
def feed(items,slug,label):
    rss=ET.Element('rss',version='2.0');ch=ET.SubElement(rss,'channel')
    for k,v in [('title','趣事頭條新聞｜'+label),('link',root),('description','最近 48 小時新聞')]:ET.SubElement(ch,k).text=v
    for a in items[:60]:
        it=ET.SubElement(ch,'item')
        for k,v in [('title',a['title']),('guid',a.get('id',a['url'])),('link',a['url']),('pubDate',mail.format_datetime(dt.datetime.fromisoformat(a['date']))),('category',label)]:ET.SubElement(it,k).text=v
    ET.ElementTree(rss).write(out/(slug+'.xml'),encoding='utf-8',xml_declaration=True)
    ET.parse(out/(slug+'.xml'))
css='body{background:#f6f5f0;color:#142f42;margin:0 auto;padding:25px 5%;max-width:1060px;font:17px/1.65 system-ui}a{color:inherit;text-decoration:none}a:hover{text-decoration:underline}header{border-top:6px solid #17394d;border-bottom:1px solid #9fadaf;padding:18px 0}header a{font-weight:bold}h1{font-size:clamp(30px,5vw,55px);margin:18px 0 0}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}nav a{padding:4px 11px;border:1px solid #bdc8c8;border-radius:4px;font-size:14px}nav a.on{background:#16374a;color:white}article{padding:16px 0;border-bottom:1px solid #ccd3d2}article>a{display:block;font-weight:650;font-size:20px}small,time{color:#426571;font-size:14px}time{color:#ae4727;font-weight:700}input{box-sizing:border-box;border:1px solid #9eaaae;padding:12px;width:100%;font:inherit;background:white}footer{margin:32px 0}'
links=[('index','全部',allnews)]+[('category-'+str(k),names.get(k,'未分類'),v) for k,v in sorted(groups.items(),key=lambda kv:-len(kv[1]))]
for slug,label,items in links:
    key='news' if slug=='index' else slug
    if slug!='index':data(key+'.json',items)
    feed(items,key,label)
    page='<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(label)+'｜趣事頭條新聞索引</title><link rel="alternate" type="application/rss+xml" href="'+key+'.xml"><style>'+css+'</style><header><a href="https://havefun.buzz/">趣事頭條新聞 ↗</a>　 /　公開資料庫</header><main><h1>'+esc(label)+'新聞</h1><small>近 48 小時 · '+str(len(items))+' 篇　台灣時間 '+now.strftime('%m/%d %H:%M')+' 更新</small><nav>'
    for s,l,v in links:page+='<a class="'+('on' if slug==s else '')+'" href="'+s+'.html">'+esc(l)+' '+str(len(v))+'</a>'
    page+='</nav><input type="search" placeholder="搜尋標題或分類" aria-label="搜尋標題或分類"><nav><a href="'+key+'.xml">訂閱 RSS</a><a href="'+key+'.json">下載 JSON</a><a href="news.csv">全部 CSV</a></nav>'
    for a in items:
        url=a['url']+'?utm_source=github&utm_medium=referral&utm_campaign=news_index'
        page+='<article><time>'+a['date'][5:16].replace('T',' ')+'</time>　<small>'+esc(' · '.join(a['categories']))+'</small><a href="'+esc(url)+'">'+esc(a['title'])+'</a></article>'
    page+='<footer>新聞內容及更新以原文為準。時間均為台灣時間。</footer></main><script>document.querySelector("input").oninput=e=>document.querySelectorAll("article").forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(e.target.value.toLowerCase()))</script></html>'
    save(slug+'.html',page)
print('Published dataset:',len(allnews),'categories:',len(groups),'unmatched:',len(rows)-len(allnews))

# Public syndication feeds. Posting credentials stay with the subscriber.
for platform in ('threads','x','telegram','bluesky','mastodon'):
    batch=[]
    for item in allnews[:60]:
        url=item['url']+'?'+parse.urlencode(dict(utm_source=platform,utm_medium='social',utm_campaign='havefun_news'))
        tag=re.sub(r'[^\w]','',item['categories'][0])[:14]
        title=item['title'].strip().replace('\n',' ')
        text={'threads':title+'\n\n#'+tag+' #趣事頭條新聞','x':title[:89]+' #'+tag,'telegram':'【'+tag+'】\n'+title,'bluesky':title[:125]+' #'+tag,'mastodon':'#'+tag+' ｜ '+title}[platform]
        batch.append(dict(id=item['url'],title=text,url=url,date=item['date'],categories=item['categories']))
    data(platform+'.json',batch)
    feed(batch,platform,'趣事頭條 '+platform)
    assert len({a['id'] for a in batch})==len(batch)
