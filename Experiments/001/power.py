"""OneNation E001. Run python power.py with NumPy 2.3.5. No human data."""
from pathlib import Path
import json, platform
import numpy as np

def passed(y, n, a, total):
    return ((y+n+a)*2>=total) & (3*y>=total) & (y>n)

def sources(history, u, mode):
    # Draw once per reader from the distribution conditional on excluding self.
    size = len(u)
    if mode=='rotation':
        order = np.argsort(u)
        src = np.empty(size, dtype=int)
        src[order] = np.roll(order, 1)
        return src
    if mode=='uniform':
        w = np.ones(size)
    else:
        w = history + (10. if mode=='weak' else 1.)
    end = w.cumsum()
    q = u*(end[-1]-w)
    return np.searchsorted(end, q + w*(q>=end-w), side='right')

def concentration(x):
    if not x.sum(): return None
    s=x/x.sum()
    return dict(top1=float(np.sort(s)[-max(1,len(x)//100):].sum()*100),
                effective=float(1/(s@s)), covered=int((x>0).sum()))

def run(seed, mode, copy=.20, size=1000, rounds=100):
    rng=np.random.default_rng(seed)
    hist=np.zeros(size,dtype=int)
    flips=np.zeros_like(hist)
    pivotal=np.zeros_like(hist)
    windows=[]
    win=np.zeros_like(hist)
    decisions=changed=0
    for t in range(rounds):
        p=rng.uniform(.4,.6)
        pref=rng.random(size)<p
        act=rng.random(size)
        follows=rng.random(size)<copy
        src=sources(hist,rng.random(size),mode)
        assert np.all(src!=np.arange(size))
        hist+=np.bincount(src,minlength=size)
        active=act<.72
        abst=int(((act>=.72)&(act<.8)).sum())
        final=np.where(follows,pref[src],pref)
        moved=active & (final!=pref)
        impact=np.bincount(src[moved],minlength=size)
        flips+=impact
        win+=impact
        yes=int((active&final).sum())
        no=int(active.sum())-yes
        base=int((active&pref).sum())
        result=passed(yes,no,abst,size)
        decisions+=int(result)
        changed+=int(result!=passed(base,yes+no-base,abst,size))
        # Mute each author's message separately. The author's ballot remains.
        delta=np.where(pref,impact,-impact)
        pivotal+=(passed(yes-delta,no+delta,abst,size)!=result)
        if (t+1)%20==0:
            windows.append(win.copy())
            win.fill(0)
    assert hist.sum()==rounds*size
    leaders=np.argsort(-windows[0],kind='stable')[:max(1,size//100)]
    last=windows[-1]
    return dict(seed=seed,arm=mode,copy=copy,attention=concentration(hist),
        influence=concentration(flips),switches=int(flips.sum()),
        decisive=concentration(pivotal),author_rounds=int(pivotal.sum()),
        decisions_different=changed, passed=decisions,
        blocks=[concentration(w) for w in windows],
        retained_share=float(last[leaders].sum()*100/last.sum()) if last.sum() else None)

def analyze(rows):
    out={}
    for arm in dict.fromkeys(x['arm'] for x in rows):
        a=[x for x in rows if x['arm']==arm]
        stats={}
        for path in ('attention.top1','influence.top1','influence.effective','retained_share','decisions_different','author_rounds','switches','decisive.top1','passed'):
            vals=[]
            for x in a:
                for k in path.split('.'): x=x[k] if x is not None else None
                if x is not None: vals.append(x)
            stats[path]=dict(mean=float(np.mean(vals)),p05=float(np.quantile(vals,.05)),p95=float(np.quantile(vals,.95)),n=len(vals)) if vals else None
        stats['trend']=[float(np.mean([x['blocks'][j]['top1'] for x in a])) for j in range(5)] if a[0]['copy'] else None
        out[arm]=stats
    groups={(x['arm'],x['seed']):x for x in rows}
    pairs=[groups['feedback',s]['influence']['top1']-groups['uniform',s]['influence']['top1'] for s in SEEDS]
    out['paired_pp']=dict(mean=float(np.mean(pairs)),positive=int((np.array(pairs)>0).sum()),p05=float(np.quantile(pairs,.05)),p95=float(np.quantile(pairs,.95)))
    return out

SEEDS=range(100,130)
if __name__=='__main__':
    assert passed(14,6,2,40) and not passed(13,6,3,40)
    assert not passed(2,1,48,100) and not passed(20,20,0,40)
    assert concentration(np.zeros(100)) is None
    assert run(100,'uniform',size=100)==run(100,'uniform',size=100)
    rows=[]
    for seed in SEEDS:
        for mode in ('uniform','feedback','rotation','weak','zero'):
            r=run(seed,'feedback' if mode=='zero' else mode,0 if mode=='zero' else .2)
            r['arm']=mode
            if mode=='zero': assert r['switches']==r['author_rounds']==r['decisions_different']==0
            rows.append(r)
    result=dict(python=platform.python_version(),numpy=np.__version__,size=1000,rounds=100,seeds=list(SEEDS),summary=analyze(rows),runs=rows)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf8')
    for k,v in result['summary'].items():print(k,v)

