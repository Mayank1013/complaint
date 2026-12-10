"""Synthetic cohort cube: age(5) x region(4) x income(5) x customer(2) x term(3) x channel(4).
Reconciles to the existing one-way cuts and the term x channel table. Run after gen_observed.py / gen_projected.py."""
import numpy as np, json, itertools, sys
SHAPE=(5,4,5,2,3,4)  # age, zone(W,N,S,E), income, buyer(first,existing), ppt, chan
def ipf(seed,margins,it=300):
    X=seed.astype(float).copy()
    for _ in range(it):
        for ax,t in margins:
            other=tuple(a for a in range(X.ndim) if a not in ax)
            cur=X.sum(axis=other); f=np.where(cur>0,np.array(t,float)/np.maximum(cur,1e-12),1)
            shp=[1]*X.ndim
            for k,a in enumerate(ax): shp[a]=X.shape[a]
            X*=f.reshape(shp)
    return X
def lr(v,tot):
    v=np.array(v,float);v=v*tot/v.sum();f=np.floor(v).astype(int);rem=int(tot-f.sum())
    for i in np.argsort(-(v-f))[:rem]: f[i]+=1
    return f
import numba
@numba.njit(cache=True)
def _anneal(X,lo,hi,binof,tg,cur,start,cells,seed,iters,T):
    np.random.seed(seed); nb=len(tg); nm=binof.shape[0]
    err=0
    for b in range(nb): err+=abs(cur[b]-tg[b])
    n=0
    while err>0 and n<iters:
        n+=1
        # pick a random bad bin
        c=np.random.randint(nb)
        t=0
        while cur[c]==tg[c] and t<nb: c=(c+1)%nb; t+=1
        if cur[c]==tg[c]: break
        d=-1 if cur[c]>tg[c] else 1
        k=start[c]+np.random.randint(start[c+1]-start[c]); cell=cells[k]
        v=X[cell]+d
        if v<lo[cell] or v>hi[cell]: continue
        delta=0
        for m in range(nm):
            bb=binof[m,cell]; e=cur[bb]-tg[bb]; delta+=abs(e+d)-abs(e)
        if delta<=0 or np.random.random()<np.exp(-delta/T):
            X[cell]=v
            for m in range(nm):
                cur[binof[m,cell]]+=d
            err+=delta
    return err
def rnd(F,margins,lo,hi,seed,iters=20_000_000):
    X=np.clip(np.rint(F).astype(np.int64),lo,hi).ravel(); shp=F.shape
    idx=np.indices(shp).reshape(len(shp),-1)
    binof=[];tg=[];off=0
    for ax,t in margins:
        t=np.array(t).ravel(); sh=[shp[a] for a in ax]
        b=np.ravel_multi_index(tuple(idx[a] for a in ax),sh)+off
        binof.append(b); tg.extend(t.tolist()); off+=len(t)
    binof=np.array(binof,dtype=np.int64); tg=np.array(tg,dtype=np.int64)
    cur=np.zeros(off,np.int64)
    for m in range(len(margins)): np.add.at(cur,binof[m],X)
    # cells per bin (CSR)
    pairs=[(binof[m],np.arange(X.size)) for m in range(len(margins))]
    allb=np.concatenate([p[0] for p in pairs]); allc=np.concatenate([p[1] for p in pairs])
    o=np.argsort(allb,kind='stable'); cells=allc[o].astype(np.int64)
    start=np.zeros(off+1,np.int64); start[1:]=np.cumsum(np.bincount(allb,minlength=off))
    err=1
    for rep,T in enumerate([0.4,0.3,0.25,0.2,0.15]):
        err=_anneal(X,lo.ravel().astype(np.int64),hi.ravel().astype(np.int64),binof,tg,cur,start,cells,seed+rep*7,iters,T)
        if err==0: break
    assert err==0,("rounding failed",err)
    return X.reshape(shp)
def build(name,nAge,nZone,nInc,nBuy,nP,nC,kZone,kBuy,kP,kC,XN,XK,seed):
    TOT=int(sum(nAge)); K=int(sum(kP)); XN=np.array(XN); XK=np.array(XK)
    A,Z,I,B,P,C=np.indices(SHAPE)
    # --- exposure seed (who buys what, where)
    sn=np.ones(SHAPE)
    sn*=np.where(B==0,np.array([1.5,1.25,1.0,.75,.55])[A],1)       # first-time skew young
    sn*=np.where((A>=3)&(I>=3),1.25,1)*np.where((A<=1)&(I<=1),1.2,1)  # income rises with age
    sn*=np.where((Z==1)&(C==3),1.3,1)*np.where((Z==2)&(C==1),1.2,1)*np.where((Z==3)&(C==0),1.15,1)
    sn*=np.where((B==0)&(P==2),1.2,1)*np.where((A>=3)&(P==0),1.15,1)
    N=ipf(sn,[((0,),nAge),((1,),nZone),((2,),nInc),((3,),nBuy),((4,),nP),((5,),nC),((4,5),XN)])
    # --- complaint-rate seed: single-factor effects + designed interactions
    r=np.array([.8,.95,1.05,1.15,1.35])[A]*np.array([1.0,1.15,.97,.97])[Z]*np.array([1.3,1.12,1.0,.88,.75])[I]*np.array([1.25,.88])[B]
    r=r*np.array([.6,1,1.32])[P]*np.array([.9,1.1,.5,1.35])[C]
    m=np.ones(SHAPE)
    m*=np.where((A>=3)&(Z==1)&(I<=2),1.7,1)                 # 50+, North, income under 20L
    m*=np.where((A>=3)&(I<=2)&(P==2),1.3,1)                 # seniors on lower income, long term
    m*=np.where((B==0)&(P==2),1.3,1)                        # first-time x long term
    m*=np.where((B==0)&(C==1)&(A>=1)&(A<=2),1.35,1)         # first-time 30-49 via bancassurance
    m*=np.where((A==4)&(C==3),1.5,1)                        # 60+ via direct/brokers
    m*=np.where((I<=1)&(P>=1),1.2,1)                        # low income x longer terms
    m*=np.where((Z==1)&(C==0),1.2,1)*np.where((Z==3)&(C==2),.85,1)
    kA=(N*r*m).reshape(5,-1).sum(1); kI=np.moveaxis(N*r*m,2,0).reshape(5,-1).sum(1)
    kAge=lr(kA,K); kInc=lr(kI,K)
    Kf=ipf(N*r*m*0.025,[((0,),kAge),((1,),kZone),((2,),kInc),((3,),kBuy),((4,),kP),((5,),kC),((4,5),XK)])
    Nr=rnd(N,[((0,),nAge),((1,),nZone),((2,),nInc),((3,),nBuy),((4,),nP),((5,),nC),((4,5),XN)],np.zeros(SHAPE,int),np.full(SHAPE,10**6),seed)
    Kr=rnd(Kf,[((0,),kAge),((1,),kZone),((2,),kInc),((3,),kBuy),((4,),kP),((5,),kC),((4,5),XK)],np.zeros(SHAPE,int),(Nr*.3).astype(int),seed+1)
    assert Nr.sum()==TOT and Kr.sum()==K and (Kr<=Nr).all()
    print(name,TOT,K,'age K',kAge.tolist(),'inc K',kInc.tolist())
    return Nr,Kr
obs=build('obs',[5500,11500,13500,12500,7000],[20000,12000,11000,7000],[7000,13000,15000,11000,4000],[21000,29000],[12000,23000,15000],[18000,20000,7000,5000],[480,330,270,170],[630,620],[180,575,495],[400,560,120,170],json.load(open('joint.json'))['XN'],json.load(open('joint.json'))['XK'],11)
prj=build('prj',[3600,8400,10000,11000,7000],[14400,10400,8800,6400],[4800,10400,12400,8800,3600],[16000,24000],[7200,14800,18000],[10000,16000,8000,6000],[369,306,231,166],[518,554],[108,370,594],[236,475,145,216],json.load(open('joint2.json'))['XN'],json.load(open('joint2.json'))['XK'],31)
json.dump({'obs':{'N':obs[0].ravel().tolist(),'K':obs[1].ravel().tolist()},'prj':{'N':prj[0].ravel().tolist(),'K':prj[1].ravel().tolist()}},open('cube.json','w'),separators=(',',':'))
# ---- diagnostics: discover segments the same way the app does
OPT=[ [('18–29',[0]),('30–39',[1]),('40–49',[2]),('50–59',[3]),('60+',[4]),('50+',[3,4])],
      [('West',[0]),('North',[1]),('South',[2]),('East',[3])],
      [('<5L',[0]),('5–10L',[1]),('10–20L',[2]),('20–50L',[3]),('50L+',[4]),('<20L',[0,1,2]),('<10L',[0,1])],
      [('First-time',[0]),('Existing',[1])],[('5–7y',[0]),('8–10y',[1]),('11–15y',[2])],[('Agency',[0]),('Banca',[1]),('Online',[2]),('Direct',[3])]]
for nm,(N,K) in (('obs',obs),('prj',prj)):
    R0=K.sum()/N.sum()
    def coh(sel):
        m=np.ones(SHAPE,bool)
        for d,idx in sel: 
            mk=np.zeros(SHAPE[d],bool);mk[idx]=True;sh=[1]*6;sh[d]=SHAPE[d];m&=mk.reshape(sh)
        return N[m].sum(),K[m].sum()
    res=[]
    for dims in itertools.chain(itertools.combinations(range(6),2),itertools.combinations(range(6),3)):
        for ch in itertools.product(*[OPT[d] for d in dims]):
            sel=[(d,o[1]) for d,o in zip(dims,ch)]; n,k=coh(sel)
            if n<300: continue
            rr=k/n; ex=1.0
            for d,o in zip(dims,ch):
                n1,k1=coh([(d,o[1])]); ex*= (k1/n1)/R0
            exp=R0*ex; lift=rr/exp
            if rr>=1.2*R0 and lift>=1.15: res.append((k-n*R0,' × '.join(o[0] for o in ch),int(n),int(k),rr,lift))
    res.sort(reverse=True); print(nm,'R0',round(R0*100,2),'flagged',len(res))
    for x in res[:14]: print(f'  +{x[0]:.0f} {x[1]:32s} N={x[2]:5d} K={x[3]:4d} {x[4]*100:.1f}% lift {x[5]:.2f}')
