"""一次載入數個 GLB 排排站拍一張（省 GPU）：preview_garden.py out.jpg "name@x,y,rot;..." camx,camy,camz tx,ty,tz lens w,h exposure"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
from garden import *
def load(name,x=0,y=0,rot=0,z=0):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/public/models/{name}.glb'); out=[]
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.type!='MESH': continue
        n=o.data.materials[0].name.split('.')[0]; o.data.materials[0]=mat(n) if n in MATS else o.data.materials[0]; o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot),4,'Z')@o.matrix_world; out.append(o)
    return out
if __name__=='__main__':
    reset(); f=lambda s:[float(q) for q in s.split(',')]
    # 先建立我們的材質，避免 glTF 同名空材質
    for it in sys.argv[2].split(';'):
        n,p=it.split('@'); 
        for m in list(bpy.data.materials):
            pass
        b=set(bpy.data.materials); os_=load.__wrapped__(n) if False else None
        bb=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/public/models/{n}.glb'); x,y,r=f(p)[:3]; z=(f(p)+[0])[3]
        T=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z')
        for o in [o for o in bpy.data.objects if o not in bb]:
            if o.type!='MESH': continue
            k=o.name.split('__')[-1]; k=o.data.materials[0].name.split('.')[0] if o.data.materials else 'snow'; g=bpy.data.materials.get('OK_'+k)
            if g is None:
                for m in list(bpy.data.materials):
                    if m.name.split('.')[0]==k and not m.name.startswith('OK_'): m.name='gl_'+m.name
                g=mat(k)
                if k=='washi': washi_preview()
                g.name='OK_'+k
            o.data.materials[0]=g; o.matrix_world=T@o.matrix_world
    c,t=f(sys.argv[3]),f(sys.argv[4]); D=(Vector(c)-Vector(t)).length; w,h=[int(v) for v in f(sys.argv[6])]
    preview(sys.argv[1],c,t,float(sys.argv[5]),(w,h),36,'night',[((t[0]-D*.35,t[1]-D*.35,.5),D*D*3,(1,.56,.24),.08),((t[0]+D*.35,t[1]-D*.3,.5),D*D*2.2,(1,.56,.24),.08)],ground=0,exposure=float(sys.argv[7]))
