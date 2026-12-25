"""Bokem berdiri di jalan kampung untuk cek ukuran dan gaya."""
import sys,bpy,os,math
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import alat
bpy.ops.wm.open_mainfile(filepath=D+'/jalan_kampung.blend');s=bpy.context.scene
for k,x,y,r in((1,1.9,-.7,.25),(2,4.0,-.2,-.3)):
    with bpy.data.libraries.load(D+f'/../bokem_3d/bokem{k}.blend') as(a,b):b.collections=[f'Bokem{k}']
    s.collection.children.link(b.collections[0]);o=bpy.data.objects[f'Bokem{k}_rangka'];o.location=(x,y,0);o.rotation_euler.z=r
s.cycles.samples=16;alat.render(alat.kamera((3.0,-6.2,1.5),(2.9,1,1.45),44,'k'),sys.argv[1],60)
