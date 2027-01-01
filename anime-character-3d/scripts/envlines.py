"""lines of a place by reason, not by feeling.
   WHY a line: 1 one thing ends in front of another  2 a surface breaks at an edge  3 two parts meet (gap, contact)  4 snow ends on something
   HOW strong: near thick, far thin and paler, nothing on far mountains; thicker on the side away from the light; inner lines thinner and broken; fewer where it is crowded"""
import sys,numpy as np,cv2; from scipy.ndimage import distance_transform_edt as edt
GROUND,WOOD,SNOW,LEAF,HOUSE,ROCK,MAN,NONE=range(8)
#              outline  inner   step that counts (units)   colour BGR
RULE={GROUND:(.66,0.,3.2,(168,142,118)),WOOD:(1.,.55,1.1,(46,38,36)),SNOW:(.72,0.,.9,(150,122,98)),LEAF:(.80,0.,1.8,(52,46,32)),HOUSE:(1.,.62,.55,(44,37,36)),ROCK:(1.,.55,.6,(58,50,46)),MAN:(1.05,.0,.55,(22,18,20))}
# third number of the direction picture = 2 x part number + 1 when it looks upwards; part numbers are k/64 with k at most 30
def load(p):
    z=np.load(p); D=(z["coarse"].astype(np.float32)+z["fine"].astype(np.float32)/65535)*8; nx,ny=z["nx"]/127.5-1,z["ny"]/127.5-1; s=z["pid"].astype(np.float32)/64; up=(s%2)>=.98; pid=np.round((s-up)*32); nz=np.sqrt(np.clip(1-nx**2-ny**2,0,1))*np.where(up,1,-1); return D,np.stack([nx,ny,nz],-1).astype(np.float32),z["obj"].astype(np.int32),pid,z["cam"],float(z["f"])
def wave(P,s,k=0):
    """soft noise fixed in the world: the lines do not swim when the camera moves"""
    if not np.isscalar(s): s=2.**np.round(np.log2(s))         # sizes in steps, so a pattern stays on its place while the camera comes nearer
    P=P/s; a=np.array(((1.,.62,.31),(-.55,1.,.83),(.27,-.71,1.)),np.float32); return (np.sin(P@a[0]+k)+np.sin(P@a[1]*1.37+2.1*k+1)+np.sin(P@a[2]*.73+.7*k+2))/3
def lines(p,sun=(-.45,-.5,.74),base=4.3,ref=130.,mist=(232,220,206),start=330.,depth=1250.,last=1500.,gain=1.,thin=None):
    """returns (strength 0..1, colour) in the size of the measured picture"""
    D,N,O,pid,C,f=load(p) if isinstance(p,str) else p; h,w=D.shape; K=O//64; W=np.zeros((h,w),np.float32); T=np.zeros((h,w),np.uint8); step=np.array([RULE.get(k,(0,0,9e9,0))[2] for k in range(8)],np.float32)[np.clip(K,0,7)]; outl=np.array([RULE.get(k,(0,))[0] for k in range(8)],np.float32); inn=np.array([RULE.get(k,(0,0))[1] for k in range(8)],np.float32)
    thr=step+.010*D; far=D>last
    def put(ys,xs,val,ty,on):
        a=W[ys,xs]; q=on&(val>a); a[q]=val[q]; T[ys,xs][q]=ty
    full=slice(None)
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        A=(slice(0,h-dy),slice(max(0,-dx),w-max(0,dx))); B=(slice(dy,h),slice(max(0,dx),w+min(0,dx)))
        da,db=D[A],D[B]; j=db-da; Ab=np.roll(D,(dy,dx),(0,1))[A]; Ba=np.roll(D,(-dy,-dx),(0,1))[B]
        for X,Y,nearD,farD,back in ((A,B,da,db,Ab),(B,A,db,da,Ba)):                  # X lies in front of Y
            ex=(farD-nearD)-1.6*np.clip(np.abs(nearD-back),0,6)*(np.abs(nearD-back)<np.abs(j)); kx=np.clip(K[X],0,7); on=(ex>thr[X])&(kx!=NONE); s=np.clip(ex/(10+.03*nearD),0,1); same=(O[X]==O[Y]); on&=~(same&(kx==WOOD)&(ex<2.2*thr[X])); v=outl[kx]*np.where(same,.50+.38*s,.66+.34*s); v=np.where((kx==MAN)&same,.55,v); put(*X,v,1,on)
        ka,kb=np.clip(K[A],0,7),np.clip(K[B],0,7); flat=np.abs(j)<=np.minimum(thr[A],thr[B]); od=(O[A]!=O[B])&flat&(ka!=NONE)&(kb!=NONE); sn=((ka==SNOW)|(ka==GROUND))!=((kb==SNOW)|(kb==GROUND)); both=((ka==SNOW)|(ka==GROUND))&((kb==SNOW)|(kb==GROUND)); pick=np.where((ka==SNOW)|(ka==GROUND),1,2)
        v=np.where(sn,.64,.60)*np.ones_like(j); put(*A,v,3,od&~both&((~sn)|(pick==1))); put(*B,v,3,od&sn&(pick==2))
        c=(N[A]*N[B]).sum(-1); cr=flat&(O[A]==O[B])&(ka==kb)&(c<np.where(ka==WOOD,.42,.74))&(da<300)&(inn[ka]>0); put(*A,inn[ka]*(.72+.5*np.clip(.74-c,0,1)),2,cr); g=flat&(O[A]==O[B])&(pid[A]!=pid[B])&(inn[ka]>0); put(*A,inn[ka]*.86,2,g)
    W[far]=0
    g=((K==GROUND)&(W>0)).astype(np.uint8)                       # on snow only long strokes: short bits of a ridge are left out
    if g.any():
        c=(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((3,41),np.uint8))>0)&(K==GROUND)&(g==0); W[c]=.55; T[c]=1; g[c]=1      # a dotted ridge becomes one stroke
        n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(g,np.ones((3,7),np.uint8)),connectivity=8); small=np.maximum(st[:,2],st[:,3])<150; small[0]=False; W[(g>0)&small[lab]]=0
    on=W>0
    if not on.any(): return np.zeros((h,w),np.float32),np.zeros((h,w,3),np.float32)
    ys,xs=np.where(on); d=D[ys,xs]; k=np.clip(K[ys,xs],0,7); R=np.stack([(xs-w/2)/f*d,-(ys-h/2)/f*d,-d],-1); P=R@C[:3,:3].T+C[:3,3]; S=np.array(sun,np.float32); S/=np.linalg.norm(S); lit=(N[ys,xs]*S).sum(-1); ty=T[ys,xs]
    wd=W[ys,xs]*base*np.clip((ref/np.maximum(d,1))**.55,.30,1.30)*np.where(ty==1,1.16-.34*np.clip(lit,-1,1),1)*(1+.30*wave(P,np.maximum(3.,.030*d)[:,None]*1.0))*gain
    n2=wave(P,np.maximum(2.2,.022*d)[:,None],3); al=np.where(ty==2,np.clip((n2+.42)*4,0,1),1.)*np.where((k==GROUND),np.clip((n2+.55)*3,0,1),1.)*(1-np.clip((d-.50*last)/(.50*last),0,1))*np.clip(wd/1.0,0,1)**.5
    wd=wd*np.array([(thin or {}).get(q,1.) for q in range(8)],np.float32)[k]      # small things (bird, leaves, twigs) get thin lines also when they are near: the line belongs to the size of the thing
    col=np.array([RULE.get(q,(0,0,0,(0,0,0)))[3] for q in range(8)],np.float32)[k]; m=(1-np.exp(-np.clip(d-start,0,None)/depth*1.6))[:,None]; col=col*(1-m)+np.array(mist,np.float32)*.72*m
    den=cv2.blur(on.astype(np.float32),(25,25))[ys,xs]; al*=np.clip(1-(den-.17)/.30,.22,1); wd=np.maximum(wd,.9)*np.clip(1.06-(den-.20)*1.1,.55,1)
    LW=np.zeros((h,w),np.float32); LA=np.zeros((h,w),np.float32); LC=np.zeros((h,w,3),np.float32); LW[ys,xs]=wd; LA[ys,xs]=al; LC[ys,xs]=col
    ds,ix=edt(~on,return_indices=True); i,j=ix; a=np.clip(LW[i,j]/2+.55-ds,0,1)*LA[i,j]; return a.astype(np.float32),LC[i,j]
def over(img,a,c,strength=1.):
    """lines over the coloured picture; the line picture is twice as large and is made smaller here"""
    h,w=img.shape[:2]; pa=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)[...,None]*strength; pc=cv2.resize(c*a[...,None],(w,h),interpolation=cv2.INTER_AREA)/np.maximum(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)[...,None],1e-4); return img*(1-pa)+pc*pa
def focus(img,D,at,k,edges=(70,130,220,340,480,700),most=16.):
    """blur of the lens from the depth, in layers from far to near, so near things melt over far ones. at = sharp distance, k = strength in pixels"""
    h,w=img.shape[:2]; d=cv2.resize(D,(w,h),interpolation=cv2.INTER_NEAREST); E=[0]+list(edges)+[1e9]; out=np.zeros((h,w,3),np.float32); A=np.zeros((h,w,1),np.float32)
    for lo,hi in list(zip(E,E[1:]))[::-1]:
        m=((d>=lo)&(d<hi)).astype(np.float32)
        if m.sum()<30: continue
        r=min(most,k*abs(1-at/float(np.median(d[m>0])))) if hi<1e9 else min(most,k); q=max(0,int(round(r))); cm,a=img*m[...,None],m
        if r>.6: y,x=np.mgrid[-q:q+1,-q:q+1]; K_=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); K_/=K_.sum(); cm=cv2.filter2D(cm,-1,K_,borderType=cv2.BORDER_REPLICATE); a=cv2.filter2D(m,-1,K_,borderType=cv2.BORDER_REPLICATE)
        a=a[...,None]; out=out*(1-a)+cm; A=A*(1-a)+a
    return out/np.maximum(A,1e-3)
def _test():
    """made-up depth pictures: lines stand only where there is a reason"""
    h,w=360,640; C=np.eye(4,dtype=np.float32); y,x=np.mgrid[0:h,0:w]; n0=np.zeros((h,w,3),np.float32); n0[...,2]=1
    def go(D,N,K,num=None,pid=None,**q): a,c=lines((D.astype(np.float32),N.astype(np.float32),(np.asarray(K)*64+(num if num is not None else 1)).astype(np.int32),(pid if pid is not None else np.zeros((h,w))).astype(np.float32),C,500.),**q); return a
    flat=np.full((h,w),100.); a=go(flat,n0,np.full((h,w),WOOD)); assert a.max()==0,"a plain wall has no lines"
    box=(x>200)&(x<400)&(y>90)&(y<270); D=np.where(box,80.,140.); O_=np.where(box,1,2); a=go(D,n0,np.full((h,w),WOOD),O_); edge=a[180,190:211].max(); mid=a[120:240,230:370].max(); assert edge>.6 and mid==0,("edge in front of something",edge,mid)
    b=go(np.where(box,80.,140.)*7,n0,np.full((h,w),WOOD),O_); assert b.sum()<.6*a.sum(),"far lines are thinner"
    t=go(D,n0,np.full((h,w),WOOD),O_,thin={WOOD:.4}); assert t.sum()<.72*a.sum(),"small things get thin lines"
    p=np.where(x>320,3,1); a=go(flat,n0,np.full((h,w),HOUSE),None,p); assert a[60:300,316:325].max()>.3 and a[:,:300].max()==0,"two parts meet"
    r=np.hypot(x-320,y-180)/120; m=r<1; N=n0.copy(); N[m]=np.stack([(x-320)/120,-(y-180)/120,np.sqrt(np.clip(1-r**2,0,1))],-1)[m]; D=np.where(m,90-12*np.sqrt(np.clip(1-r**2,0,1)),160); a=go(D,N,np.full((h,w),ROCK),np.where(m,1,2)); assert a[r<.9].max()==0 and a[(r>.97)&(r<1.03)].max()>.6,"round things: outline, nothing inside"
    a=go(np.full((h,w),5000.),n0,np.full((h,w),WOOD),O_); assert a.max()==0,"no lines on far mountains"
    print("OK envlines")
if __name__=="__main__":
    import sys
    if "test" in sys.argv: _test()
