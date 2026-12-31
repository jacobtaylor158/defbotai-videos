# tighten pauses, map word times
import json,re,wave,numpy as np,sys
sys.path.insert(0,'..')
def go(n,cap=.36):
    w=wave.open(f'../{n}.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(-1),np.int16).astype(np.float32)/32768
    if w.getnchannels()>1:x=x[::w.getnchannels()]
    h=sr//100;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]);q=e<.008
    out=[];mp=[];i=0;t=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]:j+=1
        L=(j-i)/100
        if q[i] and L>cap:
            keep=cap if i>0 else .03
            a=int(keep*.5*100);b=int(keep*100)-a
            seg=[(i,i+a),(j-b,j)]
        else: seg=[(i,j)]
        for a,b in seg:
            mp.append((a/100,b/100,t));out.append(x[a*h:b*h]);t+=(b-a)/100
        i=j
    y=np.concatenate(out)
    def m(s):
        r=0
        for a,b,t0 in mp:
            if s>=b:r=t0+b-a
            elif s>=a:return t0+s-a
            else:return r
        return r
    t=open(f'../{n}.txt').read();d=json.JSONDecoder();o=d.raw_decode(t[t.index('{"url"'):])[0]
    W=[(k['text'],round(m(k['start']),3),round(m(k['end']),3)) for k in o['words']]
    json.dump(dict(dur=len(y)/sr,words=W),open(f'{n}.json','w'))
    ww=wave.open(f'{n}_v.wav','wb');ww.setnchannels(1);ww.setsampwidth(2);ww.setframerate(sr);ww.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());ww.close()
    print(n,round(len(y)/sr,2));print(' '.join(f'{i}:{a}@{b}' for i,(a,b,c) in enumerate(W)))
for n in('teacher','stop','letter'):go(n)
