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
def jaw_line(T,side,unit=1.):
    """the drawn line of the jaw on the skin, one shape for every angle. T = tree of the outer skin, side = [(y,z), ...] read on the side picture from the earlobe down to the bend of the jaw and on to where the front view begins; the rest is found: the lowest edge the front view sees below the chin. -> points from the ear to the middle of the chin (x > 0), smooth normals. Chin at the origin, 2.73 units from chin to eyes"""
    import kit as K
    near=lambda q,i:np.array(T.find_nearest(Vector(q))[i]); P=[np.array(T.ray_cast(Vector((9*unit,y*unit,z*unit)),Vector((-1,0,0)))[0]) for y,z in side]; F=[]; zs=np.arange(-.40,.75,.01)*unit
    for x in np.linspace(min(.80*unit,P[-1][0]-.12*unit),0,9): y=np.array([(lambda h:h.y if h else 9*unit)(T.ray_cast(Vector((x,-9*unit,z)),Vector((0,1,0)))[0]) for z in zs]); j=int(np.argmax(y[:-6]-y[6:]))+6; F.append(np.array((x,y[j],zs[j]+.012*unit)))
    L=K.spline(np.array(P+F),160); L[-1,0]=0; han=lambda n:np.hanning(n)/np.hanning(n).sum(); g,g2=han(23),han(61)
    M=np.r_[L,L[-2:-41:-1]*[-1,1,1]]; Q=np.stack([np.convolve(np.pad(M[:,i],30,mode="edge"),g2,"valid") for i in range(3)],1)[:len(L)]; w=np.clip((np.linspace(0,1,len(L))-.30)/.2,0,1)[:,None]; L=L*(1-w)+Q*w; L[-1,0]=0
    for _ in range(3): L=np.array([near(q,0) for q in L]); M=np.r_[2*L[0]-L[11:0:-1],L,L[-2:-13:-1]*[-1,1,1]]; L=np.stack([np.convolve(M[:,i],g,"valid") for i in range(3)],1)
    L=np.array([near(q,0) for q in L]); L[-1,0]=0; N=np.array([near(q,1) for q in L]); N=np.stack([np.convolve(np.pad(N[:,i],11,mode="edge"),g,"valid") for i in range(3)],1); return L,N/np.linalg.norm(N,axis=1)[:,None]
def jaw_side(v,L,N):
    """how far every point lies above (+, cheek) or below (-, neck) the jaw line, along the skin: the shadow of the head starts at 0, the skin above stays lit"""
    t=np.gradient(L,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; up=np.cross(N,t); up*=np.sign((up*[0,-.5,.85]).sum(1)+1e-9)[:,None]; up/=np.linalg.norm(up,axis=1)[:,None]; q=np.array(v,float); q[:,0]=np.abs(q[:,0]); s=np.empty(len(q))
    for a in np.array_split(np.arange(len(q)),max(1,len(q)//4000)): j=np.linalg.norm(q[a][:,None]-L[None],axis=2).argmin(1); s[a]=((q[a]-L[j])*up[j]).sum(1)
    return s
def jaw_tube(L,N,r=.0205,m=8,lift=.007):
    """the line as one thin tube over both halves, thin at the ears -> points, faces. Move L with the skin it lies on for every mouth shape (ride)"""
    A=np.r_[L,(L[:-1]*[-1,1,1])[::-1]]; M=np.r_[N,(N[:-1]*[-1,1,1])[::-1]]; A=A+M*lift; n=len(A); w=r*np.minimum(1,(1-np.abs(np.linspace(-1,1,n)))/.20)**.7+.0012; t=np.gradient(A,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; a=M-t*(M*t).sum(1)[:,None]; a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(t,a); q=np.linspace(0,2*np.pi,m+1)[:-1]
    return (A[:,None]+w[:,None,None]*(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])).reshape(-1,3),[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]
def side_fade(mat,name="along",cut=.45,start=65.,end=82.):
    """a drawn contour that is only half there from the exact side: the line material shows points up to cut (attribute name: 0 at the ear .. 1 at the chin) in the side view, everything up to start degrees of turning, and shortens softly in between"""
    mat.use_nodes=True; t=mat.node_tree; N=t.nodes.new; L=t.links.new; o=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL"); src=o.inputs[0].links[0].from_socket
    def m(op,a,b=None,c=None):
        n=N("ShaderNodeMath"); n.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    g=N("ShaderNodeNewGeometry"); x=N("ShaderNodeSeparateXYZ"); L(g.outputs["Incoming"],x.inputs[0]); r=N("ShaderNodeMapRange"); r.interpolation_type="SMOOTHSTEP"; r.inputs["From Min"].default_value=math.sin(math.radians(start)); r.inputs["From Max"].default_value=math.sin(math.radians(end)); L(m("ABSOLUTE",x.outputs[0]),r.inputs["Value"]); limit=m("SUBTRACT",1.12,m("MULTIPLY",r.outputs[0],1.12-cut)); a=N("ShaderNodeAttribute"); a.attribute_name=name; q=N("ShaderNodeMapRange"); q.inputs["From Min"].default_value=-.07; q.inputs["From Max"].default_value=.0; L(m("SUBTRACT",a.outputs["Fac"],limit),q.inputs["Value"])
    tr=N("ShaderNodeBsdfTransparent"); mx=N("ShaderNodeMixShader"); L(q.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    if hasattr(mat,"surface_render_method"): mat.surface_render_method="BLENDED"
    return mat
def ride(L,T,F,rest,shape):
    """points on the skin go with it: rest and shape are the same mesh in two poses, T the tree of the faces F at rest"""
    O=np.empty_like(L)
    for i,q in enumerate(L): f=list(F[T.find_nearest(Vector(q))[2]]); w=1/np.maximum(np.linalg.norm(rest[f]-q,axis=1),1e-5)**2; w/=w.sum(); O[i]=q+(w[:,None]*(shape[f]-rest[f])).sum(0)
    return O
def sculpt_field(V, T, forms, keep=(), mirror=True):
    """the sculpt as numbers: how far each point moves along its normal. forms = [(points, width, height), ...], points along a ridge (+) or groove (-), laid on the skin T; one point twice = a round bulge. keep = [(centre, inner, outer), ...] places that stay free, always the lids. Every point of a line counts by its nearness, so the ends fade and nothing steps"""
    q = np.array(V, float); out = np.zeros(len(q))
    if mirror: q[:, 0] = np.abs(q[:, 0])
    for P, w, h in forms:
        P = np.array(P, float); u = np.linspace(0, 1, 48); t = np.linspace(0, 1, len(P)); C = np.stack([np.interp(u, t, P[:, i]) for i in range(3)], 1); g = np.hanning(13); g /= g.sum(); C = np.stack([np.convolve(np.pad(C[:, i], 6, mode="reflect", reflect_type="odd"), g, "valid") for i in range(3)], 1); C = np.array([list(T.find_nearest(Vector(c))[0]) for c in C])
        if mirror: C[:, 0] = np.abs(C[:, 0])
        j = np.where(((q > C.min(0) - 3 * w) & (q < C.max(0) + 3 * w)).all(1))[0]; f = np.minimum(1, np.minimum(u, 1 - u) / .25 + .12)
        for s in np.array_split(j, max(1, len(j) // 20000)):
            if len(s): m = np.linalg.norm(q[s][:, None] - C[None], axis=2); d = m.min(1); n = np.exp(-(m ** 2 - d[:, None] ** 2) / (.6 * w * w)); out[s] += h * np.exp(-(d / w) ** 2) * (n * f).sum(1) / n.sum(1)
    for c, a, b in keep: t = np.clip((np.linalg.norm(np.array(V, float) - np.array(c), axis=1) - a) / (b - a), 0, 1); out *= t * t * (3 - 2 * t)
    return out
def pull_tight(skin, normals, edges, start, least=.07, rounds=90, pull=.5, hold=None):
    """a garment grown from the skin below it: every point starts where the cloth wants to be (start), then the cloth is pulled tight like fabric, bridges small dents and never comes nearer to the skin than least (a number or one per point). hold 0..1 per point keeps a cut form (straight trouser legs). It does not span a whole waist or chest: that form belongs into start. Open edges stay where they are. Same points as the skin, so the bone weights fit at once"""
    p, n, v, E = np.array(skin, float), np.array(normals, float), np.array(start, float), np.array(edges); N = len(p); c = np.maximum(np.bincount(E.ravel(), minlength=N), 1)[:, None]; w = np.full(N, float(pull)) * (1 if hold is None else 1 - np.asarray(hold, float)); l = np.broadcast_to(np.asarray(least, float), N)
    for _ in range(rounds): a = np.stack([np.bincount(E[:, 0], v[E[:, 1], i], N) + np.bincount(E[:, 1], v[E[:, 0], i], N) for i in range(3)], 1) / c; v = v + (a - v) * w[:, None]; v += n * np.maximum(l - ((v - p) * n).sum(1), 0)[:, None]
    return v
def hair_shade(V, N, F, hair, light=(-.22, -.62, .75), reach=.75, rays=24, calm=9):
    """share of rays towards the light that meet hair within reach, for every skin point: over .5 the skin lies in the shade of the hair. Calmed along the skin, or the edge of the shade frays"""
    r = np.random.default_rng(4); l = np.array(light, float); l /= np.linalg.norm(l); D_ = [Vector(l + r.normal(0, .10, 3)).normalized() for _ in range(rays)]; a = np.array([np.mean([hair.ray_cast(Vector(p + n * .03), d, reach)[0] is not None for d in D_]) for p, n in zip(np.array(V, float), np.array(N, float))])
    F = [tuple(f) for f in F]; e = np.array(sorted({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f))})); c = np.maximum(np.bincount(e.ravel(), minlength=len(a)), 1)
    for _ in range(calm): a = .35 * a + .65 * (np.bincount(e[:, 0], a[e[:, 1]], len(a)) + np.bincount(e[:, 1], a[e[:, 0]], len(a))) / c
    return a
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
    import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))          # a simple head on a neck
    h,fh=ball(1.); h=h*[1.55,1.95,2.1]+[0,-.55,2.05]; c=[(.8*math.cos(t),.25+.8*math.sin(t),z) for z in (-2.5,1.2) for t in np.linspace(0,2*np.pi,33)[:-1]]; V=np.r_[h,c]; Fj=fh+[(len(h)+i,len(h)+(i+1)%32,len(h)+32+(i+1)%32,len(h)+32+i) for i in range(32)]; T=tree(V,Fj); JL,JN=jaw_line(T,[(-.2,1.5),(-.25,1.2),(-.4,.9),(-.8,.6),(-1.2,.4)])
    d=max(T.find_nearest(Vector(q))[3] for q in JL); ck("the jaw line lies on the skin from the ear to the middle of the chin",d<.01 and JL[0,2]>1.3 and abs(JL[-1,0])<1e-6 and JL[-1,2]<.35 and np.abs(np.diff(JL,axis=0)).max()<.12,round(d,4),JL[-1].round(2))
    m=JL[60]; up_=T.find_nearest(Vector(m+[0,-.15,.25]))[0]; dn=T.find_nearest(Vector(m+[0,.15,-.25]))[0]; s=jaw_side(np.array([up_,dn]),JL,JN); ck("cheek above, neck below the line",s[0]>.05 and s[1]<-.05,s.round(2)); W=V.copy(); W[:,2]-=.4; ck("the line goes with the skin",np.allclose(ride(JL,T,Fj,V,W),JL-[0,0,.4],atol=1e-6)); J_,_=jaw_tube(JL,JN); ck("the line is the same on both sides",abs(J_[:,0].max()+J_[:,0].min())<1e-3)
    import bpy                                                   # a line that shortens in the side view: rendered from the front, half turned and from the side
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc=bpy.context.scene; r=sc.render; r.engine="BLENDER_EEVEE"; r.film_transparent=True; r.resolution_x,r.resolution_y=40,120; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; Z=np.linspace(0,1,41); me=bpy.data.meshes.new("l"); me.from_pydata([(.06*math.cos(t),.06*math.sin(t),a) for a in Z for t in np.linspace(0,2*np.pi,9)[:-1]],[],[(i*8+j,i*8+(j+1)%8,i*8+8+(j+1)%8,i*8+8+j) for i in range(40) for j in range(8)]); me.attributes.new("along","FLOAT","POINT").data.foreach_set("value",np.repeat(Z,8).astype(np.float32)); ob=bpy.data.objects.new("l",me); sc.collection.objects.link(ob); mt=bpy.data.materials.new("l"); mt.use_nodes=True; t=mt.node_tree; t.nodes.clear(); em=t.nodes.new("ShaderNodeEmission"); ou=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(em.outputs[0],ou.inputs[0]); me.materials.append(side_fade(mt)); c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=1.2; cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; import tempfile; pth=os.path.join(tempfile.gettempdir(),"livinghead_test.png"); seen=[]
    for g in (0,60,90): x=math.radians(g); cam.location=(5*math.sin(x),-5*math.cos(x),.5); cam.rotation_euler=(math.pi/2,0,x); r.filepath=pth; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(pth); px=np.empty(40*120*4,np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); a=px.reshape(120,40,4)[:,20,3]; seen.append(float((a>.5).sum()/100))
    os.remove(pth); ck("a line is whole from the front and half turned, short from the side",seen[0]>.95 and seen[1]>.95 and .35<seen[2]<.50,seen)
    V5,F5=ball(1.); b5=bmesh.new(); bmesh.ops.create_icosphere(b5,subdivisions=5,radius=1.); V5=np.array([q.co[:] for q in b5.verts]); F5=[tuple(q.index for q in g.verts) for g in b5.faces]; b5.free(); T5=tree(V5,F5); FO=[([(.3,-.9,.3),(.6,-.7,.3),(.85,-.4,.3)],.15,.05),([(.2,-.95,-.4)]*2,.2,-.04)]; h5=sculpt_field(V5,T5,FO); e5=np.array([(f[0],f[1]) for f in F5]); far=np.linalg.norm(V5-[0,1,0],axis=1)<.8
    ck("a ridge goes out, a dent goes in, the rest stays",.035<h5.max()<.055 and -.045<h5.min()<-.01 and np.abs(h5[far]).max()<1e-6,h5.max().round(3),h5.min().round(3)); ck("the sculpt has no step",np.abs(h5[e5[:,0]]-h5[e5[:,1]]).max()<.022,np.abs(h5[e5[:,0]]-h5[e5[:,1]]).max().round(3)); ck("both sides are alike",np.allclose(sculpt_field(V5*[-1,1,1],T5,FO),h5) and np.abs(sculpt_field(V5,T5,FO,mirror=False)[V5[:,0]<-.5]).max()<1e-6)
    c5=np.array([.6,-.7,.3]); c5/=np.linalg.norm(c5); k5=sculpt_field(V5,T5,FO,keep=[(c5,.15,.3)]); ck("a kept place stays free of the sculpt",np.abs(k5[np.linalg.norm(V5-c5,axis=1)<.15]).max()<1e-9 and np.abs(k5).max()>.02)
    g5=np.linspace(-1,1,41); G=np.array([(x,-1.,z) for z in g5 for x in g5]); FG=[(i*41+j,i*41+j+1,i*41+42+j,i*41+41+j) for i in range(40) for j in range(40)]; HP=tree([(-2,-1.4,.5),(2,-1.4,.5),(2,-1.0,.5),(-2,-1.0,.5)],[(0,1,2,3)]); a5=hair_shade(G,np.tile([0,-1.,0],(len(G),1)),FG,HP); z5=G[:,2]; ck("hair throws its shade below itself, not above and not far away",a5[(z5>.2)&(z5<.4)].min()>.5 and a5[z5>.65].max()<.5 and a5[z5<-.3].max()<.5)
    k6=40; a6=np.linspace(0,2*np.pi,k6,endpoint=False); z6=np.linspace(-2,2,33); d6=lambda t,z:1.2-.30*math.exp(-((math.remainder(t,2*math.pi))/.30)**2-(z/.35)**2); V6=np.array([(d6(t,z)*math.cos(t),d6(t,z)*math.sin(t),z) for z in z6 for t in a6]); F6=[(i*k6+j,i*k6+(j+1)%k6,(i+1)*k6+(j+1)%k6,(i+1)*k6+j) for i in range(32) for j in range(k6)]; m6=bpy.data.meshes.new("w"); m6.from_pydata(V6.tolist(),[],F6); N6=np.array([q.normal[:] for q in m6.vertices]); E6=np.array([e.vertices[:] for e in m6.edges]); h6=(np.abs(V6[:,2])>1.9)*1.; G6=pull_tight(V6,N6,E6,V6+N6*.1,.07,400,.5,h6); mid=16*k6; f6=lambda G:np.hypot(*G[mid+k6//2,:2])-np.hypot(*G[mid,:2])
    ck("cloth bridges a small dent and never lies in the skin",f6(G6)<.65*f6(V6) and ((G6-V6)*N6).sum(1).min()>.069,"dent",f6(V6).round(2),"cloth",f6(G6).round(2))
    q=lid(P,eye,R,1.,up,-up,np.zeros(18)); ck("the fold above the lid stays",np.allclose(q,P)); print(len(bad),"faults, living head"); sys.exit(1 if bad else 0)
if __name__=="__main__": test()
