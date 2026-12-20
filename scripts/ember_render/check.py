import hashlib
import json
import shutil
import subprocess as sp
import sys
from pathlib import Path
import cv2 as cv
import numpy as np
from render import ROOT, OUT, NAMES, DEST, SITE, probe

def check(name,n):
    p = OUT/(name+'.mp4')
    data = probe(p)
    assert (data['codec_name'],data['width'],data['height'],data['r_frame_rate']) == ('h264',1920,1080,'60/1')
    raw = p.read_bytes()
    assert 0 < raw.find(b'moov') < raw.find(b'mdat')
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
    cap = cv.VideoCapture(str(p))
    levels,sharp,diff,tiles = [],[],[],[]
    for i in range(n):
        ok,frame = cap.read()
        assert ok
        if not i:
            cv.imwrite(str(p.with_suffix('.jpg')),frame,[cv.IMWRITE_JPEG_QUALITY,91])
        if i in (0,n//4,n//2,3*n//4):
            tiles.append(cv.resize(frame[:,660:1740],(310,310),interpolation=cv.INTER_AREA))
        g = cv.cvtColor(frame[:,720:1750],cv.COLOR_BGR2GRAY)
        levels.append(cv.mean(g)[0])
        sharp.append(cv.meanStdDev(cv.Laplacian(g,cv.CV_16S))[1].item()**2)
        if i:
            diff.append(cv.mean(cv.absdiff(prev,g))[0])
        else:
            first = g
        prev = g
    assert not cap.read()[0]
    cap.release()
    diff.append(cv.mean(cv.absdiff(first,prev))[0])
    metrics = dict(peak_luma_step=float(max(abs(np.diff(levels+[levels[0]])))),
                   sharpness_ratio=float(min(sharp)/np.median(sharp)),max_change=max(diff),
                   min_change=min(diff),loop_change=diff[-1])
    print(name,metrics,flush=True)
    assert metrics['peak_luma_step'] < 1 and metrics['sharpness_ratio']>.5
    assert min(diff)>0 and max(diff)<5 and diff[-1]<3
    data.update(metrics,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    return data,np.hstack(tiles)

def main():
    backup = OUT/'backup'
    backup.mkdir(exist_ok=True)
    report,rows = {},[]
    for name,n in NAMES.items():
        data,row = check(name,n)
        rows.append(row)
        old = backup/(name+'.mp4')
        if not old.exists():
            shutil.copy2(SITE/old.name,old)
            shutil.copy2((SITE/old.name).with_suffix('.jpg'),old.with_suffix('.jpg'))
        report[name] = dict(original=probe(old),output=data)
    cv.imwrite(str(OUT/'review.jpg'),np.vstack(rows))
    (OUT/'qc.json').write_text(json.dumps(report,indent=2))
    if '--install' in sys.argv:
        current = ROOT/'.eb-check/ember-current'
        for dest in DEST+([current] if current.exists() else []):
            for stem in NAMES:
                for ext in ('.mp4','.jpg'):
                    p = OUT/(stem+ext)
                    target = dest/p.name
                    if target.exists() and target.read_bytes() not in (p.read_bytes(),(backup/p.name).read_bytes()):
                        raise ValueError(target)
                    shutil.copy2(p,target)
                    assert target.read_bytes()==p.read_bytes()

if __name__ == '__main__':
    main()
