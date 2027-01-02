"""Movement for a whole figure, a new drawing for every picture. Only numpy, no Blender needed.
Import it in the character's own script, move the points with the bone matrices, write them into the meshes, render.
  key(t,K)            soft curve through (time, value) that never swings over
  leg(...)            hip, knee, ankle from the place of the foot; lengths never change
  Step(J,...)         running or heavy walking: pelvis and both feet, planted feet stand still
  Cloth(G,pin,hold)   cloak, skirt, scarf as a grid of points: keeps its lengths, pulls softly to its designed form, stays out of the limbs
  Locks(k,...)        hair: every lock a weight on a spring, root fixed, tip late
  blinks, breath      timings of the face
  jerks(P)            sudden jumps of a point that should move softly (hips, chest, head): where two movements are joined, or one ends too abruptly
  soft_end(t,end)     time that runs softly into the end of a recording instead of stopping dead"""
import math,sys
import numpy as np
A=lambda *a:np.array(a,float); st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); TAU=2*math.pi
def Rx(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return A([1,0,0],[0,c,-s],[0,s,c])
def Ry(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return A([c,0,s],[0,1,0],[-s,0,c])
def Rz(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return A([c,-s,0],[s,c,0],[0,0,1])
def T(R,p,q=None): M=np.eye(4); M[:3,:3]=R; M[:3,3]=(p if q is None else q)-R@p; return M      # turns round p, then p lies at q
ap=lambda M,v:np.asarray(v)@M[:3,:3].T+M[:3,3]
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def bvh_rot(ax,a):
    c,s,o,i=np.cos(a),np.sin(a),np.zeros_like(a),np.ones_like(a)
    return np.stack(dict(X=[i,o,o,o,c,-s,o,s,c],Y=[c,o,s,o,i,o,-s,o,c],Z=[c,-s,o,s,c,o,o,o,i])[ax],-1).reshape(a.shape+(3,3))
def load_bvh(text):
    """a recorded movement (.bvh): places and world turns of all joints for every picture, seconds for one picture, rest offsets. Usual axes there: y up, face to +z"""
    L=text.split("\n"); J=[]; st=[]
    for i,l in enumerate(L):
        w=l.split()
        if not w: continue
        if w[0] in("ROOT","JOINT"): J.append(dict(name=w[1],par=st[-1] if st else -1,ch=[])); st.append(len(J)-1)
        elif w[0]=="End": J.append(dict(name=J[st[-1]]["name"]+"End",par=st[-1],ch=[])); st.append(len(J)-1)
        elif w[0]=="OFFSET": J[st[-1]]["off"]=np.array(list(map(float,w[1:4])))
        elif w[0]=="CHANNELS": J[st[-1]]["ch"]=w[2:]
        elif w[0]=="}": st.pop()
        elif w[0]=="Frames:": n=int(w[1])
        elif w[0]=="Frame": dt=float(w[2]); D=np.array([list(map(float,x.split())) for x in L[i+1:i+1+n]]); break
    P={}; R={}; c=0
    for j,q in enumerate(J):
        r=np.tile(np.eye(3),(n,1,1)); t=np.tile(q["off"],(n,1))
        for h in q["ch"]:
            v=D[:,c]; c+=1
            if h.endswith("position"): t[:,"XYZ".index(h[0])]=v
            else: r=r@bvh_rot(h[0],np.radians(v))
        a=q["par"]; P[j],R[j]=(t,r) if a<0 else (P[a]+np.einsum("nij,nj->ni",R[a],t),R[a]@r)
    g=lambda X:{q["name"]:X[j] for j,q in enumerate(J)}; return g(P),g(R),dt,{q["name"]:q["off"] for q in J}
def calm_swing(angles,back,front):
    """keeps the timing of a recorded arm and gives it another way: smallest angle becomes back, largest becomes front (degrees seen from the side, forward +)"""
    a=np.asarray(angles,float); return back+(a-a.min())/max(float(np.ptp(a)),1e-6)*(front-back)
def close_loop(p,n,start,end):
    """cuts whole cycles out of a recording and closes them: the places at n equal steps between two like moments, the even way taken out, the small rest spread over the whole loop. Back: places, way for one picture"""
    t=start+np.arange(n+1)/n*(end-start); i=np.minimum(t.astype(int),len(p)-2); f=(t-i)[:,None]; q=p[i]*(1-f)+p[i+1]*f; way=(q[-1]-q[0])/n; return (q-np.arange(n+1)[:,None]*way)[:-1],way
def lock_foot(ankle,pitch,on,way,heel,ball):
    """a recorded foot slides a little on other legs. While it stands (on) it gets one place on the floor: it rolls over the heel while the toe is up (pitch > 0) and over the ball while the heel is up; in the air the correction fades from one step to the next. ankle in the picture of the walker, floor z = 0, face to -y, way = walk for one picture; heel and ball = places on the sole seen from the ankle. Loops"""
    n=len(ankle); w=np.arange(3*n)[:,None]*np.asarray(way,float); r=np.tile(ankle,(3,1))+w; a=np.tile(pitch,3); s=np.tile(on,3); o=r.copy(); runs=[]; i=0; heel,ball=np.asarray(heel,float),np.asarray(ball,float)
    R=lambda x:bvh_rot("X",np.array(-x))
    while i<3*n:
        if s[i]:
            j=i
            while j+1<3*n and s[j+1]: j+=1
            runs.append((i,j)); i=j
        i+=1
    for i,j in runs:
        k=[q for q in range(i,j+1) if abs(a[q])<.1] or [i+int(np.argmin(np.abs(a[i:j+1])))]; A0=np.array([r[k,0].mean(),r[k,1].mean(),-heel[2]])
        for q in range(i,j+1): v=heel if a[q]>0 else ball; o[q]=A0+v-R(a[q])@v
    for (_,j),(k,_) in zip(runs[:-1],runs[1:]):
        for q in range(j+1,k): t=(q-j)/(k-j); t=t*t*(3-2*t); o[q]=r[q]+(o[j]-r[j])*(1-t)+(o[k]-r[k])*t
    return (o-w)[n:2*n]
class LoopNoise:
    """small differences from step to step that repeat exactly after n cycles, so the film still loops. Set phase (in cycles) before each picture; steps in seeds that belong to a single footfall get one fixed value each (footfall(seed, number))"""
    def __init__(s,n): s.n=n; s.phase=0.; s.tab={}
    def __call__(s,seed,t=None):
        if seed not in s.tab: s.tab[seed]=np.random.default_rng(int(round(abs(seed)*37))+5).uniform(0,TAU,3)
        return float(sum(w*math.sin(TAU*k*s.phase/s.n+p) for w,k,p in zip((.5,.32,.18),(1,2,3),s.tab[seed])))
    def footfall(s,seed,k): return float(np.random.default_rng(int(seed)*101+int(k)%s.n).uniform(-.8,.8))
def follow(path,freq=2.2,damp=.36,gain=1.,limit=.5,fps=24,laps=4):
    """what hangs (hair, hem) runs behind the place it hangs on: path = that place in every picture of a loop, back comes the offset of the free end. A soft spring, run until the loop closes, never more than limit"""
    r=np.asarray(path,float); n=len(r); w=TAU*freq; x=r[0].copy(); v=np.zeros(r.shape[1]); out=np.zeros_like(r); h=1/fps/8
    for _ in range(laps):
        for f in range(n):
            a,b=r[f],r[(f+1)%n]
            for i in range(8): v+=((a+(b-a)*(i/8)-x)*w*w-2*damp*w*v)*h; x=x+v*h
            out[(f+1)%n]=x-r[(f+1)%n]
    out-=out.mean(0); return limit*np.tanh(out*gain/limit)
def share(depth,room,limit):
    """how much of the swing a point takes: depth = 0 at the root to 1 at the free end, but never more than three quarters of the room to the layer below"""
    return np.minimum(np.asarray(depth,float),.75*np.asarray(room,float)/limit)
def frame(d,pole): z=nz(d); x=nz(np.cross(pole,z)); return np.stack([x,np.cross(z,x),z],1)
class Cloth:
    """a grid of points (rows from the fixed edge down, columns round the body) that keeps its lengths, pulls softly to its designed form and stays outside the body"""
    def __init__(s,G,pin,hold,cut=None,wrap=False,air=2.2,calm=.96,g=186.):
        s.G=G; R,C=G.shape[:2]; s.R,s.C=R,C; s.P=G.reshape(-1,3).copy(); s.V=np.zeros_like(s.P); s.pin=pin; s.hold=hold; s.air=air; s.calm=calm; s.g=g;      # g: 9.8 m/s2 in units of the figure (here 19 units = 1 m)
        I=np.arange(R*C).reshape(R,C); E=[]
        def add(a,b,k): E.extend((x,y,k) for x,y in zip(a.ravel(),b.ravel()))
        ok=np.ones((R,C),bool) if cut is None else cut       # ok[r,c]: joined to column c+1 at this height
        add(I[:-1],I[1:],1.); 
        for c in range(C if wrap else C-1):
            d=(c+1)%C
            for r in range(R):
                if ok[r,c]: E.append((I[r,c],I[r,d],1.))
                if r<R-1 and ok[r,c] and ok[r+1,c]: E+= [(I[r,c],I[r+1,d],.5),(I[r+1,c],I[r,d],.5)]
        add(I[:-2],I[2:],.25)
        for c in range(C if wrap else C-2):
            for r in range(R):
                if ok[r,c] and ok[r,(c+1)%C]: E.append((I[r,c],I[r,(c+2)%C],.2))
        E=np.array(E); s.a,s.b,s.k=E[:,0].astype(int),E[:,1].astype(int),E[:,2]; s.l=np.linalg.norm(s.P[s.a]-s.P[s.b],axis=1); s.n=np.maximum(np.bincount(np.r_[s.a,s.b],minlength=R*C),1); s.new=True
    def step(s,goal,push,wind,dt,sub=4,it=7):
        goal=goal.reshape(-1,3)
        if s.new: s.P=goal.copy(); s.V[:]=0; s.old=goal.copy(); s.new=False
        h=dt/sub; w=(~s.pin).astype(float)
        for q in range(sub):
            g=s.old+(goal-s.old)*(q+1)/sub; acc=A(0,0,-s.g)+(wind-s.V)*s.air; s.V+=acc*h; X=s.P+s.V*h; X[s.pin]=g[s.pin]; X+=(g-X)*(1-(1-s.hold)**(h*24))[:,None]
            for z_ in range(it):
                if z_ in (3,5): X=push(X); X[s.pin]=g[s.pin]
                d=X[s.b]-X[s.a]; L=np.linalg.norm(d,axis=1); wa,wb=w[s.a],w[s.b]; ws=np.maximum(wa+wb,1e-6); c=(L-s.l)/np.maximum(L,1e-6)*s.k/ws; D=d*c[:,None]; m=np.zeros_like(X)
                for i in range(3): m[:,i]=np.bincount(s.a,D[:,i]*wa,len(X))-np.bincount(s.b,D[:,i]*wb,len(X))
                X+=m/s.n[:,None]*1.9
            X=push(X); d=X[s.b]-X[s.a]; X=push((X+.0)); X[s.pin]=g[s.pin]; s.V=(X-s.P)/h*s.calm; v=np.linalg.norm(s.V,axis=1,keepdims=True); s.V*=np.minimum(1,260/np.maximum(v,1e-6)); s.P=X
        s.old=goal.copy(); return s.P.reshape(s.R,s.C,3)
def fine(n,f):                                                  # smooth curve through n values, f times as many
    m=(n-1)*f+1; W=np.zeros((m,n))
    for i in range(m):
        x=i/f; k=min(int(x),n-2); t=x-k; c=(-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3)
        for j,q in zip((k-1,k,k+1,k+2),c): W[i,min(max(j,0),n-1)]+=q
    return W
def pushcap(X,a,b,ra,rb,more=0.):
    d=b-a; t=np.clip((X-a)@d/(d@d),0,1); c=a+t[:,None]*d; r=ra+(rb-ra)*t+more; w=X-c; l=np.linalg.norm(w,axis=1); k=l<r; X[k]=c[k]+w[k]*(r[k]/np.maximum(l[k],1e-6))[:,None]; return X
def wob(t,k,f=1.): return (math.sin(t*f*2.1+k*1.7)+.6*math.sin(t*f*3.7+k*2.9)+.35*math.sin(t*f*6.1+k*.7))/1.95      # calm irregularity, -1..1
def lerp(a,b,k): return a+(b-a)*k
def key(t,K):                                                   # soft curve through (time, value); values may be tuples
    T=[k[0] for k in K]; V=np.array([np.atleast_1d(np.array(k[1],float)) for k in K]); 
    if t<=T[0]: v=V[0]
    elif t>=T[-1]: v=V[-1]
    else:
        i=int(np.searchsorted(T,t,side="right"))-1; h=T[i+1]-T[i]; u=(t-T[i])/h
        def tan(j):
            if j in (0,len(T)-1): return V[0]*0
            a=(V[j]-V[j-1])/(T[j]-T[j-1]); b=(V[j+1]-V[j])/(T[j+1]-T[j]); return np.where(a*b>0,2*a*b/np.where(a+b==0,1,a+b),0)
        v=V[i]*(1+2*u)*(1-u)**2+tan(i)*h*u*(1-u)**2+V[i+1]*u*u*(3-2*u)-tan(i+1)*h*u*u*(1-u)
    return float(v[0]) if len(v)==1 else tuple(v)
def leg(hip,q,l1,l2,fwd):
    """knee and ankle for a foot at q; fwd = where the knee points"""
    d=q-hip; L=np.linalg.norm(d); m=(l1+l2)*.9985
    if L>m: q=hip+d*m/L; d=q-hip; L=m
    u=d/L; f=nz(fwd-u*(fwd@u)); c=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1); return hip+u*l1*c+f*l1*math.sqrt(1-c*c),q
class Step:
    """feet and pelvis of a run (stance .40, T .7 s) or a heavy walk (stance .62, T 1.5 s) along -Y. ball = resting place of the ball of the left foot, ankle = resting ankle, sole = height of the ball over the sole"""
    def __init__(s,ball,ankle,T=.72,v=46.,stance=.40,lift=5.2,wide=.62,low=1.2,bob=1.1,sink=0.,ground=lambda x,y:0.): s.b,s.a=A(*ball),A(*ankle); s.T,s.v,s.st,s.lift,s.w,s.low,s.bob,s.sink,s.g=T,v,stance,lift,wide,low,bob,sink,ground
    def plant(s,k,of): c=((k+of)*s.T+s.st*s.T*.52)*s.v; return A(0,-c,0)
    def on(s,q,sg,pitch):                                       # ankle when the foot stands on its ball, heel up for pitch < 0
        F=A(sg,1,1); o=(s.a-s.b)*F; z=s.g(q[0],q[1])-s.sink+s.b[2]; return A(q[0],q[1],z)+(Rx(-pitch)@o if pitch<0 else o+A(0,0,.06*pitch))
    def foot(s,t,sg):
        """ankle position, pitch of the foot, planted?"""
        of=0. if sg>0 else .5; ph=t/s.T; k=math.floor(ph-of); u=ph-of-k; at=lambda k:s.plant(k,of)+A(sg*s.b[0]*s.w,0,0); a=at(k)
        if u<s.st: w=u/s.st; p=9*(1-float(st(w,0,.25)))-46*float(st(w,.52,1.))**1.2; return s.on(a,sg,p),p,True
        w=(u-s.st)/(1-s.st); p0,p1=s.on(a,sg,-46),s.on(at(k+1),sg,9); q=p0+(p1-p0)*(w-.06*math.sin(TAU*w)); q[2]+=s.lift*math.sin(math.pi*w**.85)**1.3; return q,key(w,[(0,-46),(.3,-58),(.72,8),(1,9)]),False
    def pelvis(s,t): c=t/s.T*TAU; y=-s.v*t; return A(.35*math.sin(c-.3),y,s.g(0,y)-s.sink-s.low-s.bob*.5*math.cos(2*c-1.05))      # lowest just after the foot takes the weight
class Locks:
    """k = stiffness of every lock (95 to 170), step(tips) with the tips as the head carries them; gives how far each tip hangs behind"""
    def __init__(s,k,calm=13.,most=1.5): s.k=np.asarray(k,float); n=len(s.k); s.d=np.zeros((n,3)); s.v=np.zeros((n,3)); s.p=None; s.c=calm; s.m=most
    def step(s,tips,wind,dt):
        tips=np.asarray(tips,float)
        if s.p is None: s.p=tips.copy(); s.pv=np.zeros_like(tips)
        v=(tips-s.p)/dt; a=np.clip((v-s.pv)/dt,-2600,2600); s.p=tips.copy(); s.pv=v
        for _ in range(6): s.v+=(-a*.55+(np.asarray(wind)-v)*2.-s.d*s.k[:,None]-s.v*s.c)*dt/6; s.d+=s.v*dt/6
        n=np.linalg.norm(s.d,axis=1,keepdims=True); s.d*=np.minimum(1,s.m/np.maximum(n,1e-6)); return s.d
def jerks(P,least,times=2.5,round_=5):                          # [(picture, size)]: the change of speed is far bigger than in the pictures round it
    a=np.linalg.norm(np.diff(np.asarray(P,float),2,axis=0),axis=1); return [(i+1,float(x)) for i,x in enumerate(a) if x>least and x>times*np.median(a[max(0,i-round_):i+round_+1])]
def soft_end(t,end,soft=.13): return end-soft*math.log1p(math.exp(min(60.,(end-t)/soft)))
def breath(t,rate=1.35,deep=1.): k=.5-.5*math.cos(t*rate*TAU); return dict(jaw=.16+.30*deep*k,lipU=.10+.12*k,lipL=.10,wide=.05)
def blinks(t,times): return max([0.]+[float(np.interp(t-q,[0,.075,.115,.24],[0,1,1,0])) for q in times])
def test():
    bad=[]; ck=lambda t,ok,*v:(print("ok  " if ok else "FAIL",t,*[round(float(q),3) for q in v]),None if ok else bad.append(t))
    K=[(0,0.),(1,2.),(1.5,2.),(3,-1.)]; V=[key(t,K) for t in np.linspace(0,3,400)]; ck("a curve goes through its values and never over them",abs(key(1,K)-2)<1e-9 and max(V)<=2+1e-9 and min(V)>=-1-1e-9,max(V),min(V))
    S=Step((4.4,-2.,.6),(3.,.8,2.6)); slide=0; hop=0; last={}
    for i in range(200):
        t=i/96
        for sg in (1,-1):
            q,p,on=S.foot(t,sg); b=q-(Rx(-p)@((S.a-S.b)*A(sg,1,1)) if p<0 else (S.a-S.b)*A(sg,1,1)); 
            if sg in last: r=last[sg]; hop=max(hop,np.linalg.norm(q-r[0])); slide=max(slide,np.linalg.norm((b-r[1])[:2]) if on and r[2] else 0)
            last[sg]=(q,b,on)
    ck("a planted foot does not slide, a swinging one does not jump",slide<1e-6 and hop<3.2,slide,hop)
    k,q=leg(A(2,0,19),A(3,-6,3),8.6,8.2,A(0,-1,0)); ck("leg bones keep their lengths, the knee points forward",abs(np.linalg.norm(k-A(2,0,19))-8.6)<1e-6 and abs(np.linalg.norm(q-k)-8.2)<1e-6 and k[1]<-2.5,k[1])
    k,q=leg(A(0,0,19),A(0,0,-9),8.6,8.2,A(0,-1,0)); ck("a foot too far away does not stretch the leg",np.linalg.norm(q-A(0,0,19))<16.81,np.linalg.norm(q-A(0,0,19)))
    x=np.linspace(-3,3,13); z=np.linspace(0,-7,10); G=np.stack([np.repeat(x[None],10,0),np.full((10,13),-2.6),np.repeat(z[:,None],13,1)],-1); pin=np.zeros((10,13),bool); pin[0]=True; hold=np.where(pin,1,.05).ravel(); C=Cloth(G,pin.ravel(),hold); a,b=A(0,0,-1),A(0,0,-9); far=9.; push=lambda X,e=[0]:pushcap(X,a,b+A(0,-6*e[0],6*e[0]*.4),1.9,1.9)
    for i in range(40): push.__defaults__[0][0]=min(1,i/12); X=C.step(G,push,A(0,0,0),1/24)
    e=1.; b2=b+A(0,-6,2.4); P=X.reshape(-1,3); d=b2-a; t=np.clip((P-a)@d/(d@d),0,1); w=np.linalg.norm(P-a-t[:,None]*d,axis=1); L=np.linalg.norm(np.diff(X,axis=0),axis=2); ck("a skirt over a lifted thigh: no point inside, hardly stretched",w[~pin.ravel()].min()>1.88 and L.max()<7/9*1.16,w[~pin.ravel()].min(),L.max()/(7/9))
    H=Locks([120.]); tip=A(0,0,0)[None]
    for i in range(12): H.step(tip+A(0,-i*2.,0),A(0,0,0),1/24)
    late=H.d[0,1]
    for i in range(72): H.step(tip+A(0,-22,0),A(0,0,0),1/24)
    ck("hair stays behind while the head moves and comes back to rest",late>.3 and np.linalg.norm(H.d)<.03,late,np.linalg.norm(H.d)); 
    N_=LoopNoise(3); val=lambda p: (setattr(N_,"phase",p),N_(11))[1]; q=[val(p) for p in np.linspace(0,3,79)]; ck("differences between steps repeat exactly at the end of the loop and are not all alike",abs(q[0]-q[-1])<1e-9 and np.ptp(q)>.5 and max(map(abs,q))<=1 and N_.footfall(2,1)==N_.footfall(2,4)!=N_.footfall(2,2),abs(q[0]-q[-1]),np.ptp(q))
    t=np.arange(78); way=np.stack([.8*np.sin(TAU*t/26),0*t,.4*np.cos(TAU*t/13)],1); o=follow(way,limit=.4); d2=np.linalg.norm(np.roll(o,-1,0)-2*o+np.roll(o,1,0),axis=1); ck("what hangs swings late, within its limit, and has no seam",.05<np.abs(o).max()<=.4 and np.abs(o[:,1]).max()<1e-9 and max(d2[0],d2[-1])<=d2.max()*1.0001 and np.abs(o[:26]-o[26:52]).max()<1e-3,np.abs(o).max(),np.abs(o[:26]-o[26:52]).max())
    ck("cloth over cloth swings only as far as it has room",np.allclose(share([1.,.5,1.],[.2,9.,0.],.3),[.5,.5,0.])); 
    b_="HIERARCHY\nROOT Hips\n{\nOFFSET 0 0 0\nCHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation\nJOINT Leg\n{\nOFFSET 0 -40 0\nCHANNELS 3 Zrotation Xrotation Yrotation\nEnd Site\n{\nOFFSET 0 -38 0\n}\n}\n}\nMOTION\nFrames: 2\nFrame Time: 0.04\n0 90 0 0 0 0 0 0 0\n0 90 5 0 0 0 0 90 0\n"; p_,r_,dt_,_=load_bvh(b_); ck("a recorded movement is read right",np.allclose(p_["LegEnd"],[[0,12,0],[0,50,-33]]) and dt_==.04,*p_["LegEnd"][1])
    m=np.arange(200); g_=np.stack([.1*np.sin(m*TAU/40),-.5*m+.8*np.sin(m*TAU/40),.002*m],1); l_,w_=close_loop(g_,40,10,130); ck("a loop cut from a recording has no seam",np.linalg.norm(l_[0]-(l_[-1]+(l_[-1]-l_[-2])))<.2 and abs(w_[1]+1.5)<.01,*w_)
    f_=np.arange(30); on_=f_<18; pi_=np.where(f_<4,.3*(1-f_/4),np.where((f_>12)&(f_<24),-.5*np.sin((f_-12)/12*math.pi),0)); an_=np.stack([0*f_,np.where(on_,-9+1.0*f_+.25*np.sin(f_),9-18*(f_-18)/12.),4+0.*f_],1); he_,ba_=A(0,2,-4),A(0,-4,-4); o_=lock_foot(an_,pi_,on_,(0,-1.,0),he_,ba_); W_=lambda f,v:o_[f]+bvh_rot("X",np.array(-pi_[f]))@v+A(0,-1.*f,0)
    u_=np.arange(120)/24.; walk_=np.stack([.3*np.sin(u_*TAU),-5*u_,.2*np.sin(2*u_*TAU)],1); cut_=walk_.copy(); cut_[60:]+=A(.15,0,0); stop_=np.stack([0*u_,-5*np.minimum(u_,2.5),0*u_],1); easy_=np.stack([0*u_,A(*[-5*soft_end(x,2.5) for x in u_]),0*u_],1); ck("a jump where two movements are joined is found, a walk has none, a soft end has none",jerks(walk_,.05)==[] and [i for i,_ in jerks(cut_,.05)]==[59,60] and len(jerks(stop_,.05))==1 and jerks(easy_,.05)==[],len(jerks(cut_,.05)))
    ck("the standing foot keeps its place and rolls over heel and ball",max(np.linalg.norm(W_(f,he_)-W_(5,he_)) for f in range(0,5))<1e-6 and max(np.linalg.norm(W_(f,ba_)-W_(5,ba_)) for f in range(5,18))<1e-6 and np.linalg.norm(np.diff(o_,axis=0),axis=1).max()<3.2,np.linalg.norm(np.diff(o_,axis=0),axis=1).max()); q_=calm_swing([-35,-20,-1,-10],-13,15); ck("an arm gets a calm way and keeps its timing",np.allclose([q_.min(),q_.max()],[-13,15]) and list(np.argsort(q_))==[0,1,3,2]); print(len(bad),"faults, motion"); sys.exit(1 if bad else 0)
if __name__=="__main__": test()
