import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import buat_bokem as b
from mathutils import Vector
a=sys.argv[1:];out,pose,expr,cam,tgt,lens,W,H,sp=a[0],a[1],a[2]=='kaget',eval(a[3]),eval(a[4]),float(a[5]),int(a[6]),int(a[7]),int(a[8])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
for k,x in((1,-.42),(2,.42)):
    with bpy.data.libraries.load(b.OUT+f'/bokem{k}.blend') as(src,dst):dst.collections=[f'Bokem{k}']
    sc.collection.children.link(dst.collections[0]);bpy.data.objects[f'Bokem{k}_rangka'].location.x=x
for n in('Bokem1','Bokem2'):
    r=bpy.data.objects[n+'_rangka'];b.ekspresi(n,expr)
    if pose=='naik':b.pose_naik(r);r.location.z=-.09
def m(n,c,r=.7):
    x=bpy.data.materials.new(n);x.use_nodes=True;p=x.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;return x
pr=[(-9,0)]+[(2.2+1.5*math.sin(k*math.pi/40),1.5-1.5*math.cos(k*math.pi/40)) for k in range(21)]+[(3.7,9)]
me=bpy.data.meshes.new('lantai');me.from_pydata([(x,y,z) for y,z in pr for x in(-12,12)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)]);me.polygons.foreach_set('use_smooth',[True]*(len(pr)-1))
fl=bpy.data.objects.new('lantai',me);sc.collection.objects.link(fl);me.materials.append(m('lantai',(.60,.59,.57)))
if pose=='naik':
    g=m('peraga',(.35,.36,.38))
    for n in('Bokem1','Bokem2'):
        r=bpy.data.objects[n+'_rangka'];bpy.context.view_layer.update();x=r.location.x
        pg=lambda k:r.matrix_world@r.pose.bones[k].head
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,.06,.27),scale=(.20,.42,.54));bpy.context.object.data.materials.append(g)
        bv=bpy.context.object.modifiers.new('b','BEVEL');bv.width=.03;bv.segments=4
        l=pg('jari1.L');z=l.z-.024;y=l.y-.004
        bpy.ops.mesh.primitive_cylinder_add(radius=.015,depth=abs(l.x-x)*2+.16,location=(x,y,z),rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(g)
        f=pg('kaki.L')
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,f.y-.03,(f.z-.09)/2-.01),scale=(.42,.34,max(.02,f.z-.105)));bpy.context.object.data.materials.append(g)
def area(l,e,s,c):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=s;d.color=c;o=bpy.data.objects.new('l',d);sc.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector((0,0,.9))-Vector(l)).to_track_quat('-Z','Y').to_euler()
area((-2.2,-2.6,3),130,1.6,(1,.93,.84));area((2.8,-2,1.8),45,2.5,(.82,.9,1));area((.6,2.6,2.6),110,1.4,(1,.96,.9))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45
c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);o.location=cam;o.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler();sc.camera=o
sc.render.engine='CYCLES';sc.cycles.samples=sp;sc.cycles.use_denoising=True;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
