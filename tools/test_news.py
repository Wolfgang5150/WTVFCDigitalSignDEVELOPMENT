import unittest, tempfile, shutil, datetime as dt, json
from pathlib import Path
from unittest.mock import patch
import collect_news as n
class NewsTests(unittest.TestCase):
 def setUp(self): self.c=n.read(n.ROOT/'news-config/sources.json')
 def a(self,title,source='Mon Valley Independent',url='https://monvalleyindependent.com/a',date='2026-12-16'): return dict(title=title,source=source,url=url,published=date,summary='')
 def test_classification(self):
  self.assertEqual(n.classify(self.a('Washington Township VFC Belle Vernon fire company'),self.c)[0],'station')
  self.assertIsNone(n.classify(self.a('Washington Township Volunteer Fire Company New Jersey'),self.c)[0])
  self.assertIsNone(n.classify(self.a('Station 42 fire department'),self.c)[0])
  self.assertEqual(n.classify(self.a('Monessen firefighters host toy drive'),self.c)[0],'regional')
  self.assertIsNone(n.classify(self.a('Scanner report Belle Vernon firefighters'),self.c)[0])
  self.assertEqual(n.classify(self.a('Pennsylvania firefighter grants announced'),self.c)[0],'state')
 def test_duplicate(self):
  a=self.a('Monessen firefighters host holiday toy drive');b=self.a(a['title'],url='https://triblive.com/news/a');self.assertEqual(len(n.merge([a,b])),1);self.assertEqual(len(n.merge([a,b])[0]['related']),1)
  self.assertEqual(n.canonical('https://www.triblive.com/a/?utm_source=x'), 'https://triblive.com/a')
 def test_feed(self):
  raw=b'<rss><channel><item><title>Monessen firefighters host toy drive</title><link>https://monvalleyindependent.com/a</link><pubDate>Wed, 16 Dec 2026 12:00:00 GMT</pubDate></item><item><title>Bad date</title><link>https://monvalleyindependent.com/b</link><pubDate>no</pubDate></item></channel></rss>'
  a,total=n.parse(raw,{'id':'test','kind':'rss','source':'MVI','url':'https://monvalleyindependent.com/feed/'},self.c,'2026-12-17');self.assertEqual(total,2);self.assertEqual(len(a),1);self.assertEqual(a[0]['category'],'regional')
 def test_failure_retention(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);shutil.copytree(n.ROOT/'news-config',r/'news-config');shutil.copytree(n.ROOT/'data',r/'data');now=dt.datetime(2026,12,17);n.run(True,r,now);old=n.read(r/'data/news.json');
   with patch.object(n,'fetch',side_effect=lambda s,c,t:(s['id'],[],{'ok':False,'error':'simulated'})):n.run(False,r,now)
   new=n.read(r/'data/news.json');self.assertEqual(old['articles'],new['articles']);self.assertEqual(old['updated'],new['updated']);self.assertEqual(new['status'],'partial')
 def test_expiration(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);shutil.copytree(n.ROOT/'news-config',r/'news-config');shutil.copytree(n.ROOT/'data',r/'data');n.run(True,r,dt.datetime(2027,4,1));self.assertTrue(all(a['category']=='station' for a in n.read(r/'data/news.json')['articles']))
if __name__=='__main__':unittest.main()
