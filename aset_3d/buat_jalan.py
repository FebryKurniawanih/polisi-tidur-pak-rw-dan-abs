"""Jalan kampung + teras Pak RW + polisi tidur. Motor melaju ke +X, kamera utama dari -Y. Satuan meter."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from alat import *
D=os.path.dirname(os.path.abspath(__file__));random.seed(7);mulai();U=random.uniform
J,T,P,R,B,X=[kol(n) for n in('Jalan','Teras_PakRW','Polisi_tidur','Pos_ronda','Jemuran','Latar')]
aspal=mat('aspal','45464A',.92,noise=1.3,h2='56565A',bump=.5);tanah=mat('tanah','8A6A48',.95,noise=1.5,h2='74814A',bump=.4);semen=mat('semen','A9A59B',.9,noise=2,h2='959188',bump=.25)
krem=mat('tembok_krem','E9D6A8',.85,noise=1,h2='DCC593');hijau=mat('tembok_hijau','8DBFA6',.85,noise=1,h2='7FB097');putih=mat('cat_putih','EFEAE0',.6);kayu=mat('kayu','7A4B2A',.65,noise=6,h2='8E5B35');bata=mat('genteng','B5522F',.75,noise=3,h2='9C4226')
besi=mat('besi','2C3E50',.45,.3);daun=mat('daun','4F8A34',.6,noise=3,h2='6BA043');gelap=mat('kaca_jendela','27343C',.12);bambu=mat('bambu','C9A95C',.6)
obj('tanah',[(-40,-14,-.06),(60,-14,-.06),(60,40,-.06),(-40,40,-.06)],[(0,1,2,3)],tanah,J)
balok('aspal',(10,0,-.05),(100,3.6,.1),aspal,J,0)
for s in(-1,1):
    balok(f'bahu{s}',(10,s*2.0,-.03),(100,.42,.1),semen,J,0)
balok('dasar_selokan',(10,2.42,-.045),(100,.36,.02),mat('air_got','4B5148',.2),J,0);balok('bibir_got',(10,2.66,-.0),(100,.12,.16),semen,J,0)
# polisi tidur: polos (bawaan) dan versi cat
def gundukan(n,ms,z=0):
    N=20;w=.46;h=.075;v=[];f=[];ys=[-1.78+3.56*k/14 for k in range(15)]
    for y in ys:
        for i in range(N+1):
            x=-w/2+w*i/N;v.append((3+x,y,h*(.5+.5*math.cos(2*math.pi*x/w))**.8 if i%N else -.01))
    for k in range(14):
        for i in range(N):f.append((k*(N+1)+i,k*(N+1)+i+1,(k+1)*(N+1)+i+1,(k+1)*(N+1)+i))
    for k in(0,14):f.append(tuple(k*(N+1)+i for i in range(N+1)))
    o=obj(n,v,f,None,P,True)
    for m in ms:o.data.materials.append(m)
    if len(ms)>1:
        for p in o.data.polygons:p.material_index=int(min(13,(p.center.y+1.78)/3.56*14))%2
    return o
gundukan('polisi_tidur_semen',[mat('semen_baru','C4BFB4',.95,noise=5,h2='B2ADA2',bump=.4)])
g=gundukan('polisi_tidur_cat',[mat('cat_hitam','202022',.7),putih]);g.hide_render=g.hide_viewport=True
def atap(n,x,y,z,w,d,t,m,c):
    for s in(-1,1):
        ang=math.atan2(t,d/2);L=math.hypot(t,d/2)+.12;k=int(L/.26)
        balok(n+f'_papan{s}',(x,y+s*d/4,z+t/2),(w,L,.05),m,c,0,(-s*ang,0,0))
        for i in range(k):
            q=(i+.5)/k;yy=y+s*(d/2+.05)*(1-q);zz=z+t*q-.0+.045
            tabung(n+f'_genteng{s}{i}',(x-w/2,yy,zz-.02),(x+w/2,yy,zz-.02),.045,m,c,seg=10)
    tabung(n+'_nok',(x-w/2-.03,y,z+t+.04),(x+w/2+.03,y,z+t+.04),.09,m,c)
    for s in(-1,1):obj(n+f'_segitiga{s}',[(x+s*(w/2-.25),y-d/2+.15,z),(x+s*(w/2-.25),y+d/2-.15,z),(x+s*(w/2-.25),y,z+t-.05)],[(0,1,2)],putih,c)
def jendela(x,y,z,c):
    balok('kusen',(x,y,z),(1.0,.08,1.1),kayu,c);balok('kaca',(x,y-.03,z),(.86,.06,.96),gelap,c,0);balok('palang',(x,y-.05,z),(.05,.05,.98),kayu,c,0);balok('palang2',(x,y-.05,z+.15),(.9,.05,.05),kayu,c,0)
def pot(x,y,c,s=1,m=None):
    putar('pot',[(0,0),(.11*s,0),(.16*s,.24*s),(.18*s,.24*s),(.18*s,.28*s),(.13*s,.28*s),(.12*s,.22*s),(0,.22*s)],m or bata,c,24,(x,y,0),tutup=False)
    for i in range(14):
        a=U(0,6.28);l=U(.3,.5)*s;h=U(.2,.5)*s;w=.045*s;d=Vector((math.cos(a),math.sin(a),0));n=Vector((-d.y,d.x,0));b=Vector((x,y,.22*s))
        p1=b+d*l*.5+Vector((0,0,h));p2=b+d*l+Vector((0,0,h*.8));obj('daun_pot',[b-n*.01,b+n*.01,p1+n*w,p2,p1-n*w],[(0,1,2,4),(2,3,4)],daun,c)
# teras Pak RW
hx,hy=3,6.6
balok('rumah',(hx,hy+1.6,1.5),(6.4,3.2,3.0),krem,T);balok('lantai_teras',(hx,hy-1.1,.09),(6.4,2.3,.18),mat('keramik','C98A6A',.35),T);balok('plint',(hx,hy-.01,.45),(6.42,.04,.55),mat('plint','9C4A33',.6),T,0)
balok('pintu',(hx-.3,hy-.03,1.2),(.95,.08,2.05),kayu,T);balok('gagang',(hx+.05,hy-.1,1.15),(.03,.05,.16),mat('kuningan','C9A24A',.3,1),T)
jendela(hx-2,hy-.03,1.6,T);jendela(hx+1.7,hy-.03,1.6,T)
for x in(-3.0,0.2,3.0):
    balok('tiang',(hx+x,hy-2.1,1.45),(.16,.16,2.7),putih,T);balok('kaki_tiang',(hx+x,hy-2.1,.35),(.26,.26,.4),mat('plint','9C4A33'),T)
atap('atap',hx,hy+.55,2.95,7.0,5.6,1.5,bata,T)
def kursi(x,y):
    r=mat('rotan','B98548',.7)
    balok('dudukan',(x,y,.62),(.52,.5,.06),r,T);balok('sandaran',(x,y+.25,.92),(.52,.05,.6),r,T,.02,(-.15,0,0))
    for a in(-.23,.23):
        for b in(-.21,.21):tabung('kaki_kursi',(x+a,y+b,.18),(x+a,y+b,.6),.02,r,T)
        tabung('lengan',(x+a,y-.22,.82),(x+a,y+.25,.84),.024,r,T);tabung('tiang_lengan',(x+a,y-.21,.6),(x+a,y-.21,.82),.02,r,T)
kursi(hx+1.2,hy-1.0);putar('meja',[(0,.62),(.3,.62),(.3,.66),(0,.66)],kayu,T,32,(hx+1.85,hy-1.15,0),tutup=False);tabung('kaki_meja',(hx+1.85,hy-1.15,.18),(hx+1.85,hy-1.15,.63),.04,kayu,T)
ck=(hx+1.82,hy-1.2,.66);gl=mat('keramik_putih','F4F2EC',.2,coat=1)
putar('cangkir',[(0,.004),(.026,.004),(.040,.065),(.036,.065),(.024,.010),(0,.010)],gl,T,32,ck,tutup=False);putar('tatakan',[(0,.0),(.04,.0),(.065,.012),(.04,.004),(0,.004)],gl,T,32,ck,tutup=False);putar('kopi',[(0,.054),(.0355,.054)],mat('kopi','2A1409',.1),T,32,ck,tutup=False)
for x in(-2.7,-2.2,2.6):pot(hx+x,hy-2.5,T,U(.9,1.2))
# pagar depan dengan bukaan
for a,b in((-9,-.4),(1.2+2.6,3.0+3.3),(6.3,20)):
    a2,b2=(a,b)
    balok('pagar_bawah',((a2+b2)/2,3.0,.28),(b2-a2,.14,.56),putih if b2<7 and a2>0 else hijau,X)
    n=int((b2-a2)/.16)
    for i in range(n+1):tabung('jeruji',(a2+(b2-a2)*i/n,3,.55),(a2+(b2-a2)*i/n,3,1.15),.011,besi,X,seg=8)
    for z in(.68,1.08):tabung('rel',(a2,3,z),(b2,3,z),.014,besi,X,seg=8)
    for q in(a2,b2):balok('pilar',(q,3,.62),(.24,.24,1.24),putih,X);balok('topi_pilar',(q,3,1.27),(.32,.32,.07),semen,X)
# rumah tetangga
for x,m,w in((-7.5,hijau,6.5),(13,mat('tembok_biru','8FB3CF',.85,noise=1,h2='80A5C2'),6.5),(21.5,krem,6)):
    balok('tetangga',(x,8.6,1.5),(w,3.6,3),m,X);jendela(x-1.5,6.78,1.6,X);jendela(x+1.7,6.78,1.6,X);balok('pintu_t',(x,6.78,1.1),(.95,.08,2.1),kayu,X);atap('atap_t',x,8.6,2.95,w+.6,5,1.4,bata,X)
# pos ronda (kanan)
rx,ry=8.6,4.3
balok('panggung',(rx,ry,.45),(1.9,1.5,.08),bambu,R)
for a in(-.88,.88):
    for b in(-.68,.68):tabung('tiang_pos',(rx+a,ry+b,0),(rx+a,ry+b,2.15),.045,bambu,R)
for z in(.7,.95):tabung('sandar',(rx-.88,ry+.68,z),(rx+.88,ry+.68,z),.03,bambu,R);tabung('sandar2',(rx+.88,ry-.68,z),(rx+.88,ry+.68,z),.03,bambu,R)
atap('atap_pos',rx,ry,2.1,2.4,2.1,.6,mat('seng','7F8C90',.5,.5),R)
tabung('kentongan',(rx-.88,ry-.82,1.25),(rx-.88,ry-.82,1.75),.07,kayu,R);balok('celah_kentongan',(rx-.88,ry-.885,1.5),(.022,.03,.34),mat('gelap','120C08'),R,0)
# jemuran (kiri)
j0,j1,jy=-5.6,-2.0,4.3
for x in(j0,j1):tabung('tiang_jemuran',(x,jy,0),(x,jy,1.95),.035,bambu,B)
selang('tali_jemuran',[(j0,jy,1.88),((j0+j1)/2,jy,1.80),(j1,jy,1.88)],.006,putih,B)
def kain(x,w,h,m,kaus=False):
    v=[];f=[];n=14;k=10
    for r in range(k+1):
        for i in range(n+1):
            u=i/n;q=r/k;v.append((x+w*(u-.5),jy+.05*math.sin(u*11+x)*q-.10*q*q,1.82-h*q))
    for r in range(k):
        for i in range(n):
            if kaus and r>=4 and (i<3 or i>=n-3):continue
            f.append((r*(n+1)+i,r*(n+1)+i+1,(r+1)*(n+1)+i+1,(r+1)*(n+1)+i))
    o=obj('cucian',v,f,m,B,True);s=o.modifiers.new('t','SOLIDIFY');s.thickness=.006
for x,w,h,c,k in((-5.05,.75,.62,'D8473A',1),(-4.2,.62,.85,'F2C14E',0),(-3.4,.78,.62,'EDEBE4',1),(-2.62,.55,.80,'3F7CAC',0)):kain(x,w,h,mat('kain'+c,c,.9),k)
# tiang listrik, kabel, pohon, bukit
for x in(-11,7,25):
    tabung('tiang_listrik',(x,2.9,0),(x,2.9,6.5),.10,semen,X,.07);balok('palang_listrik',(x,2.9,6.2),(.08,1.1,.08),kayu,X)
for dy in(-.45,.45):
    selang('kabel',[(-11,2.9+dy,6.25),(-2,2.9+dy,5.75),(7,2.9+dy,6.25),(16,2.9+dy,5.75),(25,2.9+dy,6.25)],.012,mat('kabel','151515'),X)
def pohon(x,y,s):
    tabung('batang',(x,y,0),(x+.15,y,2.4*s),.16*s,kayu,X,.10*s)
    for i in range(9):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=U(.6,.95)*s,location=(x+U(-.9,.9)*s,y+U(-.7,.7)*s,(2.8+U(-.3,1.0))*s));o=bpy.context.object
        for c in o.users_collection:c.objects.unlink(o)
        X.objects.link(o);o.name='rimbun';o.data.materials.append(daun);bpy.ops.object.shade_smooth()
        t=bpy.data.textures.get('riak') or bpy.data.textures.new('riak','CLOUDS');t.noise_scale=.35;d=o.modifiers.new('d','DISPLACE');d.texture=t;d.strength=.45;d.texture_coords='GLOBAL'
def pisang(x,y,s=1):
    tabung('batang_pisang',(x,y,0),(x,y,1.7*s),.11*s,mat('batang_pisang','9DAA5B',.7),X,.07*s)
    for i in range(9):
        a=i*2.4;L=U(1.3,1.8)*s;d=Vector((math.cos(a),math.sin(a),0));n=Vector((-d.y,d.x,0));v=[];f=[]
        for k in range(9):
            q=k/8;c=Vector((x,y,1.65*s))+d*L*q*.85+Vector((0,0,(1.15*q-1.35*q*q)*s*.95));w=.21*s*math.sin(math.pi*min(1,q*.93+.05))**.6
            v+=[c-n*w-Vector((0,0,.05)),c,c+n*w-Vector((0,0,.05))]
            if k:f+=[(3*k-3,3*k-2,3*k+1,3*k),(3*k-2,3*k-1,3*k+2,3*k+1)]
        obj('daun_pisang',v,f,daun,X,True)
pohon(-1.6,8.4,1.25);pohon(8.3,9.5,1.4);pohon(17.5,8.5,1.2);pohon(-14,8,1.3);pisang(7.0,6.6);pisang(-2.9,6.4,1.1);pisang(10.6,5.8,.9)
for i in range(420):
    x=U(-14,24);y=random.choice([U(-2.7,-2.25),U(2.78,2.9),U(3.3,4.2)]);h=U(.06,.2);a=U(0,3.14);obj('rumput',[(x-.02*math.cos(a),y-.02*math.sin(a),-.05),(x+.02*math.cos(a),y+.02*math.sin(a),-.05),(x+U(-.05,.05),y+U(-.05,.05),h)],[(0,1,2)],daun,X)
w=dunia('9CC4E4',.75);t=w.node_tree;bg=t.nodes['Background'];co=t.nodes.new('ShaderNodeTexCoord');se=t.nodes.new('ShaderNodeSeparateXYZ');q=t.nodes.new('ShaderNodeValToRGB')
q.color_ramp.elements[0].color=(*lin('FBE3BF'),1);q.color_ramp.elements[1].color=(*lin('7FB4DE'),1);q.color_ramp.elements[1].position=.45;t.links.new(co.outputs['Generated'],se.inputs[0]);t.links.new(se.outputs[2],q.inputs[0]);t.links.new(q.outputs[0],bg.inputs[0])
s=bpy.data.lights.new('Matahari_sore','SUN');s.energy=4.2;s.angle=.02;s.color=(1,.84,.64);so=bpy.data.objects.new('Matahari_sore',s);bpy.context.scene.collection.objects.link(so);so.rotation_euler=Vector((.62,.72,-.62)).to_track_quat('-Z','Y').to_euler()
K1=kamera((3.2,-8.5,2.3),(2.6,2,1.75),42,'Kam_utama');K2=kamera((5.1,-1.55,.42),(1.9,1.6,.62),38,'Kam_polisi_tidur');K3=kamera((3.5,3.35,1.55),(4.7,6.0,1.05),45,'Kam_teras')
atur();bpy.context.scene.camera=K1
if __name__=='__main__':
    bpy.ops.wm.save_as_mainfile(filepath=D+'/jalan_kampung.blend',compress=True);print('objek',len(bpy.data.objects))
