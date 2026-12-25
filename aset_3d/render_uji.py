import sys,bpy,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import alat
f,cam,out,sk,sp=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.open_mainfile(filepath=f);bpy.context.scene.cycles.samples=sp;alat.render(bpy.data.objects[cam],out,sk)
