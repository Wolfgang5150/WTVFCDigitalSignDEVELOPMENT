#!/usr/bin/env python3
"""Portable RSS collector. No third-party Python packages required."""
import argparse, concurrent.futures, datetime as dt, email.utils, hashlib, html, json, re, time, urllib.request, urllib.parse, urllib.robotparser, xml.etree.ElementTree as ET
from pathlib import Path
from difflib import SequenceMatcher
ROOT=Path(__file__).resolve().parents[1]
CATS=('station','regional','state')
def read(p): return json.loads(p.read_text())
def write(p,obj):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');tmp.replace(p)
def clean(s): return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s or '')).split())
def norm(s): return ' '.join(re.findall(r'[a-z0-9]+',s.lower()))
def has(text,terms): return any(re.search(r'(?<!\w)'+re.escape(norm(t))+r'(?!\w)',norm(text)) for t in terms)
def host(url): return (urllib.parse.urlsplit(url).hostname or '').lower().removeprefix('www.')
def allowed(url,c):
 try:return urllib.parse.urlsplit(url).scheme=='https' and any(host(url)==h or host(url).endswith('.'+h) for h in c['allowed_hosts'])
 except ValueError:return False
def canonical(url):
 p=urllib.parse.urlsplit(url);q=[(k,v) for k,v in urllib.parse.parse_qsl(p.query) if not k.startswith('utm_') and k not in ('fbclid','gclid')];return urllib.parse.urlunsplit(('https',host(url),p.path.rstrip('/') or '/',urllib.parse.urlencode(sorted(q)),''))
def ident(a): return hashlib.sha256(canonical(a['url']).encode()).hexdigest()[:20]
def day(s):
 try:
  try: return dt.date.fromisoformat(s[:10]).isoformat()
  except ValueError:return email.utils.parsedate_to_datetime(s).date().isoformat()
 except (ValueError,TypeError,AttributeError,OverflowError):return None
def classify(a,c):
 text=a['title']+' '+a.get('summary','');geo=has(text,c['station_geo']);station=has(text,c['station_aliases']);fire=has(text,c['fire_terms']);region=has(text,c['region']);state=has(text,['Pennsylvania','PA']) or host(a.get('publisher_url',a['url'])) in ('pa.gov','paauditor.gov');official=host(a.get('publisher_url',a['url'])) in ('rtfd.us','rostravercentral.com','washingtontownshipfayettecounty.org');score=0
 if has(text,c['excluded_terms']) or 'newsbreak' in a['source'].lower():return None,0,'dispatch or unreliable content'
 if station and geo and fire:return 'station',100,'station name and geography'
 if station:return None,0,'ambiguous station reference'
 if has(text,['Washington Township','Washington Twp']):return None,0,'ambiguous township'
 if fire and (region and (state or official or has(text,['Mon Valley','Belle Vernon','Monessen','Rostraver','Charleroi','Monongahela','Fayette City']))) :return 'regional',70,'regional fire service'
 if fire and state and has(text,c['state_topics']+['grants','regulations','audits','laws','recruitment']):return 'state',60,'state fire service policy'
 return None,0,'insufficient evidence'
def parse(raw,s,c,today):
 if len(raw)>4_000_000 or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('unsafe XML')
 root=ET.fromstring(raw);tag=lambda n:n.tag.rsplit('}',1)[-1];items=[n for n in root.iter() if tag(n) in ('item','entry')];out=[]
 if tag(root) not in ('rss','feed','RDF'):raise ValueError('not an RSS/Atom feed')
 for n in items[:c['max_items_per_feed']]:
  def get(*names):return next((x.text or '' for x in n if tag(x) in names),'')
  source=next((x for x in n if tag(x)=='source'),None);puburl=source.attrib.get('url','') if source is not None else s['url'];publisher=clean(source.text if source is not None else s.get('source',''));url=get('link');url=url or next((x.attrib.get('href','') for x in n if tag(x)=='link' and x.attrib.get('rel','alternate')=='alternate'),'');title=clean(get('title'));published=day(get('pubDate','published','updated','date'));summary=clean(get('description','summary')) if s['kind']!='google' else ''
  if publisher and title.endswith(' - '+publisher):title=title[:-len(publisher)-3]
  if not title or not published or published>today or published<'1900-01-01' or not publisher:continue
  if s['kind']=='google':
   if not allowed(puburl,c) or host(url)!='news.google.com' or not url.startswith('https://'):continue
  elif not allowed(url,c):continue
  a=dict(title=title[:400],url=url,source=publisher[:150],publisher_url=puburl,published=published,summary=summary[:1000],incident_date=None)
  a['category'],a['score'],a['reason']=classify(a,c);a['summary']='';a['id']=ident(a);a['feed']=s['id'];a['review_reason']='Verify original article and publication date; resolve aggregator link; check event/grant expiration and local involvement.'
  out.append(a)
 return out,len(items)
def fetch(s,c,today):
 # Only public RSS endpoints configured by administrators. No scraping or paywall bypass.
 req=urllib.request.Request(s['url'],headers={'User-Agent':'WTVFC-News/1.0 (public RSS reader)','Accept':'application/rss+xml,application/atom+xml,application/xml,text/xml'})
 for i in range(c['retries']+1):
  try:
   with urllib.request.urlopen(req,timeout=c['timeout']) as f: raw=f.read(4_000_001)
   a,n=parse(raw,s,c,today);return s['id'],a,{'ok':True,'entries':n,'candidates':len(a)}
  except Exception as e:
   error=str(e)[:200]
   if i<c['retries']:time.sleep(1+i)
 return s['id'],[],{'ok':False,'error':error}
def similarity(a,b):
 x,y=norm(a['title']),norm(b['title']);return x==y or (abs((dt.date.fromisoformat(a['published'])-dt.date.fromisoformat(b['published'])).days)<=3 and len(x)>25 and SequenceMatcher(None,x,y).ratio()>=.83)
def merge(articles):
 out=[]
 for a in sorted(articles,key=lambda x:(bool(x.get('pinned')),x['published']),reverse=True):
  match=next((b for b in out if canonical(a['url'])==canonical(b['url']) or similarity(a,b)),None)
  if match:
   if canonical(a['url'])!=canonical(match['url']):
    rel=match.setdefault('related',[])
    if not any(x['url']==a['url'] for x in rel):rel.append({k:a[k] for k in ('title','url','source')})
  else:out.append(a)
 return out
def run(offline=False,root=ROOT,now=None):
 today=(now or dt.datetime.now(dt.timezone.utc)).date().isoformat();c=read(root/'news-config/sources.json');ed=read(root/'news-config/editorial.json');p=root/'data/news.json';old=read(p) if p.exists() else {'articles':[]};qpath=root/'news-config/review-queue.json';queue=read(qpath) if qpath.exists() else {};reports={};candidates=[]
 if not offline:
  with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
   for key,items,report in pool.map(lambda s:fetch(s,c,today),[s for s in c['sources'] if s['enabled']]):reports[key]=report;candidates.extend(items)
 for a in candidates:
  if a['category'] or has(a['title'],c['station_aliases']):queue[a['id']]=a
 removed=set(ed.get('removed',[]));over=ed.get('overrides',{});existing={ident(a):a for a in old.get('articles',[])}
 sources={s['id']:s for s in c['sources']}
 for a in candidates:
  source=sources[a['feed']]
  if source.get('auto_publish') is True and source.get('validation')=='verified' and source['kind']=='rss' and a['category'] in ('regional','state') and a['score']>=60 and not has(a['title'],['grant','application','event','fundraiser','registration','deadline','dispatch','responded','incident','accident','fire dwelling','structure fire']) and allowed(a['url'],c):
   existing[a['id']]={**a,'approved':True}
   queue.pop(a['id'],None)
 for a in ed.get('manual',[]):
  if a.get('approved'):existing[ident(a)]={**a,'id':ident(a)}
 for k,o in over.items():
  if k in queue and o.get('approved'):
   a={**queue[k],**o};a['id']=k;existing[k]=a
  elif k in existing:existing[k]={**existing[k],**o}
 published=[]
 for k,a in existing.items():
  if k in removed or a['url'] in removed or a.get('approved') is False or a.get('category') not in CATS or not allowed(a['url'],c) or not day(a.get('published','')) or a['published']>today:continue
  if a.get('time_sensitive') and not day(a.get('expires','')):continue
  if a.get('expires') and a['expires']<today:continue
  # Retain regional/state items only for the configured period unless pinned.
  days=c['retention'][a['category']]
  if days is not None and not a.get('pinned') and (dt.date.fromisoformat(today)-dt.date.fromisoformat(a['published'])).days>days:continue
  im=a.get('image')
  if not (isinstance(im,dict) and im.get('approved') is True and isinstance(im.get('path'),str) and re.fullmatch(r'assets/images/news/[A-Za-z0-9_-]+\.(?:webp|jpg|jpeg|png)',im['path'],re.I) and (root/im['path']).is_file() and im.get('credit') and im.get('rights')):a.pop('image',None)
  published.append({k:v for k,v in a.items() if k in ('id','title','url','source','published','category','summary','incident_date','pinned','expires','related','approved','image')})
 status='seed' if offline else 'ok' if reports and all(x['ok'] for x in reports.values()) else 'partial'
 # Only advance displayed timestamp when a source actually succeeds, or on an editorial seed/update.
 updated=today if offline else dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC') if any(x['ok'] for x in reports.values()) else old.get('updated',today)
 write(p,dict(updated=updated,status=status,retention=c['retention'],limits=c['limits'],articles=merge(published)))
 # Queue is public on public GitHub: store public article metadata only; no private notes or credentials.
 write(qpath,{k:v for k,v in queue.items() if k not in removed and not over.get(k,{}).get('approved') and (dt.date.fromisoformat(today)-dt.date.fromisoformat(v['published'])).days<=180});write(root/'news-config/feed-health.json',reports)
 print(f'{len(published)} approved records; {len(candidates)} candidates; {sum(x["ok"] for x in reports.values())}/{len(reports)} feeds accessible')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--offline',action='store_true');p.add_argument('--as-of',help='ISO date for reproducible offline testing');a=p.parse_args();run(a.offline,now=dt.datetime.fromisoformat(a.as_of) if a.as_of else None)
