"""a load on straps: basket, rucksack, bag. Real weight instead of springs that only look like it
  A strap that carries weight cannot wave. It cannot stretch, so it always takes the shortest way over the body. The load is a solid thing: it hangs on the straps and leans on the back.
Everything is worked out in the coordinates of the chest (K = 4x4 matrices of the chest, one for each picture), so the walk never shakes the straps. The third axis of the chest is up, the second one points backwards.
  Surface(points,faces,centre)            the clothes as a surface: .far(p) = how far outside, direction, distance
  tight(a,b,via,surface,lift,lane,rod)    a string pulled tight from a to b over the surface. lane = sideways place where it lies on the shoulder; rod = (place, direction, radius, length) of a forearm it must go round
  fall(K,com,skin,top,low,hold,side,back,kg,pull,size)   the load as a solid body: gravity, straps, contact with the back, friction -> its matrices, and the pull in every strap in newton
  back_depth(surface,more)                how far back the clothes reach, as a grid, for fall
  band(P,N,press,wide,thick)              rings of a strap: round where it hangs free, wide and flat where it presses
  give_way(points,P,N,wide,thick,press,deep)   the cloth goes down under the strap. Use it for every layer (jacket, shirt, skin), the inner ones deeper, or they look out
  go_with(points,before,after)         seams, zip and collar go down with the cloth they are sewn on, or they float over it
  lean(load_kg,load_back,load_up,body_kg,body_up)   how far the upper body has to lean so that all the weight stands over the feet
  shake(points,K)                         what moves fast against the chest, in units. A strap under load: almost nothing
Units: U = units of one metre. Needs numpy and scipy.      python load.py test"""
import sys,math,numpy as np
from scipy.spatial import cKDTree as KD
U=24.4; FPS=24
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
inv=lambda M,p:(np.asarray(p,float)-M[:3,3])@M[:3,:3]
out=lambda M,p:np.asarray(p,float)@M[:3,:3].T+M[:3,3]
def calm(A,sig):
    """soft in time: first axis = pictures"""
    A=np.asarray(A,float); w=int(3*sig)+1; g=np.exp(-np.arange(-w,w+1)**2/2/sig**2); g/=g.sum(); P=np.concatenate([np.repeat(A[:1],w,0),A,np.repeat(A[-1:],w,0)]); return sum(x*P[i:i+len(A)] for i,x in enumerate(g))
def turns(K): q,_,w=np.linalg.svd(K[...,:3,:3]); K=K.copy(); K[...,:3,:3]=q@w; return K
def shake(points,K,sig=3.):
    X=np.stack([inv(M,p) for M,p in zip(K,points)]); return float(np.sqrt(((X-calm(X,sig))**2).sum(2).mean(0)).max())
def lean(load_kg,load_back,load_up,body_kg=45.,body_up=.33): return math.degrees(math.atan2(load_kg*load_back,body_kg*body_up+load_kg*load_up))      # metres from the hips; 45 kg = upper body, arms and head of a man
class Surface:
    def __init__(s,v,F,centre=(0,0)):
        v=np.asarray(v,float); F=np.asarray(F); a=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); N=np.zeros_like(v); [np.add.at(N,F[:,j],a) for j in range(3)]; use=np.unique(F); N=N[use]/np.maximum(np.linalg.norm(N[use],axis=1,keepdims=True),1e-9); P=v[use]; top=P[:,2].max(); o=np.c_[P[:,0]-centre[0],P[:,1]-centre[1],np.maximum(0,P[:,2]-top+2.5)*1.2]; ok=(N*o).sum(1)>.05*np.linalg.norm(o,axis=1); s.P,s.N=P[ok],N[ok]; s.t=KD(s.P)      # only the outer side of the cloth
    def far(s,p,k=6):
        d,i=s.t.query(p,k=k); g=1/np.maximum(d,.06)**2; g/=g.sum(1,keepdims=True); n=(s.N[i]*g[...,None]).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); return (((p[:,None]-s.P[i])*n[:,None]).sum(2)*g).sum(1),n,d[:,0]
def even(Q,n): l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,l[-1],n),l,Q[:,j]) for j in range(3)],1)
def tight(a,b,via,surface,lift=.2,lane=None,rod=None,n=36,steps=(90,80,70)):
    P=np.array([a,*via,b],float); h_=lift if callable(lift) else (lambda p:np.full(len(p),float(lift)))
    for k,it in zip((9,18,n),steps):
        P=even(P,k)
        for _ in range(it):
            P[1:-1]=.5*(P[:-2]+P[2:]); q=P[1:-1]; sd,N,d=surface.far(q); h=h_(q); q=q+N*np.where((sd<h)&(d<2.2),h-sd,0)[:,None]
            if lane is not None: q[:,0]+=(lane[0]-q[:,0])*.35*ss(lane[1],lane[2],q[:,2])*(d<1.2)
            if rod is not None: e=q-rod[0]; al=e@rod[1]; ra=e-al[:,None]*rod[1]; rl=np.maximum(np.linalg.norm(ra,axis=1),1e-6); k_=(al>-.1)&(al<rod[3])&(rl<rod[2]); q[k_]+=(ra/rl[:,None]*(rod[2]-rl)[:,None])[k_]
            P[1:-1]=q
    return even(P,n)
def rot(w):
    a=np.linalg.norm(w)
    if a<1e-12: return np.eye(3)
    k=w/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def between(M,t):
    i=min(max(int(math.floor(t)),0),len(M)-1); u=t-i; g=lambda j:M[min(max(j,0),len(M)-1)]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return turns(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
GRID=(np.arange(25)*.5-6,np.arange(41)*.5-20)
def back_depth(surface,more=None):
    X,Z=np.meshgrid(*GRID,indexing="ij"); P=surface.P[surface.N[:,1]>.15]; P=P if more is None else np.concatenate([P,more]); d,i=KD(P[:,(0,2)]).query(np.stack([X.ravel(),Z.ravel()],1),k=5); g=1/np.maximum(d,.1); y=.5*(P[i,1]*g).sum(1)/g.sum(1)+.5*P[i,1].max(1); return np.where(d[:,0]>.9,-9.,y).reshape(X.shape)
def fall(K,com,skin,top,low,hold,side,back,kg=15.,pull=60.,size=(5.6,16.),sub=80,before=2.2):
    """com = middle of the weight, skin = points on the side of the load that faces the back, top/low (2,3) = where the straps pull on it, all at rest in the coordinates of the chest. hold/side (pictures,2,3) = where the straps leave the shoulders and the sides of the body.
    pull = newton with which the fists keep the lower straps tight. The load settles for `before` seconds first"""
    K=turns(calm(K,1.3)); N=len(K); G=9.81*U; com,skin,top,low=(np.asarray(x,float) for x in(com,skin,top,low)); r_,h_=size; I0=np.diag([kg*(3*r_**2+h_**2)/12]*2+[kg*r_**2/2]); I1=np.linalg.inv(I0); dt=1/FPS/sub; R=K[0][:3,:3].copy(); x=out(K[0],com[None])[0]; v=np.zeros(3); w=np.zeros(3); O=[]; T=[]
    ks,kc=14000.,7000.; cs=2*.9*math.sqrt(ks*kg/2); w0=2*math.pi*3.6; hz,dz=I0[2,2]*w0**2,1.6*I0[2,2]*w0; a_,b_,c_=skin-com,top-com,low-com; len0=np.linalg.norm(x+b_@R.T-out(K[0],hold[0]),axis=1)-.12
    for s in range(-int(before*FPS*sub),(N-1)*sub+1):
        f=max(0.,s/sub); M,M2=between(K,f),between(K,max(0.,(s-1)/sub)); i=min(int(f),N-1); j=min(i+1,N-1); u=f-i; mix=lambda A:A[i]*(1-u)+A[j]*u; F=np.array((0,0,-kg*G)); Q=np.zeros(3); ten_=[]
        for arm_,pt,l0 in((b_,mix(hold),len0),(c_,mix(side),None)):
            H,H2=out(M,pt),out(M2,pt); a=arm_@R.T; d=H-(x+a); l=np.linalg.norm(d,axis=1); e=d/l[:,None]; quick=(((H-H2)/dt-v-np.cross(w,a))*e).sum(1); ten=np.where(l>l0,np.maximum(0,ks*(l-l0)+cs*quick),0) if l0 is not None else np.maximum(0,pull*U+90.*quick); fo=e*ten[:,None]; F=F+fo.sum(0); Q=Q+np.cross(a,fo).sum(0); ten_.append(ten/U)
        a=a_@R.T; p=x+a; c=inv(M,p); g=mix(back); ix=np.clip(np.rint((c[:,0]-GRID[0][0])/.5).astype(int),0,24); iz=np.clip(np.rint((c[:,2]-GRID[1][0])/.5).astype(int),0,40); pen=g[ix,iz]-c[:,1]; hit=pen>0
        if hit.any(): va=v+np.cross(w,a[hit]); rel=va-(p[hit]-out(M2,c[hit]))/dt; yd=M[:3,1]; vn=rel@yd; fo=yd*np.maximum(0,kc*pen[hit]-min(90.,1400./hit.sum())*vn)[:,None]-5000./hit.sum()*(rel-vn[:,None]*yd); F=F+fo.sum(0); Q=Q+np.cross(a[hit],fo).sum(0)
        Om=(M[:3,:3]-M2[:3,:3])@M[:3,:3].T/dt; wm=np.array((Om[2,1]-Om[1,2],Om[0,2]-Om[2,0],Om[1,0]-Om[0,1]))/2; D=M[:3,:3].T@R; Q=Q-M[:3,2]*(hz*math.atan2(D[1,0],D[0,0])+dz*((w-wm)@M[:3,2]))      # two wide bands pressed on the shoulders hold it against turning round
        v=v+F/kg*dt; w=w+R@I1@R.T@(Q-np.cross(w,R@I0@R.T@w))*dt; x=x+v*dt; R=rot(w*dt)@R
        if s<0: v*=1-3.*dt; w*=1-3.*dt
        if s%200==0: q,_,e=np.linalg.svd(R); R=q@e
        if s>=0 and s%sub==0: B=np.eye(4); B[:3,:3]=R; B[:3,3]=x-R@com; O.append(np.linalg.inv(K[s//sub])@B); T.append(ten_)
    return np.array(O),np.array(T)                             # matrices against the chest: multiply with the real K of every picture
def frames(P,N):
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); N=N-d*(N*d).sum(1,keepdims=True); N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); return d,N,np.cross(N,d)
def band(P,N,press,wide=.41,thick=.41,k=8):
    press=np.broadcast_to(press,(len(P),)); _,N,T=frames(P,N); w=np.broadcast_to(wide,(len(P),))*(1+.38*press); h=np.broadcast_to(thick,(len(P),))*(1-.48*press); a=np.arange(k)*2*np.pi/k; return (P[:,None]+T[:,None]*(np.cos(a)[None]*w[:,None])[...,None]+N[:,None]*(np.sin(a)[None]*h[:,None])[...,None]).reshape(-1,3),w,h
def give_way(v,P,N,wide,thick,press,deep=0.,soft=.95,fine=181,only=None):
    """only = True for the points that may move: the body of the jacket. A sleeve that swings past the strap must stay free, or its points jump"""
    v=np.array(v,float); D=np.linspace(0,len(P)-1,fine); ip=lambda A:np.stack([np.interp(D,np.arange(len(A)),A[:,j]) for j in range(3)],1); _,N,T=frames(P,N); P4,n4,t4=ip(P),ip(N),ip(T); w4,h4,c4=(np.interp(D,np.arange(len(P)),np.broadcast_to(x,(len(P),))) for x in(wide,thick,press)); dd,ix=KD(P4).query(v,distance_upper_bound=2.); ok=np.where(np.isfinite(dd))[0]; j=ix[ok]; e=v[ok]-P4[j]; la=np.abs((e*t4[j]).sum(1)); he=(e*n4[j]).sum(1); lim=-h4[j]*.97+(h4[j]+.30)*ss(.72*w4[j],w4[j]+soft,la)-deep; q=(la<w4[j]+soft)&(he>lim)&(he<1.1)&(c4[j]>.02)&(np.asarray(only)[ok] if only is not None else True); v[ok[q]]+=n4[j[q]]*((lim[q]-he[q])*ss(0,.25,c4[j[q]]))[:,None]; return v
def go_with(points,before,after,k=4): d,i=KD(before).query(points,k=k); g=1/np.maximum(d,.02); g/=g.sum(1,keepdims=True); return np.asarray(points,float)+((np.asarray(after,float)-before)[i]*g[...,None]).sum(1)
if __name__=="__main__" and "test" in sys.argv:
    # a small body: an upright tube with a round top; its coordinates are those of the chest
    a=np.linspace(0,2*np.pi,64,endpoint=False); rows=[(1.,z) for z in np.linspace(-20,-3,40)]+[(math.cos(t),-3+2.6*math.sin(t)) for t in np.linspace(.08,1.5,16)]; V=np.array([(4.2*r*math.cos(x),2.7*r*math.sin(x),z) for r,z in rows for x in a]); F=np.array([t for i in range(len(rows)-1) for j in range(64) for t in((i*64+j,i*64+(j+1)%64,(i+1)*64+(j+1)%64),(i*64+j,(i+1)*64+(j+1)%64,(i+1)*64+j))]); S=Surface(V,F); assert len(S.P)>3000
    # a tight string over a ball is the shortest way
    th=np.linspace(0,np.pi,60); ph=np.linspace(0,2*np.pi,120,endpoint=False); B=np.array([(3*math.sin(t)*math.cos(p),3*math.sin(t)*math.sin(p),3*math.cos(t)) for t in th for p in ph]); FB=np.array([t for i in range(59) for j in range(120) for t in((i*120+j,(i+1)*120+j,(i+1)*120+(j+1)%120),(i*120+j,(i+1)*120+(j+1)%120,i*120+(j+1)%120))]); sb=Surface.__new__(Surface); sb.P=B; sb.N=B/3; sb.t=KD(B); P=tight((0,-5,0),(0,5,0),[(.3,0,4.5)],sb,lift=0.,steps=(300,300,300)); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); best=2*4+3*(math.pi-2*math.acos(3/5)); assert abs(L-best)<.06*best and np.linalg.norm(P,axis=1).min()>2.93,(L,best)
    # he walks, bobs and turns round: the load stays a load
    N=60; t=np.arange(N)/FPS; K=np.repeat(np.eye(4)[None],N,0); yaw=np.pi*ss(1.,2.,t)
    for i in range(N): K[i,:3,:3]=rot(np.array((0,0,yaw[i])))@rot(np.array((math.radians(12),0,0))); K[i,:3,3]=(0,-20*t[i]*(t[i]<1)-20*(t[i]>=1),.5*abs(math.sin(2*math.pi*t[i])))
    up=np.array([(2.,3.3,-4.),(-2.,3.3,-4.)]); lo=np.array([(1.2,3.6,-13.5),(-1.2,3.6,-13.5)]); ways=[tight(up[k],(2.6*s,-4.5,-7),[(2.6*s,2.6,-1.5),(2.6*s,0,0.5),(2.6*s,-2.4,-1.8)],S,lift=.15,lane=(2.6*s,-3.5,-1.5)) for k,s in((0,1),(1,-1))]; hold=np.repeat(np.array([w_[np.where(S.far(w_)[0]<.25)[0][0]] for w_ in ways])[None],N,0); side=np.repeat(np.array([(4.3,.5,-11.5),(-4.3,.5,-11.5)])[None],N,0); ang=np.radians(np.linspace(-62,62,9)); skin=np.array([(5.6*math.sin(x),9.-5.6*math.cos(x),z) for z in np.linspace(-18,-2.5,10) for x in ang]); rel,ten=fall(K,(0,9.,-11.),skin,up,lo,hold,side,np.repeat(back_depth(S)[None],N,0),kg=15.,sub=60)
    place=np.array([out(r,np.array([(0,9.,-10.)]))[0] for r in rel]); turn=np.degrees(np.arctan2(rel[:,1,0],rel[:,0,0])); usual=np.median(ten[:,0].sum(1)); assert 40<usual<190 and np.ptp(place,axis=0).max()<2.4 and np.abs(turn).max()<9,(usual,np.ptp(place,axis=0),np.abs(turn).max())      # 15 kg are 147 N, the lower straps pulled by the fists take a part
    # the strap follows the body, a strap on springs waves
    W=[out(M,ways[0]) for M in K]; good=shake(W,K); x=ways[0].copy(); vel=np.zeros_like(x); bad=[]
    for i in range(N): goal=out(K[i],ways[0]); x=goal if i==0 else x; vel+=((goal-x)*400-vel*6)/FPS*.5; x=x+vel/FPS; bad.append(x.copy())
    worse=shake(bad,K); assert good<1e-6 and worse>.05,(good,worse)
    # flat where it presses, the cloth goes down under it, the layer below too
    n=S.far(ways[0])[1]; h=S.far(ways[0])[0]; press=ss(.75,.30,h); ring,w_,h_=band(ways[0],n,press); R_=ring.reshape(-1,8,3); flat=np.linalg.norm(R_[:,2]-R_[:,6],axis=1)/np.linalg.norm(R_[:,0]-R_[:,4],axis=1); assert flat[press>.95].max()<.45 and flat[press<.02].min()>.95; V2=give_way(V,ways[0],n,w_,h_,press); V3=give_way(V*(.985,.985,1),ways[0],n,w_,h_,press,deep=.1); dd,ix=KD(ways[0][press>.95]).query(V2); _,nn,tt=frames(ways[0],n); q=np.where(press>.95)[0][ix]; e=V2-ways[0][q]; under=(np.abs((e*tt[q]).sum(1))<.3)&(dd<.5); assert under.sum()>10 and (e[under]*nn[q[under]]).sum(1).max()<-.1,(under.sum(),)
    keep=give_way(V,ways[0],n,w_,h_,press,only=np.zeros(len(V),bool)); assert np.abs(keep-V).max()==0
    sew=V[::7]*1.004; gone=go_with(sew,V,V2); down=np.linalg.norm(V2-V,axis=1)[::7]; off_=np.abs(np.linalg.norm(gone-sew,axis=1)-down); assert off_.mean()<.02 and off_.max()<.30 and down.max()>.05,(off_.mean(),off_.max(),down.max())      # a seam moves as far as its cloth
    assert 9<lean(15,.32,.35)<16 and lean(0,.3,.3)==0
    print("OK load: shoulders carry",round(float(usual)),"N, load moves",round(float(np.ptp(place,axis=0).max()*100/U),1),"cm and",round(float(np.abs(turn).max()),1),"degrees while he turns round; a strap on springs shakes",round(worse*100/U,1),"cm, a tight one 0")
