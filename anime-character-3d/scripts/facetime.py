"""A face that plays a feeling, part by part. Every control (brow, lid, lip, jaw ...) has its own line of keys; nothing is faded as a whole face.
  score = {"Brow_Raise_Inner":[.5,(4.66,.22,1.35,.06)], "jaw":[0,(4.98,.16,12,.05)], "look":[(0,0),(1.2,(5,0))], "blink":[1.95]}
  key   = (start in seconds, length, value, how far it goes too far: 0.05 = 5 %)
  play(score,t) -> dict(k={...both sides...}, jaw, look)      check(score,length) -> list of faults in words, empty = good
python facetime.py test"""
import math,sys
ease=lambda x:(lambda q:q*q*q*(q*(6*q-15)+10))(min(1.,max(0.,x))); LID=("Eye_Blink","Eye_Wide","Eye_Squint")
def track(keys,t):
    v=keys[0]
    for q in keys[1:]:
        t0,d,to=q[:3]; over=q[3] if len(q)>3 else 0.; x=(t-t0)/d
        if x<=0: break
        v=v+(to-v)*ease(x)+((to-v)*over*math.exp(-((x-1.15)/.35)**2)*ease(x/.8) if over else 0.)
    return v
def gaze(keys,t):
    x,y=keys[0]
    for t0,(a,b) in keys[1:]: e=ease((t-t0)/.085); x+=(a-x)*e; y+=(b-y)*e          # the eye jumps, it never glides
    return x,y
def wob(t,seed,hz): return .6*math.sin(t*6.2832*hz+seed*2.1)+.4*math.sin(t*6.2832*hz*1.73+seed*4.7)
def shut(t,T): return max([0.]+[(lambda b:b*b*(3-2*b))(max(0.,min(1.,(t-q)/.085 if t<q+.085 else 1. if t<q+.125 else 1-(t-q-.125)/.165))) for q in T])
def play(s,t,lag=.03,even=.9,life=1.):
    """the second side comes `lag` seconds later and a little weaker; lids always together"""
    k={}
    for n,K in s.items():
        if n in("jaw","look","blink","tremble"): continue
        for side,late,w in(("_L",0.,1.),("_R",0. if n in LID else lag,1. if n in LID else even)): k[n+side]=track(K,t-late)*w
    for i,n in enumerate(("Brow_Raise_Inner_L","Brow_Raise_Inner_R","Brow_Raise_Outer_L","Brow_Compress_L","Brow_Compress_R")): k[n]=k.get(n,0.)+.045*life*wob(t,i+1,.5+.13*i)
    b=shut(t,s.get("blink",())); wide=k.get("Eye_Wide_L",0.)
    for q in "LR": o=k.get("Eye_Blink_"+q,0.); k["Eye_Blink_"+q]=max(o,o+(1-o)*b); k["Eye_Wide_"+q]=k.get("Eye_Wide_"+q,0.)*(1-b)*(1-min(1.,max(0.,o)))+.03*life*wob(t,7,1.1)*(wide>.3)
    jaw=track(s.get("jaw",[0.]),t)+.22*life*wob(t,9,.45)*(t>=0); tr=track(s["tremble"],t) if "tremble" in s else 0.; jaw+=tr*wob(t,3,6.1)
    x,y=gaze(s.get("look",[(0.,0.)]),t); i=int(t/.53); x+=1.1*life*math.sin(i*3.1)*ease((t-i*.53)/.06); y+=.6*life*math.sin(i*1.9)*ease((t-i*.53)/.06)-3*b
    return dict(k=k,jaw=max(jaw,-.6),look=(x,y))
GROUP=lambda n:"brow" if n.startswith("Brow") else "lid" if n in LID else "jaw" if n=="jaw" else "mouth" if n.startswith("Mouth") else "other"
def check(s,length,still=.55):
    """faults: 1 the whole face changes in the same picture   2 a strong change without a stage before it   3 the face stands still   4 a part never moves"""
    F=[]; N=int(length*24); big={}
    for n,K in s.items():
        if n in("look","blink","tremble"): continue
        if GROUP(n)=="other": continue
        last=K[0]; lim=3. if n=="jaw" else .3
        for q in K[1:]:
            if abs(q[2]-last)>lim: big.setdefault(GROUP(n),[]).append((q[0],q[1],n))
            last=q[2]
    for g,T in big.items():
        for t0,d,n in T:
            same={h for h,U in big.items() for u in U if abs(u[0]-t0)<.021}
            if len(same)>=3: F.append(f"{t0:.2f} s: {', '.join(sorted(same))} start in the same picture")
            if d<.07: F.append(f"{t0:.2f} s: {n} changes in {d:.2f} s, shorter than two pictures")
    V=[play(s,f/24) for f in range(N)]; run=0
    for f in range(1,N):
        m=max(max(abs(V[f]["k"][a]-V[f-1]["k"][a])/.006 for a in V[f]["k"]),abs(V[f]["jaw"]-V[f-1]["jaw"])/.05); run=run+1 if m<1 else 0
        if run==int(still*24): F.append(f"{(f-run)/24:.2f} s: the face stands still for more than {still:.2f} s")
    for g in("brow","lid","jaw"):
        if g not in big and not(g=="lid" and s.get("blink")): F.append(f"{g} never acts")
    return sorted(set(F))
if __name__=="__main__" and sys.argv[1:]==["test"]:
    mask={n:[0.,(1.,.13,v)] for n,v in dict(Brow_Raise_Inner=1.3,Eye_Wide=1.5,Mouth_Stretch=.5).items()}|dict(jaw=[0.,(1.,.13,20)])
    good=dict(Brow_Raise_Inner=[.3,(1.16,.2,1.3,.05)],Brow_Drop=[0.,(.5,.3,.8),(1.12,.2,0.)],Eye_Blink=[0.,(.6,.22,1.),(1.,.09,.45),(1.09,.15,0.)],Eye_Wide=[.4,(1.08,.16,1.5),(1.3,.4,1.1)],Mouth_Stretch=[0.,(1.05,.14,.8),(1.4,.3,.5)],jaw=[0.,(1.34,.16,12,.05),(1.6,.2,6),(1.9,.2,9)],look=[(0,0),(1.5,(4,0))])
    a,b=check(mask,2.5),check(good,2.5); assert a and "same picture" in a[0],a; assert not b,b
    v=[play(good,f/240)["jaw"] for f in range(600)]; assert max(v)<13.5 and max(abs(x-y) for x,y in zip(v,v[1:]))<1.2
    p=play(good,1.25); assert p["k"]["Brow_Raise_Inner_R"]<p["k"]["Brow_Raise_Inner_L"]; assert play(dict(Eye_Wide=[1.],blink=[1.]),1.1)["k"]["Eye_Blink_L"]>.98
    print("FACETIME ok: a mask gives",len(a),"faults, a played face none")
