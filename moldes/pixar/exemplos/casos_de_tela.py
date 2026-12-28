"""Três casos difíceis do vídeo aprovado, em código, para ler e adaptar quando o telas.py não resolver. arte(w, h, p) -> imagem, como as funções do telas.py.
  tv(ent, sai, arte)    TV maior que o quadro: não há 4 cantos para rastrear, então valem as retas de cima e de baixo
  cel(ent, sai, arte)   tela verde coberta de faíscas e com o polegar por cima
  placa(quadro, regiao) letras sem sentido num letreiro: escreve a palavra certa dentro do painel escuro"""
import subprocess
import cv2,numpy as np
def tv(ent,sai,arte):
    """a TV passa das bordas do quadro; em vez do rastreio de 4 cantos, retas de cima e de baixo da tela verde (câmera parada) e só o deslocamento lateral no chicote"""
    c=cv2.VideoCapture(str(ent));F=[]
    while True:
        ok,q=c.read()
        if not ok: break
        F.append(q)
    h,w=F[0].shape[:2];A=[]
    for q in F:
        q=q.astype(np.float32);A.append(np.clip((q[...,1]-np.maximum(q[...,0],q[...,2])-18)/60,0,1))
    ar=np.array([a.mean() for a in A]);par=[i for i,a in enumerate(A) if ar[i]>.85*ar.max()];med=np.median(np.stack([A[i] for i in par]),0)>.5
    X=[x for x in range(20,w-20,10) if med[:,x].sum()>h*.1];ct=np.polyfit(X,[np.argmax(med[:,x]) for x in X],1);cb=np.polyfit(X,[h-np.argmax(med[::-1,x]) for x in X],1);m=int(w*.04)
    y=lambda c_,x:float(np.polyval(c_,x));Q0=np.float32([[-m,y(ct,-m)-4],[w+m,y(ct,w+m)-4],[w+m,y(cb,w+m)+4],[-m,y(cb,-m)+4]]);cw=1200;ch=int(cw*(Q0[3,1]-Q0[0,1]+Q0[2,1]-Q0[1,1])/2/(w+2*m));dx=[]
    for i,a in enumerate(A):
        v=np.where(a[int(h*.2):int(h*.7)].mean(0)>.18)[0]
        dx.append(0. if i in par or len(v)<8 else float(v[0]+m) if v[0]>w-v[-1] else float(v[-1]-w-m))
    g=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",str(sai)],stdin=subprocess.PIPE);ref=np.median(np.stack([F[i] for i in par[::4]]),0).max(2)
    for i,(q,a) in enumerate(zip(F,A)):
        q=q.astype(np.float32);d_=q.copy();d_[...,1]=np.minimum(q[...,1],np.maximum(q[...,0],q[...,2])*1.03)
        if a.max()>.3:
            cn=cv2.cvtColor(np.asarray(arte(cw,ch,min(1,.2+i/len(F))).convert("RGB")),cv2.COLOR_RGB2BGR)
            H=cv2.getPerspectiveTransform(np.float32([[0,0],[cw,0],[cw,ch],[0,ch]]),Q0+np.float32([dx[i],0]));k=cv2.warpPerspective(cn,H,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            b=int(max(1,abs(dx[i]-dx[max(0,i-1)])*.5,abs(dx[min(len(dx)-1,i+1)]-dx[i])*.5));k=cv2.blur(k,(min(b,240),1)) if b>2 else cv2.GaussianBlur(k,(0,0),1.1)
            al=cv2.GaussianBlur(a,(0,0),1.2)[...,None];lz=np.clip(q.min(2)-40,0,255)[...,None]*.35;d_=d_*(1-al)+np.clip(k*.92+lz,0,255)*al
        g.stdin.write(np.clip(d_,0,255).astype(np.uint8).tobytes())
    g.stdin.close();g.wait();print("tv",len(par),"parados; dx",[round(x) for x in dx if x][:12])
def cel(ent,sai,arte):
    """tela verde coberta por faíscas; cantos pelas retas das 4 bordas, polegar por cima, faíscas recolocadas sobre a arte"""
    c=cv2.VideoCapture(str(ent));F=[]
    while True:
        ok,q=c.read()
        if not ok: break
        F.append(q)
    h,w=F[0].shape[:2];Q=[];el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    for q in F:
        b,g,r=[x.astype(np.int16) for x in cv2.split(q)];m=((g>b+45)&(g>r-10)&(g>90)).astype(np.uint8);m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,el(9)),cv2.MORPH_CLOSE,el(41))
        ct=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea,default=None)
        if ct is None or cv2.contourArea(ct)<h*w*.02: Q.append(None);continue
        hu=cv2.convexHull(ct);ap=hu
        for e in np.arange(.01,.12,.005):
            ap=cv2.approxPolyDP(hu,e*cv2.arcLength(hu,True),True)
            if len(ap)<=4: break
        P=ap[:,0].astype(np.float32)
        if len(P)!=4: Q.append(None);continue
        P=P[np.argsort(P[:,1])];P=np.float32([*sorted(P[:2].tolist()),*sorted(P[2:].tolist(),reverse=True)]);pt=hu[:,0].astype(np.float32);pt=np.concatenate([np.linspace(a,b_,max(2,int(np.hypot(*(b_-a))/3))) for a,b_ in zip(pt,np.roll(pt,-1,0))]);L=[]
        for a,b_ in zip(P,np.roll(P,-1,0)):
            d=b_-a;n=np.hypot(*d);u=(pt-a)@d/n**2;ds=np.abs((pt-a)@np.float32([-d[1],d[0]])/n);v=pt[(u>.2)&(u<.8)&(ds<.09*n)]
            L.append(cv2.fitLine(v if len(v)>5 else np.float32([a,b_]),cv2.DIST_HUBER,0,.01,.01).ravel())
        X=[]
        for l1,l2 in zip([L[3]]+L[:3],L): t=np.linalg.solve(np.float64([[l1[0],-l2[0]],[l1[1],-l2[1]]]),np.float64([l2[2]-l1[2],l2[3]-l1[3]]));X.append([l1[2]+t[0]*l1[0],l1[3]+t[0]*l1[1]])
        Q.append(np.float32(X))
    ok=[i for i,x in enumerate(Q) if x is not None];A=np.stack([Q[i] for i in ok]).reshape(len(ok),8);A=np.stack([np.interp(range(len(F)),ok,A[:,k]) for k in range(8)],1)
    A=np.stack([np.median(A[max(0,i-4):i+5],0) for i in range(len(A))]);k=np.exp(-.5*(np.arange(-5,6)/2.2)**2);k/=k.sum();A=np.stack([np.convolve(np.pad(A[:,j],5,mode="edge"),k,"valid") for j in range(8)],1).reshape(-1,4,2).astype(np.float32)
    G0=np.median(F[2][int(A[2][:,1].mean())-40:int(A[2][:,1].mean())+40,int(A[2][:,0].mean())-40:int(A[2][:,0].mean())+40].reshape(-1,3),0);cw=900;lg=np.hypot(*(A[0][1]-A[0][0]));al=np.hypot(*(A[0][3]-A[0][0]));ch=int(cw*al/lg);mr=np.zeros((ch,cw),np.uint8);R_=int(cw*.1);cv2.rectangle(mr,(R_,2),(cw-R_,ch-3),255,-1);cv2.rectangle(mr,(2,R_),(cw-3,ch-R_),255,-1);[cv2.circle(mr,c_,R_-2,255,-1) for c_ in ((R_,R_),(cw-R_,R_),(R_,ch-R_),(cw-R_,ch-R_))]
    gp=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",str(sai)],stdin=subprocess.PIPE)
    for i,q in enumerate(F):
        x=q.astype(np.float32);H=cv2.getPerspectiveTransform(np.float32([[0,0],[cw,0],[cw,ch],[0,ch]]),A[i]);art=cv2.cvtColor(np.asarray(arte(cw,ch,min(1,.15+i/len(F)*1.6)).convert("RGB")),cv2.COLOR_RGB2BGR)
        ar=cv2.warpPerspective(art,H,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)*.9;ma=cv2.warpPerspective(mr,H,(w,h),flags=cv2.INTER_LINEAR);ma=cv2.GaussianBlur(cv2.dilate(ma,el(3)),(0,0),1.1).astype(np.float32)/255
        ded=((x[...,2]>x[...,1]*1.3)&(x[...,2]>60)).astype(np.uint8);ded=cv2.morphologyEx(ded,cv2.MORPH_OPEN,el(25));n_,lb,st,_=cv2.connectedComponentsWithStats(ded);dk=np.zeros((h,w),np.float32)
        for j in range(1,n_):
            if st[j,1]+st[j,3]>h*.78 and st[j,4]>2500: dk[lb==j]=1
        dk=cv2.GaussianBlur(cv2.dilate(dk,el(5)),(0,0),1.3);a_=(ma*(1-dk))[...,None]
        sp=np.clip((x[...,2]-G0[2]-22)/190,0,1);sp=(sp*(1-cv2.GaussianBlur(cv2.dilate(dk,el(61)),(0,0),8)))[...,None]*.9;ouro=np.float32([70,185,255]);dentro=ar*(1-sp)+ouro*sp;ds=x.copy();ds[...,1]=np.minimum(x[...,1],np.maximum(x[...,2],x[...,0])*1.02);y=ds*(1-a_)+dentro*a_
        gp.stdin.write(np.clip(y,0,255).astype(np.uint8).tobytes())
    gp.stdin.close();gp.wait();print("celular",len(ok),"de",len(F),"quadros; cantos",A[0].round().tolist())
def placa(q,R_):
    """letreiro do teto do táxi: troca as letras sem sentido por TÁXI dentro do painel escuro (acha o painel em cada quadro)"""
    from PIL import Image,ImageDraw,ImageFont
    h,w=q.shape[:2];x0,y0,x1,y1=int(R_[0]*w),int(R_[1]*h),int(R_[2]*w),int(R_[3]*h);z=q[y0:y1,x0:x1];v=z.max(2);C=[]
    for lim in (105,120,90):
        for kx in (9,15,5):
            m=cv2.morphologyEx((v<lim).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,kx),np.uint8));n,lb,st,_=cv2.connectedComponentsWithStats(m);C+=[tuple(st[j,:5]) for j in range(1,n) if st[j,4]>.7*st[j,2]*st[j,3] and 1.7<st[j,2]/st[j,3]<4.2 and w*.055<st[j,2]<w*.17]
        if C: break
    if not C: placa.sem=getattr(placa,"sem",0)+1;return q
    X,Y,L,A=max(C,key=lambda c:c[4])[:4];ps=z[Y:Y+A,X:X+L];cor=np.median(ps[ps.max(2)<lim],0);e=4;t=Image.new("RGB",(L*e,A*e),tuple(int(x) for x in cor));d=ImageDraw.Draw(t);f=ImageFont.truetype("fontes/Inter-Bold.ttf",int(A*e*.78));d.text((L*e/2,A*e*.5),"TAXI",font=f,fill=(214,218,220),anchor="mm")
    k=np.zeros(z.shape[:2],np.float32);k[Y+1:Y+A-1,X+1:X+L-1]=1;k=cv2.GaussianBlur(k,(0,0),.8)[...,None];y=z.astype(np.float32);y[Y:Y+A,X:X+L]=cv2.GaussianBlur(np.asarray(t.resize((L,A),Image.LANCZOS)),(0,0),.7);o=q.copy();o[y0:y1,x0:x1]=(z*(1-k)+y*k).astype(np.uint8);return o
