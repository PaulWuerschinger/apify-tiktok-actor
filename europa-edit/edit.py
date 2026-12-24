import cv2,numpy as np,json,os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None; os.environ['OPENCV_IO_MAX_IMAGE_PIXELS']='4000000000'; cv2.setNumThreads(1)
W,H,FPS,BF=1080,1920,30,18; END=60; TOT=int(END*BF+1.5*FPS)
def P(p1,p2): return dict(a=[p1,p2])
# anchors: circle c,r(px frac of width) | two points | box
circ=dict(cx=540,cy=900,r=430)
S=[]
def s(b,d,k,cap=None,**o): S.append(dict(b=b,d=d,k=k,cap=cap,**o))
def C(b,d,k,c,r,cap=None,**o): s(b,d,k,cap,m=('c',c,r),z=(b-8)/10 if b<20 else (b-54)/4,**o)
s(0,4,'nasa/iss029e021987_L',m=('cover',.5,.5,1.0),hit='boom',z0=1.12,z1=1.0)
s(4,4,'nasa/iss040e080962_L',m=('cover',.55,.5,1.0),z0=1.0,z1=1.10,title='EUROPA')
C(8,2,'T.30',(.497,.5),.442,hit='boom'); C(10,2,'T.3',(.508,.505),.398,'PRAG · 1410'); C(12,2,'T.6',(.51,.465),.41,'LONDON · 1859',fill=.22); C(14,2,'T.21',(.495,.46),.36,None,sx=1.25); C(16,2,'T.35',(.494,.588),.078,'PARIS · 1225')
def E(b,d,k,x,y,w,cap,**o): s(b,d,k,cap,m=('plat',x,y,w),**o)
E(18,1,'T.12',.503,.42,.473,'PARIS · 1888',bw=1,hit='boom');E(19,1,'T.13',.503,.565,.565,'1888',bw=1);E(20,1,'T.14',.523,.69,.425,'1888',bw=1);E(21,1,'T.15',.503,.73,.375,'1889',bw=1);E(22,1,'T.16',.485,.665,.26,'1889',bw=1,f=.80);E(23,1,'T.27',.468,.59,.135,'1900');E(24,2,'T.32',.49,.665,.40,'HEUTE',hit='boom')
s(26,1,'T.9',None,m=('pt',(.34,.07),.83)); s(27,1,'T.31','PISA',m=('pt',(.57,.155),.70))
s(28,4,'film','LA CIOTAT · LUMIÈRE 1897',film=1,bw=1,hit='boom')
s(32,2,'T.19','NORMANDIE · 6. JUNI 1944',m=('cover',.40,.5,1.0),bw=1,hit='braam',z0=1,z1=1.09)
def K(b,d,k,x1,x2,y,cap,**o): s(b,d,k,cap,m=('seg',x1,x2,y,400,680,420),chain=(34,4),**o)
K(34,1,'d11.3',.589,.661,.156,'KÖLN · 1945',bw=1,hit='boom');K(35,1,'d11.12',.328,.50,.044,'KÖLN · 1946',bw=1);K(36,2,'T.20',.3495,.466,.111,'KÖLN · HEUTE',hit='boom')
def G(b,d,k,x1,x2,y,cap,**o): s(b,d,k,cap,m=('seg',x1,x2,y,60,1020,840),chain=(38,6),**o)
G(38,1,'c0.3',.36,.715,.475,'BERLIN · 1945',bw=1,stretch=1,crop=(.065,.055,.98,.97),hit='boom');G(39,1,'c1.3',.255,.665,.40,'BERLIN · APRIL 1989',bw=1);G(40,2,'c1.1',.255,.685,.455,'BERLIN · NOVEMBER 1989',hit='boom');G(42,2,'T.7',.125,.885,.385,'BERLIN · HEUTE',hit='braam')
s(44,1,'T.10','ROM',m=('seg',.085,.92,.80,-60,2240,1450),chain=(44,2),hit='boom');s(45,1,'T.11','ROM',m=('seg',.11,.87,.88,-60,2240,1450),chain=(44,2))
def F(b,d,k,e1,e2,cap,**o): s(b,d,k,cap,m=('eyes',e1,e2),chain=(46,8),**o)
F(46,1,'T.8',(.302,.249),(.432,.245),'HADRIAN',hit='boom');F(47,1,'T.4',(.54,.122),(.58,.122),'AUGUSTUS');F(48,1,'T.33',(.4255,.175),(.525,.175),'VENUS VON MILO');F(49,1,'T.23',(.467,.19),(.514,.185),'DAVID')
F(50,1,'T.1',(.359,.25),(.4875,.243),'DÜRER · 1500',hit='boom');F(51,1,'T.24',(.397,.2306),(.5006,.229),'DA VINCI · 1503');F(52,.5,'T.0',(.342,.3757),(.462,.3945),'VERMEER · 1665');F(52.5,.5,'T.28',(.479,.283),(.584,.282),'REMBRANDT · 1659');F(53,1,'T.34',(.357,.371),(.537,.379),'VAN GOGH · 1887')
q=[('T.30',(.497,.5),.442,1),('T.3',(.508,.505),.398,1),('T.6',(.51,.465),.41,1),('T.21',(.495,.46),.36,1.25),('T.35',(.494,.588),.078,1)]
for i in range(8): k,c,r,sx=q[i%5]; C(54+i*.25,.25,k,c,r,None,sx=sx,fill=.22 if k=='T.6' else 1.)
s(56,99,'stars',stars=1,hit='braam')
json.dump([{k:v for k,v in x.items() if k in('b','hit')} for x in S],open('timeline.json','w'))
def load(x):
    k=x['k']; f=f'dl/{k}.jpg' if '/' in k else f'dl/full/{k}.jpg'
    im=cv2.imread(f); h,w=im.shape[:2]
    if 'crop' in x:
        a,b,c,d=x['crop']; # keep coords: blank outside replaced by border replicate
        y0,y1,x0,x1=int(b*h),int(d*h),int(a*w),int(c*w); im=cv2.copyMakeBorder(im[y0:y1,x0:x1],y0,h-y1,x0,w-x1,cv2.BORDER_REPLICATE)
    if x.get('stretch'):
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); lo,hi=np.percentile(g,[.5,97]); g=np.clip((g.astype(np.float32)-lo)/(hi-lo),0,1)**1.7*235; im=cv2.cvtColor(g.astype(np.uint8),cv2.COLOR_GRAY2BGR)
    return im
Q=1.12; CW,CH=int(W*1.3*Q),int(H*1.3*Q)   # canvas: 1.3x frame area at 1.12x density
def base(x):
    "affine image px -> frame px"
    im=load(x); h,w=im.shape[:2]; m=x['m']; R=0; sx=x.get('sx',1)
    if m[0]=='cover': sc=max(W/w,H/h)*m[3]*1.02; A=np.array([[sc,0,W/2-m[1]*w*sc],[0,sc,H/2-m[2]*h*sc]])
    elif m[0]=='c':
        sc=circ['r']/(m[2]*w); 
        if sx!=1: sc*=.86
        A=np.array([[sc*sx,0,circ['cx']-m[1][0]*w*sc*sx],[0,sc,circ['cy']-m[1][1]*h*sc]])
    elif m[0]=='plat':
        u=min(1,(x['b']-18)/5.); tw=(760*(1-u)+440*u)*x.get('f',1); sc=tw/(m[3]*w); ty=1230*(1-u)+1400*u; A=np.array([[sc,0,540-m[1]*w*sc],[0,sc,ty-m[2]*h*sc]])
    elif m[0]=='pt': sc=m[2]; A=np.array([[sc,0,540-m[1][0]*w*sc],[0,sc,210-m[1][1]*h*sc]])
    elif m[0]=='seg': _,x1,x2,y,X1,X2,Y=m; sc=(X2-X1)/((x2-x1)*w); A=np.array([[sc,0,X1-x1*w*sc],[0,sc,Y-y*h*sc]])
    elif m[0]=='eyes':
        p=np.array([m[1][0]*w,m[1][1]*h]);r=np.array([m[2][0]*w,m[2][1]*h]);d=r-p; c=complex(260,0)/complex(*d); A=np.array([[c.real,-c.imag,0],[c.imag,c.real,0]]); A[:,2]=np.array([410,800])-A[:,:2]@p
    return im,A
def canvas(x):
    im,A=base(x); h,w=im.shape[:2]; sc=np.hypot(A[0,0],A[1,0])*Q
    if sc<.7: f=sc*1.0; im2=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); D=np.diag([w/im2.shape[1],h/im2.shape[0],1.]); im=im2
    else: D=np.eye(3)
    T=np.array([[Q,0,.15*W*Q],[0,Q,.15*H*Q],[0,0,1.]])@np.vstack([A,[0,0,1]])@D
    inter=cv2.INTER_CUBIC
    out=cv2.warpAffine(im,T[:2],(CW,CH),flags=inter,borderMode=cv2.BORDER_REPLICATE)
    msk=cv2.warpAffine(np.full(im.shape[:2],255,np.uint8),T[:2],(CW,CH),flags=cv2.INTER_LINEAR)
    if msk.min()<255:
        bl=cv2.GaussianBlur(cv2.resize(out,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),14); bl=cv2.resize(bl,(CW,CH),interpolation=cv2.INTER_CUBIC)
        e=cv2.erode(cv2.copyMakeBorder(msk,1,1,1,1,cv2.BORDER_REPLICATE),np.ones((3,3)),iterations=1)[1:-1,1:-1]
        d=cv2.distanceTransform((np.pad(e,((60,60),(60,60)),'edge')>250).astype(np.uint8),cv2.DIST_L2,3)[60:-60,60:-60]; a=np.clip(d/90,0,1)[...,None]; a=a*a*(3-2*a)
        out=(out*a+bl*x.get('fill',1.)*(1-a)).astype(np.uint8)
    if sc>1.6: # soft archive scans: mild local contrast
        g=cv2.GaussianBlur(out,(0,0),6); out=cv2.addWeighted(out,1.35,g,-.35,0)
    return out
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=1-.62*np.clip((((xx-W/2)/(W*.80))**2+((yy-H/2)/(H*.72))**2),0,1)**1.4; vig=vig[...,None].astype(np.float32)
rg=np.random.default_rng(1); grain=[cv2.GaussianBlur(rg.normal(0,1,(H//2+80,W//2+80)).astype(np.float32),(0,0),.7) for _ in range(5)]
def curve(v): v=np.clip(v,0,1); return v*.86+.14*(v*v*(3-2*v))*1.0
def look(f,bw,n,gain=1.):
    f=f.astype(np.float32)/255; l=(f@np.array([.114,.587,.299],np.float32))[...,None]
    if bw: f=l*np.array([.955,.985,1.01],np.float32); g=.055; gain*=1+.035*np.sin(n*2.1)*np.cos(n*.7)
    else: f=l+(f-l)*.74; g=.032
    sh=(1-l)**2; f=f+sh*np.array([.028,.012,-.012],np.float32)+(l**1.5)*np.array([-.045,.0,.03],np.float32)
    f=np.clip(f,0,1); f=f*f*(3-2*f)*.55+f*.45
    b=cv2.resize(np.clip(f-.62,0,1),(W//8,H//8),interpolation=cv2.INTER_AREA); f=f+cv2.resize(cv2.GaussianBlur(b,(0,0),9),(W,H))*.55
    o=n*37%60; G=cv2.resize(grain[n%5][o:o+H//2,(n*53)%60:(n*53)%60+W//2],(W,H))[...,None]
    return np.clip(f*vig*gain+G*g*(1-.4*l),0,1)
def font(sz,wt=500):
    f=ImageFont.truetype('cinzel.ttf',sz); f.set_variation_by_axes([wt]); return f
def text(t,sz,sp,y,wt=500):
    f=font(sz,wt); w=[f.getlength(c) for c in t]; tot=sum(w)+sp*(len(t)-1); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); x=(W-tot)/2
    for c,cw in zip(t,w): d.text((x,y),c,font=f,fill=255); x+=cw+sp
    return np.asarray(im,np.float32)/255
_tc={}
def txt(f,t,sz,sp,y,a,wt=500):
    if a<=0: return f
    k=(t,sz,round(sp,1),y,wt)
    if k not in _tc: _tc[k]=text(t,sz,sp,y,wt)
    m=_tc[k]; s=cv2.GaussianBlur(m,(0,0),16)[...,None]; s2=cv2.GaussianBlur(m,(0,0),4)[...,None]; f=f*(1-np.clip(s*2.4+s2*.7,0,.80)*a); m=m[...,None]*a; return f*(1-m)+m*np.array([.86,.95,1.],np.float32)
def star(n,t):
    f=np.zeros((H,W,3),np.float32); f[:]=np.array([.60,.20,.0]); f*=.55
    e=1-np.exp(-t*2.2); im=np.zeros((H,W),np.uint8); R=circ['r']*1.10
    for i in range(12):
        if t<i*.05: continue
        p=min(1,(t-i*.05)/.25); p=1-(1-p)**3; an=-np.pi/2+i*np.pi/6; c=(540+R*.92*np.cos(an),900+R*.92*np.sin(an)); r=68*p*(1.25-.25*p)
        pts=[(c[0]+(r if j%2==0 else r*.382)*np.cos(-np.pi/2+j*np.pi/5),c[1]+(r if j%2==0 else r*.382)*np.sin(-np.pi/2+j*np.pi/5)) for j in range(10)]
        cv2.fillPoly(im,[np.round(np.array(pts)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    m=im.astype(np.float32)[...,None]/255; gl=cv2.GaussianBlur(m[...,0],(0,0),30)[...,None]
    f=f*(1-m)+m*np.array([.0,.80,1.]); return np.clip(f+gl*np.array([.0,.25,.4])*.8,0,1)*255
def filmframes():
    d='dl/film/fr'; return sorted(os.listdir(d)) if os.path.isdir(d) else []
def render(i0,i1,out):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for n in range(i0,i1): p.stdin.write((frame(n)*255).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait()==0
_c={}
def frame(n):
    b=n/BF; x=[q for q in S if q['b']<=b+1e-6][-1]; t=(b-x['b'])*BF/FPS; u=(b-x['b'])/x['d']; k=id(x)
    if x.get('stars'): f=star(n,t)
    elif x.get('film'):
        fr=filmframes(); j=min(len(fr)-1,int(u*len(fr))); im=cv2.imread('dl/film/fr/'+fr[j]); z=1.01+.10*u+.03*np.exp(-(u*9%1)*4); M=np.array([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)+2*np.sin(n*1.7)]]); f=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    else:
        if k not in _c: _c.clear(); _c[k]=canvas(x)
        m=x['m'][0]; px,py=540,960
        if 'z0' in x: e=u*u*(3-2*u)*.4+u*.6; z=x['z0']+(x['z1']-x['z0'])*e
        elif m=='c': z=1+.12*((b-8)/10 if b<20 else (b-54)/2); py=900
        elif 'chain' in x: z=1+.09*(b-x['chain'][0])/x['chain'][1]; px,py={'eyes':(540,860),'seg':(540,840)}[m]
        elif m=='plat': z=1.05-.05*min(1,(b-18)/8); py=1400
        else: z=1+.05*(b-26)/2; py=210
        z*=1+.035*np.exp(-t*14)                       # cut punch
        sh=(9*np.exp(-t*9) if x.get('hit') else 0); dx,dy=sh*np.sin(n*2.9),sh*np.cos(n*3.7)
        if x.get('bw'): dx+=.9*np.sin(n*1.3); dy+=1.3*np.sin(n*2.3+1)
        s_=z/Q; M=np.array([[s_,0,px-z*(px+.15*W)+dx],[0,s_,py-z*(py+.15*H)+dy]])
        f=cv2.warpAffine(_c[k],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    g=1.; 
    if x.get('hit'): g+=(.55 if x['hit']=='braam' else .28)*np.exp(-t*11)
    if b<2: g*=(b/2)**1.3
    if n>TOT-36: g*=max(0,(TOT-1-n)/35)
    f=look(f,x.get('bw'),n,g)
    if x.get('cap'): f=txt(f,x['cap'],50,7,1490,min(1,t/.06),700)
    if x.get('title'): a=np.clip((u-.12)/.3,0,1)*np.clip((1-u)/.08,0,1); f=txt(f,x['title'],128,round(16+14*u,0),830,a,500)
    if x.get('stars'):
        fd=max(0,min(1,(TOT-1-n)/35)); f=txt(f,'EUROPA',96,14,830,np.clip((t-.6)/.5,0,1)*fd); f=txt(f,'IN VIELFALT GEEINT',36,8,960,np.clip((t-1.2)/.5,0,1)*fd,600)
    return f.astype(np.float32)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        L=[]
        for x in S:
            if x.get('film') and not filmframes(): continue
            n=int(x['b']*BF)+ (75 if x.get('stars') else 50 if x.get('title') else min(9,int(x['d']*BF)-1) if x['b']>0 else 60); L.append(cv2.resize((frame(n)*255).astype(np.uint8),(216,384),interpolation=cv2.INTER_AREA))
        L+= [L[0]*0]*(-len(L)%10); cv2.imwrite('sheet.png',np.vstack([np.hstack(L[i:i+10]) for i in range(0,len(L),10)]))
    else: render(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
