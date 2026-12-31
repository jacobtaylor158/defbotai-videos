from eng import *
import sys
def words(n): return json.load(open(n+'.json'))
WALL='f3e6c8';WOOD='a8703c';WOOD2='8a5a30'
# ---------- sets
def classroom(s,board=True,front=True):
    s.box((0,-.1,0),(12,.1,12),'c99a63',.01)
    s.box((0,3.5,-2.6),(9,3.6,.1),'bcd8c8',.01);s.box((0,.16,-2.46),(9,.16,.05),'f4f0e4',.02)
    if board:
        s.box((0,2.55,-2.42),(2.75,1.35,.05),WOOD,.03);s.box((0,2.55,-2.38),(2.6,1.2,.05),'2f5d4a',.01);s.box((0,1.2,-2.3),(2.6,.05,.12),WOOD,.02)
        s.box((.9,1.28,-2.28),(.12,.03,.03),'ffffff',.02);s.box((1.3,1.29,-2.28),(.16,.05,.06),'5b6a8a',.02)
    # window
def backroom(s):
    s.box((0,-.1,0),(12,.1,14),'c99a63',.01)
    s.box((0,3.5,-5.4),(9,3.6,.1),'f0d9b0',.01);s.box((0,.16,-5.26),(9,.16,.05),'f4f0e4',.02)
    for i,(x,c) in enumerate(((-2.2,'e8776b'),(-.75,'f2c14e'),(.75,'6fb8d8'),(2.2,'7cc26b'))):
        s.box((x,3.75,-5.27),(.55,.68,.02),'ffffff',.02)
        with s.push(T(x,3.75,-5.24)):paw(s,1.15,c)
def desk(s,x,z,sc=1,c='d9a864'):
    with s.push(T(x,0,z),SC(sc)):
        s.box((0,1.02,0),(.72,.06,.42),c,.05)
        for q in(-1,1):
            for r in(-1,1):s.box((q*.62,.48,r*.33),(.045,.48,.045),'7d8796',.02)
def bigdesk(s,z=0,w=1.7):
    s.box((0,.5,z),(w,.5,.55),WOOD,.04);s.box((0,1.04,z),(w+.12,.07,.65),'b98048',.05);s.box((0,.5,z+.56),(w-.2,.34,.02),WOOD2,.02)
def chair(s,x,z,sc=1):
    with s.push(T(x,0,z),SC(sc)):
        s.box((0,.52,0),(.42,.05,.4),'4f7fc0',.04)
        for q in(-1,1):
            for r in(-1,1):s.box((q*.34,.25,r*.32),(.04,.25,.04),'7d8796',.02)
def paper(s,M,w,h,lines=0):
    pass
# ---------- substitute teacher
def teacher():
    W=words('teacher')['words'];b=lambda i:W[i][1]
    D=words('teacher')['dur']+1.7
    cut=[0,b(7)-.12,b(19)-.12,b(24)-.12,b(33)-.12,b(47)-.12,b(55)-.12,b(59)-.12,D]
    def sh0(s,t,u):
        classroom(s);s.text('TODAY:  SUBSTITUTE',(0,3.3,-2.31),.28,'f4f0e4')
        bigdesk(s,-.2);p=pop(t,b(6)-.25)
        s.ball((1.25,1.27,-.1),.16,'d8412f');s.box((1.25,1.45,-.1),(.015,.05,.015),'5a3a22',.01)
        for i in range(3):s.box((-1.2+.03*i,1.15+.09*i,-.15),(.34,.045,.25),('3e6c8c','e8b84a','b8503c')[i],.02,RY(.12*i-.1))
        gary(s,0,1.11,.0,0,1.15,head=(0,.1*sin(t*1.7),.0),wag=t*9,t=t,lid=.35,brow=.0)
        k=ez(t,0,3.3);return cam((lerp(.35,0,k),2.35,lerp(4.3,6.3,k)),(0,lerp(2.1,2.0,k),-.3),42,IN)
    def sh1(s,t,u):
        classroom(s);n=int(cl((t-b(8))/.75)*5.99)
        s.text('MR.',(-1.05,2.75,-2.31),.95,'f4f0e4')
        with s.push(T(.85,2.72,-2.31)):paw(s,1.75,n=n)
        sw=sin(t*16)*.12*(t<b(14))
        s.box((.75,.3,-1.45),(.5,.3,.42),WOOD,.04)
        gary(s,.75,.6,-1.35,pi-.55 if t<b(14)-.05 else lerp(pi-.55,.0,ez(t,b(14)-.05,b(14)+.3)),1.05,head=(-.25*(t<b(14)),0,sw*.4),paw=(0,(2.3+sw) if t<b(14) else lerp(2.3,0,ez(t,b(14),b(14)+.25))),t=t,wag=t*10,lid=.35)
        k=ez(t,cut[1],cut[2]);return cam((-.1,2.0,lerp(5.0,4.3,k)),(0,2.05,-2),42,IN)
    def kid(s,x,z,kind,yaw,t,down,sc,mm):
        desk(s,x,z+.62,.82);chair(s,x,z,.85);y=0
        hop=.12*sin(pi*cl((t-down)/.25)) if t>down else 0
        if t<down:human(s,x,0,z-.12,yaw,sc,kind,t=t,m='flat',look=(0,.3))
        else:human(s,x,-.13+hop*.5,z-.1,yaw,sc,kind,t=t,m=mm,sit=True,L=(-.3,1.12,.52),R=(.3,1.12,.52),look=(0,.2),brow=.2)
    def sh2(s,t,u):
        backroom(s);d=b(23)
        kid(s,-1.3,-1.0,'girl',.12,t,d,.76,'smile');kid(s,0.05,-1.35,'kid',0,t,d+.03,.76,'flat');kid(s,1.38,-1.0,'blue',-.12,t,d+.06,.76,'o')
        k=ez(t,cut[2],cut[3]);return cam((.15-.3*k,2.15,5.2-.35*k),(0,1.5,-1),42,IN)
    def dadseat(s,t,m,brow,**kw):
        chair(s,0,-.1,.85);desk(s,0,.72,.72)
        human(s,0,-.13,-.12,0,.98,'dad',t=t,m=m,brow=brow,sit=True,L=(-.3,1.08,.66),R=(.3,1.08,.66),**kw)
    def sh3(s,t,u):
        backroom(s);dadseat(s,t,'smile' if t>b(30) else 'flat',.06,look=(0.4*sin(t*1.6),.1),head=(0,.12*sin(t*1.6),0))
        human(s,-1.75,-.13,-1.2,.45,.74,'kid',t=t,sit=True,look=(.9,.1),L=(-.3,1.1,.5),R=(.3,1.1,.5));chair(s,-1.75,-1.1,.8);
        human(s,1.8,-.13,-1.2,-.45,.74,'girl',t=t,sit=True,look=(-.9,.1),L=(-.3,1.1,.5),R=(.3,1.1,.5));chair(s,1.8,-1.1,.8)
        k=ez(t,cut[3],cut[4]);return cam((0,2.0,lerp(4.7,5.7,k)),(0,1.55,-.2),42,IN)
    def sheet(s,t,ans=None,grade=None,ta=0,tg=0):
        # upright test sheet on an easel-like clipboard
        s.box((0,1.75,0),(1.42,1.72,.04),'b98048',.03);s.box((0,1.72,.05),(1.3,1.6,.012),'fbfaf4',.01);s.box((0,3.42,.07),(.4,.1,.06),'9aa4b2',.03)
        s.text('TEST',(0,2.95,.075),.46,'2a2f45')
        s.box((0,2.62,.066),(1.1,.012,.004),'c9d2dc',.002)
        if t>b(43)-.25:s.text("1. WHO'S A",(-1.1,2.3,.075),.3,'2a2f45',al='LEFT');s.text('GOOD BOY?',(-1.1,1.95,.075),.3,'2a2f45',al='LEFT')
        s.box((0,.98,.066),(1.05,.014,.004),'2a2f45',.002)
        if ans and t>ta:
            n=int(cl((t-ta)/.35)*len(ans)+.99);s.text(ans[:n],(-.98,1.22,.075),.5,'2f62c8',al='LEFT')
        if grade and t>tg:
            q=1+.9*(1-cl((t-tg)/.14))
            with s.push(T(.72,2.12,.09),RZ(.2),SC(q)):s.text(grade,(0,0,0),.72,'e0322a')
    def sh4(s,t,u):
        backroom(s);k=ez(t,cut[4],cut[5]);sheet(s,t)
        gary(s,1.02,0,.55,-.25,.95,head=(-.12,-.2,.12*sin(t*2)),wag=t*8,t=t,lid=.35)
        q=pop(t,cut[4]-.1,.3);return cam((-.12,1.85,lerp(5.6,5.0,k)),(0,1.72,0),42,IN)
    def sh5(s,t,u):
        backroom(s);sheet(s,t,'GARY','A+',b(48),b(53)-.05)
        human(s,1.08,0,.72,-.3,.62,'kid',t=t,m='smile' if t>b(53) else 'flat',brow=.05,look=(-.7,.6),tie=False)
        k=ez(t,cut[5],cut[6]);return cam((.1,1.85,lerp(5.0,4.7,k)),(0,1.7,0),42,IN)
    def sh6(s,t,u):
        backroom(s);tg=b(58)+.4;ok=t<tg
        human(s,0,0,-.35,0,1.02,'dad',t=t,m='smile' if ok else 'sad',brow=.04 if ok else .45,L=(-.62,1.0,.62),R=(.62,1.0,.62),look=(0,0 if ok else -.8))
        with s.push(T(0,.98,.42),RX(-.12)):
            s.box((0,0,0),(.62,.5,.012),'fbfaf4',.01)
            s.text("WHO'S A GOOD BOY?",(0,.34,.02),.115,'2a2f45');s.box((0,-.2,.013),(.5,.01,.004),'2a2f45',.002)
            if t>b(58)-.1:s.text('ME',(-.12,.02,.02),.42,'2f62c8')
            if not ok:
                with s.push(T(.4,.1,.03),RZ(.2),SC(1+.9*(1-cl((t-tg)/.14)))):s.text('F',(0,0,0),.5,'e0322a')
        k=ez(t,cut[6],cut[7]);return cam((.1,1.65,lerp(5.0,4.5,k)),(0,1.27,-.2),42,IN)
    def sh7(s,t,u):
        classroom(s);L=['GARY IS A GOOD BOY']*6;q=(t-cut[7])/1.5
        for i in range(6):
            n=len(L[0]) if i<4 else int(cl(q-(i-4))*18)
            if n:s.text(L[i][:n],(-1.95,3.48-.31*i,-2.31),.27,'f4f0e4',al='LEFT')
        w=t<cut[7]+3.0;tu=ez(t,cut[7]+2.0,cut[7]+2.3)
        human(s,-1.15,0,-1.35,lerp(pi*.93,.35,tu),.98,'dad',t=t,m='sad',brow=.45,look=(.7*tu,-.3),R=None,L=None if tu>.5 else (-.35+.1*sin(t*14),1.75,.55))
        gary(s,.85,0,-.35,-.12,1.12,head=(0,-.25*tu,0),wag=t*9,t=t,lid=.4,blink=(t%2.1)<.1)
        k=ez(t,cut[7],D);return cam((.15,2.05,lerp(5.3,4.9,k)),(-.05,1.85,-1.3),42,IN)
    ov=dict(badges=[(cut[0],cut[1],'SUBSTITUTE','A DOG'),(cut[1],cut[2],'NAME','MR. PAW'),(cut[2],cut[3],'LESSON 1','SIT'),(cut[3],cut[4],'STUDENT AGE','52'),(cut[4],cut[5],'QUESTIONS','1'),(cut[5],cut[6],'MY GRADE',('?','A+'),b(53)-.05),(cut[6],cut[7],"DAD'S GRADE",('?','F'),b(58)+.4),(cut[7],D,'DETENTION','UNTIL FRIDAY')],
        bub=[(b(31),cut[4],'I LIKE IT HERE.',(540,560),(540,650)),(cut[7]+2.4,D,"WHO'S A GOOD BOY?",(770,1000),(815,1105))],
        fix={21:'SIT.',49:'"GARY."',58:'"ME."'},sfx=[(b(6)-.1,'pop'),(b(23),'thud'),(b(31)-.05,'pop'),(b(53)-.05,'ding'),(b(58)+.4,'buzz'),(cut[7]+2.4,'pop')]+[(b(8)+.15*i,'tick') for i in range(5)]+[(cut[7]+.25*i,'tick') for i in range(8)])
    return D,cut,[sh0,sh1,sh2,sh3,sh4,sh5,sh6,sh7],ov
# ---------- stop sign
def pole(s,x,z,sign=False,y=0):
    s.cyl((x,1.35,z),(.055,1.35,.055),'b4bcc6');s.cyl((x,.03,z),(.2,.04,.2),'8c949e')
    if sign:
        with s.push(T(x,2.5,z+.08)):octo(s,.62)
def cardboard(s,wob=0):
    # hangs around Gary's neck, in Gary space
    with s.push(T(0,.5,.3),RX(-.1),RZ(wob)):
        s.box((0,0,0),(.4,.22,.015),'c9995c',.01);s.text('STOP',(0,-.005,.02),.255,'c4201c')
    for q in(-1,1):s.box((q*.2,.77,.22),(.012,.09,.012),'7a5236',.01,RZ(q*.35)@RX(-.35))
def stop():
    W=words('stop')['words'];b=lambda i:W[i][1];D=words('stop')['dur']+1.9
    cut=[0,b(6)-.12,b(12)-.12,b(24)-.12,b(30)-.12,b(39)-.12,b(46)-.12,b(50)-.12,b(56)-.12,b(63)-.12,b(67)-.1,b(75)-.1,D]
    CC=['3f8fd0','e8b84a','7cc26b','f4f0e4','8a5ab0','e8776b','4fb0a8','d9d9e0']
    def sh0(s,t,u):
        s.set('street');pole(s,.05,.62)
        s.box((.05,2.66,.62),(.03,.05,.03),'8c949e',.01)
        for i in range(3):
            a=t*5+i*2.1;s.box((.05+.3*cos(a),2.95+.05*sin(t*7+i),.62+.3*sin(a)),(.03,.09,.015),'ffe27a',.01,RZ(a),.6) if False else None
        human(s,-1.05,.1,.45,.55,.98,'dad',t=t,m='o',brow=.45,look=(.7,.8),head=(-.18,.1,0),R=(.75,1.95,.45) if t<b(6) else None)
        human(s,1.1,.1,.5,-.5,.76,'kid',t=t,m='flat',brow=.3,look=(-.8,.9),head=(-.25,-.1,0))
        k=ez(t,0,2.3);return cam((.25,2.1,lerp(5.4,6.4,k)),(0,1.85,.2),42)
    def road(s,n0=0): s.set('long')
    def sh1(s,t,u):
        road(s);gary(s,0,.06,1.6,0,1.3,head=(0,.06*sin(t*2),0),wag=t*8,t=t,lid=.35,badge=False)
        with s.push(T(0,.06,1.6),SC(1.3)):cardboard(s,.03*sin(t*3))
        k=ez(t,cut[1],cut[2]);return cam((.25,1.2,lerp(5.8,4.7,k)),(0,.82,1),42)
    def sh2(s,t,u):
        road(s);gary(s,0,.06,1.7,0,1.2,head=(.0,0,.12*sin(t*3) if t>b(20) else 0),wag=t*(16 if t>b(20) else 8),t=t,lid=.0 if t<b(20) else 0,blink=t>b(20)+.1,badge=False)
        with s.push(T(0,.06,1.7),SC(1.2)):cardboard(s)
        for i,(x,z,c) in enumerate(((-1.75,-1.6,0),(1.75,-2.3,1),(-1.75,-7.2,2),(1.75,-8.2,4),(-1.75,-13,5),(1.75,-14,6))):
            p=pop(t,cut[2]+.1+.12*i,.9);k=1-(1-cl((t-cut[2]-.05*i)/1.35))**3;car(s,x,z-14*(1-k),CC[c],y=.06)
        if t>b(20)-.15:
            q=ez(t,b(20)-.15,b(20)+.2);human(s,lerp(2.6,1.02,q),.06,1.55,-1.0,.8,'girl',t=t,m='smile',brow=.25,L=(-.35,1.6+.05*sin(t*12),.85),look=(-.4,-.4))
        k=ez(t,cut[2],cut[3]);return cam((-.35+.3*k,2.0,lerp(7.6,6.6,k)),(.1,.95,0),42)
    def sh3(s,t,u):
        road(s);k=ez(t,cut[3],cut[4])
        for i in range(15):
            for q in(-1,1):car(s,q*1.75,-1.8-4.95*i-(1.1 if q>0 else 0),CC[(i*3+(q>0)*2)%8],y=.06+.012*sin(t*30+i*2+q))
        gary(s,0,.06,1.9,0,1.2,wag=t*8,t=t,badge=False)
        with s.push(T(0,.06,1.9),SC(1.2)):cardboard(s)
        return cam((0,lerp(2.6,7.4,k),lerp(7.5,9.5,k)),(0,lerp(1.5,.6,k),lerp(-2,-7,k)),42)
    def dadcar(s,t,**kw):
        car(s,0,0,'3f8fd0',top=False,y=.06);kw.setdefault('sit',True)
        human(s,-.0,.62,-.05,0,.95,'dad',t=t,**kw)
        # wheel
        with s.push(T(0,1.62,.62),RX(-.5)):
            for i in range(20):a=i*pi/10;s.ball((.27*cos(a),.27*sin(a),0),.045,'22242c')
            s.box((0,0,0),(.25,.035,.025),'22242c',.02)
    def sh4(s,t,u):
        road(s);late=t>b(38)-.1
        dadcar(s,t,m='flat' if not late else 'sad',brow=.1 if not late else .35,eye=1 if not late else .55,stub=late,L=(-.36,1.08,.68),R=(.36,1.08,.68),look=(0,-.2),head=(.05*late,0,.06*sin(t*1.3)))
        for i in range(4):
            for q in(-1,1):car(s,q*3.0 if False else 0,-5.4-5*i,CC[(i*3+1)%8],y=.06) if q>0 else None
        k=ez(t,cut[4],cut[5]);return cam((.35,2.5,lerp(6.3,5.0,k)),(0,1.95,0),42)
    def sh5(s,t,u):
        road(s);dadcar(s,t,m='talk',brow=-.35,L=(-.85,1.75+.12*sin(t*9),.45),R=(.36,1.08,.68),head=(0,.1*sin(t*5),0))
        for i in range(4):car(s,0,-5.4-5*i,CC[(i*3+1)%8],y=.06)
        return cam((-.5,2.45,4.7-.3*u),(0,2.05,0),42)
    def sh6(s,t,u):
        road(s);gary(s,0,.06,1.6,0,1.35,head=(-.1,0,0),lid=.75,brow=-.12,wag=0,t=t,badge=False,tongue=False)
        with s.push(T(0,.06,1.6),SC(1.35)):cardboard(s)
        for q in(-1,1):car(s,q*1.75,-2.2,CC[0 if q<0 else 1],y=.06)
        k=ez(t,cut[6],cut[7]);return cam((0,.95,lerp(4.9,3.7,k)),(0,1.35,1.2),44)
    def mcar(s,t,sh=0):
        car(s,0,0,'2a2e3d',top=False,y=.06+sh)
        for q in(-1,1):
            s.cyl((q*.98,1.45,2.0),(.018,.4,.018),'c9d2dc');s.box((q*.98-.17,1.72,2.0),(.16,.1,.012),'d8412f',.005)
    def sh7(s,t,u):
        road(s);h=1 if b(53)-.05<t<b(53)+.75 else 0
        mcar(s,t,.02*h*sin(t*60));goose(s,0,1.0,-.1,0,.85,head=(-.12*h,0,.05*sin(t*40)*h),beak=h,brow=-.35,t=t,legs=False)
        for i in range(3):car(s,0,-5.4-5*i,CC[(i*3+1)%8],y=.06)
        return cam((.4,2.4,5.5-.4*u),(0,1.95,0),42)
    def ticket(s,M):
        with s.push(M):
            s.box((0,0,0),(.27,.36,.01),'ffe27a',.01);s.text('TICKET',(0,.23,.016),.115,'2a2f45')
            s.box((0,.14,.012),(.21,.006,.003),'2a2f45',.001);s.text('FINE:',(0,.04,.016),.09,'2a2f45');bone(s,(0,-.14,.03),.55)
    def sh8(s,t,u):
        road(s);mcar(s,t);goose(s,0,1.0,-.1,.35,.85,head=(.1,.35,0),brow=-.2,t=t,legs=False)
        s.box((1.75,.45,1.15),(.42,.4,.42),'b98048',.04);r=pop(t,b(60)-.2,.35)
        gary(s,1.75,.85,1.1,-.75,1.05,paw=(2.0*r,0),lid=.6,head=(0,-.1,0),t=t,wag=t*6,hat='cap',badge=False)
        if r>0:ticket(s,T(.98,lerp(1.5,2.32,r),1.55)@RY(-.08)@RZ(.08)@SC(1.0*max(r,.05)))
        k=ez(t,cut[8],cut[9]);return cam((.9,2.3,lerp(6.2,5.6,k)),(.65,1.75,.6),42)
    def sh9(s,t,u):
        road(s);mcar(s,t);c=abs(sin(t*13));goose(s,0,1.0,-.1,0,.95,head=(.08*c,0,.05*sin(t*9)),beak=.25+.5*c,t=t,legs=False)
        q=cl(1-(t-cut[9])/1.0)
        if q>.12:
            s.box((0,2.72-.02*c,.62+.1*q),(.25*q,.012,.22*q),'ffe27a',.004,RX(.3)@RY(.2*sin(t*13)))
        for i in range(6):
            a=(t-cut[9])*1.6-i*.12
            if 0<a<1:s.box((.32*sin(i*2.4)*(.4+a),2.55-1.1*a*a,.75+.15*a),(.03,.03,.006),'ffe27a',.003,RZ(a*7+i)@RX(a*5))
        return cam((.2,2.7,3.7-.2*u),(0,2.4,0),42)
    def house(s,op=0):
        s.box((0,-.1,0),(40,.1,40),'5f9a52',.01)
        s.box((0,.9,-.6),(1.45,.9,1.1),'c8553d',.04)
        s.pri((0,2.35,-.6),(1.75,.65,1.35),'5a3846')
        s.box((0,.72,.5),(.72,.72,.03),'2a1c18',.02);s.cyl((0,1.4,.49),(.72,.035,.72),'2a1c18',1,RX(pi/2))
        s.box((0,1.98,.56) if False else (0,2.4,.79),(.5,.17,.03),'f4f0e4',.02);s.text('GARY',(0,2.4,.83),.27,'2a2f45')
        for i in range(-6,7):
            if abs(i)<20:s.box((i*.75,.75,-3.4),(.3,.75,.05),'e9e4d8',.04)
        s.box((0,.95,-3.45),(5,.07,.04),'d8d2c4',.01)
        s.ball((-2.6,6.9,-14),.95,'fff3c4',em=1.1)
        for i in range(24):s.ball((sin(i*12.9)*8,5.5+(i*37%60)/9.,-16),.035+.02*(i%3),'ffffff',em=2)
        s.box((1.75,.1,.7),(.35,.1,.35),'5a8fc0',.05);s.cyl((1.75,.18,.7),(.27,.03,.27),'7a4a2a')
    def sh10(s,t,u):
        house(s);x=lerp(-3.0,-1.32,ez(t,cut[10],b(71)))
        human(s,x,0,1.15,1.0,.78,'kid',t=t,m='flat',brow=.3,look=(.6,0),R=(.35,1.25,.6),lean=.08);
        with s.push(T(x+.52,1.02,1.62),RY(1.25)):
            s.cyl((0,0,0),(.055,.17,.055),'d8412f',1,RX(pi/2));s.cyl((0,0,.2),(.085,.05,.085),'ffe27a',1,RX(pi/2),1.5)
        k=ez(t,cut[10],cut[11]);return cam((.3,1.9,lerp(7.2,5.8,k)),(-.25,1.65,0),42,NIGHT)
    def sh11(s,t,u):
        # inside the dog house
        s.box((0,-.05,0),(4,.05,4),'7a4a2a',.01);s.box((0,2.4,-1.5),(4,2.6,.08),'a8623c',.01)
        for i in range(-5,6):s.box((i*.62,2.4,-1.415),(.015,2.6,.01),'7d4526',.005)
        with s.push(T(0,2.52,-1.25),RZ(.04*sin(t*2)*0)):octo(s,.92)
        for i,(x,c) in enumerate(((-1.62,'ffe27a'),(1.62,'ffe27a'))):s.box((x,2.9,-1.36),(.1,.16,.05),c,.05,em=2.2)
        s.box((0,.14,-.1),(1.15,.14,.75),'5a8fc0',.13);s.box((0,.26,-.12),(.9,.08,.55),'8fbfe0',.08)
        for i,(x,z,r) in enumerate(((-1.25,.75,.4),(1.3,.6,-.5),(1.1,.95,.2))):bone(s,(x,.1,z),1,RY(r)@RX(pi/2))
        n=t-b(79)-.35
        gary(s,0,.3,-.05,0,1.0,head=(0,.05*sin(t*2),0),lid=.0 if n>0 else .3,brow=.3 if n>0 else 0,look=(1.2*sin(t*3.2) if n>0 else 0,0),wag=t*5,t=t,badge=False)
        k=ez(t,cut[11],D);return cam((.15,1.75,lerp(5.1,4.4,k)),(0,1.62,-.5),42,dict(IN,amb=.85,suc=[1.35,1.05,.75]))
    ov=dict(badges=[(0,cut[1],'STOP SIGNS','0'),(cut[1],cut[2],'NEW SIGN','GARY'),(cut[2],cut[3],'EVERYBODY','STOPS'),(cut[3],cut[4],'TRAFFIC','9 MILES'),(cut[4],cut[5],'DAD WAITING',('2 HOURS','26 HOURS'),b(38)-.1),(cut[7],cut[8],'ANGRY','THE MAYOR'),(cut[8],cut[9],'FINE','1 BONE'),(cut[9],cut[10],'TICKET','EATEN'),(cut[10],cut[11],'11:42 PM',"GARY'S HOUSE"),(cut[11],D,'STOP SIGN','FOUND')],
        bub=[(cut[5]+.05,cut[6],'JUST GO AROUND!',(560,500),(530,600)),(b(53)-.05,b(53)+.8,'HONK!',(790,420),(660,520)),(b(79)+.35,D,'YOU SAW NOTHING.',(540,925),(545,1030))],
        fix={38:'YESTERDAY.'},sfx=[(cut[2]+.75,'brake'),(b(20),'pop'),(b(53)-.05,'honk'),(b(53)+.3,'honk'),(b(60)-.1,'pop'),(cut[9]+.1,'munch'),(cut[9]+.4,'munch'),(b(75)-.1,'ding'),(b(79)+.35,'pop')])
    return D,cut,[sh0,sh1,sh2,sh3,sh4,sh5,sh6,sh7,sh8,sh9,sh10,sh11],ov
# ---------- the letter
def living(s,pic=True):
    s.box((0,-.1,0),(12,.1,12),'c99a63',.01);s.box((0,.01,.3),(2.9,.02,2.0),'3fb0a4',.02)
    s.box((0,3.5,-2.2),(9,3.6,.1),'fbe6c2',.01);s.box((0,.16,-2.06),(9,.16,.05),'d9a864',.02)
    if pic:
        s.box((-1.25,3.15,-2.08),(.55,.62,.04),'8a5a30',.03);s.box((-1.25,3.15,-2.05),(.46,.53,.03),'cfeaf5',.01)
        with s.push(T(-1.25,2.62,-2.0),SC(.36)):
            s.box((0,1.4,0),(.5,.46,.03),'c98a4b',.03)
            for q in(-1,1):s.box((q*.56,1.42,0),(.12,.36,.03),'8a5a2e',.03);s.box((q*.2,1.55,.04),(.08,.09,.02),'20202a',.02)
            s.box((0,1.22,.04),(.22,.16,.03),'f0d2a8',.03);s.box((0,1.33,.08),(.09,.07,.03),'2a2230',.03)
def suitcase(s,x,z,op=1,n=0,t=0,yaw=0,closed=False,y=0):
    with s.push(T(x,y,z),RY(yaw)):
        if closed:
            s.box((0,.42,0),(.52,.36,.16),'8a4a2e',.06)
            for q in(-1,1):s.box((q*.3,.42,.0),(.04,.37,.17),'d9a864',.02)
            s.box((0,.85,0),(.16,.025,.03),'3a2a22',.02)
            for q in(-1,1):s.box((q*.15,.81,0),(.022,.05,.03),'3a2a22',.02)
            return
        s.box((0,.05,0),(.72,.05,.45),'8a4a2e',.03)
        for q in(-1,1):s.box((q*.69,.18,0),(.035,.17,.45),'8a4a2e',.03);s.box((0,.18,q*.42),(.72,.17,.035),'8a4a2e',.03)
        s.box((0,.12,0),(.65,.02,.39),'f2c0b0',.01)
        with s.push(T(0,.34,-.45),RX(-.25)):
            s.box((0,.42,-.04),(.72,.42,.05),'8a4a2e',.04);s.box((0,.42,.015),(.64,.35,.012),'f2c0b0',.01)
        for i in range(int(n)):bone(s,(-.38+.38*(i%3),.27+.1*(i//3),.2-.3*((i//3)%2)),.85,RY(.3*(i%3-1))@RX(pi/2))
def flybone(s,x,z,t,t0,frm):
    u=(t-t0)/.38
    if 0<u<1:
        a=np.array(frm);e=np.array([x,.35,z]);p=a+(e-a)*u;p[1]+=.75*4*u*(1-u)*.6;bone(s,p,.8,RZ(u*7))
def letter():
    W=words('letter')['words'];b=lambda i:W[i][1];D=words('letter')['dur']+2.0
    cut=[0,b(7)-.12,b(11)-.12,b(16)-.12,b(23)-.12,b(26)-.12,b(32)-.12,b(35)-.12,b(57)-.12,b(68)-.12,D]
    def env(s,M,sc=1):
        with s.push(M,SC(sc)):
            s.box((0,0,0),(.42,.28,.02),'fbfaf4',.015)
            for q in(-1,1):s.box((q*.2,.1,.022),(.23,.008,.003),'b9b4aa',.002,RZ(q*.62))
            s.ball((0,-.03,.015),.06,'d8412f')
    def sh0(s,t,u):
        s.set('street')
        s.box((1.15,.62,.55),(.07,.55,.07),'7a5236',.02);s.box((1.15,1.35,.55),(.24,.23,.36),'3e7cb1',.14);s.box((1.42,1.5,.55),(.02,.17,.05),'d8412f',.01)
        s.box((1.15,1.35,.92),(.19,.18,.015),'2c5f8a',.02)
        gary(s,0,.11,.75,.0,1.25,head=(.03,.05*sin(t*2),.04*sin(t*3)),wag=t*13,t=t,tongue=False)
        with s.push(T(0,.11,.75),SC(1.25)):env(s,T(0,.80,.56)@RX(-.08)@RZ(.05*sin(t*3)),.62)
        k=ez(t,0,2.1);return cam((.25,1.75,lerp(4.1,5.3,k)),(.1,1.35,.5),42)
    def sh1(s,t,u):
        living(s);q=b(10)
        bigdesk(s,-.1,1.5);lk=sin((t-cut[1])*7)*1.5
        gary(s,0,1.11,-.15,0,1.25,head=(.08,.10*sin((t-cut[1])*7),0),look=(lk,-.6),t=t,wag=0,tongue=False,brow=.25 if t>q else 0,paw=(1.15,1.15))
        with s.push(T(0,1.62,.62),RX(-.28)):
            s.box((0,0,0),(.52,.38,.01),'fbfaf4',.005)
            for i in range(4):s.box((0,.0+.22-.14*i,-.012),(.4,.012,.004),'9aa4b2',.002)
        s.cyl((1.15,1.24,0),(.13,.13,.13),'e8776b')
        k=ez(t,cut[1],cut[2]);return cam((.1,2.75,lerp(4.7,4.0,k)),(0,2.0,-.1),42,IN)
    def sh2(s,t,u):
        living(s);n=int(t>b(15)+.4)+int(t>b(15)+.75)
        suitcase(s,-.45,.75,n=n,t=t)
        for i in range(2):flybone(s,-.45,.75,t,b(15)+.02+.35*i,(.6,1.0,.6))
        gary(s,.95,.03,.35,-.5,1.2,head=(.1*sin(t*9),0,0),wag=t*5,t=t,tongue=False,brow=.15,lid=.2)
        k=ez(t,cut[2],cut[3]);return cam((.1,2.0,lerp(6.0,5.2,k)),(.1,1.15,.2),42,IN)
    def arm(s,x,z,yaw=0):
        with s.push(T(x,0,z),RY(yaw)):
            s.box((0,.42,0),(.72,.2,.6),'c2473a',.12);s.box((0,.68,.08),(.52,.12,.5),'d95a4b',.1);s.box((0,1.15,-.5),(.72,.75,.17),'c2473a',.15)
            for q in(-1,1):s.box((q*.7,.72,0),(.15,.34,.6),'c2473a',.13)
            for q in(-1,1):
                for r in(-1,1):s.box((q*.55,.1,r*.45),(.05,.12,.05),'5a3a22',.02)
    def sh3(s,t,u):
        living(s,False);p=pop(t,b(21)-.1,.35)
        arm(s,.85,-.5,-.25)
        for i in range(8):
            a=i*pi/4+t*.8;r=1.15*p
            if p>0:s.box((.85+r*cos(a)*1.05,1.35+r*sin(a),-1.55),(.05,.05,.02),'ffe27a',.02,RZ(a),.9)
        human(s,-.85,0,.0,.35,1,'dad',t=t,m='talk' if t<b(22)+.3 else 'smile',brow=.4,L=None,R=(.98,1.35,.35),look=(.0,-.5),head=(.0,-.05,0))
        k=ez(t,cut[3],cut[4]);return cam((0,2.05,lerp(6.1,5.6,k)),(0,1.5,-.2),42,IN)
    def pack(a,n0,brow):
        def f(s,t,u):
            living(s);t0=a();n=n0+int(t>t0+.4)+int(t>t0+.8)
            suitcase(s,-.35,.85,n=n,t=t)
            for i in range(2):flybone(s,-.35,.85,t,t0+.02+.4*i,(.55,1.15,.7))
            gary(s,.95,.03,.45,-.45,1.2,head=(.12*sin(t*9),0,0),wag=0,t=t,tongue=False,lid=.55,brow=brow)
            return cam((-.05,1.8,4.6-.3*u),(.25,1.1,.3),42,IN)
        return f
    def sh5(s,t,u):
        living(s,False);s.box((.75,1.55,-2.06),(.78,1.55,.06),'ffffff',.03);s.box((.75,1.5,-2.0),(.66,1.5,.05),'5a9bd0',.03)
        s.ball((.25,1.45,-1.9),.08,'f2c14e');s.box((.75,2.3,-1.93),(.5,.2,.02),'ffe27a',.02);s.text('MY ROOM',(.75,2.3,-1.9),.19,'2a2f45')
        human(s,-.95,0,-.35,.35,1,'dad',t=t,m='talk' if t<b(31)+.35 else 'smile',brow=.4,R=(1.0,1.5,-.1),look=(0,-.3))
        n=t>b(30);human(s,.95,0,.35,-.1,.76,'kid',t=t,m='open' if n else 'flat',brow=.45 if n else .1,look=(-.5*(not n),.1),L=(-.62,1.35,.35) if n else None,R=(.62,1.35,.35) if n else None)
        return cam((0,2.05,5.9-.3*u),(0,1.6,-.3),42,IN)
    def sh7(s,t,u):
        s.box((0,0,-.3),(6,6,.05),'b98048',.01)
        for i in range(-4,5):s.box((i*1.1,0,-.248),(.012,6,.004),'9a6a38',.002)
        with s.push(RZ(.02)):
            s.box((0,.1,0),(1.36,2.0,.02),'fbfaf4',.01)
            for i in range(9):s.box((0,1.62-.42*i,.022),(1.25,.008,.003),'bcd8ec',.002)
            s.box((-1.05,.1,.022),(.008,1.95,.003),'f0b0a8',.002)
            L=[(40,'FROM: THE NEXT',1.72,.21,'8c8278'),(43,'TOWN OVER',1.42,.21,'8c8278'),(48,'DEAR GARY,',.98,.33,'2f62c8'),(50,"WE DON'T HAVE",.4,.25,'2f62c8'),(53,'A DOG.',-.02,.25,'2f62c8'),(55,'PLEASE COME.',-.38,.29,'d8412f'),(56,'- THE NEXT TOWN',-1.3,.2,'8c8278')]
            for i,x,y,z,c in L:
                if t>b(i)-.08:s.text(x,(-.93,y,.03),z,c,al='LEFT')
        k=ez(t,cut[7],cut[8]);return cam((.1,lerp(.6,-.05,k),lerp(5.2,4.75,k)),(0,lerp(.45,-.0,k),0),42,dict(IN,amb=1.1,sun=[.3,.5,1]))
    def sh8(s,t,u):
        living(s);bigdesk(s,.35,1.25);w=t<b(61)
        human(s,-.35,.12,-.55,.0,.98,'dad',t=t,m='flat' if w else 'smile',brow=.1 if w else .35,look=(-.1,-.9) if w else (.9*sin(t*5),.1),head=(.16 if w else 0,0,0),L=(-.35,1.12,.75),R=(.34+.06*sin(t*22)*w,1.13,.78))
        s.box((-.25,1.125,.62),(.36,.008,.24),'fbfaf4',.004)
        s.box((.12+.06*sin(t*22)*w,1.36,.56),(.018,.17,.018),'e8b84a',.01,RZ(-.35))
        gary(s,1.0,1.11,.15,-.62,1.0,head=(0,-.12,0),lid=.7,t=t,wag=0,tongue=False,brow=-.1)
        k=ez(t,cut[8],cut[9]);return cam((.2,2.3,lerp(5.3,4.8,k)),(.15,1.85,0),42,IN)
    def sh9(s,t,u):
        s.set('street')
        s.cyl((1.28,1.5,.45),(.05,1.5,.05),'b4bcc6');s.box((1.28,2.75,.5),(.46,.3,.03),'2f5fa8',.03);s.text('BUS',(1.28,2.84,.54),.27,'ffffff');s.text('6:00',(1.28,2.6,.54),.16,'ffe27a')
        s.box((.3,.5,.35),(.72,.05,.3),'b98048',.03)
        for q in(-1,1):s.box((.3+q*.55,.28,.35),(.06,.2,.25),'5a6474',.02)
        gary(s,.3,.56,.4,0,1.0,hat='bowler',head=(0,-.35*ez(t,b(71),b(71)+.4),0),t=t,wag=0,tongue=False,brow=.3,badge=False)
        suitcase(s,1.0,.95,closed=True,yaw=-.15,y=.1)
        human(s,-1.05,.12,.5,.45,1,'dad',t=t,m='sad',brow=.5,look=(.8,-.6),head=(.08,.1,.05*sin(t*8)),L=None,R=None)
        for i in range(3):
            v=((t*.9+i/3)%1);
            with s.push(T(-1.05,.12,.5),RY(.45+.1)):s.ball((-.24 if i%2 else .24,1.82-.5*v,.5),.045*(1-v*.4),'7cc8f0',em=.2)
        k=ez(t,cut[9],D);return cam((.1,1.95,lerp(5.6,6.3,k)),(.05,1.6,.2),42,dict(OUT,sky=[[.18,.16,.42],[.98,.55,.34]],suc=[1.5,1.05,.7],sun=[-.6,.55,.7]))
    ov=dict(badges=[(0,cut[1],'MAIL FOR','GARY'),(cut[1],cut[2],'TIMES READ',('1','2'),b(10)),(cut[2],cut[3],'PACKED',('0 BONES','2 BONES'),b(15)+.6),(cut[3],cut[4],'OFFER 1','THE GOOD CHAIR'),(cut[4],cut[5],'PACKED',('2 BONES','4 BONES'),b(23)+.6),(cut[5],cut[6],'OFFER 2','MY ROOM'),(cut[6],cut[7],'PACKED',('4 BONES','6 BONES'),b(32)+.6),(cut[8],cut[9],'DAD',('WRITING','LYING'),b(63)),(cut[9],D,'BUS LEAVES','6:00 PM')],
        bub=[(b(30),cut[6],'MY ROOM?!',(735,690),(770,800)),(b(73)+.35,D,'STAY OR GO?',(330,470),(300,580))],
        fix={49:'GARY,',73:'SIX.'},sfx=[(.05,'pop'),(b(21)-.1,'ding'),(b(30),'pop')]+[(x,'thud') for x in(b(15)+.4,b(15)+.75,b(23)+.4,b(23)+.8,b(32)+.4,b(32)+.8)]+[(b(61)-.8+.13*i,'tick') for i in range(6)]+[(b(73)+.35,'pop')])
    return D,cut,[sh0,sh1,sh2,sh3,pack(lambda:b(23),2,0),sh5,pack(lambda:b(32),4,-.1),sh7,sh8,sh9],ov
EP=dict(teacher=teacher,stop=stop,letter=letter)
ZF=dict(teacher=[1.1,1.4,1.42,1.2,1.38,1.42,1.12,1.32],stop=[1.4,1.3,1.25,1,1.15,1.12,1.18,1.18,1.46,1.12,1.45,1.15],letter=[1.15,1.12,1.3,1.32,1.4,1.32,1.4,1.12,1.22,1.27])
def frame(n,E,t):
    D,cut,sh,ov=E;i=max(j for j in range(len(sh)) if cut[j]<=t+1e-6);s=S();u=(t-cut[i])/(cut[i+1]-cut[i]);c=sh[i](s,t,u);f=ZF[n][i];c['e']=[b+(a-b)*f for a,b in zip(c['e'],c['t'])];return i,s,c
if __name__=='__main__':
    n=sys.argv[1];E=EP[n]();D,cut,sh,ov=E;print(n,'dur',round(D,2),[round(c,2) for c in cut])
    if sys.argv[2]=='test': 
        ts=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [lerp(cut[i],cut[i+1],.75) for i in range(len(sh))];o=n+'_test.gz'
    else: ts=[i/30 for i in range(int(D*30))];o=n+'.gz'
    write(o,[(t,)+frame(n,E,t) for t in ts]);json.dump(dict(D=D,cut=cut,ov=ov,words=words(n)['words']),open(n+'_ov.json','w'));print('frames',len(ts))
