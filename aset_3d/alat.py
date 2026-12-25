"""Alat bantu bersama: material, bentuk dasar, kamera, render."""
import bpy, math, random
from mathutils import Vector, Matrix
def lin(h): return tuple((lambda c: c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4))
def mulai(): bpy.ops.wm.read_factory_settings(use_empty=True)
def kol(n):
    c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
def mat(n,h,r=.7,metal=0,alpha=1,emit=0,noise=None,h2=None,bump=0,coat=0):
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];c=lin(h)
    for k,v in dict(Roughness=r,Metallic=metal,Alpha=alpha).items():p.inputs[k].default_value=v
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Coat Weight'].default_value=coat;m.diffuse_color=(*c,alpha)
    if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
    if noise:
        co=t.nodes.new('ShaderNodeTexCoord');x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=noise;x.inputs['Detail'].default_value=6
        t.links.new(co.outputs['Object'],x.inputs['Vector'])
        if h2:
            q=t.nodes.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.35;q.color_ramp.elements[1].position=.65
            q.color_ramp.elements[0].color=(*c,1);q.color_ramp.elements[1].color=(*lin(h2),1);t.links.new(x.outputs[0],q.inputs[0]);t.links.new(q.outputs[0],p.inputs['Base Color'])
        if bump:
            y=t.nodes.new('ShaderNodeTexNoise');y.inputs['Scale'].default_value=noise*18;t.links.new(co.outputs['Object'],y.inputs['Vector'])
            b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.01;t.links.new(y.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def obj(n,v,f,m,c,halus=False):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(a) for a in v],[],f);me.validate()
    import bmesh
    b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    if m:me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[halus]*len(me.polygons))
    o=bpy.data.objects.new(n,me);c.objects.link(o);return o
def balok(n,p,s,m,c,bev=.01,rot=None):
    v=[(x*s[0]/2,y*s[1]/2,z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    o=obj(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,c);o.location=p
    if rot:o.rotation_euler=rot
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def putar(n,prof,m,c,seg=64,loc=(0,0,0),sumbu='z',tutup=True):
    """Badan putar dari profil [(r,z)] tertutup."""
    v=[];f=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof:
            x,y=r*math.cos(a),r*math.sin(a);v.append((x,y,z) if sumbu=='z' else (x,z,y))
    for i in range(seg):
        for j in range(k if tutup else k-1):f.append((i*k+j,((i+1)%seg)*k+j,((i+1)%seg)*k+(j+1)%k,i*k+(j+1)%k))
    o=obj(n,v,f,m,c,True);o.location=loc;s=o.modifiers.new('e','EDGE_SPLIT');s.split_angle=math.radians(40);return o
def tabung(n,a,b,r,m,c,r2=None,seg=20):
    a,b=Vector(a),Vector(b);d=b-a;r2=r if r2 is None else r2
    v=[];f=[(tuple(range(seg-1,-1,-1))),tuple(range(seg,2*seg))]
    for z,q in((0,r),(d.length,r2)):v+=[(q*math.cos(2*math.pi*i/seg),q*math.sin(2*math.pi*i/seg),z) for i in range(seg)]
    f+=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]
    o=obj(n,v,f,m,c,True);o.location=a;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();s=o.modifiers.new('e','EDGE_SPLIT');s.split_angle=math.radians(40);return o
def selang(n,pts,r,m,c):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;cu.use_fill_caps=True;s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for q,p in zip(s.bezier_points,pts):q.co=p;q.handle_left_type=q.handle_right_type='AUTO'
    if m:cu.materials.append(m)
    o=bpy.data.objects.new(n,cu);c.objects.link(o);return o
def lampu(l,t,e,s,w):
    d=bpy.data.lights.new('lampu','AREA');d.energy=e;d.size=s;d.color=w;o=bpy.data.objects.new('lampu',d);bpy.context.scene.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
def kamera(l,t,lens,n='Kamera'):
    d=bpy.data.cameras.new(n);d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=36;o=bpy.data.objects.new(n,d);bpy.context.scene.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();return o
def dunia(h,s):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*lin(h),1);w.node_tree.nodes['Background'].inputs[1].default_value=s;return w
def atur(W=1080,H=1920,sp=16):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=sp;s.cycles.use_denoising=True;s.render.resolution_x=W;s.render.resolution_y=H;s.render.fps=30
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def render(cam,path,skala=100):
    s=bpy.context.scene;s.camera=cam;s.render.resolution_percentage=skala;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.render.filepath=path;bpy.ops.render.render(write_still=True)
