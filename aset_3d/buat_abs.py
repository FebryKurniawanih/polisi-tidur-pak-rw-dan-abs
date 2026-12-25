"""Peraga roda depan ABS (skematis). Poros roda = sumbu Y, kamera dari -Y. Satuan meter."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from alat import *
D=os.path.dirname(os.path.abspath(__file__));mulai()
RODA,REM,SEN,HID,BG=[kol(n) for n in('Roda_berputar','Rem_diam','Sensor','Jalur_minyak','Latar')]
karet=mat('karet','1D1D1F',.8);velg=mat('velg','3C3C3B',.35,.6,coat=.4);baja=mat('baja','C9CDD1',.28,1);alu=mat('alu','A7ACB2',.38,.9);kal=mat('kaliper_potong','2A4D9C',.35,.2,.26);kampas=mat('kampas','B0793A',.9);oranye=mat('sensor','FF7A1A',.4,emit=1.6)
minyak=mat('minyak_rem','D41E12',.3,emit=.25);bening=mat('selang_bening','DDE7F0',.08,alpha=.10);blok=mat('blok_abs','8FA3BF',.3,.1,.13);hitam=mat('plastik_hitam','232427',.5);kuning=mat('katup','F2A512',.4,emit=.3);hijau=mat('katup2','139C55',.4,emit=.3)
as_=bpy.data.objects.new('Poros_roda',None);RODA.objects.link(as_)
def ikut(o):o.parent=as_;return o
R=.285;prof=[]
for i in range(28):
    a=2*math.pi*i/28;prof.append((R-.045+.047*math.cos(a)*(1.0 if math.cos(a)>0 else .85),.052*math.sin(a)))
# ban dengan alur air berbentuk V (alur masuk ke dalam karet)
def ban():
    N,M=720,72;v=[];f=[]
    for i in range(N):
        a=2*math.pi*i/N
        for j in range(M):
            b=2*math.pi*j/M;c=math.cos(b);y=.052*math.sin(b);r=.047*c*(1 if c>0 else .85)
            if c>.35:
                k=(a*30/(2*math.pi)+abs(y)*16+(.5 if y>0 else 0))%1
                if (k<.17 and abs(y)>.007) or abs(y)<.0022:r-=.0045;y*=.93
            v.append(((R-.045+r)*math.cos(a),y,(R-.045+r)*math.sin(a)))
    for i in range(N):
        for j in range(M):f.append((i*M+j,((i+1)%N)*M+j,((i+1)%N)*M+(j+1)%M,i*M+(j+1)%M))
    return obj('ban',v,f,karet,RODA,True)
ikut(ban())
ikut(putar('pelek',[(.205,-.040),(.212,-.040),(.212,-.032),(.190,-.022),(.190,.022),(.212,.032),(.212,.040),(.205,.040),(.180,.020),(.180,-.020)],velg,RODA,96,sumbu='y'))
ikut(putar('hub',[(.012,-.045),(.036,-.045),(.040,-.02),(.040,.03),(.012,.03)],velg,RODA,48,sumbu='y'))
for i in range(5):
    a=2*math.pi*i/5+.3
    for s in(-1,1):
        o=ikut(balok('jari_velg',(0,0,0),(.152,.024,.017),velg,RODA,.005));o.matrix_local=Matrix.Rotation(-(a+s*.10),4,'Y')@Matrix.Translation((.111,.008,0))@Matrix.Rotation(s*.10,4,'Y')
# cakram berlubang: cincin dengan lubang
def cincin(n,r0,r1,y,th,m,col,holes,rh,seg=240,rings=16):
    v=[];f=[]
    for i in range(seg):
        for j in range(rings+1):
            a=2*math.pi*i/seg;r=r0+(r1-r0)*j/rings;v.append((r*math.cos(a),y,r*math.sin(a)))
    for i in range(seg):
        for j in range(rings):
            a=2*math.pi*(i+.5)/seg;r=r0+(r1-r0)*(j+.5)/rings;x,z=r*math.cos(a),r*math.sin(a)
            if any((x-h[0])**2+(z-h[1])**2<rh*rh for h in holes):continue
            f.append((i*(rings+1)+j,i*(rings+1)+j+1,((i+1)%seg)*(rings+1)+j+1,((i+1)%seg)*(rings+1)+j))
    o=obj(n,v,f,m,col);s=o.modifiers.new('t','SOLIDIFY');s.thickness=th;return o
H=[(r*math.cos(a),r*math.sin(a)) for k in range(24) for r,a in[((.080,.092,.104)[k%3],2*math.pi*k/24)]]
ikut(cincin('cakram',.070,.115,-.060,.004,baja,RODA,H,.0046,480,28))
for i in range(5):
    a=2*math.pi*i/5;ikut(tabung('dudukan_cakram',(.030*math.cos(a),-.056,.030*math.sin(a)),(.074*math.cos(a),-.060,.074*math.sin(a)),.007,velg,RODA))
S=[(.0555*math.cos(2*math.pi*k/36),.0555*math.sin(2*math.pi*k/36)) for k in range(36)]
ikut(cincin('rotor_sensor',.046,.062,-.070,.002,mat('rotor_sensor','E9EDF0',.25,1),RODA,S,.0030,432,16))
as_.rotation_euler=(0,.2,0)
# garpu, kaliper, kampas, piston
tabung('garpu',(.0,-.105,.0),(-.13,-.105,.60),.019,alu,REM);tabung('garpu_atas',(-.075,-.105,.345),(-.14,-.105,.645),.024,mat('garpu_hitam','2B2C2F',.35,.4,coat=.4),REM);tabung('as_roda',(0,-.125,0),(0,.06,0),.010,baja,REM);tabung('mur_as',(0,-.130,0),(0,-.118,0),.017,baja,REM,seg=6)
cx,cz=(.094*math.cos(2.45),.094*math.sin(2.45))
kp=balok('kaliper',(cx,-.062,cz),(.082,.062,.056),kal,REM,.010,(0,-(2.45-math.pi/2),0))
u=Vector((math.cos(2.45),0,math.sin(2.45)));tg=Vector((-u.z,0,u.x))
for s,n in((-1,'luar'),(1,'dalam')):
    balok('kampas_'+n,(cx,-.060+s*.0065,cz),(.052,.007,.034),kampas,REM,.002,(0,-(2.45-math.pi/2),0))
for s in(-1,1):
    c=Vector((cx,0,cz))+tg*s*.017;tabung(f'piston{s}',(c.x,-.090,c.z),(c.x,-.071,c.z),.0125,baja,REM)
# sensor
sp=Vector((.0555*math.cos(1.15),-.0,.0555*math.sin(1.15)))
tabung('sensor_kepala',(sp.x,-.088,sp.z),(sp.x,-.0735,sp.z),.0085,oranye,SEN);balok('sensor_badan',(sp.x+.006,-.094,sp.z+.008),(.034,.014,.022),oranye,SEN,.004,(0,-.5,0))
selang('kabel_sensor',[(sp.x+.015,-.096,sp.z+.018),(.075,-.12,.17),(.035,-.13,.36),(.11,-.12,.475)],.0035,oranye,SEN)
# blok ABS: katup masuk (kuning), katup buang (hijau), tuas rem
bx,bz=.165,.525
balok('blok_abs',(bx,-.10,bz),(.150,.07,.125),blok,HID,.010)
def pipa(n,p):selang(n+'_bening',p,.0070,bening,HID);return selang(n+'_minyak',p,.0042,minyak,HID)
pipa('tuas_ke_abs',[(-.065,-.145,.735),(.03,-.15,.72),(.13,-.115,.66),(bx-.035,-.105,bz+.055),(bx-.035,-.105,bz+.018)])
pipa('abs_ke_kaliper',[(bx-.035,-.105,bz-.018),(bx-.035,-.105,bz-.062),(.075,-.15,.36),(-.02,-.155,.20),(cx+.012,-.115,cz+.040),(cx,-.088,cz+.012)])
pipa('jalur_buang',[(bx-.035,-.105,bz-.038),(bx+.005,-.105,bz-.040),(bx+.035,-.105,bz-.018)])
pipa('jalur_balik',[(bx+.035,-.105,bz+.018),(bx+.025,-.105,bz+.045),(bx-.035,-.105,bz+.042)])
for n,x,m in(('katup_masuk',bx-.035,kuning),('katup_buang',bx+.035,hijau)):
    tabung(n+'_rumah',(x,-.105,bz-.020),(x,-.105,bz+.020),.0165,bening,HID);tabung(n,(x-.013,-.105,bz),(x+.013,-.105,bz),.0085,m,HID);tabung(n+'_kepala',(x,-.105,bz-.007),(x,-.105,bz+.007),.0125,m,HID)
mt=(-.10,-.14,.735);tabung('master_rem',(mt[0]-.035,mt[1],mt[2]),(mt[0]+.04,mt[1],mt[2]),.016,hitam,HID);balok('tabung_minyak',(mt[0],mt[1],mt[2]+.032),(.055,.038,.036),hitam,HID,.006)
tabung('setang',(-.25,-.105,.74),(.06,-.105,.74),.011,alu,HID);tabung('grip',(-.25,-.105,.74),(-.155,-.105,.74),.0175,karet,HID)
selang('tuas_rem',[(-.085,-.158,.733),(-.13,-.180,.728),(-.19,-.178,.724),(-.245,-.168,.722)],.0065,baja,HID)
# latar
pr=[(-4,0)]+[(1.2+1*math.sin(k*math.pi/40),1-1*math.cos(k*math.pi/40)) for k in range(21)]+[(2.2,5)]
o=obj('latar',[(x,y,z-R-.002) for y,z in pr for x in(-5,5)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],mat('latar','C9CDD3',.8),BG,True)
balok('aspal_peraga',(0,.0,-R-.016),(1.1,.26,.030),mat('aspal','45464A',.92,noise=9,h2='5A5A5E',bump=.5),BG,.004)
dunia('DCE6F2',.45);lampu((-1.2,-1.6,1.7),(0,0,.2),38,.8,(1,.94,.86));lampu((1.6,-1.3,.7),(0,0,.2),12,1.2,(.8,.9,1));lampu((.4,1.0,1.5),(0,0,.3),25,.7,(1,1,1))
K1=kamera((.35,-2.7,.42),(.0,0,.235),70,'Kam_penuh');K2=kamera((.20,-.75,.16),(.0,-.06,.035),62,'Kam_sensor');K3=kamera((.20,-1.0,.58),(.15,-.1,.535),88,'Kam_katup')
atur();bpy.context.scene.camera=K1
if __name__=='__main__':bpy.ops.wm.save_as_mainfile(filepath=D+'/roda_abs.blend',compress=True);print('objek',len(bpy.data.objects))
