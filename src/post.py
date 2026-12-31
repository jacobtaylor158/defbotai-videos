# overlay + sound.  post.py name in.mp4 out.mp4  |  post.py name still t in.jpg out.jpg
import sys,json,subprocess,wave,re,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));F={}
def font(z):
    if z not in F:F[z]=ImageFont.truetype(H+'/Inter900.ttf',z)
    return F[z]
def width(t,z,tr=-.035): return sum(font(z).getlength(c) for c in t)+tr*z*(len(t)-1)
def put(d,x,y,t,z,fill,tr=-.035,sw=0,sf=None):
    for c in t:
        d.text((x,y),c,font=font(z),fill=fill,anchor='lm',stroke_width=sw,stroke_fill=sf);x+=font(z).getlength(c)+tr*z
    return x
def pop(t,a,d=.2):
    u=(t-a)/d
    if u<=0:return 0
    if u>=1:return 1
    c=1.7;return 1+(c+1)*(u-1)**3+c*(u-1)**2
def chunks(W,fix):
    ph=[];cur=[]
    for i,(w,a,b) in enumerate(W):
        x=fix.get(str(i),w).upper();cur.append((x,a,b))
        if re.search(r'[.?!]"?$',x) or (x[-1] in ',:' and len(' '.join(c[0] for c in cur))>7):ph.append(cur);cur=[]
    if cur:ph.append(cur)
    out=[];ln=lambda c:len(' '.join(x[0] for x in c))
    for c in ph:
        k=-(-ln(c)//21)
        while True:
            # best balanced split into k groups
            import itertools
            best=min((max(ln(c[p:q]) for p,q in zip((0,)+s,s+(len(c),))),s) for s in itertools.combinations(range(1,len(c)),k-1))
            if best[0]<=22 or k>=len(c):break
            k+=1
        s=best[1];out+=[c[p:q] for p,q in zip((0,)+s,s+(len(c),))]
    return [(c,c[0][1],(out[i+1][0][1] if i+1<len(out) else c[-1][2]+.35)) for i,c in enumerate(out)]
class Ov:
    def __init__(s,n):
        o=json.load(open(f'{H}/{n}_ov.json'));s.o=o;s.ov=o['ov'];s.D=o['D'];s.ch=chunks(o['words'],s.ov['fix']);s.cache={}
    def scaled(s,im,L,cx,cy,k):
        if k<.05:return
        if k!=1:L=L.resize((max(1,int(L.width*k)),max(1,int(L.height*k))),Image.BILINEAR)
        im.alpha_composite(L,(max(0,int(cx-L.width/2)),max(0,int(cy-L.height/2))))
    def badge(s,a,v):
        k=('b',a,v)
        if k not in s.cache:
            z=76;w=int(max(width(v,z),width(a,27,.1),150))+92;L=Image.new('RGBA',(w+12,182),(0,0,0,0));d=ImageDraw.Draw(L)
            d.rounded_rectangle((4,4,w+7,177),30,fill=(17,20,30,240),outline=(255,104,66,255),width=6)
            put(d,(w+12-width(a,27,.1))/2,43,a,27,'white',.1);put(d,(w+12-width(v,z))/2,115,v,z,(255,104,66,255));s.cache[k]=L
        return s.cache[k]
    def bubble(s,t,tail,c):
        k=('u',t)
        if k not in s.cache:
            z=50;w=int(width(t,z))+84;h=122;p=90;L=Image.new('RGBA',(w+2*p,h+2*p),(0,0,0,0));d=ImageDraw.Draw(L)
            tx=tail[0]-c[0]+p+w/2;ty=tail[1]-c[1]+p+h/2;tx=min(max(tx,20),w+2*p-20);ty=min(ty,h+2*p-6);bx=min(max(tx,p+60),p+w-60)
            tri=[(bx-24,p+h-6),(bx+24,p+h-6),(tx,ty)]
            d.line(tri+[tri[0]],fill='#14161f',width=14,joint='curve');d.polygon(tri,fill='#14161f')
            d.rounded_rectangle((p,p,p+w,p+h),40,fill='white',outline='#14161f',width=7);d.polygon([(bx-17,p+h-9),(bx+17,p+h-9),(tx,ty-6)],fill='white')
            put(d,p+w/2-width(t,z)/2,p+h/2,t,z,'#14161f');s.cache[k]=L
        return s.cache[k]
    def draw(s,t):
        im=Image.new('RGBA',(1080,1920),(0,0,0,0))
        for b in s.ov['badges']:
            if b[0]<=t<b[1]:
                v=b[3];st=b[0]
                if isinstance(v,(list,tuple)):
                    ch=t>=b[4];v=v[int(ch)];st=b[4] if ch else st
                k=pop(t,st-.06,.22);k=1 if b[0]==0 and st==0 else max(k,.6 if st!=b[0] else 0);s.scaled(im,s.badge(b[2],v),540,250,k)
        for a,b,x,c,tail in s.ov['bub']:
            if a<=t<b:s.scaled(im,s.bubble(x,tail,c),c[0],c[1],pop(t,a-.02))
        for c,a,b in s.ch:
            if a-.04<=t<b-.04:
                L=' '.join(x[0] for x in c);z=86
                while width(L,z)>890:z-=2
                d=ImageDraw.Draw(im);sp=font(z).getlength(' ')-.035*z;k=pop(t,a-.07,.14);y=1330+18*(1-k);x0=540-width(L,z)/2
                for ps in(0,1):
                    x=x0
                    for i,(w,wa,wb) in enumerate(c):
                        nx=c[i+1][1] if i+1<len(c) else 1e9;on=wa-.04<=t<nx-.04
                        x=put(d,x,y,w,z,('#14161f' if ps==0 else ('#ffd23f' if on else 'white')),sw=13 if ps==0 else 0,sf='#0d0f16')+sp
        return im
def sound(n,D,sfx):
    w=wave.open(f'{H}/{n}_v.wav');sr=w.getframerate();v=np.frombuffer(w.readframes(-1),np.int16)/32768.;R=48000
    N=int(D*R);v=np.interp(np.arange(int(len(v)*R/sr))*sr/R,np.arange(len(v)),v);out=np.zeros(N);v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.16;v=np.tanh(v*1.1)/1.1;m=min(N,len(v));out[:m]+=v[:m]
    rng=np.random.default_rng(1)
    def snd(k):
        t=lambda d:np.arange(int(d*R))/R
        if k=='pop':x=t(.12);return .2*np.sin(2*np.pi*(380*x+2400*x*x))*np.exp(-x*30)
        if k=='tick':x=t(.05);return .1*rng.normal(size=len(x))*np.exp(-x*120)
        if k=='thud':x=t(.2);return .35*np.sin(2*np.pi*(120*x-160*x*x))*np.exp(-x*22)
        if k=='ding':x=t(.9);return sum(.11/(i+1)*np.sin(2*np.pi*f*x) for i,f in enumerate((1318,1976,2637)))*np.exp(-x*5)
        if k=='buzz':x=t(.45);return .1*np.sign(np.sin(2*np.pi*140*x))*np.minimum(1,(0.45-x)*20)
        if k=='honk':x=t(.24);e=np.minimum(1,x*60)*np.minimum(1,(.24-x)*40);f=430+40*np.sin(np.pi*x/.24);p=np.cumsum(f)/R;return .15*np.tanh(3*(np.sin(2*np.pi*p)+.5*np.sin(4*np.pi*p)))*e
        if k=='munch':x=t(.16);return .16*rng.normal(size=len(x))*np.exp(-((x-.05)/.03)**2)
        if k=='brake':x=t(.4);return .05*np.sin(2*np.pi*(1900*x-900*x*x)+2*np.sin(2*np.pi*45*x))*np.minimum(1,(.4-x)*6)
    for a,k in sfx:
        y=snd(k);i=int(max(0,a)*R);j=min(N,i+len(y))
        if j>i:out[i:j]+=y[:j-i]
    f=int(.25*R);out[-f:]*=np.linspace(1,0,f);out=np.clip(out*min(1,.95/np.abs(out).max()),-1,1);q=f'{H}/{n}_mix.wav';w=wave.open(q,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((out*32767).astype(np.int16).tobytes());w.close();return q
if __name__=='__main__':
    n=sys.argv[1];o=Ov(n)
    if sys.argv[2]=='still':
        im=Image.open(sys.argv[4]).convert('RGBA').resize((1080,1920));im.alpha_composite(o.draw(float(sys.argv[3])));im.convert('RGB').save(sys.argv[5],quality=90);sys.exit()
    a=sound(n,o.D,o.ov['sfx']);N=int(o.D*30)
    r=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[2],'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-framerate','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-ac','2','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-movflags','+faststart',sys.argv[3]],stdin=subprocess.PIPE)
    c=0
    while True:
        b=r.stdout.read(1080*1920*3)
        if len(b)<1080*1920*3:break
        im=Image.frombytes('RGB',(1080,1920),b);L=o.draw(c/30);im.paste(L,(0,0),L);w.stdin.write(im.tobytes());c+=1
    w.stdin.close();assert w.wait()==0 and c==N,(c,N);print('ok',c)
