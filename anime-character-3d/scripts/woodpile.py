"""split firewood, stacked: every piece has bark, a cut face with ring and cracks, and rests on the ones below. Own forms.   pile(...), lying(...), slab(...)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,random,numpy as np,envpass as E; from mathutils import Vector as V, Matrix
def shape(R,r,kind):
    """outline of a cut end, 18 points around its own middle: round, half or quarter, corners a little broken"""
    n=18; T=[6.2832*i/n for i in range(n)]
    if kind=="round": P=[(r*(1+.05*math.sin(2*t+R.uniform(-.2,.2))+R.uniform(-.03,.03))*math.cos(t),r*(1+R.uniform(-.03,.03))*math.sin(t)) for t in T]
    else:
        w=math.pi*(1. if kind=="half" else R.uniform(.50,.66)); q=1.28*r if kind=="half" else 1.62*r; m=n-5; P=[(q*math.cos(-w/2+w*i/(m-1)),q*math.sin(-w/2+w*i/(m-1))) for i in range(m)]; a,b=P[-1],P[0]
        side=[(0.,0.)] if kind!="half" else [((a[0]+b[0])/2,(a[1]+b[1])/2)]; c=side[0]; P+=[(a[0]+(c[0]-a[0])*u+R.uniform(-.04,.04)*r,a[1]+(c[1]-a[1])*u+R.uniform(-.04,.04)*r) for u in (.45,.9)]+[(c[0]+.05*r,c[1])]+[(c[0]+(b[0]-c[0])*u+R.uniform(-.04,.04)*r,c[1]+(b[1]-c[1])*u+R.uniform(-.04,.04)*r) for u in (.1,.55)]
        mx=sum(p[0] for p in P)/n; my=sum(p[1] for p in P)/n; P=[(p[0]-mx,p[1]-my) for p in P]
    a=R.uniform(0,6.28); cs,sn=math.cos(a),math.sin(a); return [(x*cs-y*sn,x*sn+y*cs) for x,y in P]
class Wood:
    def __init__(s,F,seed=1): s.F,s.R=F,random.Random(seed); s.v,s.f,s.c,s.p=[],[],[],[]; s.sv,s.sf=[],[]; s.k=0; s.tones=((74,67,70),(92,80,78),(126,110,102),(58,50,52))      # bark, edge of the cut, cut face, cracks
    def piece(s,at,axis,length,r,kind=None,snow=0.,tone=1.):
        """at = middle of the front cut, axis = direction into the pile"""
        R=s.R; kind=kind or R.choice(("round","half","quarter","quarter","half","round","quarter")); P=shape(R,r,kind); ax=V(axis).normalized(); u=ax.cross(V((0,0,1))).normalized()*-1; w=u.cross(ax)*-1; w=w if w.z>0 else -w; at=V(at); n=len(P); q=R.uniform(.86,1.14)*tone; bark,rim,cut,dark=([z*q for z in g] for g in s.tones); s.k+=1; num=1+(s.k*3)%27; pt=lambda x,y,d=0.: at+u*x+w*y+ax*d
        def add(V_,F_,col,p): b=len(s.v); s.v+=V_; s.f+=[tuple(b+i for i in g) for g in F_]; s.c+=[col]*len(V_); s.p+=[p]*len(F_)
        add([pt(x,y,.18) for x,y in P]+[pt(x*.97,y*.97,length) for x,y in P],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],bark,num)
        add([pt(x,y,.18) for x,y in P]+[pt(x*.90,y*.90,0.) for x,y in P],[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)],rim,num)
        add([pt(x*.90,y*.90,0.) for x,y in P],[tuple(range(n))[::-1]],cut,num+1)
        for _ in range(R.choice((1,2,2,3))):                     # cracks run from the heart outwards, thin to a point
            i=R.randrange(n); x,y=P[i]; a,b=R.uniform(.02,.25),R.uniform(.55,.86); l=math.hypot(x,y); ox,oy=-y/l*r*.030,x/l*r*.030; add([pt(x*a+ox,y*a+oy,-.03),pt(x*a-ox,y*a-oy,-.03),pt(x*b,y*b,-.03)],[(0,1,2)],dark,num+1)
        if R.random()<.7:                                        # one or two pieces of a year ring
            for g in ((.55,.72) if R.random()<.5 else (.62,)):
                i0=R.randrange(n); m=R.randint(4,9); Q=[P[(i0+i)%n] for i in range(m+1)]; add([pt(x*g,y*g,-.03) for x,y in Q]+[pt(x*(g+.028*math.sin(math.pi*(i+.3)/(m+.6))),y*(g+.028*math.sin(math.pi*(i+.3)/(m+.6))),-.03) for i,(x,y) in enumerate(Q)],[(i,i+1,i+m+2,i+m+1) for i in range(m)],dark,num+1)
        if snow>0:                                               # a soft cap on everything that looks up
            i0=max(range(n),key=lambda i:P[i][1]); J=[]
            for d in (-1,1):
                j=i0
                while len(J)<12:
                    a,b=P[j],P[(j+d)%n]; e=math.hypot(b[0]-a[0],b[1]-a[1])
                    if abs(b[0]-a[0])<.62*e or (b[0]-a[0])*d*(-1 if P[(i0+1)%n][0]<P[i0][0] else 1)<0 or b[1]<P[i0][1]-.55*r: break
                    j=(j+d)%n; J.append(j)
                J=[i0]+J if d==-1 else J
            L=sorted({i0,*J},key=lambda i:P[i][0])
            if len(L)>=2:
                X0,X1=P[L[0]][0],P[L[-1]][0]
                if X1-X0>.5*r:
                    top=lambda x:float(np.interp(x,[P[i][0] for i in L],[P[i][1] for i in L])); b=len(s.sv); nu,nv=9,7; dep=min(length*.7,2.2*r)
                    for jv in range(nv):
                        v_=jv/(nv-1); y_=-.35*r*.5+dep*v_; round_=min(1,(v_*3.2+.02))**.5*min(1,(1-v_)*3+.05)**.5
                        for iu in range(nu): u_=iu/(nu-1); x=X0+(X1-X0)*(u_*1.06-.03); s.sv.append(pt(x,top(min(X1,max(X0,x)))-.05+snow*r*(max(0.,math.sin(math.pi*min(.985,max(.015,u_))))**.55)*round_,y_))
                    s.sf+=[(b+j*nu+i,b+j*nu+i+1,b+(j+1)*nu+i+1,b+(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    def pile(s,x0,x1,top,y=(-3.,1.5),length=38,size=(2.,3.9),snow=.42,z0=0.,most=900):
        """every piece falls into the lowest place where it rests on others, until the line top(x) is reached"""
        R=s.R; C=[]; fails=0
        while fails<40 and len(C)<most:
            r=R.uniform(*size); best=None
            for _ in range(26):
                x=R.uniform(x0+r*.5,x1-r*.5); z=z0+r
                for a,b,c in C:
                    d=.90*(r+c)
                    if abs(x-a)<d: z=max(z,b+math.sqrt(d*d-(x-a)**2))
                if z+r*.5<top(x) and (best is None or z<best[1]): best=(x,z)
            if best is None: fails+=1; continue
            C.append((best[0],best[1],r))
        for x,z,r in C:
            free=not any(abs(a-x)<.62*(r+c) and 0<b-z<1.25*(r+c)*.86 for a,b,c in C); s.piece((x,R.uniform(*y),z),(R.uniform(-.05,.05),1,R.uniform(-.03,.03)),length,r*.98,snow=snow*R.uniform(.7,1.3) if (free or R.random()<.38) else 0.)
        return C
    def put(s,mat,snowmat,name="wood pile"):
        F=s.F; me=bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in s.v],[],s.f); me.materials.append(mat); a=me.attributes.new("pid","FLOAT","FACE"); a.data.foreach_set("value",np.array(s.p,np.float32)/64); q=np.ones((len(s.v),4),np.float32); q[:,:3]=[F.lin(tuple(int(min(255,z)) for z in w))[:3] for w in s.c]; a=me.attributes.new("col","FLOAT_COLOR","POINT"); a.data.foreach_set("color",q.ravel()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); E.kind(o,E.HOUSE); out=[o]
        if s.sf: me=bpy.data.meshes.new(name+" snow"); me.from_pydata([tuple(q) for q in s.sv],[],s.sf); me.materials.append(snowmat); me.polygons.foreach_set("use_smooth",[True]*len(s.sf)); o=bpy.data.objects.new(name+" snow",me); bpy.context.scene.collection.objects.link(o); E.kind(o,E.SNOW); out.append(o)
        return out
def slab(x,y,z,mat,slope=0.,vn=None,soft=3.4,rough=1.,name="snow slab",n=(150,40)):
    """a thick layer of snow with a round lip: from x[0] to x[1], front y[0], back y[1], lower edge z[0], upper z[1]; slope = height per unit to the right"""
    nu,nv=n; v=[]; cx,cy,cz=[(a+b)/2 for a,b in (x,y,z)]; hx,hy,hz=[(b-a)/2 for a,b in (x,y,z)]; sg=lambda q,e:math.copysign(abs(q)**e,q); e=2/soft
    for j in range(nv+1):
        b=-math.pi/2+math.pi*j/nv
        for i in range(nu): a=6.2832*i/nu; v.append((cx+hx*sg(math.cos(b),e)*sg(math.cos(a),e*.55),cy+hy*sg(math.cos(b),e)*sg(math.sin(a),e),cz+hz*sg(math.sin(b),e)))
    v=np.array(v); 
    if vn is not None: w=vn(v[:,0]*1.+v[:,2]*.6,v[:,1]+v[:,2]*1.3,22,5); w2=vn(v[:,0],v[:,2]*1.5,7,9); v[:,2]+=rough*(1.5*w+.35*w2); v[:,1]+=rough*(1.3*vn(v[:,0],v[:,2],16,8)+.3*w2)
    v[:,2]+=slope*(v[:,0]-x[0]); f=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)]; me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f); me.materials.append(mat); me.polygons.foreach_set("use_smooth",[True]*len(f)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); E.kind(o,E.SNOW); return o
if __name__=="__main__" and "test" in sys.argv:                 # blender -b --factory-startup --python-exit-code 1 -P woodpile.py -- test
    import forest as F
    m=bpy.data.materials.new("m"); w=Wood(F,4); C=w.pile(-20,20,lambda x:30 if x<0 else 16,snow=.5); o=w.put(m,m); assert len(C)>24,len(C); assert max(z+r*.5 for x,z,r in C if x<0)<30 and max(z+r*.5 for x,z,r in C if x>0)<16,"stays under the line"
    for i,(x,z,r) in enumerate(C): assert z-r<.01 or any(abs(math.hypot(a-x,b-z)-.90*(r+c))<1e-3 for a,b,c in C[:i]),("floats",i)
    for i,(x,z,r) in enumerate(C): assert all(math.hypot(a-x,b-z)>.899*(r+c) for a,b,c in C[:i]),("inside another",i)
    p=np.round(np.array([a.value for a in o[0].data.attributes["pid"].data])*64); assert p.min()>=1 and p.max()<=29 and len(set(p))>15; q=slab((0,60),(0,30),(4,16),m,-.1,F.vn); Z=np.array([v.co for v in q.data.vertices]); assert Z[:,1].min()<1.5 and 9<np.ptp(Z[Z[:,0]<8][:,2])<18; print("OK woodpile",len(C),"pieces")
