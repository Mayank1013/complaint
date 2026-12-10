import numpy as np, json, itertools
rng=np.random.default_rng(7)
def ipf(seed,margins,it=500):
    X=seed.astype(float).copy()
    for _ in range(it):
        for ax,t in margins:
            other=tuple(a for a in range(X.ndim) if a not in ax)
            cur=X.sum(axis=other)
            f=np.where(cur>0,np.array(t,float)/cur,1)
            shp=[1]*X.ndim
            for k,a in enumerate(ax): shp[a]=X.shape[a]
            X*=f.reshape(shp)
    return X
def errs(X,margins):
    e=0
    for ax,t in margins:
        other=tuple(a for a in range(X.ndim) if a not in ax)
        e+=np.abs(X.sum(axis=other)-np.array(t)).sum()
    return e
def rnd(F,margins,lo,hi,seed=1,iters=400000):
    for sd in range(seed,seed+40):
        try: return rnd1(F,margins,lo,hi,sd,iters)
        except AssertionError: pass
    raise AssertionError('all seeds failed')
def rnd1(F,margins,lo,hi,seed=1,iters=400000):
    r=np.random.default_rng(seed)
    X=np.clip(np.rint(F).astype(int),lo,hi)
    e=errs(X,margins)
    n=0
    while e>0 and n<iters:
        n+=1
        # pick a margin line in error
        ax,t=margins[r.integers(len(margins))]
        other=tuple(a for a in range(X.ndim) if a not in ax)
        cur=X.sum(axis=other)-np.array(t)
        bad=np.argwhere(cur!=0)
        if len(bad)==0: continue
        idx=tuple(bad[r.integers(len(bad))]) if len(bad) else None
        d=-1 if cur[idx]>0 else 1
        # random cell within that line
        cell=[r.integers(s) for s in X.shape]
        for k,a in enumerate(ax): cell[a]=idx[k]
        cell=tuple(cell)
        v=X[cell]+d
        if v<lo[cell] or v>hi[cell]: continue
        X[cell]=v
        e2=errs(X,margins)
        if e2<=e: e=e2
        else: X[cell]-=d
    assert e==0,("rounding failed",e)
    return X
AGE=["18–30","31–45","46–60","60+"];BUY=["First-time","Existing"];INC=["≤₹50k","₹50k–1L","₹1L–2.5L",">₹2.5L"]
PPT=["5–7","8–10","11–15"];CH=["Agency","Bancassurance","Online","Direct / brokers"]
import math
def lr(v,tot):
    v=np.array(v,float);v=v*tot/v.sum();f=np.floor(v).astype(int);rem=int(tot-f.sum())
    for i in np.argsort(-(v-f))[:rem]: f[i]+=1
    return f.tolist()
nAge=[6400,17200,12000,4400];nBuy=[16000,24000];nInc=[9000,14000,11000,6000];nP=[7200,14800,18000];nC=[10000,16000,8000,6000]
rAge=[.02,.025,.0286,.0225];rBuy=[.03,.0214];rInc=[.0214,.025,.0283,.0267];rP=[.015,.025,.033];rC=[.0222,.028,.0171,.034]
K2=int(round(sum(n*r for n,r in zip(nP,rP))))
kAge=lr([n*r for n,r in zip(nAge,rAge)],K2);kBuy=lr([n*r for n,r in zip(nBuy,rBuy)],K2);kInc=lr([n*r for n,r in zip(nInc,rInc)],K2);kP=lr([n*r for n,r in zip(nP,rP)],K2);kC=lr([n*r for n,r in zip(nC,rC)],K2)
TOT=40000
print("K2",K2,kAge,kBuy,kInc,kP,kC)
# --- 3D profile table
tb=np.array([[1.6,1.1,.8,.6],[1,1,1,1]]).T  # age x buyer
ti=np.array([[1.25,1.0,.9,.7],[.9,1,1.05,1.2]]).T # inc x buyer ... (inc index rows, buyer cols)
seedN=np.ones((4,2,4))
for a in range(4):
    for b in range(2):
        for i in range(4): seedN[a,b,i]=tb[a,b]*(ti[i,b])
N3f=ipf(seedN,[((0,),nAge),((1,),nBuy),((2,),nInc)])
rate=np.ones((4,2,4))
for a in range(4):
    for b in range(2):
        for i in range(4):
            r=[.8,1.15,1.1,.9][a]*[1.2,.9][b]*[1.0,.95,1.05,1.1][i]
            if b==0 and a==1: r*=1.3
            if b==0 and i==2: r*=1.25
            if a==3 and i==0: r*=1.35
            if a==0 and b==0 and i==3: r*=.7
            rate[a,b,i]=r
K3f=ipf(N3f*rate*0.025*K2/1250*50000/TOT,[((0,),kAge),((1,),kBuy),((2,),kInc)])
N3=rnd(N3f,[((0,),nAge),((1,),nBuy),((2,),nInc)],np.full((4,2,4),25),np.full((4,2,4),10**6),seed=2)
K3=rnd(K3f,[((0,),kAge),((1,),kBuy),((2,),kInc)],np.zeros((4,2,4),int),(N3*0.12).astype(int),seed=3)
assert N3.sum()==TOT and K3.sum()==K2
prof=[(a,b,i) for a in range(4) for b in range(2) for i in range(4)]
NP=np.array([N3[p] for p in prof]);KP=np.array([K3[p] for p in prof])
# --- profile x ppt
def tilt_pp(a,b,i,j):
    t=1.0
    if b==0: t*=[.85,1,1.3][j]
    if i>=2: t*=[1.15,1,.85][j]
    if a==3: t*=[1.1,1,.9][j]
    return t
def rr_pp(a,b,i,j):
    t=[.75,1,1.45][j]
    if b==0 and j==2: t*=1.9
    if a==3 and j==2: t*=1.8
    if a==1 and j==2: t*=1.25
    if a==0 and j==0: t*=.8
    return t
seed=np.array([[NP[k]*tilt_pp(*prof[k],j) for j in range(3)] for k in range(32)])
PPNf=ipf(seed,[((0,),NP),((1,),nP)])
PPKf=ipf(PPNf*np.array([[KP[k]/NP[k]*rr_pp(*prof[k],j) for j in range(3)] for k in range(32)]),[((0,),KP),((1,),kP)])
PPN=rnd(PPNf,[((0,),NP),((1,),nP)],np.full((32,3),15),np.full((32,3),10**6),seed=4)
PPK=rnd(PPKf,[((0,),KP),((1,),kP)],np.zeros((32,3),int),(PPN*0.14).astype(int),seed=5)
# --- profile x channel
def tilt_pc(a,b,i,j):
    t=1.0
    if a==0 and j==2: t*=2.2
    if a==2 and j==0: t*=1.3
    if b==0 and j==1: t*=1.25
    if i==3 and j==0: t*=1.2
    if a==3 and j==1: t*=1.2
    return t
def rr_pc(a,b,i,j):
    t=[1,1.1,.75,1.5][j]
    if b==0 and j==1: t*=1.8
    if a==3 and j==3: t*=2.2
    if a==0 and j==2: t*=.7
    if a==2 and j==0: t*=1.3
    if i==3 and j==1: t*=1.4
    return t
seed=np.array([[NP[k]*tilt_pc(*prof[k],j) for j in range(4)] for k in range(32)])
PCNf=ipf(seed,[((0,),NP),((1,),nC)])
PCKf=ipf(PCNf*np.array([[KP[k]/NP[k]*rr_pc(*prof[k],j) for j in range(4)] for k in range(32)]),[((0,),KP),((1,),kC)])
PCN=rnd(PCNf,[((0,),NP),((1,),nC)],np.full((32,4),10),np.full((32,4),10**6),seed=6)
PCK=rnd(PCKf,[((0,),KP),((1,),kC)],np.zeros((32,4),int),(PCN*0.16).astype(int),seed=7)
# --- ppt x channel
tx=np.array([[1.1,.8,2.0,.8],[1,1,1,1],[.8,1.5,.4,1.0]])
rx=np.array([[1,.8,1,.8],[1,1,.9,1],[.9,1.35,.45,2.8]])
XNf=ipf(tx*np.outer(nP,nC)/TOT,[((0,),nP),((1,),nC)])
XKf=ipf(XNf*0.025*rx*np.outer([.6,1,1.32],[1,1.12,.5,1.35]),[((0,),kP),((1,),kC)])
XN=rnd(XNf,[((0,),nP),((1,),nC)],np.full((3,4),50),np.full((3,4),10**6),seed=8)
XK=rnd(XKf,[((0,),kP),((1,),kC)],np.zeros((3,4),int),(XN*0.12).astype(int),seed=9)
# verify
assert (PPN.sum(0)==nP).all() and (PPK.sum(0)==kP).all() and (PPN.sum(1)==NP).all() and (PPK.sum(1)==KP).all()
assert (PCN.sum(0)==nC).all() and (PCK.sum(0)==kC).all() and (PCN.sum(1)==NP).all() and (PCK.sum(1)==KP).all()
assert (XN.sum(0)==nC).all() and (XN.sum(1)==nP).all() and (XK.sum(0)==kC).all() and (XK.sum(1)==kP).all()
assert (PPK<=PPN).all() and (PCK<=PCN).all() and (XK<=XN).all()
# adjusted gaps
wC=np.array(nC)/TOT;wP=NP/TOT
adjC=[(wC*(XK[p]/XN[p])).sum() for p in range(3)]
adjP=[(wP*(PPK[:,p]/PPN[:,p])).sum() for p in range(3)]
raw=[kP[p]/nP[p] for p in range(3)]
print("raw",[round(x*100,2) for x in raw],"gap",round((raw[2]-raw[0])*100,2))
print("adjC",[round(x*100,2) for x in adjC],"gap",round((adjC[2]-adjC[0])*100,2))
print("adjP",[round(x*100,2) for x in adjP],"gap",round((adjP[2]-adjP[0])*100,2))
print("xc rates\n",np.round(XK/XN*100,2));print("xcN\n",XN)
r0=K2/TOT
cb=[]
for i in range(3):
    for j in range(4):
        N,K=XN[i,j],XK[i,j];ra=kP[i]/nP[i];rb=kC[j]/nC[j];exp=ra*rb/r0
        cb.append(("XC",f"PPT {PPT[i]} × {CH[j]}",N,K,K/N,K/N/exp,K-N*r0))
for k,(a,b,i) in enumerate(prof):
    lab=f"{AGE[a]} · {BUY[b]} · {INC[i]}"
    for j in range(3):
        N,K=PPN[k,j],PPK[k,j];ra=KP[k]/NP[k];rb=kP[j]/nP[j];cb.append(("PP",f"{lab} × PPT {PPT[j]}",N,K,K/N,K/N/(ra*rb/r0),K-N*r0))
    for j in range(4):
        N,K=PCN[k,j],PCK[k,j];ra=KP[k]/NP[k];rb=kC[j]/nC[j];cb.append(("PC",f"{lab} × {CH[j]}",N,K,K/N,K/N/(ra*rb/r0),K-N*r0))
cb=[c for c in cb if c[2]>=300 and c[5]>=1.15 and c[4]>=1.2*r0]
cb.sort(key=lambda c:-c[6])
for c in cb[:14]: print(c[0],c[1],int(c[2]),int(c[3]),f"{c[4]*100:.1f}% lift {c[5]:.2f} excess {c[6]:.0f}")
print("profile rates");
for k,p in enumerate(prof): print(AGE[p[0]],BUY[p[1]],INC[p[2]],NP[k],KP[k],round(KP[k]/NP[k]*100,1))
json.dump({"NP":NP.tolist(),"KP":KP.tolist(),"PPN":PPN.tolist(),"PPK":PPK.tolist(),"PCN":PCN.tolist(),"PCK":PCK.tolist(),"XN":XN.tolist(),"XK":XK.tolist()},open("joint2.json","w"),separators=(",",":"))
