import json,re,sys
s=open(sys.argv[1],encoding='utf8').read()
def grab(name):
    i=s.find(name+'=[');j=i+len(name)+1;d=0;q=None;k=j
    while k<len(s):
        c=s[k]
        if q:
            if c=='\\':k+=2;continue
            if c==q:q=None
        elif c in '"\'`':q=c
        elif c in '[{':d+=1
        elif c in ']}':
            d-=1
            if d==0:return s[j:k+1]
        k+=1
def tojson(src):
    src=re.sub(r'([{,])\s*([A-Za-z_$][\w$]*)\s*:',r'\1"\2":',src)
    src=src.replace('!0','true').replace('!1','false')
    return json.loads(src)
data=tojson(grab(sys.argv[2]))
json.dump(data,open(sys.argv[3],'w'),indent=1,ensure_ascii=False)
print(len(data))
