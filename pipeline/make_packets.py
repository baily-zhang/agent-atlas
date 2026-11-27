import json,sys,os,re
sys.path.insert(0,'pipeline');from terms_seed import TERMS,MODULES
st=json.load(open('build/stats.json'))['stats'];ex=json.load(open('build/excerpts.json'));ax=json.load(open('raw/arxiv.json'))
def papers(t):
    names=[a.lstrip('=') for a in t[3] if a.lstrip('=')[:1].isupper() and len(a.lstrip('='))>3]+[t[1].split(' (')[0]]
    out=[]
    for aid,m in ax.items():
        if any(re.search(r'\b'+re.escape(n)+r'\b',m['title'],re.I) for n in names):
            out.append({'arxiv':aid,'title':m['title'],'abstract':m['abstract'][:900]})
    return out[:3]
batches={'pilot':['rlvr','grpo','dapo','rler','dr-tulu','agentir','reward-hacking','compaction','skills','harness']}
order=[t for t in TERMS if t[0] not in batches['pilot']]
groups={}
for t in order: groups.setdefault(t[4],[]).append(t[0])
for mod,ids in groups.items():
    for k in range(0,len(ids),19): batches[f'{mod}{k//19+1}']=ids[k:k+19]
os.makedirs('build/packets',exist_ok=True);os.makedirs('build/glossary',exist_ok=True)
T={t[0]:t for t in TERMS}
for b,ids in batches.items():
    pk=[{'id':i,'en':T[i][1],'zh':T[i][2],'module':MODULES[T[i][4]][1],'aliases':[a.lstrip('=') for a in T[i][3]],'related':T[i][7],
         'measured':{'mentions':st[i]['mentions'],'lectures':sorted(st[i]['per'].keys())},'slide_excerpts':ex[i][:10],'arxiv':papers(T[i])} for i in ids]
    json.dump(pk,open(f'build/packets/{b}.json','w'),ensure_ascii=False,indent=1)
    print(b,len(ids))
