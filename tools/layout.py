"""唯一的尺寸/座標來源。座標：three.js 慣例，公尺，x 右、y 上、z 朝向招牌鏡頭。
python tools/layout.py -> public/data/layout.json + shots/overlay_layout.png"""
import json, math, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L={}
L['hero']=dict(pos=[0,3.0,0],pitch=-2.65,yaw=0,vfov=56.72)
L['G']=1.55
E=(3.58,1.55,-12.2)
L['frames']={
 'main':dict(pos=E,yaw=-60),        # 本館：原點=玄關門檻中心；local x 沿正面往右，-z 往室內
 'wing':dict(pos=(-2.9,1.55,-18.5),yaw=-30),
 'hinoki':dict(pos=(11.2,1.55,0.6),yaw=-60),
 'bridge':dict(pos=(-6.1,0.5,-16.5),yaw=0),
 'ashiyu':dict(pos=(-14.6,0.62,-21.2),yaw=8),
 'gate':dict(pos=(-24.5,0.7,-20.2),yaw=80),
 'terrace':dict(pos=(2.0,5.6,-32.0),yaw=0),
}
L['main_dims']=dict(x0=-3.4,x1=10,depth=8,floor=0.45,eave1=2.85,eave1_out=1.5,floor2=3.3,eave2=5.2,eave2_out=1.8,ridge=8.0)
L['wing_dims']=dict(x0=0,x1=5.6,x0_2f=0.9,depth=7,eave1=2.7,floor2=3.3,eave2=6.1,eave2_out=1.5,ridge=9.6,roof_x0=-0.2,roof_x1=12)
L['pool_upper']=dict(y=1.30,poly=[(0.35,-9.2),(1.0,-10.1),(1.9,-9.7),(2.7,-8.5),(3.5,-7.1),(4.3,-5.7),(4.9,-4.6),(4.2,-4.0),(3.0,-4.4),(2.3,-5.1),(1.6,-5.75),(1.0,-6.4),(0.55,-7.5)])
L['pool_lower']=dict(y=0.85,poly=[(0.05,-6.7),(0.55,-6.75),(0.95,-6.05),(1.5,-5.4),(2.1,-4.85),(1.95,-4.35),(1.5,-4.1),(0.95,-4.25),(0.5,-4.8),(0.15,-5.6)])
L['river']=dict(y=-0.6,right=[(0.5,6),(-0.6,0),(-1.2,-3),(-1.7,-6.1),(-2.8,-9.4),(-3.9,-14),(-4.5,-17.4),(-5.1,-22),(-4.7,-28),(-4.6,-36),(-7,-52),(-14,-75),(-16,-110)],
  left=[(-3.5,6),(-3.9,0),(-4.3,-4),(-5.4,-8.3),(-6.4,-11.7),(-8.0,-15),(-8.8,-17.4),(-9.5,-22),(-9.4,-28),(-9.2,-36),(-12,-52),(-19,-75),(-21,-110)])
L['path']=[(-27,-20.6),(-24.5,-20.2),(-20,-19.2),(-16,-18.1),(-12.5,-17),(-9.7,-16.5)]
L['path2']=[(-2.9,-16.4),(-1.9,-14.6),(-1.0,-13.0),(0.3,-11.9),(1.7,-11.9)]
L['path3']=[(9.5,1.0),(14.5,-3.5),(17.0,-10),(17.5,-18),(15.0,-25),(11.5,-30),(8.5,-33)]
L['stone_lanterns']=[dict(pos=(1.73,0.9,-3.75),yaw=18),dict(pos=(-0.17,0.95,-9.1),yaw=-10)]
L['sign']=dict(pos=(2.42,0.85,-4.0),yaw=-8,h=1.66)
L['hero_pine']=dict(pos=(0.4,1.1,-12.4),h=5.4)
# 紙燈籠: type A(標準45cm) B(低 30cm) C(高 75cm 有小木頂)
lan=[]
def add(x,z,t='A',**k): lan.append(dict(p=(x,z),t=t,**k))
P=[(-23,-19.9),(-21,-19.4),(-19,-18.95),(-17,-18.4),(-15,-17.75),(-13,-17.15),(-11,-16.7)]
for i,(x,z) in enumerate(P): add(x+0.1,z-0.95,'C' if i%3==0 else 'A'); add(x-0.15,z+1.05,'A' if i%2 else 'B')
for x,z,t in [(-10.1,-15.3,'C'),(-9.9,-17.9,'A'),(-2.9,-15.2,'C'),(-2.7,-17.6,'A'),(-1.2,-15.0,'A'),(-1.7,-12.9,'A'),(-0.2,-13.0,'B'),(-0.75,-11.2,'C'),(0.75,-11.05,'A'),
  (-0.95,-9.3,'A'),(-0.55,-7.3,'A'),(-0.62,-5.5,'B'),(0.1,-4.35,'A'),(1.1,-3.45,'B'),(2.95,-2.75,'A'),(5.0,-3.6,'A'),(-1.6,-10.6,'B'),
  (2.55,-10.6,'B'),(5.35,-5.55,'A'),(7.7,-1.3,'A'),(9.6,2.6,'C'),(12.5,3.4,'A'),(14.6,-2.2,'C'),(16.2,-7.5,'A'),(18.2,-14,'C'),(17.6,-20.5,'A'),(14.3,-26.3,'C'),(11.0,-29.0,'A'),
  (-0.7,-29.6,'A'),(1.3,-28.6,'B'),(3.3,-29.0,'A'),(4.4,-33.6,'A'),(7.8,-29.3,'C'),(-1.6,-33.0,'C'),(-17.6,-20.3,'B'),(-11.6,-20.6,'A')]: add(x,z,t)
lan+=[dict(p=p,t=t) for p,t in (((16.0,-11.2),'C'),((18.5,-17.2),'A'),((15.9,-15.6),'C'),((15.4,-22.6),'A'))]  # 爬坡段補燈
L['lanterns']=lan
L['moon']=dict(u=0.48,v=0.06)
json.dump(L,open(ROOT+'/public/data/layout.json','w'),indent=1)
# ---- overlay
def world(fr,p):
    f=L['frames'][fr]; a=math.radians(f['yaw']); c,s=math.cos(a),math.sin(a); x,y,z=p
    return (f['pos'][0]+c*x+s*z, f['pos'][1]+y, f['pos'][2]-s*x+c*z)
def proj(p,W=1080,H=864):
    x,y,z=p; y-=3.0; a=math.radians(2.65); c,s=math.cos(a),math.sin(a)
    y2=y*c-z*s; z2=y*s+z*c   # 鏡頭向下
    if z2>-0.2: return None
    f=H/2/math.tan(math.radians(L['hero']['vfov']/2)); return (W/2+f*x/-z2, H/2-f*y2/-z2)
if __name__=='__main__' and os.path.exists(ROOT+'/ref/main.png'):   # 疊圖比對用，沒有參考圖就略過
    from PIL import Image,ImageDraw
    im=Image.open(ROOT+'/ref/main.png').convert('RGB'); d=ImageDraw.Draw(im)
    def line(pts,col,w=3):
        q=[]
        for a,b in zip(pts,pts[1:]):
            for i in range(20):
                t=i/19; q.append(tuple(a[k]+(b[k]-a[k])*t for k in range(3)))
        q=[proj(p) for p in q]
        for a,b in zip(q,q[1:]):
            if a and b: d.line([a,b],fill=col,width=w)
    m=L['main_dims']; x0,x1,D=m['x0'],m['x1'],m['depth']
    M=lambda *p: world('main',p); W_=lambda *p: world('wing',p)
    line([M(x0,0,0),M(x1,0,0)],'red'); line([M(x0,0,0),M(x0,5.6,0)],'red')
    line([M(x0-1,m['eave1'],1.5),M(x1,m['eave1'],1.5)],'orange'); line([M(x0-1.2,m['eave2'],1.8),M(x1,m['eave2'],1.8)],'yellow')
    line([M(x0-1.2,m['eave2'],1.8),M(x0-1.2,m['ridge'],-4)],'yellow'); line([M(x0-1.2,m['ridge'],-4),M(x1,m['ridge'],-4)],'yellow')
    line([M(x0,3.3,1.0),M(x1,3.3,1.0)],'pink',2); line([M(x0,4.2,1.0),M(x1,4.2,1.0)],'pink',2)
    line([M(-1.7,0,0),M(-1.7,2.5,0),M(1.7,2.5,0),M(1.7,0,0)],'white')
    w=L['wing_dims']; line([W_(0,0,0),W_(5.6,0,0)],'cyan'); line([W_(0,0,0),W_(0,6.5,0)],'cyan'); line([W_(-1,2.7,1.4),W_(5.6,2.7,1.4)],'cyan')
    line([W_(-1.5,6.1,1.5),W_(12,6.1,1.5)],'lime'); line([W_(0.8,7.0,0),W_(5.6,9.6,0),W_(10.4,7.0,0)],'lime')
    for k,c in (('pool_upper','deepskyblue'),('pool_lower','blue')):
        P_=[(x,L[k]['y'],z) for x,z in L[k]['poly']]; line(P_+P_[:1],c)
    for s in('left','right'): line([(x,-0.6,z) for x,z in L['river'][s] if z<-2],'magenta')
    B=lambda *p: world('bridge',p)
    for h in(0,0.8): line([B(-3.2+6.4*i/16,h+0.38*(1-((i-8)/8)**2),0.9) for i in range(17)],'lime')
    for s in L['stone_lanterns']:
        x,y,z=s['pos']; line([(x-.25,y,z),(x+.25,y,z),(x+.25,y+.95,z),(x-.25,y+.95,z),(x-.25,y,z)],'white')
    x,y,z=L['sign']['pos']; line([(x-.16,y,z),(x+.16,y,z),(x+.16,y+1.66,z),(x-.16,y+1.66,z),(x-.16,y,z)],'white')
    x,y,z=L['hero_pine']['pos']; line([(x,y,z),(x,y+L['hero_pine']['h'],z)],'white')
    for l in lan:
        q=proj((l['p'][0],1.0,l['p'][1]))
        if q: d.ellipse([q[0]-4,q[1]-4,q[0]+4,q[1]+4],outline='yellow',width=2)
    im.save(ROOT+'/shots/overlay_layout.png'); print(len(lan),'lanterns')
