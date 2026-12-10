import json, numpy as np
rng=np.random.default_rng(11)
J=json.load(open('joint2.json')); J0=json.load(open('joint.json'))
def lr(v,tot,cap=None):
    v=np.array(v,float);v=v*tot/v.sum();f=np.floor(v).astype(int);rem=int(tot-f.sum())
    for i in np.argsort(-(v-f))[:rem]: f[i]+=1
    return f.tolist()
NP=np.array(J['NP']);KP=np.array(J['KP']);TOT=int(NP.sum());K2=int(KP.sum())
PPN=np.array(J['PPN']);PPK=np.array(J['PPK']);XN=np.array(J['XN']);XK=np.array(J['XK']);PCN=np.array(J['PCN']);PCK=np.array(J['PCK'])
AGE=["Age 18–30","Age 31–45","Age 46–60","Age 60+"];INCL=["Premium up to ₹50k","₹50k–1L","₹1L–2.5L","Above ₹2.5L"]
PPTL=["PPT 5–7 years","PPT 8–10 years","PPT 11–15 years"];CHL=["Agency","Bancassurance","Online","Direct / brokers"]
nP=PPN.sum(0);kP=PPK.sum(0);nC=PCN.sum(0);kC=PCK.sum(0)
age_n=[0]*4;age_k=[0]*4;inc_n=[0]*4;inc_k=[0]*4;b_n=[0,0];b_k=[0,0]
for k in range(32):
    a,b,i=k//8,(k//4)%2,k%4
    age_n[a]+=NP[k];age_k[a]+=KP[k];inc_n[i]+=NP[k];inc_k[i]+=KP[k];b_n[b]+=NP[k];b_k[b]+=KP[k]
dims={}
dims['ppt']=[[PPTL[i],int(nP[i]),int(kP[i])] for i in range(3)]
dims['age']=[[AGE[i],int(age_n[i]),int(age_k[i])] for i in range(4)]
dims['buyer']=[["First-time insurance buyers",int(b_n[0]),int(b_k[0])],["Existing customers",int(b_n[1]),int(b_k[1])]]
dims['chan']=[[CHL[j],int(nC[j]),int(kC[j])] for j in range(4)]
dims['income']=[[INCL[i],int(inc_n[i]),int(inc_k[i])] for i in range(4)]
def split(nv,rates,tot_n,tot_k,jit=.08):
    n=lr(np.array(nv)*np.exp(rng.normal(0,jit,len(nv))),tot_n)
    k=lr([a*b*np.exp(rng.normal(0,jit)) for a,b in zip(n,rates)],tot_k)
    for i in range(len(k)): k[i]=min(k[i],int(n[i]*.12))
    d=tot_k-sum(k)
    i=0
    while d!=0: 
        j=i%len(k)
        if d>0 and k[j]<n[j]*.12: k[j]+=1;d-=1
        elif d<0 and k[j]>0: k[j]-=1;d+=1
        i+=1
    return n,k
# originals
zone0=[["West",20000,480],["North",12000,330],["South",11000,270],["East",7000,170]]
ten0=[9000,18000,14000,9000],[300,450,300,200]
st0=[["Maharashtra",12000,290],["Gujarat",6000,130],["Goa & other West",2000,60],["Delhi NCR",5000,150],["Uttar Pradesh",4000,120],["Rajasthan",3000,60],["Karnataka",4000,100],["Tamil Nadu",3700,85],["Telangana",3300,85],["West Bengal",4000,100],["Odisha & other East",3000,70]]
zmap=[[0,1,2],[3,4,5],[6,7,8],[9,10]]
city0=[["Mumbai",6500,170],["Pune",3000,70],["Delhi NCR",4500,135],["Bengaluru",3000,78],["Hyderabad",2000,55],["Chennai",2000,45],["Ahmedabad",2500,55],["Kolkata",2200,55],["All other cities",24300,587]]
gen0=[["Male",28000,725],["Female",21500,505],["Other / undisclosed",500,20]]
ag0=[["Agency · tenured (3+ yrs)",9000,160],["Agency · mid (1–3 yrs)",5500,135],["Agency · new (<1 yr)",3500,105],["Bank partner A",8000,200],["Bank partner B",7000,215],["Bank partner C",5000,145],["Online · direct",7000,120],["Broker X",2500,90],["Broker Y",1500,45],["Other brokers",1000,35]]
agmap=[[0,1,2],[3,4,5],[6],[7,8,9]]
# zone
zn_n=[.36,.26,.22,.16];zn_n=[int(x*TOT) for x in zn_n];zn_n[0]+=TOT-sum(zn_n)
zn,zk=split(zn_n,[r[2]/r[1] for r in zone0],TOT,K2,.0)
zn=zn_n
zk=lr([a*b for a,b in zip(zn,[r[2]/r[1] for r in zone0])],K2)
dims['zone']=[[zone0[i][0],zn[i],zk[i]] for i in range(4)]
st=[None]*11
for zi,m in enumerate(zmap):
    n,k=split([st0[i][1] for i in m],[st0[i][2]/st0[i][1] for i in m],zn[zi],zk[zi])
    for q,i in enumerate(m): st[i]=[st0[i][0],n[q],k[q]]
dims['state']=st
n,k=split([r[1] for r in city0],[r[2]/r[1] for r in city0],TOT,K2);dims['city']=[[city0[i][0],n[i],k[i]] for i in range(9)]
n,k=split([r[1] for r in gen0],[r[2]/r[1] for r in gen0],TOT,K2,.02);dims['gender']=[[gen0[i][0],n[i],k[i]] for i in range(3)]
ag=[None]*10
for ci,m in enumerate(agmap):
    n,k=split([ag0[i][1] for i in m],[ag0[i][2]/ag0[i][1] for i in m],int(nC[ci]),int(kC[ci]),.05) if len(m)>1 else ([int(nC[ci])],[int(kC[ci])])
    for q,i in enumerate(m): ag[i]=[ag0[i][0],n[q],k[q]]
dims['agent']=ag
n,k=split(ten0[0],[a/b for a,b in zip(ten0[1],ten0[0])],TOT,K2,.02);dims['tenure']=[[l,n[i],k[i]] for i,l in enumerate(["0–3 months","4–12 months","13–24 months","25+ months"])]
for key,v in dims.items():
    assert sum(r[1] for r in v)==TOT and sum(r[2] for r in v)==K2,(key,sum(r[1] for r in v),sum(r[2] for r in v))
    assert all(r[2]<=r[1] for r in v)
EV=int(round(K2*1650/1250))
cat0=[520,440,360,230,100];jr0=[410,150,120,110,180,330,260,90];tr0=[110,118,125,130,135,140,142,145,150,155,150,150]
cat=lr(cat0,EV);jr=lr(jr0,EV);tr=lr(tr0,EV)
# ---- portfolio of existing products (pooled analogues)
shape=np.array(J0['XK'],float)/np.array(J0['XN'],float);shape=shape/ (np.array(J0['XK']).sum()/50000)
prods=[("Sanchay Par Advantage","Par savings",50000,1.00,[.24,.46,.30],[.36,.40,.14,.10],.42),
("Non-par guaranteed plan","Savings",41000,1.12,[.20,.42,.38],[.28,.44,.14,.14],.45),
("Market-linked plan","ULIP",57000,.78,[.30,.40,.30],[.32,.30,.28,.10],.33),
("Term protection plan","Protection",72000,.55,[.10,.30,.60],[.20,.18,.50,.12],.28),
("Guaranteed pension plan","Pension",26000,1.25,[.12,.38,.50],[.30,.38,.08,.24],.55),
("Long-term income plan","Income",33000,1.30,[.10,.30,.60],[.18,.42,.12,.28],.52)]
newmix=np.array([nP/TOT,nC/TOT],dtype=object)
def vec(pt,ch,fb): return np.array(list(pt)+list(ch)+[fb],float)
nv=vec(nP/TOT,nC/TOT,b_n[0]/TOT)
PX_N=np.zeros((3,4),int);PX_K=np.zeros((3,4),int);rows=[]
for i,(nm,typ,pol,fac,pt,ch,fb) in enumerate(prods):
    if i==0:
        N=np.array(J0['XN']);K=np.array(J0['XK'])
    else:
        mix=np.outer(pt,ch)*rng.lognormal(0,.1,(3,4));mix/=mix.sum();N=np.array(lr((mix*pol).ravel(),pol)).reshape(3,4)
        rt=shape*0.025*fac*rng.lognormal(0,.06,(3,4));K=np.array([[int(rng.binomial(N[a,b],min(rt[a,b],.2))) for b in range(4)] for a in range(3)])
    PX_N+=N;PX_K+=K
    sim=1-(np.abs(np.array(pt)-nP/TOT).sum()+np.abs(np.array(ch)-nC/TOT).sum()+abs(fb-b_n[0]/TOT))/4
    rows.append([nm,typ,int(N.sum()),int(K.sum()),round(float(sim),3),round(float(N[2].sum()/N.sum()),3),round(float(N[:,3].sum()/N.sum()),3)])
out=dict(pol=TOT,cp=K2,ev=EV,J=J,dims=dims,cat=cat,jr=jr,trend=tr,prods=rows,PXN=PX_N.tolist(),PXK=PX_K.tolist(),AN=int(PX_N.sum()),AK=int(PX_K.sum()))
json.dump(out,open('data2.json','w'),separators=(',',':'),ensure_ascii=False)
print(TOT,K2,EV,out['AN'],out['AK']);print(rows);print((PX_K/PX_N*100).round(2))
print(dims['state'][:3],dims['agent'])
