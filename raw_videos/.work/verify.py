from pathlib import Path
import cv2 as c,numpy as np,subprocess as sp,json
def verify():
 rows=[]
 for p in sorted(Path('..').glob('reel_0*.mp4')):
  s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
  print(p,s['codec_name'],s['width'],s['height'],s['avg_frame_rate'],s['duration'],s['nb_frames'],p.stat().st_size,flush=True)
  v=c.VideoCapture(str(p)); frames=[];i=0;last=None;diff=[]
  while True:
   ok,f=v.read()
   if not ok: break
   f=c.resize(f,(144,256),interpolation=c.INTER_AREA)
   if last is not None:diff.append(c.absdiff(f,last).mean())
   if i in [15,94,172,214,315,460,497,613,712]:frames.append(f)
   last=f;i+=1
  print('decoded',i,'duplicates',diff.count(0),'cuts',[j+1 for j,d in enumerate(diff) if d>15])
  assert i==720
  rows.append(np.hstack(frames))
 c.imwrite('verified.jpg',np.vstack(rows))
if __name__=='__main__': verify()
