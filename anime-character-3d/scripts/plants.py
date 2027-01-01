"""low plants, bare shoots, snow round trunks, footprints: own forms, no bought models. Use with forest.py (F) and envpass.py (E)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,random,numpy as np,envpass as E; from mathutils import Vector as V
def mounds(X,Y,P,vn):
    """snow lies a little higher round every trunk, uneven, so the roots grow out of it: P = (x,y,radius)"""
    z=np.zeros_like(X); dark=np.zeros_like(X); n=vn(X,Y,9.,5)
    for x,y,r in P:
        d=np.hypot(X-x,Y-y); q=d<r*5
        if q.any(): u=d[q]/r; z[q]+=r*.16*np.exp(-((u-1.5)/.9)**2)*(.75+.6*n[q]); dark[q]=np.maximum(dark[q],.16*np.exp(-((u-.9)/.5)**2))
    return z,dark
def prints(P,ground,mat,size=(1.7,3.1),hide=True):
    """footprints as flat hollows with a soft rim: P = (x,y,direction in radians,moment when it appears). returns [(moment,object)]"""
    out=[]; n=22
    for i,(x,y,a,t) in enumerate(P):
        R=random.Random(i); v=[]; u=(math.cos(a),math.sin(a)); w=(-u[1],u[0]); z0=ground(x,y)
        for j in range(n): q=6.2832*j/n; l=size[1]*math.cos(q)*(1.08 if math.cos(q)>0 else .92)*R.uniform(.96,1.04); b=size[0]*math.sin(q)*(1.1 if math.cos(q)>.1 else .86)*R.uniform(.95,1.05); px,py=x+u[0]*l+w[0]*b,y+u[1]*l+w[1]*b; v.append((px,py,ground(px,py)+.10))
        me=bpy.data.meshes.new("print"); me.from_pydata(v,[],[tuple(range(n))]); me.materials.append(mat); o=bpy.data.objects.new("print",me); bpy.context.scene.collection.objects.link(o); E.kind(o,E.ROCK); o["print"]=1; out.append((t,o))
    return out
def flat(name,F,sun,shade=(176,186,206)):
    """flat material for small things: colour of each point x light or shade, two tones"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; c=N("ShaderNodeAttribute"); c.attribute_name="col"; g=N("ShaderNodeNewGeometry"); d=N("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; L(g.outputs["Normal"],d.inputs[0]); d.inputs[1].default_value=V(sun).normalized(); d.name="Sun"
    r=F.ramp(t,d.outputs["Value"],[(.10,shade),(.20,(255,255,255))]); r=r.outputs[0] if hasattr(r,"outputs") else r; x=N("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1.; L(c.outputs["Color"],x.inputs[6]); L(r,x.inputs[7]); F.mist_on(t,x.outputs[2]); return m
def leaves(P,ground,mat,snowmat,F,size=6.,seed=1,snow=.45,greens=((58,82,74),(78,104,84),(98,120,88),(122,134,92))):
    """low plants with long pointed leaves. P = (x,y,number of leaves,height). Every leaf has a middle fold, a pale edge, its own part number (so lines stand between leaves) and some carry snow"""
    R=random.Random(seed); v,f,c,pid=[],[],[],[]; sv,sf=[],[]; k_=0; S=9
    for x,y,n,h in P:
        for s_ in range(max(1,n//5)):
            ax,ay=x+R.gauss(0,1.5),y+R.gauss(0,1.2); top=V((ax+R.uniform(-1,1),ay+R.uniform(-1,1),ground(ax,ay)+h*R.uniform(.45,1.))); ph=R.uniform(0,6.28)
            for j in range(5):
                a=ph+6.2832*j/5+R.uniform(-.4,.4); L_=size*R.uniform(.7,1.25); W=L_*R.uniform(.085,.115); up=R.uniform(.15,.75); dr=R.uniform(.35,.85); d=V((math.cos(a),math.sin(a),0)); sd=V((-d.y,d.x,0)); tl=R.uniform(-.35,.35); g=greens[min(3,int(R.triangular(0,4,1.6)))]; b=len(v); line=[]
                for i in range(S+1):
                    u=i/S; p=top+d*(L_*(u-.10*u*u))+V((0,0,L_*(up*u-dr*u*u))); w=W*(math.sin(math.pi*min(1,.06+.94*u)**.72))**.85 if i<S else 0; line.append((p,w)); fold=.28*w
                    for e,q in((-1,.30),(0,-.12),(1,.30)): v.append(p+sd*(e*w)+V((0,0,fold*abs(e)+tl*e*w))); c.append([g[z]*(1+q*.55)+(18 if e else 0) for z in range(3)])
                for i in range(S):
                    for e in(0,1): o=b+i*3+e; f.append((o,o+1,o+4,o+3)); pid.append(1+k_%29)
                k_+=1
                if R.random()<snow and up<.66:
                    u0=R.uniform(.10,.28); u1=u0+R.uniform(.30,.48); b=len(sv); m=8
                    for i in range(m+1):
                        u=u0+(u1-u0)*i/m; q=u*S; i0=min(S-1,int(q)); p=line[i0][0].lerp(line[i0+1][0],q-i0); w=(line[i0][1]*(1-q+i0)+line[i0+1][1]*(q-i0))*.92*math.sin(math.pi*(i+.35)/(m+.7))**.5; t_=.55*W*math.sin(math.pi*(i+.35)/(m+.7))**.6
                        for e,hh in((-1,.0),(-.55,.85),(0,1.),(.55,.85),(1,.0)): sv.append(p+sd*(e*w)+V((0,0,.28*w*abs(e)+tl*e*w+.06+t_*hh)))
                    for i in range(m):
                        for e in range(4): o=b+i*5+e; sf.append((o,o+1,o+6,o+5))
    me=bpy.data.meshes.new("leaves"); me.from_pydata([tuple(q) for q in v],[],f); me.materials.append(mat); me.polygons.foreach_set("use_smooth",[True]*len(f)); a=me.attributes.new("pid","FLOAT","FACE"); a.data.foreach_set("value",np.array(pid,np.float32)/64); q=np.ones((len(v),4),np.float32); q[:,:3]=[F.lin(tuple(int(min(255,z)) for z in w))[:3] for w in c]; a=me.attributes.new("col","FLOAT_COLOR","POINT"); a.data.foreach_set("color",q.ravel()); o=bpy.data.objects.new("leaves",me); bpy.context.scene.collection.objects.link(o); E.kind(o,E.HOUSE)
    me=bpy.data.meshes.new("leaves snow"); me.from_pydata([tuple(q) for q in sv],[],sf); me.materials.append(snowmat); me.polygons.foreach_set("use_smooth",[True]*len(sf)); s=bpy.data.objects.new("leaves snow",me); bpy.context.scene.collection.objects.link(s); E.kind(s,E.SNOW); return o,s
def twigs(P,ground,mat,snowmat,F,seed=3):
    """a few bare shoots with side twigs, thin, each bent on its own. P = (x,y,height)"""
    R=random.Random(seed); g=F.Geo(); w=F.Geo()
    for x,y,h in P:
        a=R.uniform(0,6.28); p=V((x,y,ground(x,y)-.3)); Q=[p]; d=V((math.cos(a)*.25,math.sin(a)*.15,1)).normalized()
        for i in range(5): d=(d+V((R.uniform(-.28,.28),R.uniform(-.2,.2),.25))).normalized(); Q.append(Q[-1]+d*h/5)
        rr=h*.030; g.tube(Q,[rr*(1-.15*i) for i in range(6)],6)
        for i in (2,3,4):
            for sd in ((-1,1) if R.random()<.6 else (R.choice((-1,1)),)):
                e=(Q[i]-Q[i-1]).normalized(); s=V((sd*R.uniform(.6,1.),R.uniform(-.4,.4),R.uniform(.2,.6))).normalized(); l=h*R.uniform(.14,.30)*(1.15-.13*i); m=Q[i]+s*l*.55; t=m+(s+V((0,0,.55))).normalized()*l*.55; g.tube([Q[i],m,t],[rr*.62,rr*.5,rr*.26],5)
                if R.random()<.55: w.tube([Q[i].lerp(m,.25)+V((0,0,rr*.55)),m+V((0,0,rr*.75)),m.lerp(t,.4)+V((0,0,rr*.45))],[rr*.35,rr*.62,rr*.25],6)
    o=bpy.data.objects.new("twigs",g.mesh("twigs",mat)); bpy.context.scene.collection.objects.link(o); E.kind(o,E.HOUSE); s=bpy.data.objects.new("twigs snow",w.mesh("twigs snow",mat)); bpy.context.scene.collection.objects.link(s); s.data.materials.clear(); s.data.materials.append(snowmat); E.kind(s,E.SNOW); return o,s
if __name__=="__main__" and "test" in __import__("sys").argv:    # blender -b --factory-startup --python-exit-code 1 -P plants.py -- test
    import forest as F; z=lambda x,y:0.; m=flat("leaf",F,(-.5,-.5,.6)); w=flat("white",F,(-.5,-.5,.6)); o,s=leaves([(0,0,40,3.),(6,0,20,3.)],z,m,w,F); P=np.array([v.co for v in o.data.vertices]); p=np.round(np.array([a.value for a in o.data.attributes["pid"].data])*64); assert 1<=p.min() and p.max()<=29; n=len(p)//18; q=p.reshape(n,18); assert (q==q[:,:1]).all(),"one number for each leaf"; assert (np.diff(q[:,0])!=0).all(),"neighbours differ"
    L=P.reshape(n,10,3,3); W=np.linalg.norm(L[:,:,2]-L[:,:,0],axis=2); assert (W[:,-1]<1e-5).all() and (W.max(1)<.27*np.linalg.norm(L[:,-1,1]-L[:,0,1],axis=1)+.6).all(),"long and pointed"; assert len(s.data.polygons)>40
    t,_=twigs([(0,0,8.),(2,1,6.)],z,"branch",w,F); Z=[v.co.z for v in t.data.vertices]; assert 5<max(Z)<10; X,Y=np.meshgrid(np.linspace(-20,20,81),np.linspace(-20,20,81)); h,d=mounds(X,Y,[(0,0,4)],F.vn); r=np.hypot(X,Y); assert h[(r>4)&(r<8)].mean()>3*abs(h[r>17]).mean(); print("OK plants",n,"leaves")
