"""A natural walk without motion files, computed from how people walk: heel strike, flat foot, heel off, swing. Feet are placed first and stay on their spot, the legs are solved from the feet, so nothing slides.
    import gait
    W = gait.Walk(joints, parents, sole=0.0, heel_y=..., tip_y=..., stride=.70 * height, ...)     joints = {name: (x, y, z)} in metres, she faces -Y, her left is +X
    H, D = W.pose(frame)      place of the hips; turn of every joint against its rest (a quaternion in the space of the figure)
    P, D = W.space(frame)     place of every joint as well: x' = D[joint] @ (x - joint) + P[joint]
Names: Hips Spine Spine1 Spine2 Neck Head, Left/Right + Shoulder Arm ForeArm Hand UpLeg Leg Foot ToeBase, and Left/RightHand + Index Middle Ring Pinky Thumb + 1 2 3.
W.rep["stretch"] > 0: the step is too long or the hips too high for the legs; the knee snaps at the heel strike. Shorten the stride or lower hips_low."""
import math
import numpy as np
from mathutils import Vector, Quaternion, Matrix
FWD, UP, RT = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0))
CODE = r'''
def footyaw(side):
    sx = 1 if side == "Left" else -1; A, Bl = pos[side + "Foot"], pos[side + "ToeBase"]
    return Quaternion((0, 0, 1), math.radians(sx * 7 - math.degrees(math.atan2(Bl.x - A.x, -(Bl.y - A.y)))))
rot = lambda ax, deg: Quaternion(ax, math.radians(deg))
PITCH = Vector((1, 0, 0))                                                     # + turns the front (-Y) side down

def noise(seed, t):                                                           # slow, never repeating, about -1..1
    return .5 * math.sin(t * .61 + seed * 1.7) + .32 * math.sin(t * 1.13 + seed * 4.1) + .18 * math.sin(t * 2.37 + seed * 2.9)
ez = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(min(1., max(0., x)))
seg = lambda f, a, b: ez((f - a) / (b - a))
def curve(keys):                                                              # smooth closed curve through (phase, value)
    ph = np.array([k[0] for k in keys]); v = np.array([k[1] for k in keys], float); n = len(ph)
    P = np.concatenate([ph - 1, ph, ph + 1]); V = np.tile(v, 3)
    d = np.diff(V) / np.diff(P); m = np.zeros(len(P))
    for i in range(1, len(P) - 1):                                            # monotone slopes: no overshoot
        if d[i - 1] * d[i] > 0: m[i] = 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    def f(x):
        x %= 1; i = int(np.searchsorted(P, x, "right") - 1); h = P[i + 1] - P[i]; t = (x - P[i]) / h
        return ((1 + 2 * t) * (1 - t) ** 2 * V[i] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * V[i + 1] + t * t * (t - 1) * h * m[i + 1])
    return f

HS, FF, HO, TO = 0.0, .09, .36, .62                                           # heel strike, foot flat, heel off, toe off
footpitch = curve([(0, 19), (.05, 8), (FF, 0), (.22, 0), (HO, 0), (.50, -22), (TO, -58), (.72, -46), (.84, -8), (.93, 15)])   # + toes up
swing = curve([(0, -23), (.12, -17), (.30, 0), (.50, 21), (.62, 17), (.80, -6), (.92, -21)])        # arm of the same side: back at own heel strike
elbow = curve([(0, 14), (.25, 18), (.50, 38), (.66, 32), (.85, 17)])

def foot(side, f):
    """ankle position, foot pitch and toe pitch at time f (frames), in armature space without travel removed"""
    off = 0 if side == "Left" else .5
    p = f / CYC + off; k = math.floor(p); ph = p - k
    A, Bl = pos[side + "Foot"], pos[side + "ToeBase"]; sx = 1 if A.x > 0 else -1
    az = A.z - sole; yq = footyaw(side)                                       # pivots relative to the ankle
    ball = yq @ (Bl - A); heel = yq @ Vector((0, HEELY - A.y, -az)); tip = yq @ Vector((Bl.x - A.x, TIPY - A.y, -az)); under = yq @ Vector((Bl.x - A.x, Bl.y - A.y, -az))
    base = lambda n: Vector((sx * STEP_WIDTH + .010 * noise(3 + sx, n * 2.3), START_Y - ((n - off) * STRIDE) - STRIDE * .265 + .016 * noise(8 + sx, n * 1.9), ground + az))            # flat ankle place of step n
    def planted(ph, n):
        a = footpitch(ph); q = rot(PITCH, -a); piv = heel if ph < FF else ball
        return base(n) + piv - q @ piv, a
    if ph <= TO:
        P, a = planted(ph, k); toe = 0 if ph > HO else a
        return P, a, toe * 1.0, True
    t = (ph - TO) / (1 - TO); a = footpitch(ph)
    P0, _ = planted(TO, k); P1, _ = planted(0, k + 1); e = 1e-3
    v0 = (planted(TO, k)[0] - planted(TO - e, k)[0]) / e * (1 - TO); v1 = (planted(e, k + 1)[0] - P1) / e * (1 - TO)
    h = lambda t: P0 * ((1 + 2 * t) * (1 - t) ** 2) + v0 * (t * (1 - t) ** 2) + P1 * (t * t * (3 - 2 * t)) + v1 * (t * t * (t - 1))
    s = min(1, t / .45); toe = a * (s * s * (3 - 2 * s)); R, T = rot(PITCH, -a), rot(PITCH, -toe)
    P = h(t); flat = max(0., -min((R @ heel).z, (R @ under).z, (R @ ball + T @ (tip - ball)).z, (R @ ball + T @ (under - ball)).z) - (P.z - ground))
    P.z += flat + .012 * math.sin(math.pi * t) ** 2 * (1 if flat > 0 else 0)   # the shoe never goes through the floor
    return P, a, toe, False

def frame3(d, side):                                                          # rotation matrix from direction + side vector
    d = d.normalized(); s = (side - d * side.dot(d)).normalized(); return Matrix((d, s, d.cross(s))).transposed()
def turn(d0, s0, d1, s1): return (frame3(d1, s1) @ frame3(d0, s0).transposed()).to_quaternion()

rep = {"stretch": 0.}; LOW = HIPS_LOW
def pose(f):
    p = f / CYC; w = 2 * math.pi; D = {}
    travel = START_Y - p * STRIDE + .012 * math.sin(2 * w * p + .6)
    low = LOW - .017 * math.cos(2 * w * (p - .07))                          # lowest just after heel strike, highest over the standing leg
    lat = .020 * math.sin(w * (p - .04))                                      # weight over the standing foot (left stands 0-.62)
    yaw = -5.5 * math.cos(w * p); drop = 3.6 * math.sin(w * (p + .02)); tilt = 4 + 1.2 * math.cos(2 * w * p)
    H = Vector((lat, travel, pos["Hips"].z + low))
    D["Hips"] = rot(UP, yaw) @ rot(FWD, -drop) @ rot(PITCH, tilt)
    chest_yaw = 5.0 * math.cos(w * (p - .03)); chest_yaw *= 1 + .14 * noise(11, p * 1.3); chest_roll = -1.4 * math.sin(w * p) + .5 * noise(12, p)
    chest = rot(UP, chest_yaw) @ rot(FWD, -chest_roll) @ rot(PITCH, 2.6 + .8 * math.cos(2 * w * p + .8))
    for b, t in (("Spine", .3), ("Spine1", .65), ("Spine2", 1.)): D[b] = D["Hips"].slerp(chest, t)
    head = rot(UP, 1.2 * math.cos(w * (p - .08)) + 2.2 * noise(1, p * 2.2) + LOOK(f)[0]) @ rot(FWD, 1.4 * noise(5, p * 1.7)) @ rot(PITCH, .5 + 1.0 * noise(6, p * 2.1) + LOOK(f)[1] + .9 * math.cos(2 * w * (p - .12)))
    D["Neck"] = chest.slerp(head, .5); D["Head"] = head
    root = pos["Hips"]
    for side in ("Left", "Right"):
        off = 0 if side == "Left" else .5; sx = 1 if side == "Left" else -1; ph = (p + off) % 1
        # leg from the foot
        A, a, toe, _ = foot(side, f); U, K, F = side + "UpLeg", side + "Leg", side + "Foot"
        hip = H + D["Hips"] @ (pos[U] - root); l1, l2 = (pos[K] - pos[U]).length, (pos[F] - pos[K]).length
        v = A - hip; d = v.length; mx = (l1 + l2) * .9985
        if d > mx: rep["stretch"], rep["at"] = max((rep["stretch"], rep.get("at", 0)), (d - mx, round(ph, 2))); d = mx
        u = v.normalized(); out_ = Vector((sx * .10, -1, 0)); pole = (out_ - u * out_.dot(u)).normalized()
        ca = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d); sa = math.sqrt(max(0, 1 - ca * ca))
        knee = hip + u * (l1 * ca) + pole * (l1 * sa); ank = hip + u * d
        s0 = Vector((-1, 0, 0)); s1 = Vector((-1, -sx * .10, 0)).normalized()
        D[U] = turn(pos[K] - pos[U], s0, knee - hip, s1); D[K] = turn(pos[F] - pos[K], s0, ank - knee, s1)
        yawf = footyaw(side); D[F] = rot(PITCH, -a) @ yawf; D[side + "ToeBase"] = rot(PITCH, -toe) @ yawf
        # arm: hangs down and swings against the leg; the hand follows a little later
        S, UA, FA, HN = side + "Shoulder", side + "Arm", side + "ForeArm", side + "Hand"
        sw = ARM_SWING * swing(ph) * (1 + .13 * noise(20 + sx, p * 1.4)) * (1.04 if sx < 0 else .88); el = elbow(ph) * (.95 if sx > 0 else 1.05) + 3 * noise(24 + sx, p * 1.6); D[S] = chest @ rot(UP, -sx * sw * .10) @ rot(Vector((0, 1, 0)), sx * 5)
        down = Vector((sx * math.sin(math.radians(ARM_OUT)), 0, -math.cos(math.radians(ARM_OUT))))
        dn = lambda extra: rot(UP, chest_yaw * .6) @ rot(PITCH, -extra) @ down
        r_u, r_f = pos[FA] - pos[UA], pos[HN] - pos[FA]; hinge0 = r_u.cross(FWD); hinge1 = down.cross(FWD)
        D[UA] = turn(r_u, hinge0, dn(sw), rot(UP, chest_yaw * .6) @ hinge1)
        inw = rot(UP, sx * ARM_IN)                                                 # forearms point slightly inwards
        D[FA] = turn(r_f, r_f.cross(FWD), inw @ dn(sw + el), inw @ hinge1)
        D[HN] = D[FA].slerp(turn(r_f, r_f.cross(FWD), inw @ dn(sw + el - 5 - 4 * math.sin(w * (ph - .15))), inw @ hinge1), .8)
        across = pos[side + "HandIndex1"] - pos[side + "HandPinky1"]
        fd = pos[side + "HandMiddle2"] - pos[side + "HandMiddle1"]; pn = across.cross(fd).normalized()
        if pn.dot(Vector((-sx * .7, 0, -.7))) < 0: pn = -pn
        ax_ = (D[FA] @ r_f).normalized(); have = D[HN] @ pn; want = Vector((-sx, .30, 0))     # palm looks at the thigh, a little back
        have = (have - ax_ * have.dot(ax_)).normalized(); want = (want - ax_ * want.dot(ax_)).normalized()
        tw = math.atan2(have.cross(want).dot(ax_), have.dot(want))
        D[FA] = Quaternion(ax_, tw * .55) @ D[FA]; D[HN] = Quaternion(ax_, tw) @ D[HN]
        for fi, c in (("Index", 13), ("Middle", 18), ("Ring", 22), ("Pinky", 25), ("Thumb", 7)):
            q = D[HN]; ax = across.normalized()
            if fi != "Thumb":                                                 # fingers rest side by side, not spread
                own = pos[f"{side}Hand{fi}2"] - pos[f"{side}Hand{fi}1"]; q = q @ Quaternion().slerp(own.rotation_difference(fd), .8)
            else:
                own = pos[f"{side}HandThumb3"] - pos[f"{side}HandThumb1"]; q = q @ Quaternion().slerp(own.rotation_difference(fd), .30)
            if (Quaternion(ax, .3) @ fd - fd).dot(Vector((-sx * .7, 0, -.7))) < 0: ax = -ax
            for j, m in ((1, 1.), (2, 1.45), (3, .9)):
                q = q @ Quaternion(ax, math.radians(c * m)); D[f"{side}Hand{fi}{j}"] = q
    return H, D

'''
class Walk:
    def __init__(s, joints, parents, sole=0., heel_y=.06, tip_y=-.17, stride=None, cycle=33, arm_out=12, arm_in=6, arm_swing=.9, hips_low=-.045, step_width=.05, look=lambda f: (0., 0.)):
        """cycle = pictures for two steps; arm_out = degrees the arms hang away from the body (a wide coat needs 15); look(f) = turn and nod of the head in degrees"""
        pos = {k: Vector(v) for k, v in joints.items()}; leg = (pos["LeftUpLeg"] - pos["LeftLeg"]).length + (pos["LeftLeg"] - pos["LeftFoot"]).length; s.stride = stride or 1.47 * leg; s.cycle = cycle; s.order = list(joints); s.par = parents
        s.n = dict(math=math, np=np, Vector=Vector, Quaternion=Quaternion, Matrix=Matrix, FWD=FWD, UP=UP, RT=RT, pos=pos, par=parents, ground=sole, sole=sole, HEELY=heel_y, TIPY=tip_y, CYC=cycle, STRIDE=s.stride, START_Y=0., ARM_OUT=arm_out, ARM_IN=arm_in, ARM_SWING=arm_swing, HIPS_LOW=hips_low, STEP_WIDTH=step_width, LOOK=look); exec(compile(CODE, "gait", "exec"), s.n); s.rep = s.n["rep"]
    def pose(s, f): return s.n["pose"](f)
    def space(s, f):
        H, D = s.pose(f); P, Q = {}, {}; p0 = s.n["pos"]
        for k in s.order: q = s.par[k]; Q[k] = D.get(k, Q[q] if q else Quaternion()); P[k] = H.copy() if not q else P[q] + Q[q] @ (p0[k] - p0[q])
        return P, Q
    def check(s, frames):
        """slip of the standing foot (metres), largest change of speed of a joint (degrees a picture), missing length of a leg (metres)"""
        g = s.n; L, J, slip = {}, [], 0.
        for f in range(frames):
            P, Q = s.space(f); J.append(Q)
            for sd in ("Left", "Right"):
                p = f / s.cycle + (0 if sd == "Left" else .5)
                if g["FF"] < p % 1 < g["TO"] - .02: slip = max(slip, (P[sd + "ToeBase"] - L.setdefault((sd, int(p)), P[sd + "ToeBase"])).length)
        a = lambda x, y: math.degrees(2 * math.acos(min(1, abs(x.dot(y))))); jump = max(abs(a(J[i][k], J[i + 1][k]) - a(J[i - 1][k], J[i][k])) for i in range(1, frames - 1) for k in s.order); return slip, jump, s.rep["stretch"]
