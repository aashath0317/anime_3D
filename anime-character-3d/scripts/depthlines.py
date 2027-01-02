"""Lines from depth: the render measures how deep everything lies and draws the ink itself. No line is searched or placed by hand.
Edge = the depth jumps. Fold = the surface sinks in. Jaw = the skin turns away and the neck lies behind it. More depth, thicker line; no depth, no line.
The face is drawn, not measured: eyes, brows, mouth and nostrils stay drawn parts, depth lines there make a face old.

1) blender -b figure.blend --python-exit-code 1 -P depthlines.py -- measure OUT [options]      colour picture without lines + measured picture for each view
2) python depthlines.py draw OUT [--style=thin|normal|few] [--back=D4D9DD] [--jaw=line|shade]                      needs: pip install numpy opencv-python scikit-image
3) python depthlines.py test                                                                    checks the rules on simple shapes

Hands: number the fingers once with `finger_numbers(skin,code)` (codes from grip.numbers), then fingers that press on each other, nails, joints and knuckles get their lines in every pose.

options of measure:  --views=0,-35,-90,180   --frame=whole|head   --height=2120 (pixels)   --head=Head
  --headframe=7.6,1.7   height of the head picture and the height of its middle, in units
  --unit=1       size of one unit in the scene; the distance from chin to eye line is 2.73 units, chin at the origin, face looks along -Y
  jaw=shade (draw) leaves the line between face and neck out; build the shadow with kit.neck_shadow first
  --remove=...   names (beginnings, comma) of old hand lines and outline shells that are taken out; a name ending with * at the front (*outline) counts from the end
  --drawn=...    names of flat drawn parts (eyes, brows, mouth, seams, light spots): visible, but not measured. A sewn seam has no depth, so mark it once on the cloth
  --hair=Hair    beginning of the material names of hair: strands that only touch get no line      --crown=NAME  top of the hair, has no edge against other hair
  --eyes=.8,-1.98,2.73,.42   middle of the eye (|x|,y,z) and half the width of its opening: no lines from the gap between lid and eyeball. More places with ; and a fifth number = how deep a step stays quiet, for a chin whose jaw line is drawn: ;0,-1.6,-.45,.75,3
                 a fifth number below 0 (-1) = a calm place on any part: no fold lines there, outlines and steps stay (loose cloth at the crotch, a soft belly)
  --rig=NAME     empty that carries the lights and turns with the camera      --ear=1.45,-.08,.95,1.6,3.1  box of the ear: |x| over, y from, to, z from, to
Nothing is saved into the .blend file."""
import sys,math,json,os,glob
import numpy as np
try: import bpy
except ImportError: bpy=None
TONGUE=299      # part number of the tongue
HAND0,HAND1=100,200      # part numbers of fingers: 100 + 25*hand + 5*finger + part (0, 1, 2 from palm to tip, 3 nail, 4 back of the hand behind the knuckle). Fingers that press on each other have no step in depth, so only their numbers tell them apart
STYLES=dict(thin=dict(width=.032,hi=1.9,lo=.95,least=.40,step=.09),normal=dict(width=.050,hi=1.9,lo=.95,least=.40,step=.09),few=dict(width=.046,hi=3.4,lo=1.5,least=.75,step=.09)); S=STYLES["thin"]; JAW="line"
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]; O=dict(x[2:].split("=",1) for x in A if x.startswith("--") and "=" in x); INK=np.array([10,12,20.])

def finger_numbers(o,code):
    """writes the part numbers of fingers and nails (one per face, 0 = not a finger) into the skin of the figure. The measured picture then knows every finger. `o` must have part number 1"""
    me=o.data; n=len(me.loops); z=np.zeros(len(me.vertices),np.float32); a=me.attributes.get("zone")
    if a and a.domain=="POINT": a.data.foreach_get("value",z)
    elif a: raise ValueError("fingers are numbered already")
    vi=np.empty(n,np.int32); me.loops.foreach_get("vertex_index",vi); L=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get("loop_total",L); c=np.repeat(np.asarray(code),L); q=np.where(c>0,4.*(c-1)+1,z[vi]).astype(np.float32)
    if a: me.attributes.remove(a)
    me.attributes.new("zone","FLOAT","CORNER").data.foreach_set("value",q); me.update(); return int((np.asarray(code)>0).sum())
if bpy is None:
    import cv2
    from skimage.morphology import skeletonize
    def sh(a,dx,dy):                                           # the border of the picture is no edge: outside goes on like the last pixel (close-ups cut the figure)
        r=np.roll(a,(dy,dx),(0,1))
        if dx>0: r[:,:dx]=a[:,:dx]
        elif dx<0: r[:,dx:]=a[:,dx:]
        if dy>0: r[:dy]=a[:dy]
        elif dy<0: r[dy:]=a[dy:]
        return r
    def strokes(e,k,u,edge,gap=.45,least=.40,grow=.30):
        """thin marks -> pen strokes: traced, joined over small gaps, smoothed, thin at a free end, full where they grow out of an edge"""
        s=skeletonize(cv2.dilate(e.astype(np.uint8),np.ones((3,3),np.uint8))>0); P=set(zip(*np.where(s))); nb=lambda p:[(p[0]+a,p[1]+b) for a,b in ((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)) if (p[0]+a,p[1]+b) in P]; L=[]; deg={p:len(nb(p)) for p in P}
        for st in sorted(P,key=lambda p:deg[p]!=1):
            if st not in P: continue
            c=[st]; P.discard(st)
            while True:
                q=nb(c[-1])
                if not q: break
                if len(c)>4: d=np.subtract(c[-1],c[-min(len(c),9)]); q.sort(key=lambda z:-np.dot(np.subtract(z,c[-1]),d)/np.linalg.norm(np.subtract(z,c[-1])))
                c.append(q[0]); P.discard(q[0]); [P.discard(z) for z in q[1:]]
            if len(c)>5: L.append(np.array(c,float)[:,::-1])
        L=[l[2:-2] if len(l)>14 else l for l in L]; m=max(4,int(.18*u)); end=lambda l,t:(l[0],l[0]-l[min(m,len(l)-1)]) if t==0 else (l[-1],l[-1]-l[-min(m,len(l)-1)-1])
        while True:                                                # join pieces of one fold
            best=None
            for i in range(len(L)):
                for j in range(i+1,len(L)):
                    for a_ in (0,1):
                        for b_ in (0,1):
                            p,d=end(L[i],a_); q,f=end(L[j],b_); g=q-p; n=np.hypot(*g)
                            if n>gap*u: continue
                            d=d/(np.hypot(*d)+1e-6); f=f/(np.hypot(*f)+1e-6); g_=g/(n+1e-6)
                            if d@f<-.75 and (n<.06*u or (d@g_>.75 and -f@g_>.75)) and (best is None or n<best[0]): best=(n,i,j,a_,b_)
            if best is None: break
            _,i,j,a_,b_=best; x=L[i] if a_ else L[i][::-1]; y=L[j][::-1] if b_ else L[j]; L=[l for t,l in enumerate(L) if t not in (i,j)]+[np.r_[x,y]]
        C=np.zeros(e.shape,np.uint8); H,V=e.shape
        for l in L:
            t=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; T=t[-1]
            if T<least*u: continue
            n=max(24,int(T/1.5)); t2=np.linspace(0,T,n); l=np.stack([np.interp(t2,t,l[:,i]) for i in (0,1)],1); sg=min(.13*u,T*.12)/(T/n); w=int(3*sg)+1; g=np.exp(-np.arange(-w,w+1)**2/2/sg**2); g/=g.sum(); sm=lambda x:np.convolve(np.pad(x,w,mode="reflect",reflect_type="odd"),g,"valid") if w<n else x; l=np.stack([sm(l[:,0]),sm(l[:,1])],1); val=[k[int(np.clip(y,0,H-1)),int(np.clip(x,0,V-1))] for x,y in l[2:-2]]; W0=S["width"]*u*np.clip(.16+(np.percentile(val,70)-.7)/3.2,.2,.72); free=[1,1]
            for z in (0,1):                                        # a fold that starts at an edge grows out of it
                p,d=end(l,z); d=d/(np.hypot(*d)+1e-6)
                for r in np.arange(0,grow*u,1.):
                    x,y=(p+d*r).astype(int)
                    if not (0<=x<V and 0<=y<H): break
                    if edge[y,x]: free[z]=0; ext=p+d*np.linspace(1,max(r,2),max(2,int(r)))[:,None]; l=np.r_[ext[::-1],l] if z==0 else np.r_[l,ext]; break
            t=np.linspace(0,1,len(l)); f=(np.clip(t/.38,0,1) if free[0] else 1.)*(np.clip((1-t)/.38,0,1) if free[1] else 1.); rad=np.maximum(W0*.5*(f*np.ones(len(l)))**.75,.35)
            for (x,y),q in zip(l,rad): cv2.circle(C,(int(round(x*16)),int(round(y*16))),max(1,int(round(q*16))),255,-1,cv2.LINE_AA,4)
        return C/255.
    def kin(a,b):
        """parts of one finger, and a finger and the palm it grows out of, belong together: their border is no line. Two fingers, a tip on the palm and a nail on its finger do not"""
        ha,hb=(a>=HAND0)&(a<HAND1),(b>=HAND0)&(b<HAND1); ka,kb=(a-HAND0)%5,(b-HAND0)%5; same=ha&hb&((a-HAND0)//5==(b-HAND0)//5)&(ka!=3)&(kb!=3); return same|(ha&(ka%4==0)&(b==1))|(hb&(kb%4==0)&(a==1))|(ha&hb&(ka%4==0)&(kb%4==0)&((ka==4)|(kb==4)))
    def middle(e,part=.5):
        """only the middle of every short line: a fold at a joint is a stroke, not a ring"""
        n,l=cv2.connectedComponents(cv2.dilate(e.astype(np.uint8),np.ones((3,3),np.uint8)),connectivity=8); o=np.zeros_like(e); l=l*e
        for i in range(1,n):
            y,x=np.where(l==i)
            if len(y)<6: continue
            P=np.stack([x,y],1).astype(float); P-=P.mean(0); t=P@np.linalg.svd(P,full_matrices=False)[2][0]; a,b=np.percentile(t,(0,100)); k=np.abs(t-(a+b)/2)<(b-a)*part/2; o[y[k],x[k]]=True
        return o
    def lines(d,pid,zone,u,eyes=()):
        """d = depth in units (chin to eye line = 2.73), pid = part number (0 nothing, 1 head, 300 crown of the hair, more = hair), zone on the head (0 face, 1 turned away and neck, -1 ear), u = pixels per unit. Returns how much ink lies on every pixel, 0..1"""
        pid=pid.astype(int).copy(); solid=pid>0; d=np.where(solid,d,130.); tg=pid==TONGUE; pid[tg]=1
        # 1. jumps: a neighbour lies further back than the straight continuation of this surface
        J=np.zeros_like(d); Jo=J.copy(); part=np.zeros(d.shape,bool); fingers=(pid>=HAND0)&(pid<HAND1); touch=part.copy(); joint=part.copy(); valley=part.copy()
        for dx,dy in ((1,0),(0,1),(1,1),(1,-1)):
            for s in (1,-1):
                q_=sh(pid,s*dx,s*dy); own=kin(pid,q_)|(pid==q_); near_=fingers&(q_>=HAND0)&(q_<pid)&own&(np.abs(sh(d,s*dx,s*dy)-d)<.06); one_=(pid-HAND0)//5==(q_-HAND0)//5; joint|=near_&one_&((pid-HAND0)%5<3)&((q_-HAND0)%5<3); valley|=near_&~one_&((pid-HAND0)%5==4)&((q_-HAND0)%5==4); touch|=fingers&((q_>=HAND0)&(q_<HAND1)|(q_==1))&~own&(q_<pid)&(np.abs(sh(d,s*dx,s*dy)-d)<.6)
                a=sh(d,s*dx,s*dy); b=sh(d,-s*dx,-s*dy); slope=np.clip(d-b,-1.2/u*4,1.2/u*4); j=a-d-np.maximum(slope,0)*1.5; j=np.where((pid==300)&(sh(pid,s*dx,s*dy)>300),0,j); J=np.maximum(J,np.where(solid,j,0)); Jo=np.maximum(Jo,np.where(solid&~own,j,0)); part|=(pid==1)&(zone<-.5)&(sh(pid,s*dx,s*dy)>1)&(a-d>.0005)      # the ear keeps its outline even where the hair lies close behind it
                part|=solid&~own&(a-d>-.02)&(sh(pid,s*dx,s*dy)<pid)&((j>.012)|(pid<300)|(sh(pid,s*dx,s*dy)<300))
        quiet=(pid==1)&(zone>-.5); J=np.where(quiet&(J<.12)&(zone<.12),0,J); under=cv2.distanceTransform((~((pid==1)&(zone<.5))).astype(np.uint8),cv2.DIST_L2,5)>.035*u; J=np.where((pid==1)&(zone>.9)&under,Jo,J)      # the face is drawn, not measured: only its big edges get a line
        calm=np.zeros(d.shape,bool)
        for ex,ey,er,lim in eyes:                                      # inside the eye opening the small gap between lid and eyeball is no edge; a real outline (far deeper) stays
            Y_,X_=np.ogrid[:d.shape[0],:d.shape[1]]; in_=(X_-ex)**2+(Y_-ey)**2<er*er; J=np.where(in_&(pid==1)&(J<lim),Jo,J); calm|=in_&(lim<0)
        if JAW=="shade": n_=cv2.dilate(((pid==1)&(zone>.5)).astype(np.uint8),np.ones((3,3),np.uint8),iterations=max(1,int(.11*u)))>0; J=np.where((pid==1)&n_&(zone>-.5),Jo,J)      # chin and neck are told apart by shade alone
        W=np.zeros_like(d)
        part|=touch; e=(J>.035)|part
        # a surface that turns away steeply jumps from pixel to pixel over a whole strip: only its real edge gets ink, otherwise the strip becomes a black wedge
        el=lambda r_:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r_+1,2*r_+1)); wide=cv2.dilate(cv2.morphologyEx(e.astype(np.uint8),cv2.MORPH_OPEN,el(2)),el(1))>0
        if wide.any():
            e0=e.copy(); top=cv2.dilate(np.minimum(J,3).astype(np.float32),el(max(3,int(.12*u)))); e&=~wide|((np.minimum(J,3)>=.6*top)&((J>.10)|part)); full=cv2.morphologyEx(e.astype(np.uint8),cv2.MORPH_CLOSE,el(max(2,int(.13*u))))>0; add=full&e0&~e; fat=cv2.dilate(cv2.morphologyEx((e|add).astype(np.uint8),cv2.MORPH_OPEN,el(2)),el(1))>0; e|=add&~fat      # gaps in the line are closed again, as long as it stays thin
        n,l,st,_=cv2.connectedComponentsWithStats(e.astype(np.uint8),connectivity=8); e&=(st[:,2:4].max(1)>=.16*u)[l]&(l>0); edge=e.copy()
        if not e.any(): e[0,0]=True                            # a close-up without any edge still has folds
        q,lab=cv2.distanceTransformWithLabels((~e).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); val=np.zeros(lab.max()+1,np.float32); thin=np.ones_like(d)                                    # a thin hair gets a thin line, never thicker than half of itself
        for p_ in np.unique(pid[e]):
            if p_<300: continue
            o_=pid==p_; ys=np.where(o_.any(1))[0]; xs=np.where(o_.any(0))[0]; c_=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; m_=int(.10*u); t_=cv2.dilate(np.where(o_[c_],q[c_],0).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*m_+1,2*m_+1))); thin[c_]=np.where(o_[c_],np.clip(t_/(.085*u),.28,1),thin[c_])
        soft=np.interp(J,(.035,.07,.14,.30),(.45,.62,.80,1.)); few_=min(1.15,2.1/(S["width"]*u)); soft=np.where(touch,np.maximum(soft,np.where((pid-HAND0)%5==3,max(.62,.72*few_),max(.86,few_))),soft);      # in a small picture a line between fingers may not get thinner than a pixel, or it breaks into dashes
        val[lab[e]]=soft[e]*thin[e]; w=cv2.GaussianBlur(val[lab],(0,0),.06*u); f=cv2.GaussianBlur(S["width"]*w*u*.5-q,(0,0),max(.012*u,.8)); W=np.clip(f+.5,0,1)          # one width that changes softly, and no staircase
        # jaw: the border where the skin turns under, with the neck lying behind it. How far behind is measured below the line; no depth, no line
        un=(pid==1)&(zone>.5)&(JAW!="shade"); up=(pid==1)&~un&(zone>-.5); e=un&(sh(up,1,0)|sh(up,-1,0)|sh(up,0,1)|sh(up,0,-1)); step=np.zeros_like(d); Y,X=np.mgrid[:d.shape[0],:d.shape[1]].astype(np.float32); at=lambda f,px,py:cv2.remap(f.astype(np.float32),X+px.astype(np.float32),Y+py.astype(np.float32),cv2.INTER_LINEAR)
        z_=cv2.GaussianBlur(np.where(pid==1,np.clip(zone,0,1),.5).astype(np.float32),(0,0),.05*u); gx=cv2.Sobel(z_,cv2.CV_32F,1,0); gy=cv2.Sobel(z_,cv2.CV_32F,0,1); l_=np.hypot(gx,gy)+1e-9; gx/=l_; gy/=l_; skin=(pid==1).astype(np.float32); d0=(d-100).astype(np.float32)
        for r_ in (.12,.2,.3,.4,.5):                              # how far the skin behind lies deeper than this form would go on by itself
            r=r_*u; ahead=at(d0,gx*r,gy*r); behind=at(d0,-gx*r,-gy*r); ok_=(at(skin,gx*r,gy*r)>.99)&(at(skin,-gx*r,-gy*r)>.99); step=np.maximum(step,np.where(ok_,ahead-d0-np.maximum(d0-behind,0),0))
        big=cv2.distanceTransform((J<=.12).astype(np.uint8),cv2.DIST_L2,5); ear_=cv2.distanceTransform((~((pid==1)&(zone<-.5))).astype(np.uint8),cv2.DIST_L2,5); e&=(step>S["step"])&(big>S["width"]*u*1.3)&(ear_>.12*u); n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(e.astype(np.uint8),np.ones((5,5),np.uint8)),connectivity=8); e&=(st[:,2:4].max(1)>=.4*u)[l]
        if e.any(): W=np.maximum(W,strokes(e,1.2+cv2.dilate(np.where(e,step,0).astype(np.float32),np.ones((9,9),np.uint8))*3.5,u,edge,grow=.80))
        # 2. valleys inside one surface: folds
        sg=max(.055*u,2.); near=cv2.dilate(((J>.035)|part|~solid).astype(np.uint8),np.ones((3,3),np.uint8)); ok=1.-near; G=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),sg); c=np.where(solid,d,0); base=d[solid].min(); g=G((c-base)*ok)/np.maximum(G(ok),1e-3)
        far=cv2.distanceTransform((near==0).astype(np.uint8),cv2.DIST_L2,5)>2.2*sg
        gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)/8*u; gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)/8*u; xx=cv2.Sobel(gx,cv2.CV_32F,1,0,ksize=3)/8*u; yy=cv2.Sobel(gy,cv2.CV_32F,0,1,ksize=3)/8*u; xy=cv2.Sobel(gx,cv2.CV_32F,0,1,ksize=3)/8*u
        tr=(xx+yy)/2; dt=np.sqrt(((xx-yy)/2)**2+xy**2); k=-(tr-dt); a=.5*np.arctan2(2*xy,xx-yy)+np.pi/2; nx,ny=np.cos(a),np.sin(a); Y,X=np.mgrid[:d.shape[0],:d.shape[1]].astype(np.float32); at=lambda f,s:cv2.remap(f,X+(nx*s).astype(np.float32),Y+(ny*s).astype(np.float32),cv2.INTER_LINEAR)
        k=(k/(1+gx**2+gy**2)**1.5).astype(np.float32); ridge=(k>=at(k,1.2))&(k>at(k,-1.2))&far&solid&~quiet&~calm; hi,lo=ridge&(k>S["hi"]),ridge&(k>S["lo"])
        n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(lo.astype(np.uint8),np.ones((2,2),np.uint8)),connectivity=8); keep=np.zeros(n,bool); keep[np.unique(l[hi])]=True; keep[0]=False; keep&=st[:,4]>=.45*u*2; keep&=st[:,2:4].max(1)>=.3*u; hl=np.zeros(n,bool); hl[np.unique(l[lo&(pid>=300)])]=True; keep&=~hl|(st[:,2:4].max(1)>=S.get("hair",.9)*u); e=lo&keep[l]      # in the hair only long strokes: short dashes look scratched
        W=np.maximum(W,strokes(e,k,u,edge,least=S["least"]))
        if (joint|valley).any() and u>70:                               # a short stroke over every joint, only when the hand is large in the picture
            e=joint&(cv2.distanceTransform((~edge).astype(np.uint8),cv2.DIST_L2,5)>.02*u); e=middle(e,.55)
            if e.any(): W=np.maximum(W,strokes(e,np.full(d.shape,1.8),u,np.zeros_like(edge),gap=.03,least=.07))
            e=valley&(cv2.distanceTransform((~edge).astype(np.uint8),cv2.DIST_L2,5)>.02*u)      # between the knuckles the lines of the fingers run out on the back of the hand
            if e.any(): W=np.maximum(W,strokes(e,np.full(d.shape,2.1),u,edge,gap=.05,least=.25))
        if tg.any():                                           # the tongue: a line only where its own edge lies in front (room, lip, air). Lips and teeth in front of it bring no line
            e=np.zeros(d.shape,bool)
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)): e|=tg&~sh(tg,dx,dy)&(sh(d,dx,dy)-d>.008)
            n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(e.astype(np.uint8),np.ones((3,3),np.uint8)),connectivity=8); e&=(st[:,2:4].max(1)>=.10*u)[l]
            if e.any(): q=cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5); W=np.maximum(W,np.clip(cv2.GaussianBlur(S["width"]*.78*u*.5-q,(0,0),max(.012*u,.8))+.5,0,1))
        return W

    def unpack(m): c=m[...,1]; pid=np.rint(c/4).astype(int); return (m[...,2]+m[...,0])/16,pid,np.where(pid==1,c-4,0)
    def draw(out):
        from concurrent.futures import ThreadPoolExecutor
        global S,JAW
        S=STYLES[O.get("style","thin")]; JAW=O.get("jaw","line"); h=O.get("back","D4D9DD"); bg=np.array([int(h[i:i+2],16) for i in (4,2,0)],float); info=json.load(open(os.path.join(out,"views.json"))); q_=os.path.join(out,"eyes.json"); eyes=json.load(open(q_)) if os.path.exists(q_) else {}
        def one(k):
            W=cv2.resize(lines_near(*unpack(np.load(os.path.join(out,f"measure {k}.npy"))),info[k]*2,eyes.get(k,())),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None]; b=cv2.imdecode(np.fromfile(os.path.join(out,f"colour {k}.png"),np.uint8),-1).astype(np.float32); a=b[...,3:]/255; f=b[...,:3]*a*(1-W)+INK*W; al=1-(1-a)*(1-W)
            for n,p in (("lines",f+bg*(1-al)),("clear",np.dstack([f/np.maximum(al,1e-3),al*255])),("ink only",np.repeat(255*(1-W),3,2))): cv2.imencode(".png",np.clip(p,0,255).astype(np.uint8))[1].tofile(os.path.join(out,f"{n} {k}.png"))
            print("DRAWN",k)
        with ThreadPoolExecutor(3) as p: list(p.map(one,info))
    def lines_near(d,pid,zone,u,eyes=()):
        """the same lines in less time: only the part of the picture where the figures are, with a border"""
        full=np.zeros(d.shape,np.float32); m=pid>0
        if m.sum()<=400: return full
        y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]; b=int(max(24,.35*u)); y0,y1=max(0,y[0]-b),min(d.shape[0],y[-1]+b+1); x0,x1=max(0,x[0]-b),min(d.shape[1],x[-1]+b+1); q=np.s_[y0:y1,x0:x1]
        full[q]=lines(d[q],pid[q],zone[q],u,[(a-x0,c-y0,*k) for a,c,*k in eyes]); return full
    def test():
        bad=[]; u=100.; n=600; Y,X=np.mgrid[:n,:n].astype(np.float32); x,y=(X-n/2)/u,(Y-n/2)/u; ck=lambda t,ok,*v:(print("ok  " if ok else "FAIL",t,*[round(float(q),3) for q in v]),None if ok else bad.append(t))
        run=lambda d,p,z=None: lines(d.astype(np.float64),p,np.zeros_like(d) if z is None else z,u); r=np.hypot(x,y); one=np.ones((n,n),int)*5
        ball=np.where(r<2,100-np.sqrt(np.maximum(4-r*r,0)),130); W=run(ball,np.where(r<2,5,0)); ck("a round ball gets its outline and nothing inside",W[(r>1.96)&(r<1.99)].mean()>.4 and W[r<1.8].max()<.05,W[(r>1.96)&(r<1.99)].mean(),W[r<1.8].max())
        W=run(100+x*1.2+y*.7,one); ck("a slanted flat wall gets no line",W[20:-20,20:-20].max()<.05,W[20:-20,20:-20].max())
        t=[run(100+q*(x>0),one)[200:400,200:400].sum(1).mean() for q in (.01,.05,.4)]; ck("no step no line, a deeper step a thicker line",t[0]<.05 and t[1]>.4 and t[2]>t[1]*1.3,*t)
        g=.12*np.exp(-(y/.09)**2)*(np.abs(x)<1.6)*np.maximum(np.cos(np.clip(x/1.6,-1,1)*np.pi/2),0)**.5; W=run(100+g,one); c=W[:,150:450]; ck("a groove is one stroke in its middle",(c.max(0)>.5).mean()>.9 and np.abs(c.argmax(0)-n/2).max()<4 and W[:240].max()<.05,(c.max(0)>.5).mean(),np.abs(c.argmax(0)-n/2).max())
        G_=100+g+.6*(x>1.9); a0,a1=lines(G_.astype(np.float64),one,np.zeros_like(G_),u),lines(G_.astype(np.float64),one,np.zeros_like(G_),u,[(n/2,n/2,1.75*u,-1.)]); ck("a calm place has no fold, its outline outside stays",a0[260:340,200:400].max()>.5 and a1[260:340,200:400].max()<.05 and a1[100:500,480:500].max()>.5,a1[260:340,200:400].max(),a1[100:500,480:500].max())
        w=[W[:,int(300+q*100)].sum() for q in (0,1.25)]; ck("a stroke is thin at its free end",w[1]<w[0]*.85,*w)
        R_=2.; bow=np.where(x<0,100+R_-np.sqrt(np.maximum(R_*R_-(x+R_)**2,0))*1.0,104.); bow=np.where((x<0)&(x>-R_),bow,np.where(x<=-R_,100.,104.)); W=run(bow,one); c=W[200:400,220:320]; ck("a surface that turns away steeply has a thin edge, no black wedge",c.max(1).mean()>.5 and (c>.5).sum(1).max()<=9,c.max(1).mean(),(c>.5).sum(1).max())
        half=lambda a,b:np.where(x<0,a,b); W1=run(np.full((n,n),100.),half(301,302)); W2=run(np.full((n,n),100.),half(5,6)); ck("hair that only touches hair gets no line, cloth on cloth a thin one",W1[100:500,250:350].max()<.05 and W2[100:500,250:350].max()>.3,W1[100:500,250:350].max(),W2[100:500,250:350].max())
        face=100+.10*np.exp(-(y/.09)**2); W=run(face,np.ones((n,n),int)); ck("the same groove in the face stays quiet",W[20:-20,20:-20].max()<.05,W[20:-20,20:-20].max())
        s=np.where(y>0,1.,0.); jaw=100+np.where(y>0,np.minimum(y*1.2,.5),0); W=run(jaw,np.ones((n,n),int),cv2.GaussianBlur(s,(0,0),4)); cheek=100+y*y*.12; V=run(cheek,np.ones((n,n),int),cv2.GaussianBlur(s,(0,0),4)); ck("a jaw with the neck behind it gets a line, a soft cheek none",W[280:320,150:450].max(0).mean()>.5 and V[20:-20,20:-20].max()<.05,W[280:320,150:450].max(0).mean(),V[20:-20,20:-20].max())
        global JAW
        JAW="shade"; W=run(jaw,np.ones((n,n),int),cv2.GaussianBlur(s,(0,0),4)); V=run(100+.4*(x>0),one); JAW="line"; ck("jaw=shade leaves only the jaw line out",W[20:-20,20:-20].max()<.05 and V[200:400,250:350].max()>.4,W[20:-20,20:-20].max(),V[200:400,250:350].max())
        st_=lambda h:100+h*(x>0); W=lines(st_(.3),np.ones((n,n),int),np.zeros((n,n)),u,[(300,300,80,1.1)]); V=lines(st_(1.4),np.ones((n,n),int),np.zeros((n,n)),u,[(300,300,80,1.1)]); ck("the gap beside the eyeball gets no line, an outline there does",W[270:330,280:320].max()<.05 and W[100:180,280:320].max()>.4 and V[270:330,280:320].max()>.4,W[270:330,280:320].max(),V[270:330,280:320].max())
        two=np.where(x<0,1,5); W=lines(st_(.6),two,np.zeros((n,n)),u,[(300,300,80,3.)]); V=lines(st_(.6),np.ones((n,n),int),np.zeros((n,n)),u,[(300,300,80,3.)]); ck("a calm place on the skin keeps the outline towards hair and cloth",W[230:370,285:315].max(1).min()>.4 and V[250:350,285:315].max()<.05,W[230:370,285:315].max(1).min(),V[250:350,285:315].max())
        ear=np.where(x<0,1,305); W=lines(st_(.01),ear,np.where(x<0,-1.,0.),u); V=lines(st_(.01),ear,np.zeros((n,n)),u); ck("the ear keeps its outline where the hair lies close behind it",W[150:450,285:315].max(1).min()>.3,W[150:450,285:315].max(1).min(),V[150:450,285:315].max())
        tg_=np.where(r<1.5,TONGUE,1); lip=(y>.8); W=lines(np.where(lip,99.8,np.where(r<1.5,100.,100.6)),np.where(lip,1,tg_),np.zeros((n,n)),u); rim=(r>1.46)&(r<1.50); ck("the tongue has an outline against the room of the mouth, none of its own where the lip lies before it",W[rim&(y<.6)].mean()>.3 and W[(r<1.3)&(y<.6)].max()<.05 and W[(np.abs(x)<1.)&(y>.9)&(y<1.4)].max()<.05,W[rim&(y<.6)].mean(),W[(r<1.3)&(y<.6)].max(),W[(np.abs(x)<1.)&(y>.9)&(y<1.4)].max())
        q_=np.hypot(x+1.2,y-.4); far=np.where(q_<.9,100-np.sqrt(np.maximum(.81-q_*q_,0)),130.); W=lines(far,np.where(q_<.9,5,0),np.zeros((n,n)),u); V=lines_near(far,np.where(q_<.9,5,0),np.zeros((n,n)),u); ck("a small figure in a large picture gets the same lines from the faster way",W.max()>.4 and np.abs(W-V).max()<.05,W.max(),np.abs(W-V).max())
        # fingers that press on each other: one flat piece of depth, only the numbers differ. 105 106 107 = parts of finger one, 108 its nail, 110 111 = finger two, 1 = palm, 109 and 114 the back of the hand behind the knuckles
        b=np.where(y<0,np.where(x<-.6,105,np.where(x<.6,106,107)),np.where(x<-.6,110,111)); b=np.where((np.abs(y+.5)<.3)&(x>1.2),108,b); b=np.where(x<-1.8,1,b); m_=(np.abs(y)<1.2)&(x>-2.9)&(x<2.5); W=run(np.where(m_,100.,130.),np.where(m_,b,0)); V=run(np.where(m_,100.,130.),np.where(m_,5,0)); at=lambda x0,x1,y0,y1,A=None:(W if A is None else A)[(x>x0)&(x<x1)&(y>y0)&(y<y1)]
        row=lambda x0,x1:W[int(n/2-8):int(n/2+8),int(n/2+x0*u):int(n/2+x1*u)].max(0); ck("two fingers that touch have a line between them, without any step in depth",(row(-1.7,2.3)>.4).mean()>.97 and V[280:320,120:520].max()<.05,(row(-1.7,2.3)>.4).mean(),V[280:320,120:520].max())
        ck("a nail has an outline, a finger grows out of the palm without a line",at(1.14,1.26,-.7,-.3).max()>.3 and at(-1.9,-1.7,-1.0,-.2).max()<.05,at(1.14,1.26,-.7,-.3).max(),at(-1.9,-1.7,-1.0,-.2).max())
        ck("a joint is a short stroke in the middle of the finger, not a ring",at(-.66,-.54,-.7,-.5).max()>.3 and at(-.66,-.54,-.22,-.08).max()<.05 and at(-.66,-.54,-1.12,-.98).max()<.05,at(-.66,-.54,-.7,-.5).max(),at(-.66,-.54,-.22,-.08).max())
        k_=np.where(x>.4,np.where(y<0,105,110),np.where(x>-.6,np.where(y<0,109,114),1)); W=run(np.where(m_,100.,130.),np.where(m_,k_,0)); ck("between two knuckles the line runs out on the back of the hand",(row(-.3,2.3)>.3).mean()>.93 and at(-2.5,-.8,-.9,.9).max()<.05 and at(.3,.5,-.9,-.2).max()<.05,(row(-.3,2.3)>.3).mean(),at(-2.5,-.8,-.9,.9).max())
        print(len(bad),"faults, depth lines"); sys.exit(1 if bad else 0)
    if __name__=="__main__": test() if A[0]=="test" else draw(A[1])
else:
    from mathutils import Vector,Matrix
    D=bpy.data; U=float(O.get("unit",1)); EAR=[float(q) for q in O.get("ear","1.45,-.08,.95,1.6,3.1").split(",")]
    def over(kind):
        m=D.materials.new(kind); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); c=N("ShaderNodeCombineXYZ"); L(c.outputs[0],e.inputs[0])
        k=N("ShaderNodeCameraData"); 
        def M(op,a,b=0.):
            z=N("ShaderNodeMath"); z.operation=op; L(a,z.inputs[0]); z.inputs[1].default_value=b; return z.outputs[0]
        q=M("MULTIPLY",k.outputs["View Z Depth"],16./U); L(M("FRACT",q),c.inputs[0]); L(M("FLOOR",q),c.inputs[2])      # depth in two parts: the render keeps only 11 bits, one number alone makes steps like height lines
        i=N("ShaderNodeObjectInfo"); a=N("ShaderNodeAttribute"); a.attribute_name="zone"; g=N("ShaderNodeMath"); g.operation="MULTIPLY_ADD"; L(i.outputs["Object Index"],g.inputs[0]); g.inputs[1].default_value=4.; L(a.outputs["Fac"],g.inputs[2]); L(g.outputs[0],c.inputs[1]); return m
    def zones(h):
        # the head finds its own face: skin that looks to the front, up to where it turns away. The border at the bottom is the jaw. No point is placed by hand
        n=len(h.data.vertices); v=np.empty(n*3); h.data.vertices.foreach_get("co",v); v=v.reshape(-1,3)/U; N_=np.empty(n*3); h.data.vertices.foreach_get("normal",N_); N_=N_.reshape(-1,3); g=-N_[:,1]*math.cos(math.radians(14))+N_[:,2]*math.sin(math.radians(14)); E=np.empty(len(h.data.edges)*2,int); h.data.edges.foreach_get("vertices",E); E=E.reshape(-1,2); cn=np.maximum(np.bincount(E.ravel(),minlength=n),1)
        for _ in range(14): g=.5*g+.5*(np.bincount(E[:,0],g[E[:,1]],n)+np.bincount(E[:,1],g[E[:,0]],n))/cn
        def parts(m):
            lab=np.arange(n); e=E[m[E].all(1)]
            while True:
                q=np.minimum(lab[e[:,0]],lab[e[:,1]]); w=lab.copy(); np.minimum.at(w,e[:,0],q); np.minimum.at(w,e[:,1],q); w=w[w]
                if (w==lab).all(): return lab
                lab=w
        away=g<0; lab=parts(away); root=np.bincount(lab[away]).argmax(); away&=lab==root      # small hollows (under nose and lip) belong to the face
        nose=v[:,1].argmin(); lab=parts(~away); face=~away&(lab==lab[nose]); rim=np.zeros(n,bool); m=face[E[:,0]]!=face[E[:,1]]; rim[E[m].ravel()]=True
        zone=np.where(face,0.,1.); zone=np.where(rim|(face&(g<.15)&(g>-.15)),np.clip(.5-g/.3,0,1),zone); zone[face]=np.minimum(zone[face],.499); print("FACE",int(face.sum()),v[face].min(0).round(2),v[face].max(0).round(2))
        # the border at the jaw lies exactly where the bend of the jaw ends (kit.jaw_edge), not where the skin leaves the front view: that line sags towards the neck
        try:
            sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kit
            rd,en=(q/U for q in kit.jaw_edge(h,unit=U)); T=kit.tree(h); di=en[-1]-en[-12]; di/=np.linalg.norm(di)
            for _ in range(10):                                # behind the corner the border goes on in the same direction towards the ear: no step in the depth there, so the line fades by itself
                x=np.array(T.find_nearest(Vector((en[-1]+di*.1)*U))[0])/U; rd=np.r_[rd,[x+rd[-1]-en[-1]]]; en=np.r_[en,[x]]
            q=v*[1,1,1]; q[:,0]=np.abs(q[:,0]); near=np.where((q[:,2]<2.2)&(q[:,2]>-.6)&(q[:,1]<.6))[0]; ds=np.linalg.norm(q[near][:,None]-en[None],axis=2); j=ds.argmin(1); dm=ds.min(1); up=rd-en; up/=np.maximum(np.linalg.norm(up,axis=1),1e-6)[:,None]; sd=((q[near]-en[j])*up[j]).sum(1); inside=(j<len(en)-1)&(dm<.45); zone[near[inside]]=np.clip(.5-sd[inside]/.16,0,1); up_=(v[:,2]>en[-1][2])&(v[:,1]<.35); zone[up_]=np.minimum(zone[up_],0.); ab=near[(sd>.16)&(v[near][:,1]<.35)&(v[near][:,2]>.4)]; zone[ab]=np.minimum(zone[ab],0.); print("JAW EDGE",len(en),en[-1].round(2))
        except Exception as x: print("JAW EDGE not found, using the front view:",x)
        ear=(np.abs(v[:,0])>EAR[0])&(v[:,1]>EAR[1])&(v[:,1]<EAR[2])&(v[:,2]>EAR[3])&(v[:,2]<EAR[4]); zone[ear]=-1.
        at=h.data.attributes.new("zone","FLOAT","POINT"); at.data.foreach_set("value",zone.astype(np.float32))

    def measure(out):
        sc=bpy.context.scene; cam=sc.camera; os.makedirs(out,exist_ok=True); names=lambda k,d="":[q for q in O.get(k,d).split(",") if q]; hit=lambda o,L:any(o.name.endswith(q[1:]) if q[0]=="*" else o.name.startswith(q) for q in L); drawn=names("drawn"); gone=names("remove"); rig=D.objects.get(O.get("rig","")); head=D.objects.get(O.get("head","Head")); hair=O.get("hair","Hair"); crown=O.get("crown")
        for o in [o for o in sc.objects if o.type=="MESH"]:
            if hit(o,drawn): continue
            if hit(o,gone): D.objects.remove(o); continue
            for m in [m for m in o.modifiers if m.type=="SOLIDIFY" and m.use_flip_normals]: o.modifiers.remove(m)      # outline shells
        M_=sorted((o for o in sc.objects if o.type=="MESH"),key=lambda o:o.name)
        if len(M_)>290: raise SystemExit("Error: more than 290 parts, join some first")
        for i,o in enumerate(M_): ma=o.data.materials[0] if o.data.materials else None; o.pass_index=1 if head and (o==head or o.name.startswith(("Eye","Teeth"))) else TONGUE if head and o.name.startswith("Tongue") else 300 if o.name==crown else i+2+(300 if ma and ma.name.startswith(hair) else 0)
        if head: zones(head)
        ov=over("Measure"); vl=bpy.context.view_layer; r=sc.render; r.engine="BLENDER_EEVEE"; r.film_transparent=True; sc.view_settings.view_transform="Standard"; cam.data.type="ORTHO"; cam.data.clip_end=500*U; H=int(O.get("height",2120)); info={}
        P=[o.matrix_world@Vector(c) for o in M_ if not o.hide_render for c in o.bound_box]; lo=Vector([min(q[i] for q in P) for i in range(3)]); hi=Vector([max(q[i] for q in P) for i in range(3)]); wide=2*max(abs(q.x*math.cos(math.radians(d))+q.y*math.sin(math.radians(d))) for q in P for d in [float(t) for t in O.get("views","0,-35,-90,180").split(",")])
        if O.get("frame","whole")=="head": size,z=[float(q)*U for q in O.get("headframe","7.6,1.7").split(",")]; w=H
        else: size=(hi.z-lo.z)*1.06; z=(hi.z+lo.z)/2; w=int(H*min(1,wide*1.08/size))
        for d in [float(q) for q in O.get("views","0,-35,-90,180").split(",")]:
            k=f"{O.get('frame','whole')} {d:g}"; x=math.radians(d); cam.location=Vector((0,0,z))+Vector((math.sin(x),-math.cos(x),0))*100*U; cam.rotation_euler=(math.pi/2,0,x); lx=x*.8 if abs(d)<=90 else x-math.copysign(math.radians(18),d)
            if rig: rig.rotation_euler=(0,0,lx); [setattr(q.inputs[1],"default_value",Matrix.Rotation(lx,3,"Z")@Vector((-.36,-.62,.70)).normalized()) for m in D.materials if m.use_nodes for q in m.node_tree.nodes if q.name=="Sun"]
            f=r.image_settings; r.resolution_x,r.resolution_y=w,H; r.resolution_percentage=100; cam.data.sensor_fit="AUTO"; cam.data.ortho_scale=size; f.file_format="PNG"; f.color_mode="RGBA"; f.color_depth="8"; r.filepath=os.path.join(out,f"colour {k}.png"); bpy.ops.render.render(write_still=True); info[k]=max(w,H)/size*U
            hid=[o for o in M_ if hit(o,drawn) and not o.hide_render]; [setattr(o,"hide_render",True) for o in hid]; keep=(r.filter_size,sc.eevee.taa_render_samples); vl.material_override=ov; r.filter_size=.01; sc.eevee.taa_render_samples=1; r.resolution_percentage=200; f.file_format="OPEN_EXR"; f.color_mode="RGB"; f.color_depth="32"; e=os.path.join(out,"measure.exr"); r.filepath=e; bpy.ops.render.render(write_still=True)
            i=D.images.load(e); i.colorspace_settings.name="Non-Color"; q=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(q); np.save(os.path.join(out,f"measure {k}.npy"),q.reshape(i.size[1],i.size[0],4)[::-1,:,:3][...,::-1]); D.images.remove(i); os.remove(e)
            vl.material_override=None; r.filter_size,sc.eevee.taa_render_samples=keep; [setattr(o,"hide_render",False) for o in hid]; print("MEASURED",k)
        json.dump(info,open(os.path.join(out,"views.json"),"w"))
        if "eyes" in O:                                            # --eyes=|x|,y,z,r: middle of the eye and half the width of its opening
            Q_=[[float(t) for t in e.split(",")] for e in O["eyes"].split(";")]; E_={}
            for k,s in info.items(): x=math.radians(float(k.split()[-1])); E_[k]=[[w+(sg*q[0]*math.cos(x)+q[1]*math.sin(x))*s*2,H-(q[2]-z/U)*s*2,q[3]*s*2,q[4] if len(q)>4 else 1.1] for q in Q_ for sg in ((1,-1) if q[0] else (1,)) if len(q)<6 or (sg*math.sin(x)>-.12 if q[5]==1 else abs(math.sin(x))<.35)]      # a sixth number: 1 = only on the side one sees (ears), 2 = only from the front
            json.dump(E_,open(os.path.join(out,"eyes.json"),"w"))
    if A and A[0]=="measure": measure(os.path.abspath(A[1]))
