"""distance comes from the steps, never from feeling. One cycle = two steps in N pictures; a foot stands for the share ST of it and moves from +A to -A under him, so the ground must pass by 2A in that time"""
import math
class Steps:
    def __init__(s,A=9.2,ST=.62,N=34,wide=1.9,fps=24): s.A,s.ST,s.N,s.wide,s.fps=A,ST,N,wide,fps; s.pic=2*A/(ST*N); s.speed=s.pic*fps; s.step=s.pic*N/2
    def way(s,t,rate=1.): return s.speed*rate*t                 # units after t seconds; rate = how fast the cycle is played
    def phase(s,t,rate=1.,start=0.): return (t*s.fps*rate+start)%s.N
    def prints(s,d0,d1,start=0.):
        """places of the feet between the distances d0 and d1: (distance along the way, side -1/1 to his left, distance he has walked when the foot comes down)"""
        out=[]; k=math.floor((d0-s.A)/s.step)-1
        while True:
            came=(k-start/(s.N/2))*s.step; at=came+s.A-1.2     # the foot comes down A in front of him
            if at>d1: return out
            if at>=d0: out.append((at,1 if k%2==0 else -1,came))
            k+=1
if __name__=="__main__":                                        # python steps.py : a standing foot must not move on the ground
    for A,ST,N,rate in ((9.2,.62,34,1.),(7.,.65,40,.8),(12.,.38,20,1.2)):
        q=Steps(A,ST,N); worst=0.
        for n in range(2000):
            t=n/240; a=q.phase(t,rate)/N; b=q.phase(t+.004,rate)/N
            if a<b<ST: foot=lambda u,w:q.way(w,rate)+A-2*A*u/ST; worst=max(worst,abs(foot(b,t+.004)-foot(a,t)))
        P=q.prints(0,200); gap=[y[0]-x[0] for x,y in zip(P,P[1:])]; assert worst<1e-6,worst; assert all(abs(g-q.step)<1e-6 for g in gap) and all(x[1]==-y[1] for x,y in zip(P,P[1:])); assert all(x[2]<=x[0] for x in P)
    print("OK steps")
