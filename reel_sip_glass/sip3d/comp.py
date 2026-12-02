"""Composite 3D frames over the photo plate. usage: comp.py plate.png horizon_row [frames...]"""
import sys, json, numpy as np
from PIL import Image, ImageFilter
D='/home/user/1122/reel_sip_glass/sip3d/'
plate=Image.open(sys.argv[1]).convert('RGB');HR=float(sys.argv[2]);cam={int(k):v for k,v in json.load(open(D+'fr/cam.json')).items()}
W,H=1080,1920;frames=sorted(cam) if len(sys.argv)<4 else [int(x) for x in sys.argv[3].split(',')]
yaws=[cam[f]['yaw'] for f in cam];y0,y1=min(yaws),max(yaws);hfov=cam[frames[0]]['hfov'];ppd=W/hfov;PAR=.8
need=W+(y1-y0)*ppd*PAR+40;S=max(need/plate.width,1.0);P=plate.resize((int(plate.width*S),int(plate.height*S)),Image.LANCZOS)
# extend sky upward with the top row colour so tall frames never run out of plate
top=np.array(P)[:8].mean(axis=(0,1)).astype(np.uint8);ext=Image.new('RGB',(P.width,P.height+1400),tuple(int(x) for x in top));ext.paste(P,(0,1400));P=ext;hr=1400+HR*S
for f in frames:
    c=Image.open(D+f'fr/c_{f:04d}.jpg').convert('RGB');m=Image.open(D+f'fr/m_{f:04d}.png').convert('L').filter(ImageFilter.GaussianBlur(.7))
    x=20+(cam[f]['yaw']-y0)*ppd*PAR;y=hr-cam[f]['hy']
    bg=P.crop((int(x),int(y),int(x)+W,int(y)+H))
    out=Image.composite(c,bg,m);out.save(D+f'fr/o_{f:04d}.jpg',quality=93)
print('ok',len(frames),'scale',round(S,2))
