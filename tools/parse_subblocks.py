import re, json
lines=open('cols.txt').read().split('\n')
P=json.load(open('params.json'))
sub_re=re.compile(r'^\|\s+([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})\s*\|\s*(\S+)\s.*\[(\w+)\]\s*\|')
tables={}; cur=None
for L in lines:
    m=re.match(r'^\s*\*\s*\[(Patch|Patch2|Patch3)\]',L)
    if m: cur=m.group(1); tables[cur]=[]; continue
    if cur:
        m=sub_re.match(L)
        if m:
            a,n,d=m.groups(); b=[int(x,16) for x in a.split()]
            tables[cur].append({'off':b[0]*16384+b[1]*128+b[2],'name':n,'def':d})
        elif L.startswith('* [') : cur=None
missing=set()
for t,subs in tables.items():
    for s in subs:
        if s['def'] not in P: missing.add(s['def'])
print({k:len(v) for k,v in tables.items()}); print('missing defs',missing)
# size check
bad=0
seen=set()
for k,v in P.items():
    if id(v) in seen or v['size'] is None: continue
    if not v['params']: print('empty',k); continue
    last=max(p['off']+p['n'] for p in v['params'])
    if last!=v['size']: print('size mismatch',v['names'],last,v['size']); bad+=1
json.dump(tables,open('tables.json','w'),indent=0)
