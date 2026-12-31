"""Tools for a head that lives: a ready base mesh gets a jaw, close teeth and lids that slide over the eyeball.
    import livinghead as L                                  (inside Blender)
    blender -b --factory-startup --python-exit-code 1 -P livinghead.py        tests everything on simple shapes
points are numpy arrays (n,3), the face looks along -Y, z is up"""
import sys,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def ring(a,b,F):
    """the closed edge loop that starts with the edge a-b in a mesh of four-sided faces (None when it does not close): the place to cut and sew a neck, or to take a lip or lid edge"""
    nb={}; ef={}
    for i,f in enumerate(F):
        for p,q in zip(f,tuple(f[1:])+tuple(f[:1])): nb.setdefault(p,set()).add(q); nb.setdefault(q,set()).add(p); ef.setdefault((min(p,q),max(p,q)),[]).append(i)
    R=[a,b]
    while len(R)<len(nb)+2:
        p,c=R[-2],R[-1]; side={q for i in ef[(min(p,c),max(p,c))] for q in F[i]}; n=[q for q in nb[c] if q!=p and q not in side]
        if len(nb[c])!=4 or len(n)!=1: return None
        if n[0]==R[0]: return R
        if n[0] in R: return None
        R.append(n[0])
def jaw(p,f,j,joint=(-.1,2.0),turn=17.,slide=.26):
    """p moves with the lower jaw as far as f says (0 skull .. 1 jaw), j 0 closed .. 1 wide open. The jaw turns AND slides forward, or the chin falls back into the neck"""
    p=np.asarray(p,float); f=np.broadcast_to(np.asarray(f,float),p.shape[:-1]); a=np.radians(j*turn)*f; c,s=np.cos(a),np.sin(a); y,z=p[...,1]-joint[0],p[...,2]-joint[1]; q=p.copy(); q[...,1]=joint[0]+y*c-z*s-slide*j*f; q[...,2]=joint[1]+y*s+z*c; return q
def in_flesh(B,p):
    """True when p lies inside the body: an odd number of skins on the way out to the front. Do not use the normal of the nearest face, it lies near sharp edges such as lips"""
    o=Vector([float(c) for c in p]); d=Vector((.013,-1,.017)).normalized(); k=0
    while k<40:
        h=B.ray_cast(o,d)[0]
        if h is None: break
        k+=1; o=h+d*1e-4
    return k%2==1
def free(B,P,gap): return all(B.find_nearest([float(c) for c in p])[3]>=gap and not in_flesh(B,p) for p in P)
def fit_row(row,shapes,gap=.016,back=np.arange(.02,.6,.02),wide=np.arange(.60,.35,-.02),prefer=.7):
    """row(back,width,j) -> points of a row of teeth; shapes: [(tree of the skin, jaw)], also the ways between. Closest to the lips first, width counts less. None: the hollow is too small, grow it"""
    for c,b,w in sorted((b+prefer*(max(wide)-w),b,w) for b in back for w in wide):
        if all(free(B,row(b,w,j),gap) for B,j in shapes): return float(b),float(w)
def grow(P,wish,skin,thick,steps=20):
    """the hollow of the mouth grows by wish (n,3), every point only while thick is left to the skin -> new points. Thin lips are what lets teeth stand close"""
    P=np.asarray(P,float); d=[skin.find_nearest(p.tolist())[3] for p in P]; k=np.zeros(len(P)); go=np.ones(len(P),bool)
    for t in np.linspace(1/steps,1,steps):
        for i in np.where(go)[0]:
            if skin.find_nearest((P[i]+wish[i]*t).tolist())[3]>=min(d[i],thick): k[i]=t
            else: go[i]=False
    return P+wish*k[:,None]
def through(V,skin,hollow):
    """how often the hollow comes through the skin. A check of part against part never sees this, both are one mesh"""
    V=[list(map(float,p)) for p in V]; return len(BVHTree.FromPolygons(V,skin).overlap(BVHTree.FromPolygons(V,hollow)))
def lid(P,eye,r,c,upper,lower,w,meet=.1,room=.03):
    """lid points turn round the eyeball (centre eye, radius r). upper, lower: angle of the open edge for each point, w how far it follows (1 edge .. 0 fold), c 0 open .. 1 closed. Only forward from the ball, never sideways, or the corners gape"""
    D=np.asarray(P,float)-eye; t=np.arctan2(D[:,2],-D[:,1]); rho=np.hypot(D[:,1],D[:,2]); goal=lower+meet*(upper-lower); n=t+c*w*np.where(t>=(upper+lower)/2,goal-upper,goal-lower); q=D.copy(); q[:,1]=-rho*np.cos(n); q[:,2]=rho*np.sin(n); m=np.sqrt(np.maximum(0,(r+room)**2-q[:,0]**2)); z=rho<m; q[z,1:]*=(m[z]/np.maximum(rho[z],1e-9))[:,None]; return q+eye
def test():
    import bmesh; bad=[]
    def ck(n,ok,*x): print("ok   " if ok else "FAULT",n,*x); bad.append(n) if not ok else None
    F=[(k*8+i,k*8+(i+1)%8,k*8+8+(i+1)%8,k*8+8+i) for k in range(4) for i in range(8)]; ck("an edge loop round a neck closes",sorted(ring(16,17,F))==list(range(16,24))); ck("an open edge gives no loop",ring(0,8,F) is None)
    def ball(r): b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=3,radius=r); v=np.array([q.co[:] for q in b.verts]); f=[tuple(q.index for q in g.verts) for g in b.faces]; b.free(); return v,f
    o,fo=ball(2.); i,fi=ball(1.); V=np.r_[o,i]; H=[tuple(a+len(o) for a in f) for f in fi]; tree=lambda V,F:BVHTree.FromPolygons([list(map(float,p)) for p in V],F); B=tree(V,fo+H); S=tree(o,fo)
    ck("flesh and air are told apart",in_flesh(B,(0,0,1.5)) and in_flesh(B,(0,-1.5,0)) and not in_flesh(B,(0,0,0)) and not in_flesh(B,(0,-3,0)))
    row=lambda b,w,j:np.array([(w*x,-1.05+b+.3*x*x,0) for x in (-1,-.5,0,.5,1)]); b=fit_row(row,[(B,0)],.05); ck("teeth stand close behind the wall and never in it",b is not None and .09<b[0]<.13 and free(B,row(*b,0),.05),b)
    ck("no room gives no teeth",fit_row(row,[(B,0)],1.2) is None)
    g=grow(i,i*1.5,S,.3); r=np.linalg.norm(g,axis=1); ck("the hollow grows and leaves the skin thick enough",r.min()>1.4 and r.max()<1.72,r.min().round(2),r.max().round(2)); ck("a grown hollow stays inside",through(np.r_[o,g],fo,H)==0); g2=i.copy(); g2[5]*=2.3; ck("a hole in the chin is found",through(np.r_[o,g2],fo,H)>0)
    a=jaw([(0,-2.5,1.0),(0,-2.2,0.),(0,-2.6,1.3)],[1,1,0],1.); a0=jaw([(0,-2.2,0.)],1,1.,slide=0); ck("the jaw goes down and forward, the skull stays",a[0,2]<.4 and a[1,1]<a0[0,1]-.2 and np.allclose(a[2],(0,-2.6,1.3)))
    eye=np.array([.8,-2.,2.7]); R=.28; x=np.linspace(-.2,.2,9); h=np.sqrt((R+.03)**2-x**2); E=lambda t:np.stack([x,-h*np.cos(t),h*np.sin(t)],1)+eye; P=np.r_[E(.45),E(-.45)]; up=np.full(18,.45); near=min(np.linalg.norm(lid(P,eye,R,c,up,-up,np.ones(18))-eye,axis=1).min() for c in np.linspace(0,1,9)); q=lid(P,eye,R,1.,up,-up,np.ones(18)); ck("a lid never enters the eyeball on its way",near>=R+.029,round(near,3)); ck("closed lids meet and keep their corners",np.abs(q[:9]-q[9:]).max()<1e-6 and np.allclose(q[:,0],P[:,0]))
    q=lid(P,eye,R,1.,up,-up,np.zeros(18)); ck("the fold above the lid stays",np.allclose(q,P)); print(len(bad),"faults, living head"); sys.exit(1 if bad else 0)
if __name__=="__main__": test()
