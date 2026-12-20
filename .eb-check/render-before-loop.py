"""python scripts/ember_render/render.py --reels [mocha ...] for offline vertical exports."""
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
FPS = 60
LENGTHS = (150,120,180)
OVERLAP = 15

def exposure(source, phase, t):
    # Continuous lens travel with a brief acceleration into the splash.
    h,w = source.shape[:2]
    ease = t*t*(3-2*t)
    if phase == 1:
        mag = 1.015 + .14*ease + .12*t**9
        cy = .5 + .052*ease
    elif phase == 2:
        mag = 1.04 + .19*(1-t)**6 + .075*ease
        cy = .5 - .027*ease
    else:
        mag = 1.003 + .14*(1-t)**2
        cy = .5 - .031*(1-t)**2
    scale = max(1080/w,1920/h)*mag
    tx = (w*scale-1080)*(.5+.09*math.sin(math.pi*t))
    ty = min(h*scale-1920,max(0,h*scale*cy-960))
    transform = np.array([[scale,0,-tx],[0,scale,-ty]])
    return cv.warpAffine(source,transform,(1080,1920),flags=cv.INTER_CUBIC,
                         borderMode=cv.BORDER_REPLICATE)

def shot(name,phase,count,target):
    source = cv.imread(str(PORTRAIT/f'{name}-{phase}.png'))
    if source is None or source.shape[0] <= source.shape[1]:
        raise ValueError(f'Missing or invalid portrait {name}-{phase}')
    # Integrate subframes along the optical path over a 180-degree shutter.
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24',
           '-s','1080x1920','-r','120','-i','-','-vf',
           "tmix=frames=2:weights='1 1',select='mod(n,2)',setpts=N/(60*TB),scale=out_color_matrix=bt709",
           '-r','60','-c:v','libx264','-preset','ultrafast','-crf','11','-pix_fmt','yuv444p',str(target)]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for i in range(count):
            for dt in (.25,.75):
                enc.stdin.write(exposure(source,phase,(i+dt)/count).data)
    if enc.returncode:
        raise RuntimeError(f'Failed to encode {target}')

def export_stills(name,movie):
    """Save one clean graded frame from each phase outside of the upload folder."""
    dest = PORTRAIT/'1080x1920'
    dest.mkdir(exist_ok=True)
    indices = [sum(LENGTHS[:i])-i*OVERLAP+n//2 for i,n in enumerate(LENGTHS)]
    select = '+'.join(f'eq(n,{i})' for i in indices)
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(movie),'-vf',f"select='{select}'",
            '-fps_mode','vfr','-frames:v','3','-compression_level','3',
            str(dest/f'{name}-%d.png')],check=True)

def reel(name):
    READY.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=READY) as tmp:
        movie = Path(tmp)/(name+'.mp4')
        cmd = ['ffmpeg','-nostdin','-v','error','-y']
        for phase,count in enumerate(LENGTHS,1):
            clip = Path(tmp)/f'{phase}.mp4'
            shot(name,phase,count,clip)
            cmd += ['-i',str(clip)]
        d = OVERLAP/FPS
        cut1 = LENGTHS[0]/FPS-d
        cut2 = sum(LENGTHS[:2])/FPS-2*d
        filters = (f'[0:v][1:v]xfade=transition=fade:duration={d}:offset={cut1}[mix];'
                   f'[mix][2:v]xfade=transition=smoothup:duration={d}:offset={cut2},'
                   'eq=contrast=1.012:brightness=0.004:saturation=0.97,'
                   'unsharp=5:5:0.24,format=yuv420p[v]')
        sp.run(cmd+['-filter_complex',filters,'-map','[v]','-an','-r','60','-c:v','libx264',
                    '-crf','16','-preset','veryfast','-maxrate','16M','-bufsize','24M',
                    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                    '-movflags','+faststart',str(movie)],check=True)
        info = probe(movie)
        expected = sum(LENGTHS)-2*OVERLAP
        if (info['width'],info['height'],info['r_frame_rate'],int(info['nb_frames'])) != (1080,1920,'60/1',expected):
            raise ValueError(info)
        sp.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
        export_stills(name,movie)
        print(name,info,movie.stat().st_size,flush=True)
        movie.replace(READY/movie.name)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reels',action='store_true')
    parser.add_argument('names',nargs='*')
    args = parser.parse_args()
    if set(args.names)-NAMES.keys():
        parser.error('Unknown drink. Choose from '+', '.join(NAMES))
    for key in args.names or NAMES:
        if args.reels:
            reel(key)
        else:
            OUT.mkdir(parents=True,exist_ok=True)
            render(key,NAMES[key])
