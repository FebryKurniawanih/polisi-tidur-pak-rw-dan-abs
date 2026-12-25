"""Ayam (berangka: kaki & sayap bisa diputar), dua layangan, hamparan kerikil."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from alat import *
import numpy as np
from skimage.measure import marching_cubes
D=os.path.dirname(os.path.abspath(__file__));random.seed(3);mulai();U=random.uniform
A,L,G,Z=[kol(n) for n in('Ayam','Layangan','Kerikil','Latar')]
def cone(P,a,b,r1,r2):
    a=np.array(a,float);d=np.array(b,float)-a;t=np.clip(sum((P[i]-a[i])*d[i] for i in range(3))/(d@d),0,1)
    return np.sqrt(sum((P[i]-a[i]-t*d[i])**2 for i in range(3)))-(r1+(r2-r1)*t)
def su(a,b,k):h=np.maximum(k-abs(a-b),0)/k;return np.minimum(a,b)-h*h*k/4
def isi(n,f,lo,hi,h,m,c,induk=None):
    ax=[np.arange(lo[i],hi[i],h) for i in range(3)];v,q,_,_=marching_cubes(f(np.meshgrid(*ax,indexing='ij')),0,spacing=(h,)*3)
    o=obj(n,v+np.array(lo),q.tolist(),m,c,True);o.parent=induk;return o
# --- ayam, hadap +X, tinggi sekitar 0,42 m
bulu=mat('bulu_ayam','B5531F',.8,noise=14,h2='D9822B',bump=.3);leher=mat('bulu_leher','E3A235',.8,noise=16,h2='D07A22',bump=.3);ekor=mat('bulu_ekor','14322E',.35,coat=.4);merah=mat('jengger','C8201C',.5);kuning=mat('kaki_ayam','E0A93A',.55);hitam=mat('mata_ayam','080808',.08,coat=1);putih=mat('mata_putih','F6F1E4',.2)
ind=bpy.data.objects.new('Ayam_induk',None);A.objects.link(ind)
def badan(P):
    d=cone(P,(-.06,0,.235),(.05,0,.225),.075,.082);d=su(d,cone(P,(-.10,0,.27),(-.17,0,.33),.050,.022),.06);return su(d,cone(P,(.08,0,.25),(.115,0,.33),.058,.036),.05)
isi('badan',badan,(-.24,-.12,.11),(.20,.12,.42),.004,bulu,A,ind)
isi('leher',lambda P:su(cone(P,(.085,0,.265),(.125,0,.365),.060,.034),cone(P,(.125,0,.365),(.135,0,.385),.034,.034),.02),(0,-.09,.18),(.2,.09,.45),.0035,leher,A,ind)
isi('jengger',lambda P:np.maximum(np.minimum.reduce([cone(P,(.125,0,.40),(x,0,z),.013,.007) for x,z in((.160,.425),(.143,.443),(.122,.447),(.100,.436),(.088,.418))]),abs(P[1])-.006),(.06,-.02,.38),(.19,.02,.47),.0018,merah,A,ind)
isi('pial',lambda P:np.minimum(cone(P,(.158,.009,.362),(.158,.010,.338),.008,.012),cone(P,(.158,-.009,.362),(.158,-.010,.338),.008,.012)),(.13,-.04,.31),(.19,.04,.39),.0018,merah,A,ind)
tabung('paruh',(.158,0,.385),(.205,0,.374),.013,kuning,A,.001).parent=ind
for s in(-1,1):
    for r,p,m in((.0105,(.146,s*.026,.395),putih),(.0062,(.1505,s*.0325,.396),hitam)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p);o=bpy.context.object;[c.objects.unlink(o) for c in o.users_collection];A.objects.link(o);o.data.materials.append(m);bpy.ops.object.shade_smooth();o.parent=ind
    e=bpy.data.objects.new(f'Sayap{s}',None);A.objects.link(e);e.location=(.045,s*.070,.265);e.parent=ind
    def sayap(P,s=s):
        Q=[P[0],(P[1]-s*.022)*1.9,P[2]];d=cone(Q,(0,0,0),(-.05,0,-.012),.042,.040)
        for n in range(4):d=np.minimum(d,cone(Q,(-.02,0,.012-.014*n),(-.165+.022*n,0,.022-.030*n),.024,.010))
        return d
    isi(f'sayap{s}',sayap,(-.20,-.07,-.12),(.06,.07,.07),.003,mat('bulu_sayap','8A3514',.75,noise=16,h2='A9481C',bump=.3),A,e)
    k=bpy.data.objects.new(f'Kaki{s}',None);A.objects.link(k);k.location=(0,s*.038,.19);k.parent=ind
    isi(f'paha{s}',lambda P:cone(P,(0,0,0),(-.012,0,-.075),.036,.016),(-.06,-.05,-.11),(.05,.05,.05),.003,bulu,A,k)
    tabung('ceker',(-.012,0,-.07),(.0,0,-.182),.0075,kuning,A,.0065).parent=k
    for a,l in((-.5,.055),(0,.065),(.5,.055),(math.pi,.03)):tabung('jari',(0,0,-.183),(l*math.cos(a),l*math.sin(a),-.187),.0065,kuning,A,.003).parent=k
for i in range(9):
    a=(i-4)*.10;H=U(.17,.23);v=[];f=[]
    for k in range(13):
        q=k/12;x=-.15-H*.95*q;z=.31+H*(1.5*q-1.15*q*q);w=.021*math.sin(math.pi*min(1,.12+q*.87))**.6;y=a*(.08+.30*q)
        v+=[(x,y-w,z-.004),(x,y,z+.003),(x,y+w,z-.004)]
        if k:f+=[(3*k-3,3*k-2,3*k+1,3*k),(3*k-2,3*k-1,3*k+2,3*k+1)]
    o=obj('ekor',v,f,ekor,A,True);o.parent=ind;t=o.modifiers.new('t','SOLIDIFY');t.thickness=.003
bpy.data.objects['Kaki1'].rotation_euler.y=.55;bpy.data.objects['Kaki-1'].rotation_euler.y=-.45
for s in(-1,1):bpy.data.objects[f'Sayap{s}'].rotation_euler=(s*.10,.12,0)
# --- layangan
bam=mat('bambu','C9A95C',.6)
def layang(n,x,w1,w2):
    e=bpy.data.objects.new(n,None);L.objects.link(e);e.location=(x,0,1.35);e.rotation_euler=(-.25,0,.12)
    T,Bw,Ka,Ki,C=(0,0,.36),(0,0,-.42),(.36,0,.10),(-.36,0,.10),(0,-.02,.10)
    for i,(p,q,w) in enumerate(((T,Ka,w1),(Ki,T,w2),(Ka,Bw,w2),(Bw,Ki,w1))):
        o=obj(n+f'_kertas{i}',[C,p,q],[(0,1,2)],mat('kertas'+w,w,.75),L);o.parent=e;o.modifiers.new('t','SOLIDIFY').thickness=.0015
    selang(n+'_rangka_tegak',[T,C,Bw],.005,bam,L).parent=e;selang(n+'_rangka_silang',[Ki,(0,.035,.17),Ka],.0045,bam,L).parent=e
    p=[(0.05*math.sin(k*1.3),.02*k,-.42-.10*k) for k in range(8)];selang(n+'_ekor',p,.003,bam,L).parent=e
    for k in range(1,8):
        x0,y0,z0=p[k]
        for s in(-1,1):o=obj(n+'_pita',[(x0,y0,z0),(x0+s*.05,y0,z0+.022),(x0+s*.05,y0,z0-.022)],[(0,1,2)],mat('kertas'+(w1 if k%2 else w2),w1,.75),L);o.parent=e
    selang(n+'_benang',[(0,-.02,.10),(.05,-.5,-.35),(.10,-1.2,-1.1)],.0018,mat('benang','F4F4F0',.6),L).parent=e
layang('Layangan_putus',-.48,'D8342C','F4EFE2');layang('Layangan_ulur',.48,'2A4D9C','F2B632')
# --- kerikil: 5 bentuk batu, disebar
base=[]
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;me=o.data
    q=[Vector((U(-1,1),U(-1,1),U(-1,1))).normalized() for _ in range(9)];s=[U(.62,.9) for _ in q]
    for v in me.vertices:
        for n,h in zip(q,s):
            t=v.co.dot(n)-h
            if t>0:v.co-=n*t*.85
        v.co.z*=.7
    me.materials.append(mat('batu'+str(k%3),('8E8A83','A79F92','6F6C69')[k%3],.9,noise=2,h2=('9C978E','B8B0A2','807C78')[k%3],bump=.3));me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));base.append(me);bpy.data.objects.remove(o)
balok('dasar_kerikil',(0,0,-.03),(2.4,1.2,.05),mat('tanah_kerikil','8D7F6C',.95,noise=9,h2='7A6D5C',bump=.4),G,.01)
for i in range(3200):
    r=U(.008,.021);o=bpy.data.objects.new('batu',random.choice(base));G.objects.link(o);o.scale=(r*U(.8,1.3),r,r);o.location=(U(-1.18,1.18),U(-.58,.58),U(-.004,.012));o.rotation_euler=(U(-.5,.5),U(-.5,.5),U(0,6.28))
G_=bpy.data.objects.new('Kerikil_induk',None);G.objects.link(G_)
for o in list(G.objects):
    if o is not G_:o.parent=G_
G_.location=(6,0,0)
bpy.ops.mesh.primitive_plane_add(size=60);o=bpy.context.object;[c.objects.unlink(o) for c in o.users_collection];Z.objects.link(o);o.location.z=-.06;o.data.materials.append(mat('latar','C9CDD3',.8))
balok('lantai_ayam',(0,0,-.03),(3,3,.06),mat('latar','C9CDD3'),Z,0)
dunia('BFD6EA',.7);lampu((-1.5,-2,2.6),(0,0,.5),90,.8,(1,.93,.84));lampu((2,-1,1.5),(0,0,.5),25,1.5,(.85,.92,1));lampu((4.6,-2,2.4),(6,0,0),90,.6,(1,.92,.82))
kamera((.55,-1.35,.42),(-.03,0,.225),50,'Kam_ayam');kamera((0,-4.2,1.15),(0,0,1.02),48,'Kam_layangan');kamera((6.3,-1.3,.5),(6,0,.0),60,'Kam_kerikil')
atur();bpy.context.scene.camera=bpy.data.objects['Kam_ayam'];bpy.ops.wm.save_as_mainfile(filepath=D+'/aset_kecil.blend',compress=True)
