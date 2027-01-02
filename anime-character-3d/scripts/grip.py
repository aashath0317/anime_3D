"""a hand that holds a strap, a stick, a handle: does the thing go through the skin, and is the hand really closed round it?
  local(points,wrist,ahead,palm,left)   coordinates of the hand: u = wrist to knuckles, v = out of the palm, w = towards the thumb
  middle(rings,k)                       middle line of a tube made of rings with k points each
  widths(rings,k)                       radius of every ring, for a soft thing that is pressed narrow in the fist; `radius` below may be such a list
  through(skin,line,radius)             (skin points inside the thing, deepest, % of the skin that touches it). Right is 0 inside and 3 % or more touching
  closed(skin,line,radius,at)           how far round the thing the hand closes at the place `at`, in degrees. Below 180 it lies on the hand, it is not held
  channel(hand,radius,heights)          for each height w the free place (u,v) that touches the most skin: the way the thing has to take. `hand` in coordinates of the hand, None where nothing is free
  numbers(...)                          part number of every face of a hand for the lines (depthlines.finger_numbers): each finger, its three parts, the nail, the back behind the knuckle
python grip.py test"""
import sys,numpy as np
def local(points,wrist,ahead,palm,left):
    h=np.asarray(ahead,float); h=h/np.linalg.norm(h); p=np.asarray(palm,float); p=p-h*(p@h); p/=np.linalg.norm(p); t=np.cross(p,h) if left else np.cross(h,p); return (np.asarray(points,float)-np.asarray(wrist,float))@np.stack([h,p,t],1)
def middle(rings,k): return np.asarray(rings,float).reshape(-1,k,3).mean(1)
def widths(rings,k): R=np.asarray(rings,float).reshape(-1,k,3); return np.linalg.norm(R-R.mean(1,keepdims=True),axis=2).mean(1)
def nearest(skin,line,radius=0.):
    """distance of every point to the line, the nearest place on it, and the radius there"""
    P=np.asarray(skin,float); L=np.asarray(line,float); r=np.broadcast_to(np.asarray(radius,float),(len(L),)); best=np.full(len(P),np.inf); at=np.zeros_like(P); rad=np.zeros(len(P))
    for i,(a,b) in enumerate(zip(L[:-1],L[1:])):
        e=b-a; t=np.clip(((P-a)@e)/max(1e-12,e@e),0,1); q=a+t[:,None]*e; ri=r[i]+(r[i+1]-r[i])*t; d=np.linalg.norm(P-q,axis=1); k=d-ri<best-rad; best[k]=d[k]; at[k]=q[k]; rad[k]=ri[k]
    return best,at,rad
def through(skin,line,radius,slack=.07,touch=.30):
    if len(skin)==0: raise ValueError("no skin points near the thing: wrong hand, wrong picture or wrong coordinates")
    d,_,r=nearest(skin,line,radius); return int((d<r*(1-slack)).sum()),round(float(max(0.,(r-d).max())),3),round(float((d<r*(1+touch)).mean()*100),1)
def closed(skin,line,radius,at,reach=.9,thick=1.6):
    """looks along the thing at the place `at` (half a hand up and down) and counts in which of 24 directions there is skin"""
    L=np.asarray(line,float); at=np.asarray(at,float); i=int(np.linalg.norm(L-at,axis=1).argmin()); i=min(max(i,1),len(L)-2); ax=L[i+1]-L[i-1]; ax/=np.linalg.norm(ax); d,q,rr=nearest(skin,L,radius); radius=float(np.broadcast_to(np.asarray(radius,float),(len(L),))[i]); P=np.asarray(skin,float); k=(d<rr*thick)&(np.abs((P-at)@ax)<radius*2*reach); r=(P-q)[k]; x=np.cross(ax,(0,0,1.) if abs(ax[2])<.9 else (1.,0,0)); x/=np.linalg.norm(x); y=np.cross(ax,x); a=np.degrees(np.arctan2(r@y,r@x))%360; return len(np.unique((a//15).astype(int)))*15
def channel(hand,radius,heights,half=None,step=.12,span=8.):
    """no place with skin inside the radius; of the free ones the one with most skin close to it"""
    H=np.asarray(hand,float); half=half or radius*.25; out=[]
    for w in heights:
        c=H[np.abs(H[:,2]-w)<half][:,:2]
        if len(c)<8: out.append(None); continue
        s=radius*step; lo,hi=np.maximum(c.min(0)-radius,c.mean(0)-radius*span),np.minimum(c.max(0)+radius,c.mean(0)+radius*span); g=np.stack(np.meshgrid(np.arange(lo[0],hi[0],s),np.arange(lo[1],hi[1],s)),-1).reshape(-1,2); D=np.linalg.norm(g[:,None]-c[None],axis=2); free=D.min(1)>=radius; n=np.where(free,(D<radius*1.7).sum(1),-1); k=int(n.argmax()); out.append((round(float(g[k][0]),2),round(float(g[k][1]),2)) if n[k]>0 else None)
    return out
def numbers(middle_,normal,share,joints,wrist,left,hand=0,nail=None,first=100,behind=.66):
    """middle_, normal: middle and direction of every face in the rest pose. share: (faces,5) how much each face belongs to thumb, first, middle, ring, little finger (0..1, from the bone weights; the ball of the thumb belongs to the palm).
    joints: (5,3,3) places of the three joints of every finger in the rest pose. For the thumb the first one is not used. nail: True for faces of a nail. Returns 0 for the palm and everything else"""
    C=np.asarray(middle_,float); J=np.asarray(joints,float); S=np.asarray(share,float); N=np.asarray(normal,float); nail=np.zeros(len(C),bool) if nail is None else np.asarray(nail,bool); code=np.zeros(len(C),np.int32); unit=lambda v:v/np.linalg.norm(v)
    for d in range(5):
        q=S[:,d]>=.5
        if not q.any(): continue
        a=J[d]; u=[unit(a[1]-a[0]),unit(a[2]-a[1])]; t=C[q][((C[q]-a[2])@u[1]).argmax()]-a[2]; u.append(unit(t)); cut=lambda j:(C-a[j])@unit(u[j-1]+u[j])>0; k=np.where(cut(2),2,0) if d==0 else np.where(cut(2),2,np.where(cut(1),1,0)); code[q]=(first+hand*25+d*5+np.where(nail,3,k))[q]
    K=J[1:,0]; w0=np.asarray(wrist,float); r=unit(K[1]-w0); c=K[0]-K[3]; n=unit(np.cross(r,c) if left else np.cross(c,r)); t=np.cross(n,r); P=C-w0; ku,kw=(K-w0)@r,(K-w0)@t; o=np.argsort(kw); i=o[np.searchsorted((kw[o][1:]+kw[o][:-1])/2,P@t)]; L=np.linalg.norm(K[1]-w0)
    back=(N@n<-.25)&(code==0)&(P@r>ku[i]-behind)&(P@r<ku[i]+.5*behind)&(np.linalg.norm(P,axis=1)<1.6*L)&(P@t>kw.min()-.5*behind)&(P@t<kw.max()+.5*behind); code[back]=(first+hand*25+(i+1)*5+4)[back]; return code
if __name__=="__main__" and "test" in sys.argv:
    # a hand as a shell: flat palm, fingers that go round a stick of radius .42 whose middle stands at u 1.9, v 1.0, open towards the wrist
    R=.42; a=np.radians(np.linspace(-95,150,90)); w=np.linspace(-1,1,40); A,W=np.meshgrid(a,w); fingers=np.stack([1.9+.47*np.cos(A),1.0+.47*np.sin(A),W],-1).reshape(-1,3); U,W2=np.meshgrid(np.linspace(0,1.9,60),w); palm=np.stack([U,np.full_like(U,.53),W2],-1).reshape(-1,3); hand=np.concatenate([fingers,palm])
    L=lambda u,v:np.stack([np.full(30,u),np.full(30,v),np.linspace(-3,3,30)],1)
    good=through(hand,L(1.9,1.0),R); assert good[0]==0 and good[2]>20,good; bad=through(hand,L(1.5,.62),R); assert bad[0]>300 and bad[1]>.25,bad
    c0=closed(hand,L(1.9,1.0),R,(1.9,1.0,0)); c1=closed(palm,L(1.2,.97),R,(1.2,.97,0)); assert c0>=225 and c1<=135,(c0,c1)
    for x in channel(hand,R,(-.6,0,.6)): assert x and abs(x[0]-1.9)<.1 and abs(x[1]-1.)<.1,x
    assert channel(hand,R,(5.,))==[None]
    # a soft strap: wide outside, pressed narrow in the fist. With one width for all it would seem to cross
    soft=np.where(np.abs(np.linspace(-3,3,30))<1.3,R,.62); assert through(hand,L(1.9,1.0),soft)[0]==0 and through(hand,L(1.9,1.0),.62)[0]>1000; g=np.linspace(0,2*np.pi,8,endpoint=False); ring=np.stack([np.stack([r*np.cos(g),r*np.sin(g),np.full(8,z_)],1) for r,z_ in((.3,0),(.5,1))]); assert np.allclose(widths(ring,8),(.3,.5))
    try: through(np.zeros((0,3)),L(0,0),R); raise SystemExit("no error for an empty hand")
    except ValueError: pass
    # both hands, turned and moved somewhere else in the world, give the same coordinates
    for left in(True,False):
        h=np.array((-.27,-.96,.08)); h/=np.linalg.norm(h); p=np.array((-.96,.27,-.07))*(1 if left else -1); p-=h*(p@h); p/=np.linalg.norm(p); t=np.cross(p,h) if left else np.cross(h,p); X=hand@np.stack([h,p,t]); X+=np.array((4.5,49.,-9.)); assert np.abs(local(X,(4.5,49.,-9.),h,p,left)-hand).max()<1e-6
    # a flat hand: palm 0..2, fingers 2..4.4 with joints at 2, 3, 3.8, thumb beside it. Left and right, both with the same numbers
    for left in(True,False):
        m=1 if left else -1; g=np.array([(x,y,z) for x in np.arange(.05,4.4,.1) for y in np.arange(-.95,1.,.1) for z in(-.2,.2)]); nr=np.zeros_like(g); nr[:,2]=np.sign(g[:,2]); J=np.array([[(.5,1.2,0),(1.3,1.6,0),(1.9,1.8,0)]]+[[(2.,y,0),(3.,y,0),(3.8,y,0)] for y in(.75,.25,-.25,-.75)],float); f=np.zeros((len(g),5)); 
        for d,y in enumerate((.75,.25,-.25,-.75)): f[(g[:,0]>2)&(np.abs(g[:,1]-y)<.25),d+1]=1
        flip=np.array((1,m,1)); nn=(g[:,0]>4.1)&(g[:,2]<0); c=numbers(g*flip,nr*flip,f,J*flip,(0,0,0),left,nail=nn); at=lambda x,y,z:int(c[np.linalg.norm(g-np.array((x,y,z)),axis=1).argmin()]); up=-.2 if at(1.75,.75,-.2)==109 else .2
        assert (at(2.45,.75,.2),at(3.45,.75,.2),at(4.05,.75,.2),at(4.25,.75,-.2))==(105,106,107,108),(at(2.45,.75,.2),at(3.45,.75,.2),at(4.05,.75,.2)); assert at(3.45,-.75,.2)==121 and at(.5,.25,.2)==0==at(.5,.25,-.2); assert at(1.75,.75,up)==109 and at(1.75,-.75,up)==124 and at(1.75,.75,-up)==0
    print("OK grip: in the fist",good,", through the palm",bad,", closed",c0,"degrees, lying on the palm",c1)
