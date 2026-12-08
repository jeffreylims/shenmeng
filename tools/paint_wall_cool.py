"""冷灰木墙板：竖向窄板 + 板缝 + 钉眼，把墙从暖木地板里拉开。"""
import os, random
from PIL import Image, ImageDraw
ROOT=os.path.join(os.path.dirname(__file__),'..'); OUT=os.path.join(ROOT,'assets/px2/tiles')
BASE=[(96,96,102),(89,89,95),(102,101,106),(83,83,90)]
SEAM=(44,44,50); HI=(128,128,134); LOW=(62,62,68); NAIL=(52,50,54)

def board(seed, w=32, h=32, vertical=True):
    random.seed(seed)
    im=Image.new('RGB',(w,h),(90,90,96)); d=ImageDraw.Draw(im)
    step=8 if vertical else 8
    for x in range(0,w,step):
        c=BASE[random.randrange(len(BASE))]
        d.rectangle([x,0,x+step-1,h],fill=c)
        d.line([x,0,x,h],fill=SEAM)
        d.line([x+1,0,x+1,h],fill=HI)
        d.line([x+step-2,0,x+step-2,h],fill=LOW)
        # 钉眼：每块板两端
        for y in (5, h-6):
            d.point([(x+3,y)],fill=NAIL); d.point([(x+4,y)],fill=NAIL)
        # 细木纹
        for _ in range(3):
            yy=random.randrange(2,h-2); xx=random.randrange(x+2,x+step-2)
            d.point([(xx,yy)],fill=(c[0]-10,c[1]-10,c[2]-10))
    # 顶部一条压暗，底部亮边
    d.rectangle([0,0,w-1,1],fill=(64,64,72))
    d.rectangle([0,h-2,w-1,h-1],fill=(112,112,120))
    return im

for name,seed in [('wall_wood',11),('wall_left',12),('wall_right',13),('wall_front',14)]:
    board(seed).save(os.path.join(OUT,name+'.png'))
print('wall cool done')
