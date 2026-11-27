import json,re,sys,time,urllib.request,xml.etree.ElementTree as ET
urls=[u.strip() for u in open('raw/urls.txt') if 'arxiv.org' in u]
ids=sorted({re.sub(r'v\d+$','',m.group(1)) for u in urls for m in [re.search(r'(\d{4}\.\d{4,5}(?:v\d+)?)',u)] if m})
print(len(ids))
ns={'a':'http://www.w3.org/2005/Atom'};out={}
for i in range(0,len(ids),50):
    q='http://export.arxiv.org/api/query?max_results=60&id_list='+','.join(ids[i:i+50])
    req=urllib.request.Request(q,headers={'User-Agent':'course-notes-builder/0.1'})
    x=ET.fromstring(urllib.request.urlopen(req,timeout=60).read())
    for e in x.findall('a:entry',ns):
        aid=re.sub(r'v\d+$','',e.find('a:id',ns).text.rsplit('/',1)[-1])
        out[aid]={'title':' '.join(e.find('a:title',ns).text.split()),'abstract':' '.join(e.find('a:summary',ns).text.split()),'year':e.find('a:published',ns).text[:4],'authors':[a.find('a:name',ns).text for a in e.findall('a:author',ns)][:6]}
    print(i,len(out));time.sleep(4)
json.dump(out,open('raw/arxiv.json','w'),ensure_ascii=False,indent=0)
