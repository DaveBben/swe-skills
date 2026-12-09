import json, glob, os, numpy as np
from scipy import stats
K='/tmp/swe-exp/keys'; rng=np.random.default_rng(7)
rows=[]; pairs=[]; fa={'sep':[], 'cb':[]}; fa1={'sep':[], 'cb':[]}; wb={'sep':[[],[]],'cb':[[],[]]}
for m in sorted(glob.glob(K+'/*/seed/blind.map.json')):
    d=os.path.dirname(m); names=json.load(open(m)); key={k['id']:k for k in json.load(open(d+'/key.json'))}
    r={}
    for arm in ('sep','cb'):
        p=d+f'/judge2-{names[arm]}.json'
        if not os.path.exists(p): r=None; break
        j2={f['id']:bool(f['found']) for f in json.load(open(p))['faults']}
        j1={f['id']:bool(f['found']) for f in json.load(open(d+f'/judge-{arm}.json'))['faults']}
        tests=[i for i,k in key.items() if k['kind']=='test']; code=[i for i,k in key.items() if k['kind']=='code']
        r[arm]=(np.mean([j2.get(i,False) for i in tests]), np.mean([j2.get(i,False) for i in code]), json.load(open(p))['unmatched_test_findings'])
        for i in key: pairs.append((j1.get(i,False), j2.get(i,False)))
        fa[arm]+=[j2.get(i,False) for i in tests]; fa1[arm]+=[j1.get(i,False) for i in tests]
        for i in tests: wb[arm][bool(key[i].get('needs_wrong_build'))].append(j2.get(i,False))
    if r: rows.append(r)
a=np.array([x for x,_ in pairs]); b=np.array([y for _,y in pairs])
po=(a==b).mean(); pe=a.mean()*b.mean()+(1-a.mean())*(1-b.mean())
print(f"judges agree on {po:.3f} of {len(a)} fault verdicts, Cohen's kappa {(po-pe)/(1-pe):.2f}")
def paired(name,x,y):
    d=np.array(x)-np.array(y); boot=[rng.choice(d,len(d)).mean() for _ in range(10000)]
    print(f"{name}: n={len(d)} separate {np.mean(x):.3f} combined {np.mean(y):.3f} diff {d.mean():+.3f} [{np.percentile(boot,2.5):+.3f}, {np.percentile(boot,97.5):+.3f}] Wilcoxon p={stats.wilcoxon(d).pvalue if np.any(d!=0) else 1:.5f} ({(d>0).sum()} up, {(d<0).sum()} down)")
paired('BLIND JUDGE recall of seeded test faults', [r['sep'][0] for r in rows],[r['cb'][0] for r in rows])
paired('BLIND JUDGE recall of seeded code faults', [r['sep'][1] for r in rows],[r['cb'][1] for r in rows])
paired('BLIND JUDGE unmatched test findings', [r['sep'][2] for r in rows],[r['cb'][2] for r in rows])
s=np.array(fa['sep']); c=np.array(fa['cb']); print('per fault, blind judge: only separate', int((s&~c).sum()), 'only combined', int((~s&c).sum()), 'McNemar p', stats.binomtest(int((s&~c).sum()), int((s&~c).sum()+(~s&c).sum())).pvalue)
for flag,name in ((1,'faults with a verified wrong build'),(0,'faults without one')):
    print(f"  {name}: n={len(wb['sep'][flag])} separate {np.mean(wb['sep'][flag]):.3f} combined {np.mean(wb['cb'][flag]):.3f}")
# both judges must agree it was found
both={arm: np.array(fa[arm]) & np.array(fa1[arm]) for arm in fa}
print('found by both judges: separate', both['sep'].mean().round(3), 'combined', both['cb'].mean().round(3), 'McNemar p', stats.binomtest(int((both['sep']&~both['cb']).sum()), int((both['sep']&~both['cb']).sum()+(~both['sep']&both['cb']).sum())).pvalue)
