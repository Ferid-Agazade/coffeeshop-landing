import numpy as np,cv2 as c, subprocess as sp, os
from math import sin,cos,pi
os.chdir(os.path.dirname(os.path.abspath(__file__)))
c.setNumThreads(4)
images=[c.imread(p+'.png')[:,i:i+556].copy() for p in ['3e6d646a','32d41ae3','079afe52','70dfd38a'] for i in [0,558,1116]]
def ice(u):
 a=c.resize(images[10],(460,990))[25:966]
 b=images[3].copy()
 blend=np.clip((148-abs(np.arange(460)-230))/15,0,1)[None,:,None]; b[:,48:508]=a*blend+b[:,48:508]*(1-blend)
 # Preserve the photographed rim and base
 w=np.clip(np.minimum(np.arange(941)-70,814-np.arange(941))/22,0,1)[:,None,None]
 b=(b*w+images[3]*(1-w)).astype('uint8')
 polys=[[(171,627),(205,610),(376,639),(389,769),(362,808),(211,804),(178,781)],[(174,461),(354,449),(401,477),(390,634),(350,646),(172,609)],[(157,313),(247,274),(366,297),(360,447),(184,466),(157,445)],[(179,146),(326,87),(393,115),(408,264),(209,298)]]
 for i,p in enumerate(polys):
  m=np.zeros(b.shape[:2],np.uint8);c.fillConvexPoly(m,np.array(p),255)
  t=(u*3-i*.62)/.73
  if t<0:continue
  dy=-(max(y for x,y in p)+8)*(1-t*t) if t<1 else -13*abs(sin(14*(t-1)))*np.exp(-8*(t-1))
  M=c.getRotationMatrix2D(tuple(map(float,np.mean(p,0))),max(0,1-t)*(19 if i%2 else -22),1)
  M[1,2]+=dy
  f=c.warpAffine(np.dstack([images[3],c.GaussianBlur(m,(9,9),2)]),M,(556,941))
  if t<1:f=c.blur(f,(1,1+int(14*t)))
  alpha=f[:,:,3:]/255.
  b=(b*(1-alpha)+f[:,:,:3]*alpha).astype('uint8')
 return b
def droplet(a,u):
 x=int(270+9*sin(u*6));y=int(210+455*u**1.45)
 Y,X=np.mgrid[-55:55,-40:40].astype('f')
 U=X/24;V=Y/np.where(Y<0,40.,28.)
 R=U**2*(1-.42*V)+V**2
 z=np.sqrt(np.maximum(0,1-R))
 col=c.remap(a,(x+X*(1-3*z)).astype('f'),(y+Y*(1-3*z)-60*z).astype('f'),1)
 light=220*np.exp(-((U-.42)**2+(V+.62)**2)*95)+140*np.exp(-((U+.3)**2+(V-.72)**2)*15)
 col=col*(.48+.54*z[:,:,None])+light[:,:,None]+65*np.exp(-((R-.94)*22)**2)[:,:,None]
 m=np.clip((1-R)*16,0,1)[:,:,None]
 roi=a[y-55:y+55,x-40:x+40]
 roi[:]=np.clip(col*m+roi*(1-m),0,255)
def render(k,u):
 a=ice(u) if k==3 else images[k]
 zoom={0:1.05+.21*u,9:1.32-.18*u,1:1.14+.18*u,2:1.18-.15*u,3:1.01+.035*u,4:1.08+.21*u,5:1.06+.23*u,11:1.11+.13*u,6:1.03+.19*u,7:1.25+.14*u,8:1.38-.16*u}[k]
 cy={4:415-48*u,5:447+86*u,7:388-25*u,8:571-176*u,2:415+48*u}.get(k,470)
 cy=np.clip(cy,467/zoom,940-467/zoom)
 Y,X=np.mgrid[0:320,0:180].astype('f')
 x=278+(X-89.5)*2.90/zoom+7*sin(u*3+k)
 y=cy+(Y-159.5)*2.90/zoom
 def mask(cx,cy,w,h):return np.exp(-((x-cx)/w)**4-((y-cy)/h)**4)
 dx=x*0;dy=y*0
 if k in [0,9,1,4,5,6,7]:
  cx,end,width={0:(275,450,55),9:(280-y*.195,480,29),1:(268,440,24),4:(282,300,22),5:(276,236,17),6:(273,258,17),7:(292,136,8)}[k]
  m=mask(cx,0,width,end)
  dx+=m*3*sin(u*11)
  dy+=m*8*np.sin(.037*y-19*u)
 if k in [0,1,9]:
  cx,cy0,r,h={0:(266,522,132,77),1:(273,464,219,169),9:(189,485,155,91)}[k]
  A=x-cx; B=(y-cy0)*1.32
  m=mask(cx,cy0,r,h)
  angle=m*((u-.5)*(.47 if k==1 else .28)+.045*np.sin(np.hypot(A,B)*.065-u*15))
  if k!=0:angle*=np.clip((y-cy0+35)/60,0,1) + np.clip((cy0-25-y)/60,0,1)*np.clip((abs(x-(268 if k==1 else 280-y*.195))-32)/95,0,1)
  dx+=A*(np.cos(angle)-1)-B*np.sin(angle)
  dy+=(B*(np.cos(angle)-1)+A*np.sin(angle))/1.32
  if k==0:dy+=m*21*(u-.5)
 if k==2:
  m=np.clip((284-y)/116,0,1)
  dx+=m*21*np.sin(y*.021+6*u+x*.009)
  dy+=m*95*u
 if k==4:dy+=mask(278,497,137,182)*118*(u-.5)
 if k in [5,7]:
  m=mask(271,515 if k==5 else 355,169 if k==5 else 128,187 if k==5 else 71)
  dy+=m*(.5-u)*(108 if k==5 else 64)
  dx+=m*12*np.sin(y*.029+u*4+x*.017)
 b=c.remap(a,c.resize((x+dx).astype("f"),(1080,1920)),c.resize((y+dy).astype("f"),(1080,1920)),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT)
 def project(X,Y):return int(540+(X-278-7*sin(u*3+k))*zoom*2.076),int(960+(Y-cy)*zoom*2.076)
 rng=np.random.default_rng(246)
 if k==2:
  for X,Y,T,R in rng.uniform(size=(230,4)):
   v=max(0,(T*.86-u)*2.1)
   p=project(84+X*382+v*27,370+Y*146-600*v*v)
   c.ellipse(b,p,(1+int(R*3),2+int(R*3+v*6)),int(X*150),0,360,(17,39,80),-1,c.LINE_AA)
 if k in [6,7,8]:
  for X,Y,T,R in rng.uniform(size=(240,4)):
   y1=790-(Y*500+u*(230+T*510))%500
   if y1< (338 if k==6 else 390):continue
   p=project(151+X*245+3*sin(u*10+Y*15),y1)
   r=1+int(R**3*5)
   c.circle(b,p,r,(91,165,222),1,c.LINE_AA)
   c.circle(b,(p[0]+r//2,p[1]-r//2),1,(229,251,255),-1,c.LINE_AA)
 if k==11:
  # refractive bead in sensor coordinates
  roi=b[400:1341,260:816]
  droplet(roi,u)
 return b
if __name__=='__main__':
 for name,seq in [('01_mocha',[(0,180),(9,115),(1,185),(2,240)]),('02_iced_latte',[(3,180),(4,115),(5,185),(11,240)]),('03_signature',[(6,180),(7,300),(8,240)])]:

  proc=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p,noise=alls=2:allf=t','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','7','-preset','veryfast','-crf','15','-movflags','+faststart','../reel_'+name+'.mp4'],stdin=sp.PIPE)
  for k,n in seq:
   for i in range(n):
    frame=render(k,i/(n-1))
    proc.stdin.write(frame)
   print(name,k,flush=True)
  proc.stdin.close()
  assert proc.wait()==0




