import json, re
P=json.load(open('params.json')); T=json.load(open('tables.json'))
lines=open('cols.txt').read().split('\n')
# ---- top-level map (system + areas)
top=[]; 
for L in lines[:400]:
    m=re.match(r'^\|\s*([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})\s*\|\s*(.*?)\s*\[(\w+)\]\s*\|',L)
    if m:
        b=[int(x,16) for x in m.group(1).split()]
        top.append({'addr':((b[0]*128+b[1])*128+b[2])*128+b[3],'name':m.group(2).strip(),'def':m.group(3)})
# ---- note expansion
rng=re.compile(r'^(.*?)(-?\+?\d+(?:\.\d+)?)([^\d\s-][^-]*?)?\s+-\s+(?:\1)?(-?\+?\d+(?:\.\d+)?)(\S*)$')
def fmtnum(x,dec,plus):
    s=('%.*f'%(dec,x)); 
    if plus and x>0: s='+'+s
    return s
def expand(txt,count):
    m=re.match(r'^OFF, CC# 1 - CC#31, CC#64 - CC#95$',txt)
    if m and count==64: return ['OFF']+['CC#%d'%i for i in range(1,32)]+['CC#%d'%i for i in range(64,96)]
    m=re.match(r'^(.*?),\s*([A-Z]+-)(\d+) - (\d+)$',txt)
    if m:
        pre=[t.strip() for t in m.group(1).split(',')]; a,b=int(m.group(3)),int(m.group(4))
        out=pre+[m.group(2)+str(i) for i in range(a,b+1)]
        if len(out)==count: return out
    m=re.match(r'^(.*?),\s*(USER) ?(\d+) - USER ?(\d+)$',txt)
    if m:
        pre=[t.strip() for t in m.group(1).split(',')]
        out=pre+['USER %d'%i for i in range(int(m.group(3)),int(m.group(4))+1)]
        if len(out)==count: return out
    toks=[t.strip() for t in txt.split(',') if t.strip()]
    kinds=[]
    for t in toks:
        m=rng.match(t)
        kinds.append(m)
    nr=sum(1 for k in kinds if k); fixed=len(toks)-nr
    if nr!=1 or count-fixed<2: return None
    rc=count-fixed; out=[]
    for t,m in zip(toks,kinds):
        if not m: out.append(t); continue
        pre,a,u1,b,u2=m.groups(); u=(u1 or u2 or '')
        dec=len(a.split('.')[1]) if '.' in a else (len(b.split('.')[1]) if '.' in b else 0)
        plus='+' in b
        fa,fb=float(a.replace('+','')),float(b.replace('+',''))
        step=(fb-fa)/(rc-1)
        if dec==0 and abs(step-round(step))>1e-9: return None
        for i in range(rc): out.append(pre+fmtnum(fa+i*step,dec,plus)+u)
    return out if len(out)==count else None
fixed=0
uniq={}
for k,v in P.items(): uniq[id(v)]=v
for v in uniq.values():
    for p in v['params']:
        if 'min' not in p: continue
        cnt=len(p['vals']) if 'vals' in p else p['max']-p['min']+1
        if p.get('note') and not p['labels']:
            e=expand(p['note'],cnt)
            if e: p['labels']=e; del p['note']; fixed+=1
        if p.get('note','').startswith('[') : p['unit']=p.pop('note').strip('[]')
print('expanded',fixed)
# ---- expand elided rows
def clone_series(params, name_pat, first_off, count, step, template):
    out=[]
    for i in range(count):
        q=dict(template); q['off']=first_off+i*step; q['name']=name_pat%(i+1); out.append(q)
    return out
efct=P['PatchEfct']; ps=[p for p in efct['params'] if not p['name'].startswith('CHAIN ELEMENT')]
tmpl=[p for p in efct['params'] if p['name']=='CHAIN ELEMENT1'][0]
chain_labels="COMPRESSOR,DISTORTION 1,DISTORTION 2,AIRD PREAMP 1,AIRD PREAMP 2,NOISE SUPPRESSOR 1,NOISE SUPPRESSOR 2,FX 1,FX 2,FX 3,EQUALIZER 1,EQUALIZER 2,EQUALIZER 3,EQUALIZER 4,CHORUS,DELAY 1,DELAY 2,DELAY 3,DELAY 4,MASTER DELAY,FX4,REVERB,FOOT VOLUME,PEDAL FX,SEND/RETURN 1,SEND/RETURN 2,LOOPER,SUB SP.SIMULATOR L,SUB SP.SIMULATOR R,MAIN SP.SIMULATOR L,MAIN SP.SIMULATOR R,BYPASS SUB L,BYPASS SUB R,BYPASS MAIN L,BYPASS MAIN R,DIVIDER 1,BRANCH SPLIT1,MIXER 1,DIVIDER 2,BRANCH SPLIT2,MIXER 2,DIVIDER 3,BRANCH SPLIT3,MIXER 3,(RESERVED),SUB OUT L,SUB OUT R,MAIN OUT L,MAIN OUT R".split(',')
tmpl=dict(tmpl); tmpl['labels']=chain_labels; tmpl.pop('note',None); tmpl['chain']=1
ps+= clone_series(None,'CHAIN ELEMENT%d',tmpl['off'],49,1,tmpl)
ps.sort(key=lambda p:p['off']); efct['params']=ps
# sub-block list with assign expansion
subs={}
for area,lst in T.items():
    out=[]
    for s in lst:
        if s['def']=='Assign': continue
        if s['def']=='StompBoxName': continue
        out.append({'off':s['off'],'name':s['name'].replace('(*)',''),'def':s['def']})
    if area=='Patch':
        for i in range(16): out.append({'off':0x180+i*0x40,'name':'assign%d'%(i+1),'def':'Assign'})
    out.sort(key=lambda s:s['off']); subs[area]=out
# bass extensions: attach to parent sub-blocks
FXT=['AGSim','AcReso','AWah','Chorus','CVibe','Comp','Defretter','Feedbacker','Flanger','Harmonist','Humanizer','Octave','Overtone','Pan','Phaser','PitchShift','RingMod','Rotary','SitarSim','Slicer','SlowGear','SoundHold','SBend','TWah','Tremolo','Vibrato','ChorusBass','DefretterBass','FlangerBass','OctaveBass','SlowGearBass','TWahBass','Dist','MasteringFx']
defs={}
for k,v in P.items():
    if k in ('Patch','Patch2','Patch3','StompBoxCommon','StompBoxCommon2','StompBoxCommon3'): continue
    size=v['size'] or 0
    end=max([p['off']+p['n'] for p in v['params']] or [0])
    defs[k]={'size':max(size,end),'params':v['params']}
# blocks whose params begin past offset 0 (bass ext) -> read size = end
json.dump({'top':top,'subs':subs,'defs':defs,'fxTypes':FXT},open('gt1000map.json','w'),separators=(',',':'))
print('map:', len(top), 'top-level blocks', {a:len(s) for a,s in subs.items()})
left=[(k,p['name'],p['note'][:60]) for k,v in defs.items() for p in v['params'] if p.get('note')]
print(len(left), 'parameters left as internal values')
