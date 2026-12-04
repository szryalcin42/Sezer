import sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
IN=os.environ.get('IN','img')
BLK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
XB='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
SB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_fc={}
def F(p,s):
    k=(p,int(s))
    if k not in _fc: _fc[k]=ImageFont.truetype(p,int(s))
    return _fc[k]
YEL=(255,212,0); RED=(214,32,40); WHT=(255,255,255); BLKC=(10,10,12)
END=36.4
NO='#2'; PK0,PK1=12.97,15.0; STT=33.06
PEKI_TXT=('PEKİ YA','O 3 GÜNÜ ATLATSAYDI?')
CW=[("15 MART,",3.68),("MÖ 44.",4.56),("Jül",6.04),("Sezar,",6.32),("senatoda",6.88),("23",7.44),("bıçak",7.84),("darbesiyle",8.16),("öldürüldü.",8.68),("Oysa",9.48),("3",9.8),("gün",10.0),("sonra,",10.16),("16",10.68),("lejyonla",11.04),("Part",11.6),("seferine",11.84),("çıkacaktı.",12.2),
("Bir:",15.0),("Ordusunun",15.68),("ortasında,",16.16),("Roma'dan",16.96),("uzakta,",17.36),("suikast",18.0),("çok",18.44),("zorlaşırdı.",18.64),
("İki:",19.56),("Plutarkhos'a",20.12),("göre",20.72),("plan,",20.96),("Partlar'dan",21.48),("sonra",22.0),("Kafkasya'yı",22.32),("aşıp",22.96),("Germanya",23.4),("üzerinden",23.72),("dönmekti.",24.2),
("Üç:",25.12),("Varisi",25.68),("Octavianus,",26.12),("belki",26.96),("hiç",27.28),("Augustus",27.44),("olmazdı.",27.92),
("Ama",28.71),("gerçekte",28.88),("Roma",29.4),("iç",29.72),("savaşa",29.88),("sürüklendi",30.2),("ve",30.96),("Cumhuriyet",31.12),("bir",31.76),("daha",31.89),("geri",32.08),("dönmedi.",32.28)]
CEND=STT
KEY={"MÖ 44.","23","öldürüldü.","3","16","Part","suikast","zorlaşırdı.","Kafkasya'yı","Germanya","Octavianus,","Augustus","gerçekte","iç","savaşa","Cumhuriyet","dönmedi."}
SC=[('k.png',0,3.55,None,None,None,1),
('g1.png',3.55,9.46,'GERÇEKTE','15 MART MÖ 44',"Kaynak: Suetonius, Sezar'ın Hayatı",-1),
('g2.png',9.46,12.97,'GERÇEKTE','18 MART: PART SEFERİ',"Kaynak: Appianos, İç Savaşlar · Suetonius",1),
('d1.png',12.97,19.54,'TAHMİN',None,None,-1),
('d2.png',19.54,25.08,'TAHMİN',None,"Kaynak: Plutarkhos, Sezar'ın Hayatı 58",1),
('d3.png',25.08,28.66,'TAHMİN',None,None,-1),
('s.png',28.66,END,'GERÇEKTE','MÖ 27: AUGUSTUS',"Kaynak: Britannica, Augustus",1)]
CUTS=[s[1] for s in SC[1:]]
DOM=[(PK1,19.54,'1','SUİKAST ZORLAŞIRDI'),(19.54,25.08,'2','PARTLAR\'DAN GERMANYA\'YA'),(25.08,28.66,'3','AUGUSTUS OLMAZDI')]
def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def eob(x):
    x=min(max(x,0),1); c1=1.9; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
# images: cover-fit at 1.12 scale
BS=1.14
imgs=[]
for s in SC:
    im=Image.open(os.path.join(IN,s[0])).convert('RGB')
    sc=max(W*BS/im.width,H*BS/im.height)
    imgs.append(im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS))
# overlay shading
yy=np.arange(H,dtype=np.float32)[:,None]
top=np.clip(1-yy/520,0,1)*0.6
bot=np.clip((yy-950)/700,0,1)*0.72
SH=(1-np.maximum(top,bot))[...,None]*np.ones((1,W,1),np.float32)
xx=np.arange(W,dtype=np.float32)[None,:]
vig=1-0.25*(np.abs(xx-W/2)/(W/2))**3
SH=SH*vig[...,None]
def bgframe(si,t):
    s=SC[si]; im=imgs[si]; u=(t-s[1])/(s[2]-s[1])
    z=1+0.10*(u if s[6]>0 else 1-u)
    lt=t-s[1]; z*=1+0.07*math.exp(-lt*9)  # punch on cut
    cw,ch=W*BS/z,H*BS/z
    cw=min(cw,im.width); ch=min(ch,im.height)
    cx=im.width/2+(30*u*s[6]); cy=im.height/2+(-24*u)
    if si==0 and t<0.6:
        a=(0.6-t)*22; cx+=a*math.sin(t*90); cy+=a*math.cos(t*77)
    x0=min(max(cx-cw/2,0),im.width-cw); y0=min(max(cy-ch/2,0),im.height-ch)
    fr=np.asarray(im.resize((W,H),Image.BILINEAR,box=(x0,y0,x0+cw,y0+ch))).astype(np.float32)
    if si==3 and t<PK1: fr*=0.45+0.55*eo((t-(PK1-0.35))/0.35)
    fr*=SH
    # flash
    for c in [0]+CUTS:
        if 0<=t-c<0.14: fr=fr+(255-fr)*(0.55*(1-(t-c)/0.14))
    return fr
def txt_img(text,font,fill,stroke=10,sc=(0,0,0)):
    b=font.getbbox(text,stroke_width=stroke)
    im=Image.new('RGBA',(b[2]-b[0]+40,b[3]-b[1]+40),(0,0,0,0))
    d=ImageDraw.Draw(im); d.text((20-b[0],20-b[1]),text,font=font,fill=fill+(255,),stroke_width=stroke,stroke_fill=sc+(255,))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.6)))
    out=Image.new('RGBA',(im.width+16,im.height+16),(0,0,0,0)); out.alpha_composite(sh,(10,14)); out.alpha_composite(im,(0,0))
    return out
def fit(text,path,size,maxw):
    f=F(path,size)
    while f.getlength(text)>maxw and size>40: size-=4; f=F(path,size)
    return f
def paste_c(base,im,cx,cy,scale=1.0,alpha=1.0):
    if scale<=0.02 or alpha<=0.01: return
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BILINEAR)
    if alpha<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def pill(text,font,bg,fg,padx=34,pady=16,r=None):
    b=font.getbbox(text); w=b[2]-b[0]+padx*2; h=b[3]-b[1]+pady*2
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],radius=r if r else h//2,fill=bg+(255,))
    d.text((padx-b[0],pady-b[1]),text,font=font,fill=fg+(255,)); return im
# prebuilt
HOOK=[("SEZAR",0.16,170,WHT,700),("3 GÜN DAHA",0.64,170,YEL,880),("YAŞASAYDI,",1.2,150,WHT,1050),("ROMA BUGÜN",2.04,130,WHT,1210),("NASIL OLURDU?",2.64,130,WHT,1360)]
HOOKI=[(txt_img(t,fit(t,BLK,s,960),c,12),st,y) for t,st,s,c,y in HOOK]
def brand():
    p=pill('SEN YORUMLA TV',F(BLK,40),YEL,BLKC,padx=30)
    lg=Image.open(os.environ.get('LOGO','logo.png')).convert('RGBA').resize((p.height+22,p.height+22),Image.LANCZOS)
    m=Image.new('L',lg.size,0); ImageDraw.Draw(m).ellipse([0,0,lg.width-1,lg.height-1],fill=255); lg.putalpha(m)
    out=Image.new('RGBA',(lg.width+p.width-14,lg.height),(0,0,0,0))
    out.alpha_composite(p,(lg.width-24,(lg.height-p.height)//2)); out.alpha_composite(lg,(0,0)); return out
SERIES=brand()
SERNO=txt_img('YA ÖYLE OLSAYDI? '+NO,F(BLK,52),YEL,6)
LAB={'GERÇEKTE':pill('GERÇEKTE',F(BLK,40),RED,WHT),'TAHMİN':pill('TAHMİN',F(BLK,40),WHT,BLKC)}
def stamp(t):
    p=pill(t,F(BLK,76),RED,WHT,padx=40,pady=22,r=18)
    return p.rotate(3,resample=Image.BICUBIC,expand=True)
STAMPS=[stamp(s[4]) if s[4] else None for s in SC]
SRC=[txt_img(s[5],F(SB,30),(235,235,235),3) if s[5] else None for s in SC]
PEKI=[txt_img(PEKI_TXT[0],fit(PEKI_TXT[0],BLK,170,960),WHT,12),txt_img(PEKI_TXT[1],fit(PEKI_TXT[1],BLK,170,960),YEL,12)]
def numbadge(n):
    im=Image.new('RGBA',(300,300),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse([20,20,280,280],fill=YEL+(255,),outline=BLKC+(255,),width=10)
    f=F(BLK,190); b=f.getbbox(n); d.text((150-(b[0]+b[2])/2,150-(b[1]+b[3])/2),n,font=f,fill=BLKC+(255,)); return im
DOMI=[(a,b,numbadge(n),txt_img(k,fit(k,BLK,100,960),WHT,10)) for a,b,n,k in DOM]
SENCE=txt_img('SENCE?',F(BLK,230),YEL,14)
YORUM=pill('SEN YORUMLA',F(BLK,60),RED,WHT,padx=50,pady=26)
HANDLE=txt_img('@senyorumlatv',F(BLK,48),WHT,6)
# caption chunks
chunks=[];cur=[]
for i,(w,st) in enumerate(CW):
    cur.append((w,st)); L=sum(len(x[0]) for x in cur)+len(cur)
    end = w[-1] in '.?!:' or (w[-1]==',' and len(cur)>=2)
    if end or len(cur)>=3 or L>=17: chunks.append(cur); cur=[]
if cur: chunks.append(cur)
CF=F(BLK,88)
def cap_img(ch,ai):
    words=[w for w,_ in ch]; sp=CF.getlength(' ')
    tw=sum(CF.getlength(w) for w in words)+sp*(len(words)-1)
    f=CF
    if tw>940: f=F(BLK,int(88*940/tw)); sp=f.getlength(' '); tw=sum(f.getlength(w) for w in words)+sp*(len(words)-1)
    hgt=f.size+60
    im=Image.new('RGBA',(int(tw)+60,hgt+20),(0,0,0,0)); d=ImageDraw.Draw(im); x=30
    for j,w in enumerate(words):
        col=YEL if j==ai else (WHT if w not in KEY else (255,236,150))
        d.text((x,20),w,font=f,fill=col+(255,),stroke_width=10,stroke_fill=(0,0,0,255)); x+=f.getlength(w)+sp
    return im
capcache={}
def build(t):
    si=max(i for i,s in enumerate(SC) if t>=s[1]); s=SC[si]
    fr=bgframe(si,t)
    im=Image.fromarray(fr.clip(0,255).astype(np.uint8)).convert('RGBA')
    lt=t-s[1]
    # series + label
    paste_c(im,SERIES,W/2,215)
    if s[3]: paste_c(im,LAB[s[3]],W/2,300,eob(lt/0.3))
    if si==0:
        paste_c(im,SERNO,W/2,560,eob(t/0.3))
        for ti,st,y in HOOKI:
            if t>=st: paste_c(im,ti,W/2,y,eob((t-st)/0.22))
    if STAMPS[si] is not None and not (si==6 and t>=STT):
        paste_c(im,STAMPS[si],W/2,430,eob((lt-0.15)/0.3))
    if si==3 and t<PK1:
        paste_c(im,PEKI[0],W/2,760,eob((t-PK0-0.05)/0.25)); paste_c(im,PEKI[1],W/2,940,eob((t-PK0-0.4)/0.25))
    for a,b,nb,kt in DOMI:
        if a<=t<b:
            paste_c(im,nb,W/2,650,eob((t-a)/0.3)); paste_c(im,kt,W/2,880,eob((t-a-0.15)/0.3))
    if t>=STT:
        paste_c(im,SENCE,W/2,800,eob((t-STT)/0.3)); paste_c(im,YORUM,W/2,1030,eob((t-STT-1.35)/0.3)); paste_c(im,HANDLE,W/2,1150,eob((t-STT-1.65)/0.3))
    # captions
    if SC[1][1]<=t<CEND and not (PK0<=t<PK1):
        for k,ch in enumerate(chunks):
            a=ch[0][1]; b=chunks[k+1][0][1] if k+1<len(chunks) else CEND
            if a<=t<b:
                ai=max(j for j,(w,st) in enumerate(ch) if t>=st)
                key=(k,ai)
                if key not in capcache: capcache[key]=cap_img(ch,ai)
                paste_c(im,capcache[key],W/2,1250,0.82+0.18*eob((t-a)/0.15))
                break
    if SRC[si] is not None and not (si==6 and t>=STT):
        paste_c(im,SRC[si],W/2,1385,1,eo((lt-0.3)/0.3))
    return np.asarray(im.convert('RGB'))
def render(fa,fb,path):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    for fi in range(fa,fb): p.stdin.write(build(fi/FPS).tobytes())
    p.stdin.close(); p.wait()
def sfx(path):
    sr=48000; n=int(END*sr); out=np.zeros(n,np.float32); rng=np.random.default_rng(1)
    def whoosh(t0,dur=0.45,g=0.35):
        m=int(dur*sr); x=rng.normal(0,1,m).astype(np.float32)
        # crude band sweep via moving average of varying length
        env=np.sin(np.linspace(0,np.pi,m))**2
        y=np.convolve(x,np.ones(6)/6,'same')-np.convolve(x,np.ones(60)/60,'same')
        i=int(t0*sr)-m//2; i=max(i,0); out[i:i+m]+=(y*env*g)[:n-i]
    def boom(t0,g=0.9):
        m=int(1.2*sr); tt=np.arange(m)/sr; f=55*np.exp(-tt*1.5)+35
        y=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-tt*3.2)+rng.normal(0,1,m)*np.exp(-tt*25)*0.3
        i=int(t0*sr); out[i:i+m]+=(y*g)[:n-i]
    boom(0.0); boom(STT,0.7)
    for c in CUTS: whoosh(c)
    whoosh(PK1,0.35,0.25)
    import wave
    pcm=(np.clip(out,-1,1)*32767).astype(np.int16)
    with wave.open(path,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
if __name__=='__main__':
    m=sys.argv[1]
    if m=='stills':
        for t in map(float,sys.argv[3:]): Image.fromarray(build(t)).save(f'{sys.argv[2]}/k_{t:05.2f}.jpg',quality=85)
    elif m=='sfx': sfx(sys.argv[2])
    else:
        P,PI=int(sys.argv[2]),int(sys.argv[3]); NF=int(round(END*FPS)); per=math.ceil(NF/P)
        render(PI*per,min(NF,(PI+1)*per),sys.argv[4])
