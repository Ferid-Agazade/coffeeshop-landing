"""python scripts/ember_render/render.py --reels [mocha ...] for paired web and portrait loops."""
import argparse, json, math, subprocess as sp, tempfile
from pathlib import Path
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '.eb-check' / 'masters60'
SITE = ROOT / 'sites_workspace/ember-bloom-original'
DEST = [SITE, ROOT, SITE.parent/'ember-bloom']
NAMES = {'iced-latte':600, 'mocha':600, 'matcha':480, 'cherry-espresso':480}
cv.setNumThreads(5)

def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
        'stream=width,height,display_aspect_ratio,codec_name,r_frame_rate,bit_rate,nb_frames,duration',
        '-of','json',str(p)]))['streams'][0]

def fluid(name):
    # Solve passive tracer transport in the liquid only. Tangential velocity
    # vanishes near walls. Integrate backwards through paired vortex cells.
    hot = name == 'mocha'
    left,top,w,h = (730,134,740,352) if hot else (953 if name=='iced-latte' else 927,250 if name=='iced-latte' else 315,390,428)
    y,x = np.indices((h,w),np.float32)
    if hot:
        u,v = x/(w/2)-1,y/(h/2)-1
        omega = np.maximum(0,1-(u*u+v*v)*1.18)**2
        vx,vy = -v*omega*370,u*omega*176
    else:
        psi = np.zeros_like(x)
        for cx,cy,r,s in [(106,134,70,1),(242,144,76,-1),(176,260,80,.9),
                          (292,297,54,-.75),(88,322,44,-.55),(172,85,35,.48)]:
            psi += s*r*r*np.exp(-((x-cx)**2+(y-cy)**2)/(2*r*r))
        psi *= (np.sin(np.pi*x/(w-1))*np.sin(np.pi*y/(h-1)))**2
        vx,vy = np.gradient(psi)
        vy = -vy
    def integrate(amount):
        a,b = x.copy(),y.copy()
        for _ in range(10):
            dx = cv.remap(vx,a,b,cv.INTER_LINEAR)
            dy = cv.remap(vy,a,b,cv.INTER_LINEAR)
            a += dx*(amount/10)
            b += dy*(amount/10)
        return cv.merge((a,b))
    # Interpolate cached characteristic curves at 60 samples per second.
    maps = [integrate(i*(.037 if hot else .09)) for i in range(-12,13)]
    def draw(img,phase):
        k = 12+11.99*math.sin(phase)
        j = int(k)
        uv = cv.addWeighted(maps[j],1-k+j,maps[j+1],k-j,0)
        patch = img[top:top+h,left:left+w]
        patch[:] = cv.remap(patch,uv,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    return draw

def vapour(img,t):
    # Gaussian puffs expanding with altitude, projected from three depths.
    field = np.zeros((165,400),np.float32)
    for i in range(6):
        for j in range(95):
            age = ((j/95+t*2+i*.17)%1)
            z = 1+.15*math.sin(i*8+age*5)
            x = 80+i*44+(10+age*23)*math.sin(8*age-3*math.tau*t+i*5)+age*24
            y = 127-age*163+11*math.cos(i*7)
            r = (3+age*15)*z
            cv.circle(field,(round(x),round(y)),round(r),float(2.6*math.sin(math.pi*age)**2),-1)
    mist = cv.resize(cv.GaussianBlur(field,(0,0),4),(800,330))
    img[:330,700:1500] = cv.add(img[:330,700:1500],cv.merge([mist*6,mist*9,mist*11]),dtype=cv.CV_8U)

def render(name,n):
    source = cv.imread(str(Path(__file__).parent/'plates'/(name+'.png')))
    assert source.shape[:2] == (941,1672)
    hot = name=='mocha'
    cherry = name=='cherry-espresso'
    transport = None if cherry else fluid(name)
    rng = np.random.default_rng(91)
    beads = rng.uniform(size=(85,4))
    anchors = {'iced-latte':[(1114,145),(1274,87),(1412,361)],'matcha':[(1351,153),(1188,98)],
               'mocha':[(1401,195),(959,366)],'cherry-espresso':[(1348,153),(1063,246),(1370,386)]}
    process = sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080',
        '-r','60','-i','-','-vf','eq=saturation=0.965,unsharp=5:5:0.28,scale=out_color_matrix=bt709',
        '-c:v','libx264','-preset','veryfast','-crf','16','-maxrate','6500k','-bufsize','9500k',
        '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-g','120','-movflags','+faststart',str(OUT/(name+'.mp4'))],stdin=sp.PIPE)
    for f in range(n):
        t = f/n
        p = math.tau*t
        img = source.copy()
        if transport:
            transport(img,p)
        if hot:
            vapour(img,t)
        if cherry:
            light = np.zeros((300,480),np.uint8)
            for a,b,c,d in beads:
                q = (b+t*(1+int(3*c)))%1
                x = 10+a*460+3*math.sin(q*9+a*12)
                y = 290-280*q
                cv.circle(light,(int(x*16),int(y*16)),int(7+21*d),int(172*d*math.sin(q*math.pi)), -1,cv.LINE_AA,4)
            light = cv.GaussianBlur(light,(5,5),.8)
            patch = img[376:676,870:1350]
            cv.add(patch,cv.merge([light//3,light//2,light]),dst=patch)
        for j,(x,y) in enumerate(anchors[name]):
            power = (1+math.cos(p*2+j*2.5))**6
            line = cv.getGaussianKernel(141,20,cv.CV_32F)
            glow = np.uint8((line@line.T)*power*1650)
            patch = img[y-70:y+71,x-70:x+71]
            cv.add(patch,cv.merge([glow//2,glow,glow]),dst=patch)
        # Closed camera track keeps both position and velocity continuous.
        zoom = {'mocha':.19,'iced-latte':.115,'matcha':.14,'cherry-espresso':.095}[name]
        scale = (1.045+zoom*(1-math.cos(p))/2)*1920/1672
        matrix = np.array([[scale,0,1280-1115*scale+36*math.sin(p)],
                           [0,scale,540-(470-zoom*190*(1-math.cos(p)))*scale+9*math.sin(p)]])
        frame = cv.warpAffine(img,matrix,(1920,1080),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
        process.stdin.write(frame.data)
    process.stdin.close()
    if process.wait():
        raise RuntimeError(name)
    print(name,probe(OUT/(name+'.mp4')),flush=True)

PORTRAIT = Path(__file__).parent/'portrait'
READY = ROOT/'ready_to_post'
# Portrait landmarks (180 x 320 preview coordinates): centre, rim, width.
LANDMARKS = {
    'cherry-espresso': [(89,154,178),(85,176,170),(84,103,128)],
    'mocha': [(90,178,222),(87,175,190),(81,140,137)],
    'iced-latte': [(91,141,174),(90,146,172),(90,90,134)],
    'matcha': [(90,138,172),(90,138,166),(90,71,138)],
}
W,H = 900,1600
SECONDS = 6
TAU = math.tau

def align(name):
    # Stabilize the vessel before estimating motion, so ice and crema move
    # independently of the glass. Extend the dark studio at the edges.
    result = []
    for i,(cx,cy,width) in enumerate(LANDMARKS[name],1):
        src = cv.imread(str(PORTRAIT/f'{name}-{i}.png'))
        if src is None:
            raise FileNotFoundError(name)
        scale = 170/width
        transform = np.float32([[W*scale/src.shape[1],0,450-5*cx*scale],
                                [0,H*scale/src.shape[0],725-5*cy*scale]])
        result.append(cv.warpAffine(src,transform,(W,H),flags=cv.INTER_CUBIC,
                                    borderMode=cv.BORDER_REPLICATE))
    return result

def optical(a,b):
    engine = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    gray = [cv.cvtColor(cv.resize(img,(360,640)),cv.COLOR_BGR2GRAY) for img in (a,b)]
    f = engine.calc(*gray,None)
    f = cv.GaussianBlur(f,(0,0),9)
    # Clamp uncertain matches between unrelated highlights.
    return np.tanh(f/24)*12

def smooth(x):
    x = np.clip(x,0.,1.)
    return x*x*(3-2*x)

def loop_frames(name):
    photos = align(name)
    y,x = np.indices((640,360),np.float32)/2
    u,v = x-90,y-145
    hot = name=='mocha'
    walls = smooth((82-abs(u))/22)
    surface = np.exp(-(v/28)**2)
    inside = walls*smooth((v+8)/24)*smooth((295-y)/52)
    if hot:
        inside = np.exp(-((u/64)**2+(v/27)**2)*1.5)
    # Divergence-free vortex pairs carry the milk filaments down into the ice.
    psi = np.zeros_like(x)
    for cx,cy,r,sign in [(67,182,26,1),(114,191,31,-1),(71,239,29,-.8),(125,260,22,.7)]:
        psi += sign*r*r*np.exp(-((x-cx)**2+(y-cy)**2)/(2*r*r))
    vx,vy = np.gradient(psi*inside)
    if hot:
        vx,vy = -v*inside*1.9,-u*inside*.43
    velocity = cv.merge((vx,-vy))
    # Track the stream centre from the upper edge to the impact point.
    path = {'iced-latte':[104,92,87,85],'matcha':[98,92,87,85],
            'cherry-espresso':[95,90,87,85],'mocha':[92,91,90,90]}[name]
    stream = np.exp(-((x-np.interp(y,[0,45,90,145],path))/8)**2).astype('f')*smooth(-v/18)
    wave = walls*np.exp(-((v+23)/38)**2)
    mask = smooth((82-abs(u))/14)*smooth((310-y)/48)*smooth(y/38)
    base = cv.merge((x*5,y*5))
    # A periodic camera spline replaces integer zoompan crops. Combine optical
    # xfade, lens travel and fluid displacement in one subpixel resampling.
    for section,i in enumerate((2,0,1,2)):
        a = photos[i]
        b = photos[(i+1)%3]
        forward,back = [f*mask[:,:,None] for f in (optical(a,b),optical(b,a))]
        for k in range(58 if section==0 else 0,60):
            t = (i*60+k)/180
            p = TAU*t
            mix = float(smooth((k-10)/50))
            z = .929+.054*math.cos(p+1.1)
            uv = base*z+(1-z)*np.float32([450,740])
            uv[:,:,0] += 10*math.sin(p)
            uv[:,:,1] += 46*math.sin(p+1)
            uv += velocity*(3.1*math.sin(p-.5))
            uv[:,:,1] += wave*(11*math.sin(2*p)+5*np.sin(u*.09-3*p))
            uv[:,:,0] += wave*5*np.sin(v*.12+2*p)
            def sample(img,flow,w,phase):
                coords = uv-flow*(2.5*w)
                if phase==0:
                    coords[:,:,0] += stream*(6*np.sin(y*.09-4*p)+4*math.sin(2*p))
                    coords[:,:,1] += stream*12*np.sin(y*.15-6*p)
                if phase==1:
                    lift = np.exp(-((v+50)/36)**2)*smooth(y/26)
                    coords[:,:,1] += lift*(23*math.cos(p*2)+6*np.sin(.13*u+p*3))
                return cv.remap(img,cv.resize(coords,(W,H)),None,cv.INTER_LINEAR,
                                borderMode=cv.BORDER_REPLICATE)
            frame = sample(a,forward,mix,i)
            if mix>0:
                other = sample(b,back,1-mix,(i+1)%3)
                frame = cv.addWeighted(frame,1-mix,other,mix,0)
            # Warm specular glints, modulated by existing luminance.
            light = np.zeros_like(x)
            for j,(cx,cy) in enumerate([(23,145),(157,151),(105,117),(72,158)]):
                light += np.exp(-((x-cx-9*math.sin(p+j))**2+(y-cy)**2)/155)*(.5+.5*math.cos(2*p+j*4))**4
            if hot:
                for j in range(3):
                    age = (140-y)/125
                    dx = u-24*(j-1)-11*np.sin(7*age-2*p+j)-8*np.sin(11*age-p)
                    mist = np.exp(-(dx/(4+9*np.clip(age,0,1)))**2)*smooth(age*5)*smooth((1-age)*2)
                    light += mist*(.22+.18*np.sin(13*age-3*p+j))
            glow = cv.resize(light,(W,H))
            cv.add(frame,cv.merge([glow*21,glow*29,glow*36]),dst=frame,dtype=cv.CV_8U)
            yield frame

def soften_top(path,name):
    # During the wide final pose, the registered source ends above the
    # glass. Defocus just the extended studio background, never the pour.
    if name not in ('matcha','iced-latte'):
        return
    height = 560 if name=='matcha' else 388
    alpha = smooth((height-np.arange(height,dtype=np.float32))/204)
    matte = cv.merge([np.tile(alpha[:,None],(1,1080))]*3)
    video = cv.VideoCapture(str(path))
    temp = path.with_suffix('.soft.mp4')
    cmd = ['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920',
           '-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt',
           'yuv420p','-movflags','+faststart','-g','120',str(temp)]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for i in range(360):
            ok,img=video.read()
            if not ok:
                raise RuntimeError(path)
            strength=float(smooth((i-140)/86)*smooth((360-i)/88))
            if strength:
                top=img[:height]
                bg=cv.resize(cv.GaussianBlur(cv.resize(top,(32,16),interpolation=cv.INTER_AREA),(0,0),4),(1080,height))
                a=matte*strength
                top[:]=cv.add(cv.multiply(top,1-a,dtype=cv.CV_8U),cv.multiply(bg,a*.64,dtype=cv.CV_8U))
            enc.stdin.write(img.data)
    video.release()
    if enc.returncode or int(probe(temp)['nb_frames'])!=360:
        raise RuntimeError(name)
    temp.replace(path)

def finish(name, source, folder):
    '''Finish the two aspect ratios from a shared motion compensated master.'''
    # Stay inside the valid image rectangle for every alignment.
    crops = {'mocha': '774:1376:150:92', 'cherry-espresso': '936:1664:72:40',
             'iced-latte': '1044:1856:18:30','matcha': '1044:1856:18:30'}
    # Soft falloff on the copy side of the hero, without a duplicated glass.
    x = np.arange(1504,dtype=np.float32)
    matte = smooth((x-424)/355)
    mask = Path(folder)/'falloff.png'
    cv.imwrite(str(mask),np.uint8(np.tile(matte,(846,1))*255))
    web = ROOT/'sites_workspace'/'ember-bloom-baku'
    outputs = [Path(folder)/(tag+'.mp4') for tag in ('social','hero')]
    # The first mocha close-up ends inside the cup. Stay in the safe crop.
    hero = ('crop=774:1376:150:92,scale=1080:1920:flags=lanczos,crop=1080:846:0:342'
            if name=='mocha' else 'crop=1080:846:0:424')
    filters = ('[0:v]split[reel][hero];'
               f'[reel]crop={crops[name]},scale=1080:1920:flags=lanczos[vert];'
               f'[hero]{hero},pad=1504:846:424:0,split[fg][bg];'
               '[bg]scale=96:54,gblur=sigma=12,eq=brightness=-0.065:saturation=0.7,scale=1504:846[blur];'
               '[1:v]format=gray[alpha];[fg][alpha]alphamerge[front];'
               '[blur][front]overlay=0:0,scale=1280:720[site]')
    cmd = ['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(source),'-i',str(mask),
           '-filter_complex_threads','3','-filter_complex',filters]
    for path,tag,crf,rate in zip(outputs,['vert','site'],[16,19],['14M','5M']):
        cmd += ['-map',f'[{tag}]','-an','-c:v','libx264','-threads','4','-preset','veryfast',
                '-crf',str(crf),'-maxrate',rate,'-bufsize',rate,'-pix_fmt','yuv420p',
                '-g','120','-movflags','+faststart',str(path)]
    sp.run(cmd,check=True)
    soften_top(outputs[0],name)
    for f,size in zip(outputs,[(1080,1920),(1280,720)]):
        info = probe(f)
        if (info['width'],info['height'])!=size or info['r_frame_rate']!='60/1' or int(info['nb_frames'])!=360:
            raise ValueError(info)
        sp.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
    for f,dest in zip(outputs,[READY,web]):
        print(name,dest.name,f.stat().st_size,flush=True)
        f.replace(dest/(name+'.mp4'))

def movie_pair(name):
    READY.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=READY) as folder:
        source = Path(folder)/'motion.mp4'
        # Frames -2 and -1, plus 0..2 after the end, provide real neighbours
        # for interpolation across the seam. Discard the handles after MCI.
        filters = ('format=yuv420p,minterpolate=fps=60:mi_mode=mci:me_mode=bidir:me=epzs:mb_size=16:search_param=8:scd=none,'
                   f'trim=start_frame=4:end_frame={4+SECONDS*60},setpts=PTS-STARTPTS,'
                   'scale=1080:1920:flags=lanczos,unsharp=5:5:0.24')
        cmd = ['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24',
               '-s',f'{W}x{H}','-r','30','-i','-','-vf',filters,'-an','-c:v','libx264',
               '-threads','4','-preset','veryfast','-crf','17','-maxrate','12M','-bufsize','12M',
               '-pix_fmt','yuv420p','-g','120',str(source)]
        with sp.Popen(cmd,stdin=sp.PIPE) as enc:
            start=[]
            for k,frame in enumerate(loop_frames(name)):
                if 2<=k<5:
                    start.append(frame)
                enc.stdin.write(frame.data)
            for f in start:
                enc.stdin.write(f.data)
        if enc.returncode:
            raise RuntimeError(name)
        finish(name,source,folder)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reels',action='store_true',help='Render paired social and website loops')
    parser.add_argument('names',nargs='*')
    args = parser.parse_args()
    if set(args.names)-NAMES.keys():
        parser.error('Unknown drink')
    for name in args.names or NAMES:
        if args.reels:
            movie_pair(name)
        else:
            OUT.mkdir(parents=True,exist_ok=True)
            render(name,NAMES[name])
