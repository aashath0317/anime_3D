"""A face that plays a feeling, part by part. Every control (brow, lid, lip, jaw ...) has its own line of keys; nothing is faded as a whole face.
  score = {"Brow_Raise_Inner":[.5,(4.66,.22,1.35,.06)], "jaw":[0,(4.98,.16,12,.05)], "look":[(0,0),(1.2,(5,0))], "blink":[1.95]}
  key   = (start in seconds, length, value, how far it goes too far: 0.05 = 5 %)
  play(score,t) -> dict(k={...both sides...}, jaw, look)      check(score,length) -> list of faults in words, empty = good
python facetime.py test"""
import math,sys
ease=lambda x:(lambda q:q*q*q*(q*(6*q-15)+10))(min(1.,max(0.,x))); LID=("Eye_Blink","Eye_Wide","Eye_Squint"); ONE=("Mouth_Shrug_Lower","Mouth_Shrug_Upper","Mouth_Chin_Up","Mouth_L","Mouth_R")      # ONE: controls without a left and a right side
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
F=1/24                                                                                                    # one picture
def add(s,*parts):
    """puts ready movements into a score: add(score, turn(...), sigh(...)). A control that was not there starts at 0"""
    for q in parts:
        for n,K in q.items():
            if n=="blink": s.setdefault(n,[]).extend(K); continue
            base=s.setdefault(n,[(0.,0.)] if n in("look","aim") else [0.]); base.extend(K); base[1:]=sorted(base[1:],key=lambda k:k[0])
    return s
def turn(t0,to,was=0.,dip=4.,quick=1.):
    """the head turns to `to` degrees. Read from hand-drawn film: the eye goes first, 3 pictures of a small start the other way, the whole turn in 4 to 5 pictures with shut eyes and the head at its lowest, then 9 pictures in which it only arrives"""
    d=to-was; a=3*F; b=5*F/quick; c=9*F; m=t0+a
    return dict(aim=[(t0-.5*F,(to,0.))],turn=[(t0,a,was-.05*d),(m,b,was+.90*d),(m+b*.72,c,to)],nod=[(t0+F,a,dip*.45),(m,b*.6,dip),(m+b*.62,c,0.)],tilt=[(m,b*.7,-.07*d),(m+b*.7,c,0.)],
                Eye_Blink=[(m-F,2*F,1.),(m+b*.62,3*F,.35),(m+b*.62+3*F,3*F,0.)],Brow_Drop=[(t0-F,a,.45),(m+b*.7,c,0.)])
def tired_blink(t0): return dict(Eye_Blink=[(t0,2.5*F,.5),(t0+2.5*F,1.8*F,1.),(t0+9*F,2*F,.45),(t0+12*F,2.5*F,0.)])
def sigh(t0,deep=1.):
    """breath in: the chest and the head rise in 8 pictures, the eyes close on the way; held 8; breath out through a small mouth, the head sinks lower than before and the lids stay heavy"""
    i,h,o=8*F,8*F,16*F; e=t0+i+h
    return dict(nod=[(t0,i,-6.*deep),(e,o,5.*deep),(e+o+.25,.7,2.*deep)],jaw=[(t0+2*F,i*.8,3.4*deep),(e-2*F,3*F,1.2),(e+2*F,4*F,4.5*deep),(e+.55*o,.6*o,0.)],Mouth_Funnel_Up=[(t0+3*F,6*F,.15*deep),(e,5*F,.30*deep),(e+.6*o,.6*o,0.)],Mouth_Funnel_Down=[(t0+3*F,6*F,.15*deep),(e,5*F,.30*deep),(e+.6*o,.6*o,0.)],
                Eye_Blink=[(t0+2*F,5*F,.45),(t0+6*F,3*F,1.),(e+4*F,5*F,.42),(e+o+.1,.5,.18)],Brow_Raise_Inner=[(t0+F,i,.9*deep),(e,o,.45)],Brow_Drop=[(e+.3*o,.7*o,.25)],Mouth_Shrug_Lower=[(t0+3*F,6*F,.25*deep),(e,5*F,.45*deep),(e+.6*o,.6*o,0.)],Mouth_Frown=[(t0+2*F,6*F,.5*deep),(e+.6*o,.5*o,.45)],Nose_Nostril_Dilate=[(t0,i*.7,.9),(t0+i,h,.2)])
SHAPE=dict(A=(7.,0.,0.,0.),E=(3.2,.55,0.,0.),I=(2.,.70,0.,0.),O=(5.,0.,.75,0.),U=(2.2,0.,1.,0.),M=(0.,0.,0.,.65),N=(1.6,.25,0.,0.),_=(0.,0.,0.,0.))
def talk(t0,word,step=2.5,loud=1.):
    """a mouth that speaks: one letter = one shape (A E I O U, M = lips shut, N = teeth near, _ = rest), each 2 to 3 pictures. Nothing else moves: brows, eyes and head rest until the next thought"""
    K=dict(jaw=[],Mouth_Stretch=[],Mouth_Funnel_Up=[],Mouth_Funnel_Down=[],Mouth_Press=[],Mouth_Up_Upper=[],Mouth_Down_Lower=[]); t=t0
    for c in word.rstrip("_")+"_":                                                                  # a word always ends with a mouth at rest
        j,st,fu,pr=SHAPE[c]; d=step*F*(1.5 if c=="_" else 1.); D=min(d,2.4*F)
        for n,v in(("jaw",j*loud),("Mouth_Stretch",st),("Mouth_Funnel_Up",fu*.6),("Mouth_Funnel_Down",fu*.6),("Mouth_Press",pr),("Mouth_Up_Upper",.30*st+.03*j),("Mouth_Down_Lower",.25*st+.02*j)): K[n].append((t,D,v))
        t+=d
    return K
def play(s,t,lag=.03,even=.9,life=1.):
    """the second side comes `lag` seconds later and a little weaker; lids always together"""
    k={}
    for n,K in s.items():
        if n in("jaw","look","blink","tremble","aim","nod","turn","tilt"): continue
        if n in ONE: k[n]=track(K,t); continue
        for side,late,w in(("_L",0.,1.),("_R",0. if n in LID else lag,1. if n in LID else even)): k[n+side]=track(K,t-late)*w
    for i,n in enumerate(("Brow_Raise_Inner_L","Brow_Raise_Inner_R","Brow_Raise_Outer_L","Brow_Compress_L","Brow_Compress_R")): k[n]=k.get(n,0.)+.045*life*wob(t,i+1,.5+.13*i)
    b=shut(t,s.get("blink",())); wide=k.get("Eye_Wide_L",0.)
    for q in "LR": o=k.get("Eye_Blink_"+q,0.); k["Eye_Blink_"+q]=max(o,o+(1-o)*b); k["Eye_Wide_"+q]=k.get("Eye_Wide_"+q,0.)*(1-b)*(1-min(1.,max(0.,o)))+.03*life*wob(t,7,1.1)*(wide>.3)
    jaw=track(s.get("jaw",[0.]),t)+.22*life*wob(t,9,.45)*(t>=0); tr=track(s["tremble"],t) if "tremble" in s else 0.; jaw+=tr*wob(t,3,6.1)
    x,y=gaze(s.get("look",[(0.,0.)]),t); i=int(t/.53); x+=1.1*life*math.sin(i*3.1)*ease((t-i*.53)/.06); y+=.6*life*math.sin(i*1.9)*ease((t-i*.53)/.06)-3*b
    H=[track(s.get(n,[0.]),t) for n in("nod","turn","tilt")]; H=[H[0]+.35*life*wob(t,11,.31),H[1]+.5*life*wob(t,12,.27),H[2]+.3*life*wob(t,13,.23)]
    if "aim" in s:                                       # the gaze holds its target in the room while the head moves: eye = target - head
        a,b=gaze(s["aim"],t); x+=max(-24.,min(24.,a-H[1])); y+=max(-14.,min(14.,b+H[0]*.8))
    return dict(k=k,jaw=max(jaw,-.6),look=(x,y),head=tuple(H))
GROUP=lambda n:"brow" if n.startswith("Brow") else "lid" if n in LID else "jaw" if n=="jaw" else "mouth" if n.startswith("Mouth") else "other"
def check(s,length,still=.55):
    """faults: 1 the whole face changes in the same picture   2 a strong change without a stage before it   3 the face stands still   4 a part never moves"""
    F=[]; N=int(length*24); big={}
    for n,K in s.items():
        if n in("look","blink","tremble","aim","nod","turn","tilt"): continue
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
    w=add(dict(Brow_Raise_Inner=[.3]),turn(.5,50.)); H=[play(w,f/24,life=0)["head"] for f in range(48)]; T=[h[1] for h in H]; v=[b-a for a,b in zip(T,T[1:])]; k=max(range(len(v)),key=lambda i:v[i])
    assert min(T)<-1 and max(T)<54 and abs(T[-1]-50)<.5,(min(T),max(T),T[-1]); assert sum(1 for q in v if q>.25*v[k])<=7,"the middle of a turn is short"; assert play(w,(k+.5)/24,life=0)["k"]["Eye_Blink_L"]>.8,"eyes are shut in the middle"; assert max(h[0] for h in H)>2.5
    assert abs(play(w,.49+3/24,life=0)["look"][0])>12,"the eye goes first"; m=add({},talk(.2,"MAMOEN")); J=[play(m,f/24,life=0)["jaw"] for f in range(30)]; assert max(J)>5.5 and J[-1]<2.5 and not [n for n in m if n.startswith("Brow")]
    z=add({},tired_blink(.5)); b=[play(z,f/24,life=0)["k"]["Eye_Blink_L"] for f in range(40)]; assert 5<=sum(q>.9 for q in b)<=8,sum(q>.9 for q in b)
    p=play(good,1.25); assert p["k"]["Brow_Raise_Inner_R"]<p["k"]["Brow_Raise_Inner_L"]; assert play(dict(Eye_Wide=[1.],blink=[1.]),1.1)["k"]["Eye_Blink_L"]>.98
    print("FACETIME ok: a mask gives",len(a),"faults, a played face none")
