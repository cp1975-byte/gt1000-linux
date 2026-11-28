import re, json, sys
lines = open(sys.argv[1]).read().split('\n')
hdr_re = re.compile(r'^\s*\*\s*\[(.*)$')
row_re = re.compile(r'^\|(#?)\s*([0-9A-F]{2}(?: [0-9A-F]{2})+)\s*\|\s*([0-9a-z ]{9})\s*\|(.*)\|\s*$')
cont_re = re.compile(r'^\|\s*\|\s*\|(.*)\|\s*$')
size_re = re.compile(r'^\|\s*([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})\s*\|\s*Total Size')
blocks = {}
cur = None; pend_hdr = None; nib = []
def b2i(s):
    v=0
    for x in s.split(): v=v*128+int(x,16)
    return v
i=0
while i < len(lines):
    L = lines[i]
    m = hdr_re.match(L)
    if m:
        h = m.group(1)
        while ']' not in h and i+1 < len(lines):
            i+=1; h += ' '+lines[i].strip()
        h = h.split(']')[0]
        names = [n.strip().replace('(*)','').replace('(**)','') for n in h.split(',') if n.strip()]
        cur = {'names': names, 'params': [], 'size': None}
        for n in names: blocks[n] = cur
        nib=[]; i+=1; continue
    if cur is None: i+=1; continue
    m = size_re.match(L)
    if m:
        cur['size'] = b2i(m.group(1)); cur=None; i+=1; continue
    m = row_re.match(L)
    if m:
        hash_, addr, bits, desc = m.groups()
        off = b2i(addr)
        desc = desc.rstrip()
        if hash_:
            nib = [off]
        elif nib and not desc.strip():
            pass
        if desc.strip()=='' :
            i+=1; continue
        mm = re.match(r'^\s*(.*?)\s*\(([-0-9, ]+)\)\s*$', desc)
        if not mm:
            # name without range (e.g. long name wrapped) - store raw
            cur['params'].append({'off': nib[0] if nib else off, 'name': desc.strip(), 'n': (off-nib[0]+1) if nib else 1, 'raw': True, 'labels': []})
            nib=[]; i+=1; continue
        name, rng = mm.groups()
        if '-' in rng and ',' not in rng:
            a,b = [int(x) for x in re.split(r'\s+-\s+', rng.strip())] if ' - ' in rng else (int(rng),int(rng))
            vals=None
        elif ',' in rng:
            vals=[int(x) for x in rng.split(',')]; a,b=min(vals),max(vals)
        else:
            a=b=int(rng); vals=None
        start = nib[0] if nib else off
        p = {'off': start, 'n': off-start+1, 'name': name.strip(), 'min': a, 'max': b, 'labels': []}
        if vals: p['vals']=vals
        cur['params'].append(p); nib=[]
        i+=1; continue
    m = cont_re.match(L)
    if m and cur['params']:
        t = m.group(1).strip()
        if t: cur['params'][-1].setdefault('_txt', []).append(t)
    i+=1

num_re = re.compile(r'^(-?\+?[0-9.]+)\s+-\s+(?:-?\+?[0-9.]+\s+-\s+)?(-?\+?[0-9.]+)\s*(\[.*\])?$')
for b in {id(v):v for v in blocks.values()}.values():
    for p in b['params']:
        txt = ' '.join(p.pop('_txt', []))
        if not txt: continue
        # keep only first paragraph-ish (labels lines come right after); notes start with quotes or long prose
        cnt = p['max']-p['min']+1 if 'min' in p else 0
        if 'vals' in p: cnt=len(p['vals'])
        labs = [x.strip() for x in txt.split(',')]
        nm = num_re.match(txt)
        if nm and ',' not in txt:
            lo, hi, unit = nm.groups()
            lo=float(lo.replace('+','')); hi=float(hi.replace('+',''))
            if cnt>1:
                p['disp'] = {'lo':lo,'hi':hi,'unit':(unit or '').strip('[]'),'dec': 1 if '.' in txt.split()[0] else 0}
        elif len(labs)==cnt:
            p['labels']=labs
        else:
            # try: labels are first cnt items (notes appended)
            if len(labs) > cnt > 1:
                p['labels'] = labs[:cnt]; p['note']=txt
            else:
                p['note']=txt
uniq = {}
for k,v in blocks.items(): uniq[k]=v
json.dump(uniq, open(sys.argv[2],'w'), indent=0)
seen=set(); tot=0
for k,v in blocks.items():
    if id(v) in seen: continue
    seen.add(id(v)); tot+=len(v['params'])
    if v['size'] is None: print('NO SIZE', v['names'])
print(len(blocks),'names', tot,'params')
