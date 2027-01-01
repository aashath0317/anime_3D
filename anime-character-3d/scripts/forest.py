"""winter forest by script: larches with bare branches, bushes, soft snow, mist that grows with the distance. 24.4 units = 1 metre"""
import bpy,math,random,numpy as np; from mathutils import Vector as V, Matrix
lin=lambda c:tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)+(1.,)
class Look: mist=(176,186,190); start=250.; depth=900.; low=.0; gain=1.
def mist_on(t,colour,strength=1.):
    """mixes a colour socket with the mist, by distance -> emission"""
    N=t.nodes.new; L=t.links.new; c=N("ShaderNodeCameraData"); a=N("ShaderNodeMath"); a.operation="SUBTRACT"; L(c.outputs["View Distance"],a.inputs[0]); a.inputs[1].default_value=Look.start; b=N("ShaderNodeMath"); b.operation="DIVIDE"; L(a.outputs[0],b.inputs[0]); b.inputs[1].default_value=-Look.depth; e=N("ShaderNodeMath"); e.operation="EXPONENT"; L(b.outputs[0],e.inputs[0]); f=N("ShaderNodeMath"); f.operation="SUBTRACT"; f.use_clamp=True; f.inputs[0].default_value=1.; L(e.outputs[0],f.inputs[1]); a.name="mist start"; b.name="mist depth"; g=N("ShaderNodeMath"); g.operation="MULTIPLY"; L(f.outputs[0],g.inputs[0]); g.inputs[1].default_value=strength
    m=N("ShaderNodeMix"); m.data_type="RGBA"; L(g.outputs[0],m.inputs[0]); L(colour,m.inputs[6]); m.inputs[7].default_value=lin(Look.mist); m.name="mist colour"; o=N("ShaderNodeEmission"); L(m.outputs[2],o.inputs[0]); q=N("ShaderNodeOutputMaterial"); L(o.outputs[0],q.inputs[0])
def ramp(t,fac,stops,soft=True):
    r=t.nodes.new("ShaderNodeValToRGB"); t.links.new(fac,r.inputs[0]); e=r.color_ramp.elements; r.color_ramp.interpolation="EASE" if soft else "LINEAR"
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=lin(c)
    return r.outputs[0]
def material(name,kind):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; x=N("ShaderNodeTexCoord"); g=N("ShaderNodeNewGeometry")
    def noise(scale,vec,detail=4.,rough=.55):
        p=N("ShaderNodeMapping"); p.inputs["Scale"].default_value=vec; L(x.outputs["Object"] if kind!="snow" else g.outputs["Position"],p.inputs[0]); n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=detail; n.inputs["Roughness"].default_value=rough; L(p.outputs[0],n.inputs["Vector"]); return n.outputs[0]
    def math_(op,a,b): z=N("ShaderNodeMath"); z.operation=op; [L(q,z.inputs[i]) if hasattr(q,"links") else setattr(z.inputs[i],"default_value",q) for i,q in enumerate((a,b))]; return z.outputs[0]
    d=N("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; L(g.outputs["Normal"],d.inputs[0]); d.inputs[1].default_value=V((.75,-.35,.55)).normalized(); d.name="Light"; lit=d.outputs["Value"]
    if kind=="bark":
        n=noise(.35,(1,1,.10)); k=math_("ADD",math_("MULTIPLY",lit,.34),math_("MULTIPLY",n,.95)); c=ramp(t,k,[(.22,(38,42,47)),(.46,(70,76,82)),(.62,(104,111,116)),(.80,(168,176,179))])
    elif kind=="branch": n=noise(.2,(1,1,1)); c=ramp(t,math_("ADD",math_("MULTIPLY",lit,.25),n),[(.30,(44,49,54)),(.75,(88,95,100))])
    elif kind=="snow":
        big=noise(.0042,(1,1,1),3.); mid=noise(.022,(1,.55,1),4.); fine=noise(.16,(1,.6,1),5.); a_=N("ShaderNodeAttribute"); a_.attribute_name="dark"; k=math_("ADD",math_("ADD",math_("MULTIPLY",big,.62),math_("MULTIPLY",mid,.34)),math_("MULTIPLY",fine,.10)); k=math_("ADD",k,math_("MULTIPLY",math_("SUBTRACT",lit,.50),.55)); k=math_("SUBTRACT",k,a_.outputs["Fac"]); c=ramp(t,k,[(.28,(104,116,136)),(.44,(150,161,176)),(.58,(197,206,212)),(.74,(226,232,234))])
    elif kind=="leaf": n=noise(.5,(1,1,1)); c=ramp(t,math_("ADD",math_("MULTIPLY",lit,.3),n),[(.35,(52,66,58)),(.7,(112,128,118))])
    mist_on(t,c); return m
MAT={}
def mat(k):
    if k not in MAT: MAT[k]=material("W "+k,k)
    return MAT[k]
class Geo:
    def __init__(s): s.v=[]; s.f=[]; s.n=0
    def tube(s,P,R,k=3):
        """bent tube through points P with radii R"""
        P=[V(p) for p in P]; base=s.n; u=V((1,0,0))
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=(u-d*u.dot(d)); u=u.normalized() if u.length>1e-4 else d.orthogonal().normalized(); w=d.cross(u)
            for j in range(k): a=2*math.pi*j/k; s.v.append(p+(u*math.cos(a)+w*math.sin(a))*R[i])
        for i in range(len(P)-1):
            for j in range(k): a=base+i*k+j; b=base+i*k+(j+1)%k; s.f.append((a,b,b+k,a+k))
        s.n+=len(P)*k
    def mesh(s,name,m,smooth=True):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.materials.append(mat(m)); me.update()
        if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
        return me
def larch(seed,h=380.,r=6.6,clear=.30,dense=1.):
    R=random.Random(seed); g=Geo(); b=Geo(); lean=V((R.uniform(-.03,.03),R.uniform(-.03,.03),0)); bend=R.uniform(-5,5); ph=R.uniform(0,6); n=16
    at=lambda u:V((lean.x*h*u+bend*math.sin(u*3+ph)-bend*math.sin(ph),lean.y*h*u+bend*.6*math.cos(u*2.4+ph)-bend*.6*math.cos(ph),h*u)); rad=lambda u:r*(1-u)**.75*(1+.55*math.exp(-u*55))+.25
    U=[0,.006,.014,.03]+[.03+.97*(i/(n-4))**1.1 for i in range(1,n-3)]; g.tube([at(u)-V((0,0,6 if u==0 else 0)) for u in U],[rad(u) for u in U],9)
    z=clear*.55; 
    while z<.985:
        low=z<clear; k=1 if low else R.choice((2,3,3)); a0=R.uniform(0,6.28)
        for j in range(k):
            if low and R.random()<.45: continue
            a=a0+j*6.283/k+R.uniform(-.4,.4); ln=(h*.20*(1-z)**.72*min(1,.45+(z-clear*.5)*2.2)+3)*R.uniform(.65,1.1)*(.5 if low else 1); up=R.uniform(.02,.32)+.35*max(0,z-.75); o=V((math.cos(a),math.sin(a),0)); p=at(z); P=[]; m_=5
            for i in range(m_+1): t=i/m_; P.append(p+o*ln*t+V((R.uniform(-.6,.6),R.uniform(-.6,.6),ln*(up*t-.30*t*t+.10*t**4)))*1.)
            r0=max(.32,rad(z)*.24); b.tube(P,[r0*(1-.85*i/m_) for i in range(m_+1)],3)
            for q in range(int((3 if low else 7)*dense)):
                t=R.uniform(.25,1.); i=min(int(t*m_),m_-1); c=P[i].lerp(P[i+1],t*m_-i); s_=R.choice((-1,1)); d=(o*.75+V((-o.y,o.x,0))*s_*R.uniform(.5,1.)+V((0,0,R.uniform(-.35,.25)))).normalized(); l2=ln*(.34*(1.1-t)+.10)*R.uniform(.7,1.2); b.tube([c,c+d*l2*.55,c+d*l2+V((0,0,-l2*.12))],[r0*.34,r0*.22,.06],3)
        z+=R.uniform(.015,.030)/dense**.3*(1.6 if low else 1)
    return g.mesh(f"larch {seed}","bark"),b.mesh(f"larch b {seed}","branch",False)
def bush(seed,h=52.):
    R=random.Random(seed); g=Geo()
    def grow(p,d,l,r,k):
        q=p+d*l*.5+V((R.uniform(-.05,.05),R.uniform(-.05,.05),0))*l; e=p+d*l; g.tube([p,q,e],[r,r*.82,r*.66],4 if k>3 else 3)
        if k==0: return
        for s_ in range(R.choice((2,2,3))): a=R.uniform(0,6.28); w=R.uniform(.28,.62); o=V((math.cos(a),math.sin(a)*.8,0)); grow(e,(d+o*w+V((0,0,.10))).normalized(),l*R.uniform(.62,.86),r*.62,k-1)
    for i in range(R.choice((1,2,3))): a=R.uniform(0,6.28); grow(V((R.uniform(-2,2),R.uniform(-2,2),-3)),V((math.cos(a)*.35,math.sin(a)*.35,1)).normalized(),h*.30,h*.018,5)
    return g.mesh(f"bush {seed}","branch",False)
def vn(X,Y,size,seed=0,oct=3):
    """soft random noise without any pattern, -1..1"""
    out=np.zeros(np.broadcast(X,Y).shape); amp=1.; tot=0.
    for o in range(oct):
        g=np.random.RandomState(seed*17+o).rand(257,257)*2-1; x=np.asarray(X)/size*2**o+1000.; y=np.asarray(Y)/size*2**o+1000.; i=np.floor(x).astype(int); j=np.floor(y).astype(int); u=x-i; v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); q=lambda a,b:g[a%257,b%257]; out=out+amp*((q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v); tot+=amp; amp*=.5
    return out/tot*1.5
def height(x,y,seed=0.):
    """soft hills; flat along the path in the middle"""
    s=np.sin; h=16*s(x*.0041+1.3+seed)*s(y*.0033+.4)+7*s(x*.011+2.1+seed)*s(y*.009+1.7)+2.2*s(x*.031+y*.017)+1.1*s(x*.021-y*.043+1.); return h
def ground(size=3600.,n=300,extra=None,trunks=(),centre=(0,0),name="ground"):
    a=np.linspace(-1,1,n); a=np.sign(a)*np.abs(a)**1.7*size/2; X,Y=np.meshgrid(a+centre[0],a+centre[1]); Z=height(X,Y); D=np.zeros_like(Z)
    if extra: dz,dd=extra(X,Y); Z=Z+dz; D=D+dd
    for tx,ty,tr in trunks: q=np.exp(-(((X-tx)**2+(Y-ty)**2)/(tr*3.2)**2)); D=np.maximum(D,.16*q); Z-=2.2*np.exp(-(((X-tx)**2+(Y-ty)**2)/(tr*1.9)**2))
    v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(n*n).reshape(n,n); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.materials.append(mat("snow")); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); at=me.attributes.new("dark","FLOAT","POINT"); at.data.foreach_set("value",D.ravel().astype(np.float32)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
LIB={}
def tree(kind,x,y,scale=1.,turn=0.,seed=0,z=None,**kw):
    """places a linked copy"""
    k=(kind,seed)
    if k not in LIB: LIB[k]=larch(seed,**kw) if kind=="larch" else (bush(seed),)
    z=float(height(np.array(x),np.array(y))) if z is None else z
    for me in LIB[k]: o=bpy.data.objects.new("W "+kind,me); o.location=(x,y,z); o.rotation_euler=(0,0,turn); o.scale=(scale,)*3; bpy.context.scene.collection.objects.link(o)
def wood(area,count,seed=1,free=lambda x,y:True,gap=70.,kinds=6,size=(.8,1.25),bushes=0,**kw):
    """scatters trees with a distance between them; free(x,y) keeps the way open. Returns the trunks"""
    R=random.Random(seed); P=[]; x0,x1,y0,y1=area; tries=0
    while len(P)<count and tries<count*40:
        tries+=1; x,y=R.uniform(x0,x1),R.uniform(y0,y1)
        if free(x,y) and all((x-a)**2+(y-b)**2>gap*gap for a,b,_ in P): s=R.uniform(*size); P.append((x,y,6.6*s)); tree("larch",x,y,s,R.uniform(0,6.28),seed*100+len(P)%kinds,**kw)
    n=0; tries=0
    while n<bushes and tries<bushes*40:
        tries+=1; x,y=R.uniform(x0,x1),R.uniform(y0,y1)
        if free(x,y): n+=1; tree("bush",x,y,R.uniform(.6,1.3),R.uniform(0,6.28),seed*100+50+n%5)
    return P
def setup(w=1280,h=720,samples=16):
    sc=bpy.context.scene; r=sc.render; r.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=samples; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; r.film_transparent=False; sc.view_settings.view_transform="Standard"; wd=bpy.data.worlds.new("mist"); wd.use_nodes=True; wd.node_tree.nodes["Background"].inputs[0].default_value=lin(Look.mist); sc.world=wd
    c=bpy.data.objects.get("cam") or bpy.data.objects.new("cam",bpy.data.cameras.new("cam"))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    sc.camera=c; c.data.clip_start=1.; c.data.clip_end=9000; return c
def look(c,loc,aim,lens=35.,roll=0.):
    c.location=V(loc); q=(V(aim)-V(loc)).to_track_quat("-Z","Y"); c.rotation_euler=(q@Matrix.Rotation(math.radians(roll),3,"Z").to_quaternion()).to_euler(); c.data.type="PERSP"; c.data.lens=lens
if __name__=="__main__":                                      # blender -b --python-exit-code 1 -P forest.py      small test without a render
    bpy.ops.wm.read_factory_settings(use_empty=True); MAT.clear(); LIB.clear(); c=setup(320,180,1); P=wood((-300,300,-400,-50),12,3,lambda x,y:abs(x)>40,gap=60,bushes=3); g=ground(size=900,n=60,trunks=P); z=[v.co.z for v in g.data.vertices]; n=sum(1 for o in bpy.data.objects if o.name.startswith("W larch")); ok=[len(P)==12,all(abs(x)>40 for x,_,_ in P),all((a[0]-b[0])**2+(a[1]-b[1])**2>3599 for i,a in enumerate(P) for b in P[:i]),n==24,max(z)-min(z)>2,abs(float(vn(np.array(3.),np.array(9.),10)))<=1.5]
    for t,q in zip(("12 trunks","the way is free","distance kept","trunk and branches placed","ground is not flat","noise stays in its limits"),ok): print("ok  " if q else "FAIL",t)
    if not all(ok): raise SystemExit("forest test failed")
