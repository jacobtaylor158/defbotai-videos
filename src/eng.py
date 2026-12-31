import numpy as np,json,gzip,struct,pickle
from math import *
P=pickle.load(open(__file__.replace('eng.py','sets.pkl'),'rb'))
def T(x=0,y=0,z=0): M=np.eye(4);M[:3,3]=x,y,z;return M
def RX(a): c,s=cos(a),sin(a);M=np.eye(4);M[1:3,1:3]=[[c,-s],[s,c]];return M
def RY(a): c,s=cos(a),sin(a);M=np.eye(4);M[0,0]=c;M[0,2]=s;M[2,0]=-s;M[2,2]=c;return M
def RZ(a): c,s=cos(a),sin(a);M=np.eye(4);M[:2,:2]=[[c,-s],[s,c]];return M
def SC(s): return np.diag([s,s,s,1.])
def col(h): return [(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)]
def cl(x,a=0,b=1): return max(a,min(b,x))
def ez(t,a,b): u=cl((t-a)/(b-a)) if b>a else float(t>=a);return u*u*(3-2*u)
def pop(t,a,d=.28):
    u=(t-a)/d
    if u<=0:return 0
    if u>=1:return 1
    c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2
def lerp(a,b,u): return a+(b-a)*u
class S:
    def __init__(s): s.k=[[],[],[]];s.raw=[[],[],[]];s.tx=[];s.st=[np.eye(4)]
    def push(s,*M):
        A=s.st[-1]
        for m in M:A=A@m
        s.st.append(A);return s
    def __enter__(s):return s
    def __exit__(s,*a):s.st.pop()
    def add(s,k,p,h,w,c,R=None,em=0):
        M=s.st[-1]@T(*p)
        if R is not None:M=M@R
        n=np.linalg.norm(M[:3,0])
        if n<1e-3:return
        M=M.copy();M[:3,:3]/=n
        s.k[k].append(list(M.T.ravel())+[h[0]*n,h[1]*n,h[2]*n,w*(n if k==0 else 1)]+col(c)+[em])
    def box(s,p,h,c,w=.03,R=None,em=0): s.add(0,p,h,w,c,R,em)
    def ball(s,p,r,c,R=None,em=0): s.add(0,p,(r,r,r),r,c,R,em)
    def cyl(s,p,h,c,w=1,R=None,em=0): s.add(1,p,h,w,c,R,em)
    def pri(s,p,h,c,R=None,em=0): s.add(2,p,h,.02,c,R,em)
    def text(s,t,p,size,c,R=None,em=0,al='CENTER'):
        M=s.st[-1]@T(*p)
        if R is not None:M=M@R
        if np.linalg.norm(M[:3,0])<1e-3:return
        s.tx.append(dict(t=t,m=M.round(5).tolist(),s=size,c=col(c),e=em,a=al))
    def set(s,name,M=None,recolor=None):
        a,k=P[name]
        for j in range(3):
            q=a[k==j].copy()
            if not len(q):continue
            if recolor:
                for h0,h1 in recolor.items(): 
                    m=np.abs(q[:,20:23]-np.array(col(h0))).max(1)<.02;q[m,20:23]=col(h1)
            A=s.st[-1]@(M if M is not None else np.eye(4))
            q[:,:16]=np.einsum('ij,njk->nik',A,q[:,:16].reshape(-1,4,4).transpose(0,2,1)).transpose(0,2,1).reshape(-1,16)
            s.raw[j].append(q)
    def out(s):
        n=[];b=[]
        for j in range(3):
            q=[r for r in s.raw[j]]+([np.array(s.k[j],np.float32)] if s.k[j] else [])
            q=np.concatenate(q).astype(np.float32) if q else np.zeros((0,24),np.float32);n.append(len(q));b.append(q.tobytes())
        return n,b''.join(b),s.tx
def aim(d):
    # rotation taking -y to d, keeping it stable
    d=np.array(d,float);d/=np.linalg.norm(d);y=-d;z=np.array([0,0,1.]);x=np.cross(y,z)
    if np.linalg.norm(x)<.05:x=np.array([1.,0,0])
    x/=np.linalg.norm(x);z=np.cross(x,y);M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=z;return M
def mouth(s,m,t=0):
    d='6b2a2a'
    if m=='talk':m='open' if (sin(t*23)+sin(t*37+1))>-.3 else 'flat'
    if m=='open': s.box((0,-.35,.44),(.12,.085,.025),d,.025);s.box((0,-.41,.45),(.07,.025,.025),'e8776b',.02)
    elif m=='flat': s.box((0,-.33,.435),(.12,.025,.025),d,.025)
    elif m=='smile':
        s.box((0,-.35,.435),(.12,.03,.025),d,.025)
        for q in(-1,1):s.box((q*.13,-.31,.435),(.035,.035,.025),d,.025)
    elif m=='sad':
        s.box((0,-.31,.435),(.12,.03,.025),d,.025)
        for q in(-1,1):s.box((q*.13,-.35,.435),(.035,.035,.025),d,.025)
    elif m=='o': s.box((0,-.35,.44),(.07,.08,.025),d,.05)
def human(s,x=0,y=0,z=0,yaw=0,sc=1,kind='dad',shirt=None,m='flat',brow=0,look=(0,0),blink=False,head=(0,0,0),L=None,R=None,sit=False,t=0,lean=0,tie=True,eye=1.,stub=False):
    """L/R: hand targets in body space (x<0 is L, on the viewer's left when facing camera); None hangs."""
    K=dict(dad=('f2b98c','ffffff','3a3f55','8c8278'),kid=('d9a066','f2c32e','2f7d6b','2a2028'),mail=('c98f63','6fa8dc','2f4a73','3a2a22'),bun=('f2b98c','5a6474','4b4468','a8552e'),girl=('8a5a3c','d85a8a','3a4f8a','2a1c18'),blue=('f2c9a4','3f8fd0','4a4a5a','d8b04a'))[kind]
    skin,sh,pt,hr=K;sh=shirt or sh;br=.012*sin(t*2.2+x*3)
    with s.push(T(x,y,z),RY(yaw),SC(sc)):
        for q in(-1,1):
            if sit:
                s.box((q*.19,.75,.28),(.15,.16,.35),pt,.1);s.box((q*.19,.42,.5),(.145,.34,.15),pt,.1);s.box((q*.19,.09,.56),(.165,.09,.23),'2b2b33',.08)
            else:
                s.box((q*.19,.42,0),(.15,.35,.16),pt,.1);s.box((q*.19,.09,.06),(.165,.09,.23),'2b2b33',.08)
        with s.push(T(0,.7,0),RX(lean),T(0,-.7,0)):
            s.box((0,1.06+br*.5,0),(.43,.41,.26),sh,.18)
            if tie and kind in('dad','bun'):s.box((0,1.13,.26),(.065,.21,.025),'c8402f',.025)
            for q,tg in((-1,L),(1,R)):
                a=np.array([q*.47,1.33+br,0.]);h=a+np.array([q*.07,-.63,0.05]) if tg is None else np.array(tg,float)
                d=h-a;l=max(.35,min(.92,np.linalg.norm(d)));A=T(*a)@aim(d);k=l/.64
                with s.push(A):
                    s.box((0,-.25*k,0),(.12,.31*k,.13),sh,.11);s.box((0,-l,0),(.15,.15,.15),skin,.15)
            with s.push(T(0,1.53+br,0),RY(head[1]),RX(head[0]),RZ(head[2]),T(0,.45,0)):
                s.box((0,0,0),(.51,.45,.43),skin,.26)
                for q in(-1,1):
                    if blink: s.box((q*.22,.0,.43),(.1,.018,.03),'3a2a2a',.015)
                    else:
                        s.box((q*.22,.02,.42),(.1,.16*eye,.05),'ffffff',.05);s.box((q*.22+look[0]*.045,.02+look[1]*.07,.46),(.05,min(.07,.13*eye),.03),'20202a',.03)
                    s.box((q*.22,.27,.44),(.13,.03,.03),hr,.03,RZ(-q*brow))
                    s.box((q*.52,-.02,0),(.06,.11,.1),skin,.05)
                s.ball((0,-.12,.46),.075,'e08e72');mouth(s,m,t)
                if kind=='dad':
                    s.box((0,-.22,.46),(.21,.05,.04),hr,.04);s.box((0,.04,-.42),(.52,.18,.07),hr,.06)
                    for q in(-1,1):s.box((q*.5,.04,-.16),(.07,.18,.25),hr,.06)
                    if stub:
                        for q in range(-3,4):s.box((q*.1,-.42,.41),(.02,.03,.02),'8c8278',.01)
                elif kind in('kid','blue'):
                    s.box((0,.4,-.04),(.54,.13,.45),hr,.12);s.box((0,.12,-.4),(.53,.34,.1),hr,.1)
                    if kind=='kid':
                        for i in range(5):
                            for j in range(2):s.cyl((-.38+i*.19,.6,-.2+j*.28),(.1,.14,.1),hr,.1,RZ(.22-.11*i))
                    else: s.box((.1,.5,.2),(.38,.1,.24),hr,.1,RZ(-.15))
                elif kind in('bun','girl'):
                    s.box((0,.4,-.06),(.55,.15,.47),hr,.14);s.box((0,.04,-.4),(.55,.4,.11),hr,.1)
                    if kind=='bun':s.ball((0,.66,-.18),.26,hr)
                    else:
                        for q in(-1,1):s.ball((q*.62,.32,-.15),.22,hr);s.ball((q*.55,.32,-.15),.08,'f2c14e')
                elif kind=='mail':
                    s.box((0,.42,-.03),(.54,.12,.46),hr,.12);s.box((0,.14,-.4),(.54,.3,.12),hr,.1);s.box((0,.52,0),(.57,.07,.49),'ffffff',.05);s.box((0,.48,.52),(.36,.03,.16),'2f4a73',.03)
O='c98a4b';OD='8a5a2e'
def gary(s,x=0,y=0,z=0,yaw=0,sc=1,head=(0,0,0),stand=False,lid=.0,blink=False,brow=0,wag=0,paw=(0,0),badge=True,tongue=True,hat=None,t=0,look=(0,0)):
    br=.01*sin(t*2.5)
    with s.push(T(x,y,z),RY(yaw),SC(sc)):
        if stand:
            B=T(0,.52,-.32);s.box((0,.52,-.32),(.25,.21,.475),O,.2)
            for q in(-1,1):s.box((q*.15,.21,-.62),(.08,.21,.09),O,.07)
        else:
            B=T(0,.456,-.32)@RX(-.42);s.push(B);s.box((0,0,0),(.25,.23,.475),O,.2);s.st.pop()
            for q in(-1,1):s.box((q*.2,.1,-.36),(.08,.1,.24),O,.08)
        for i,q in enumerate((-1,1)):
            with s.push(T(q*.15,.42,.03),RX(-paw[i])):s.box((0,-.21,0),(.08,.21,.09),O,.07)
        with s.push(T(0,.62 if stand else .45,-.74),RZ(.55*sin(wag)),RX(-.35)):s.box((0,.17,0),(.06,.22,.06),OD,.06)
        with s.push(T(0,.756,-.05),RX(-.42)):
            s.box((0,0,0),(.25,.05,.2),'d8412f',.05);s.box((0,-.03,.17),(.065,.05,.04),'2f5fa8',.03);s.box((0,-.24,.16),(.075,.17,.03),'2f5fa8',.03)
            if badge:s.box((.15,-.2,.185),(.012,.12,.012),'d8412f',.01);s.box((.15,-.35,.2),(.085,.11,.02),'ffffff',.02);s.box((.15,-.32,.215),(.05,.045,.012),O,.01)
        with s.push(T(0,.97+br,.075),RY(head[1]),RX(head[0]),RZ(head[2])):
            s.box((0,0,0),(.26,.24,.23),O,.18);s.box((0,-.09,.28),(.14,.11,.12),'f0d2a8',.09);s.ball((0,-.01,.41),.07,'2a2230')
            for q in(-1,1):
                s.box((q*.29,.03,-.06),(.06,.2,.12),OD,.06,RZ(q*.08*(1+sin(wag*.5))))
                if blink:s.box((q*.13,.085,.225),(.06,.012,.02),'20202a',.01)
                else:
                    s.ball((q*.13+look[0]*.02,.09+look[1]*.02,.21),.055,'20202a')
                    s.ball((q*.13+.02+look[0]*.02,.112,.256),.014,'ffffff',em=.8)
                    if lid:s.box((q*.13,.15-.055*lid,.222),(.066,.05*lid,.05),'b87a3d',.02)
                s.box((q*.13,.225,.225),(.07,.02,.022),OD,.02,RZ(-q*brow))
                for yy in(0,.17):s.box((q*.137,yy,.285),(.11,.018,.02),'20202a',.01)
                for xx in(.037,.237):s.box((q*xx,.085,.285),(.015,.1,.02),'20202a',.01)
            s.box((0,.1,.285),(.04,.015,.02),'20202a',.01)
            if tongue:s.box((.04,-.21,.35),(.05,.06,.03),'e8776b',.02)
            if hat=='bowler':s.cyl((0,.235,-.01),(.34,.02,.34),'3a2e2a');s.cyl((0,.36,-.01),(.21,.12,.21),'3a2e2a',.85);s.cyl((0,.28,-.01),(.215,.03,.215),'d8412f')
            if hat=='cap':
                s.box((0,.27,-.02),(.24,.09,.22),'2f4a73',.08);s.box((0,.22,.24),(.18,.02,.12),'20202a',.02);s.box((0,.29,.2),(.05,.04,.012),'f2c14e',.01)
def goose(s,x=0,y=0,z=0,yaw=0,sc=1,head=(0,0,0),beak=0,brow=0,t=0,legs=True,neck=0,look=0):
    with s.push(T(x,y-.62,z),RY(yaw),SC(sc)):
        if legs:
            for q in(-1,1):s.box((q*.17,.655,0),(.12,.035,.17),'f28a3d',.03);s.cyl((q*.17,.86,-.05),(.05,.2,.05),'f28a3d')
        s.box((0,1.42,-.14),(.42,.42,.62),'2a2e3d',.42);s.box((0,1.6,-.71),(.22,.16,.3),'ffffff',.16)
        for q in(-1,1):s.box((q*.44,1.45,-.13),(.1,.24,.44),'363b4e',.1,RZ(q*.25))
        s.box((0,1.48,.43),(.17,.25,.06),'ffffff',.05);s.box((0,1.46,.5),(.05,.18,.025),'d8412f',.025)
        s.cyl((0,2.09+neck/2,.31),(.15,.475+neck/2,.15),'ffffff',.8)
        with s.push(T(0,2.65+neck,.32),RY(head[1]),RX(head[0]+.1),RZ(head[2])):
            s.box((0,0,0),(.24,.23,.27),'ffffff',.23)
            with s.push(T(0,.02,.22),RX(-beak*.35)):s.box((0,0,.12),(.1,.045,.16),'f28a3d',.04)
            with s.push(T(0,-.05,.2),RX(beak*.6)):s.box((0,0,.12),(.085,.03,.13),'e07525',.03)
            for q in(-1,1):
                s.ball((q*.17,.07,.13),.072,'15161e');s.ball((q*.195,.105,.17),.022,'ffffff',em=.8)
                if brow:s.box((q*.15,.17,.17),(.08,.02,.03),'3a3f55',.02,RZ(-q*brow)@RY(q*.4))
def car(s,x,z,c='d8412f',yaw=0,sc=1,top=True,y=0):
    with s.push(T(x,y,z),RY(yaw),SC(sc)):
        s.set('car',None,{'d8412f':c})
        if top:
            s.box((0,1.45,-.45),(.95,.42,1.05),c,.18);s.box((0,1.47,.58),(.82,.28,.04),'8fc4dd',.04)
            for q in(-1,1):s.box((q*.95,1.47,-.45),(.02,.26,.85),'7fb4d0',.02)
def paw(s,sc=1,c='f4f0e4',n=5,z=0,d=.02):
    pts=[(0,-.12,.2),(-.27,.12,.09),(-.1,.26,.1),(.1,.26,.1),(.27,.12,.09)]
    for i,(a,b,r) in enumerate(pts):
        if i<n:s.cyl((a*sc,b*sc,z),(r*sc,d,r*sc),c,1,RX(pi/2))
def octo(s,R,face='STOP',th=.03):
    a=R*cos(pi/8);h=R*sin(pi/8)
    for k in range(4):
        s.box((0,0,k*.0015),(a,h,th),'ffffff',.004,RZ(k*pi/4));s.box((0,0,.014+k*.002),(a*.92,h*.92,th),'d3222a',.004,RZ(k*pi/4))
    s.text(face,(0,0,th+.032),R*.62,'ffffff')
def bone(s,p,sc=1,R=None):
    with s.push(T(*p),R if R is not None else np.eye(4),SC(sc)):
        s.box((0,0,0),(.2,.05,.05),'f4ead2',.05)
        for q in(-1,1):
            for r in(-1,1):s.ball((q*.2,r*.06,0),.075,'f4ead2')
SKY=[[0.0242,0.2158,0.68],[0.5295,0.7742,0.8913]]
OUT=dict(sky=SKY,amb=1,sun=[.55,.9,.6],fog=[45,150],suc=[1.45,1.27,1.02],hz=[.35,1],roll=0)
IN=dict(OUT,amb=1.15,sun=[.4,.9,.9])
NIGHT=dict(sky=[[.006,.012,.05],[.03,.05,.14]],amb=.75,sun=[-.45,.9,.7],fog=[45,150],suc=[.55,.68,1.1],hz=[.3,1],roll=0)
def cam(e,t,fov=42,L=OUT): return dict(L,e=[float(v) for v in e],t=[float(v) for v in t],fov=fov)
def write(name,frames):
    H=[];B=[];o=0
    for i,(t,sh,s,c) in enumerate(frames):
        n,b,tx=s.out();H.append(dict(t=t,n=n,o=o,shot=sh,cam=c,tx=tx));B.append(b);o+=len(b)
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4)
    gzip.open(name,'wb',compresslevel=6).write(struct.pack('<I',len(h))+h+b''.join(B))
