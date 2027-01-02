"""joints that keep their thickness, and movement files whose left and right are swapped.
Helper bones stand between the big bones. They share what a joint does: half of a bend at elbow and knee, and the turn of a limb little by little from one end to the other.
  out = helpers(D,G,X,J,par)     D = turns you set {bone:Quaternion in the world of the figure}, G,X = solved turns and places of all bones, J = places at rest, par = parents; names after the pattern L_Upperarm, L_Forearm, L_Hand, L_Thigh, L_Calf, L_Foot
  swapped(left,right,ahead,up)   True when the "left" hip of a movement file lies on the right of the figure: then left and right must change their names, or the figure walks with crossed legs
  wrist(fore,hand,palm)          how far a wrist is bent: (all, towards the palm +, towards the thumb +) in degrees
  easy(fore,hand,most=30)        the same direction of the hand, but never further from the forearm than `most`
  foot_yaw(q)                    where a foot points, from its sideways axis: stays right when the foot stands upright at the push-off. The way from heel to toe tips over there by 180 degrees
  knee(hip,knee,ankle,ahead)     how far a knee is bent, in degrees. Below 0 it bends the wrong way
  leg_faults(rows)               rows = [(hip,knee,ankle,ahead)] of one leg, picture by picture: knees bent the wrong way, legs that snap, a knee that looks sideways, a person who never stretches the legs
blender -b --factory-startup --python-exit-code 1 -P joints.py -- test"""
import sys,math
from mathutils import Quaternion as Q,Vector as V
HALF=(("ElbowShareBone","Upperarm","Forearm"),("KneeShareBone","Thigh","Calf"))
ROLL=(("Clavicle","Upperarm","Forearm",(("UpperarmTwist01",.35),("UpperarmTwist02",.80))),("Hip","Thigh","Calf",(("ThighTwist01",.35),("ThighTwist02",.80))))
END=(("Forearm","Hand",(("ForearmTwist01",.45),("ForearmTwist02",.88))),("Calf","Foot",(("CalfTwist01",.30),("CalfTwist02",.75))))
def aim(r,v,base):
    """the turn that brings the rest direction r to v, with as little roll as possible from base"""
    return (base@r).normalized().rotation_difference(v.normalized())@base
near=lambda a,b:b if a.dot(b)>=0 else -b
def helpers(D,G,X,J,bend=.5):
    """what the pose already sets stays as it is"""
    out=dict(D); has=lambda n:n in J and n not in D
    for s in("L_","R_"):
        for n,a,b in HALF:
            if has(s+n): out[s+n]=G[s+a].slerp(near(G[s+a],G[s+b]),bend)
        for up,a,b,N in ROLL:
            up=up if up in G else s+up
            if s+a not in G or up not in G: continue
            r=(J[s+b]-J[s+a]).normalized(); v=(X[s+b]-X[s+a]).normalized(); free=aim(r,v,G[up]); full=near(free,G[s+a])
            for n,t in N:
                if has(s+n): out[s+n]=aim(r,v,free.slerp(full,t))
        for a,b,N in END:
            if s+a not in G or s+b not in G: continue
            r=(J[s+b]-J[s+a]).normalized(); v=(X[s+b]-X[s+a]).normalized(); full=near(G[s+a],aim(r,v,G[s+b]))
            for n,t in N:
                if has(s+n): out[s+n]=aim(r,v,G[s+a].slerp(full,t))
    return out
def wrist(fore,hand,palm,left=True):
    """a relaxed wrist stays below 30 degrees, a working one below 50. More than 70 no wrist can do. To the sides 20 (thumb) and 30 (little finger)"""
    f=V(fore).normalized(); h=V(hand).normalized(); p=V(palm); p=(p-f*p.dot(f)).normalized(); t=p.cross(f) if left else f.cross(p); a=math.degrees(f.angle(h)); s=h-f*h.dot(f); return (a,a*s.normalized().dot(p),a*s.normalized().dot(t)) if s.length>1e-6 else (a,0.,0.)
def easy(fore,hand,most=30.):
    f=V(fore).normalized(); h=V(hand).normalized(); a=math.degrees(f.angle(h)); return h if a<=most else (Q(f.cross(h).normalized() if f.cross(h).length>1e-6 else f.orthogonal().normalized(),math.radians(most))@f).normalized()
def foot_yaw(q,side=(1,0,0)): x=q@V(side); return math.atan2(x.y,x.x)
def knee(hip,knee_,ankle,ahead):
    h,k,a,f=V(hip),V(knee_),V(ankle),V(ahead).normalized(); t,s=k-h,a-k; n=V((0,0,1)).cross(f); u,w=t-n*t.dot(n),s-n*s.dot(n); ang=lambda v:math.atan2(v.dot(f),-v.z); return math.degrees((ang(u)-ang(w)+math.pi)%(2*math.pi)-math.pi)
def leg_faults(rows,snap=28.,squat=24.,out=35.):
    b=[knee(*r) for r in rows]; o=[]
    for i,(h,k,a,f) in enumerate(rows):
        if b[i]<-1: o.append((i,"bends the wrong way",round(b[i],1)))
        h,k,a,f=V(h),V(k),V(a),V(f).normalized(); d=(a-h).normalized(); m=(k-h)-d*(k-h).dot(d)      # where the knee looks, seen from above
        if m.length>.06*(a-h).length and m.normalized().dot(f)<math.cos(math.radians(out)): o.append((i,"knee looks sideways",round(math.degrees(m.angle(f)),0)))
        if i and abs(b[i]-b[i-1])>snap: o.append((i,"snaps",round(b[i]-b[i-1],1)))
    if len(b)>8 and min(b)>squat: o.append((-1,"never stretches, walks in a squat",round(min(b),1)))
    return o
def swapped(left,right,ahead,up=(0,0,1)): return (V(left)-V(right)).dot(V(up).cross(V(ahead)))<0      # up x ahead = the own left of the figure
if __name__=="__main__" and "test" in sys.argv:
    import numpy as np
    ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1); z=np.repeat(np.linspace(-4,4,81),48); a=np.tile(np.linspace(0,2*np.pi,48,endpoint=False),81); P=np.stack([np.cos(a),np.sin(a),z],1)
    M=lambda q:np.array(q.to_matrix()); thin=lambda p,k:np.linalg.svd(p[np.abs(z-k)<.06]-p[np.abs(z-k)<.06].mean(0),compute_uv=False)[1]/math.sqrt(48)*math.sqrt(2)
    # a tube that bends by 100 degrees in the middle: two bones, then the same with the half bone between
    big=Q((1,0,0),math.radians(100)); mid=Q().slerp(big,.5); w=ss(-.9,.9,z)[:,None]; two=P*(1-w)+P@M(big).T*w; h=np.clip(1-np.abs(z)/.9,0,1)[:,None]*.8; w2=w*(1-h); w1=(1-w)*(1-h); three=P*w1+P@M(mid).T*h+P@M(big).T*w2
    t0,t1=thin(two,0.),thin(three,0.); assert t0<.72 and t1>t0+.15,(t0,t1)
    # a wrist turned by 120 degrees: all of it at the end, or shared along the forearm
    T=Q((0,0,1),math.radians(120)); w=ss(2.6,3.4,z)[:,None]; end=P*(1-w)+P@M(T).T*w; ang=np.radians(120)*ss(-3.5,3.4,z); share=np.stack([P[:,0]*np.cos(ang)-P[:,1]*np.sin(ang),P[:,0]*np.sin(ang)+P[:,1]*np.cos(ang),z],1); e0=thin(end,3.); e1=thin(share,3.); assert e0<.75 and e1>.95,(e0,e1)
    # the helpers of a small figure
    J={"Hip":V((0,0,10)),"L_Clavicle":V((1,0,18)),"L_Upperarm":V((2,0,18)),"L_Forearm":V((5,0,18)),"L_Hand":V((8,0,18)),"L_ElbowShareBone":V((5,0,18)),"L_ForearmTwist01":V((6,0,18)),"L_ForearmTwist02":V((7,0,18)),"L_UpperarmTwist01":V((3,0,18)),"L_UpperarmTwist02":V((4,0,18)),"L_Thigh":V((1,0,10)),"L_Calf":V((1,0,5)),"L_Foot":V((1,0,1)),"L_KneeShareBone":V((1,0,5))}
    b=Q((0,0,1),math.radians(-90)); G={n:Q() for n in J}; G["L_Forearm"]=b; G["L_Hand"]=b@Q((1,0,0),math.radians(80)); k=Q((1,0,0),math.radians(100)); G["L_Calf"]=k; G["L_Foot"]=k; X=dict(J); X["L_Hand"]=X["L_Forearm"]+b@V((3,0,0)); X["L_Foot"]=X["L_Calf"]+k@V((0,0,-4)); D={n:G[n] for n in("L_Forearm","L_Hand","L_Calf","L_Foot")}; o=helpers(D,G,X,J); deg=lambda q,r:math.degrees(q.rotation_difference(r).angle)
    assert abs(deg(Q(),o["L_ElbowShareBone"])-45)<1 and abs(deg(Q(),o["L_KneeShareBone"])-50)<1; r1,r2=deg(b,o["L_ForearmTwist01"]),deg(b,o["L_ForearmTwist02"]); assert abs(r1-36)<2 and abs(r2-70.4)<2,(r1,r2); assert o["L_Hand"]==D["L_Hand"]
    w=wrist((0,-1,0),(0,-.05,1),(-1,0,0)); assert 85<w[0]<90,w; e=easy((0,-1,0),(0,-.05,1)); w=wrist((0,-1,0),e,(-1,0,0)); assert abs(w[0]-30)<.1 and e.z>.45 and abs(w[1])<1 and w[2]>25,(w,e); assert easy((0,-1,0),(0,-1,.2)).z>.19 and abs(wrist((0,-1,0),(-1,-1,0),(-1,0,0))[1]-45)<.1
    # a step as it should be, and the same with the faults
    def step(u,flip=False,low=0.):                             # u 0..1: foot goes back on the ground, then swings forward
        y=-3+6*u/.6 if u<.6 else 3-6*(u-.6)/.4; z=0 if u<.6 else 1.3*math.sin((u-.6)/.4*math.pi); h=V((0,0,9.65-.25*abs(y/3)-low)); a=V((0,y,z)); d=a-h; l=min(d.length,9.99); q=math.sqrt(max(0,25-(l/2)**2)); n=V((1,0,0)).cross(d).normalized(); n=n if n.y<0 else -n; return h,h+d*.5+n*(q if not flip else -q),a,V((0,-1,0))
    good=[step(i/24) for i in range(24)]; assert leg_faults(good)==[],leg_faults(good); bad=[step(i/24,flip=i==16) for i in range(24)]; w_={x[1] for x in leg_faults(bad)}; assert {"bends the wrong way","snaps","knee looks sideways"}<=w_ and {x[0] for x in leg_faults(bad)}<={16,17},leg_faults(bad); assert leg_faults([step(i/24,low=1.1) for i in range(24)])[-1][1].startswith("never")
    for pitch in(0,40,85,100): q_=Q((0,0,1),math.radians(20))@Q((1,0,0),math.radians(pitch)); assert abs(math.degrees(foot_yaw(q_))-20)<1e-3
    t_=Q((0,0,1),math.radians(20))@Q((1,0,0),math.radians(100))@V((0,-1,0)); assert abs((math.degrees(math.atan2(t_.x,-t_.y))-20+180)%360-180)>170      # heel to toe: turned round
    assert not swapped((1,0,9),(-1,0,9),(0,-1,0)) and swapped((-1,0,9),(1,0,9),(0,-1,0)) and not swapped((1,9,0),(-1,9,0),(0,0,1),(0,1,0))
    print("OK joints: bend keeps",round(100*t1),"% instead of",round(100*t0),"%, wrist",round(100*e1),"% instead of",round(100*e0),"%")
