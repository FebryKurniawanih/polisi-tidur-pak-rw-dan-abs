"""Figur 3D bokem 1 (Vario) & bokem 2 (Aerox), dibuat dari rumus bentuk (SDF). Satuan meter, hadap -Y."""
import bpy, numpy as np, math, sys, os
from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix, diags
from mathutils import Matrix, Vector
OUT=os.path.dirname(os.path.abspath(__file__))
V=lambda *a: np.array(a,float)
# ---------- SDF ----------
def cone(P,a,b,r1,r2):
    a=np.asarray(a,float);b=np.asarray(b,float);ba=b-a;L=float(ba@ba)
    t=np.clip(((P[0]-a[0])*ba[0]+(P[1]-a[1])*ba[1]+(P[2]-a[2])*ba[2])/L,0,1)
    return np.sqrt((P[0]-a[0]-t*ba[0])**2+(P[1]-a[1]-t*ba[1])**2+(P[2]-a[2]-t*ba[2])**2)-(r1+(r2-r1)*t)
def ell(P,c,r):
    k0=np.sqrt(sum(((P[i]-c[i])/r[i])**2 for i in range(3)))
    k1=np.sqrt(sum(((P[i]-c[i])/r[i]**2)**2 for i in range(3)))+1e-9
    return k0*(k0-1)/k1
def box(P,c,h,r):
    q=[np.abs(P[i]-c[i])-h[i]+r for i in range(3)]
    return np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def su(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k/4
def sm(a,b,k): return -su(-a,-b,k)
def cut(a,b,k): return sm(a,-b,k)          # a dikurangi b
def path(P,pts,r):
    d=None
    for a,b in zip(pts[:-1],pts[1:]):
        e=cone(P,a,b,r,r); d=e if d is None else np.minimum(d,e)
    return d
def grid_mesh(f,lo,hi,h):
    ax=[np.arange(lo[i],hi[i]+h,h,dtype=np.float32) for i in range(3)]
    D=f(np.meshgrid(*ax,indexing='ij',sparse=False))
    v,fc,_,_=marching_cubes(D,0,spacing=(h,)*3)
    return v+np.array(lo),fc
# ---------- kerangka ----------
def side(s): return dict(sh=V(s*.15,0,1.145),el=V(s*.30,.012,.985),wr=V(s*.44,-.004,.835),
    hip=V(s*.075,0,.76),kn=V(s*.088,-.008,.42),an=V(s*.092,.012,.085))
S={'L':side(1),'R':side(-1)}
def hand_axes(s):
    d=S[s]['wr']-S[s]['el']; d/=np.linalg.norm(d); return d
def torso(P,off=0,flare=0):
    z=P[2]; zs=[.66,.74,.90,1.06,1.14,1.19,1.23]
    w=np.interp(z,zs,[.125,.132,.118,.140,.135,.085,.05])+off+flare*np.clip((1.0-z)/.3,0,1)
    d=np.interp(z,zs,[.095,.10,.088,.095,.082,.062,.045])+off+flare*np.clip((1.0-z)/.3,0,1)
    k=np.sqrt((P[0]/w)**2+(P[1]/d)**2)
    return np.maximum((k-1)*np.minimum(w,d),np.maximum(z-1.215-off,.66-z))
def folds(P,seed,amp):
    r=np.random.RandomState(seed);o=0
    for i in range(7):
        k=r.normal(size=3)*V(22,22,42); o=o+np.sin(P[0]*k[0]+P[1]*k[1]+P[2]*k[2]+r.rand()*6)
    return amp*o/3
def foot(P,s):
    x=S[s]['an'][0]; q=1 if s=='L' else -1
    d=cone(P,(x,.04,.052),(x+q*.006,-.085,.045),.031,.029)
    d=su(d,ell(P,(x+q*.008,-.085,.042),(.041,.045,.022)),.02)
    d=su(d,cone(P,(x,.012,.10),(x+q*.004,-.06,.058),.03,.024),.03)
    for i,(o,y,r) in enumerate([(-.024,-.135,.0135),(-.004,-.138,.0105),(.012,-.132,.010),(.026,-.124,.0095),(.038,-.113,.009)]):
        d=su(d,cone(P,(x+q*(o*.9),-.095,.036),(x+q*o,y,.022+r),.012,r),.006)
    return d
def leg(P,s):
    b=S[s]; d=cone(P,b['hip'],b['kn'],.072,.047)
    d=su(d,cone(P,b['kn'],b['an'],.044,.029),.03)
    m=b['kn']*.68+b['an']*.32
    d=su(d,ell(P,(m[0],.022,m[2]),(.042,.044,.095)),.03)
    d=su(d,ell(P,(b['kn'][0],-.032,b['kn'][2]),(.030,.028,.036)),.02)
    return su(d,foot(P,s),.025)
def arm(P,s,s2):
    b=S[s]; q=1 if s=='L' else -1; d0=hand_axes(s); n=V(-q*.73,0,-.68)
    d=cone(P,b['sh'],b['el'],.044,.034); d=su(d,cone(P,b['el'],b['wr'],.034,.024),.02)
    m=b['el']*.7+b['wr']*.3; d=su(d,cone(P,m,m+d0*.05,.036,.03),.03)
    w=b['wr']
    for y in(-.022,-.007,.008,.022): d=su(d,cone(P,w+d0*.012+V(0,y*.6,0),w+d0*.07+V(0,y,0),.0155,.0135),.014)
    for y,L,r in((-.028,.060,.0098),(-.009,.068,.0102),(.010,.063,.0098),(.028,.050,.0088)):
        a=w+d0*.073+V(0,y,0); c=a+d0*L*.5+n*.003; e=a+d0*L+n*.012
        d=su(d,np.minimum(cone(P,a,c,r+.001,r),cone(P,c,e,r,r-.0015)),.006)
    a=w+d0*.022+V(0,-.024,0); c=w+d0*.05+V(0,-.048,0)+n*.008; e=w+d0*.082+V(0,-.056,0)+n*.014
    d=su(d,np.minimum(cone(P,a,c,.0155,.012),cone(P,c,e,.012,.0095)),.012)
    c0,dd=(b['wr']-d0*.045,d0) if s2 else (b['sh']*.55+b['el']*.45,(b['el']-b['sh'])/np.linalg.norm(b['el']-b['sh']))
    return np.maximum(d,-sum((P[i]-c0[i])*dd[i] for i in range(3)))      # bagian di balik lengan baju dibuang
EY=V(.043,-.088,1.360)
def mouth(P,shock):     # penampang mulut 2D (x,z), rongga di depan y=-.066
    x,y,z=P; c,a,h=(1.270,.024,.024) if shock else (1.279,.041,.0125)
    zz=z-c-(0 if shock else 6.5*x*x); k0=np.sqrt((x/a)**2+(zz/h)**2); k1=np.sqrt((x/a**2)**2+(zz/h**2)**2)+1e-6
    return np.maximum(k0*(k0-1)/k1,y+.066)
def head(P,shock):
    A=[np.abs(P[0]),P[1],P[2]]; dz=-.012 if shock else 0
    d=ell(P,(0,.006,1.378),(.108,.122,.118))
    d=su(d,cone(P,(0,-.022,1.318),(0,-.056,1.256+dz),.088,.052),.05)
    d=su(d,ell(A,(.054,-.066,1.312),(.042,.042,.036)),.035)
    d=su(d,cone(P,(0,.02,1.29),(0,.012,1.17),.05,.047),.03)
    d=su(d,cone(A,(.020,-.110,1.404),(.066,-.090,1.402),.012,.010),.02)
    d=cut(d,ell(A,tuple(EY+V(0,-.012,0)),(.033,.03,.030)),.012)
    d=su(d,cone(P,(0,-.108,1.366),(0,-.134,1.330),.010,.0175),.018)
    d=su(d,ell(A,(.017,-.120,1.326),(.0115,.013,.0105)),.010)
    ear=cut(ell(A,(.112,.016,1.345),(.016,.028,.036)),ell(A,(.127,.006,1.348),(.010,.016,.022)),.008)
    d=su(d,ear,.012)
    m=mouth(P,shock); d=su(d,np.maximum(np.maximum(np.abs(m)-.0032,np.abs(d)-.0022),P[1]+.07),.007)
    return cut(d,m,.003)
HC=V(0,.008,1.372)
def helm_o(P,off=0):
    z=P[2]-HC[2]; zz=np.where(z>0,z/(.153+off),z*.55)
    k=np.sqrt((P[0]/(.150+off))**2+((P[1]-HC[1])/(.164+off))**2+zz**2); return (k-1)*(.15+off)
def helm_open(P):
    return box(P,(0,-.17,1.30),(.2,.135,.128),.05)
def helm(P):
    d=sm(helm_o(P),-helm_o(P,-.022),.006)
    d=sm(d,1.262-P[2]-.10*np.clip(-(P[1]-.0),0,.1),.008)
    return cut(d,helm_open(P),.008)
def visor(P):
    d=np.abs(helm_o(P,.012))-.0022
    return sm(sm(d,P[1]+.030,.004),box(P,(0,-.1,1.352),(.3,.3,.078),.03),.004)
def strap(P):
    pts=[V(.118*math.cos(t),-.012-.035*math.sin(t),1.285-.075*math.sin(t)) for t in np.linspace(0,math.pi,17)]
    return path(P,pts,.0065)
def hair(P,style):
    d=ell(P,(0,.008,1.382),(.115,.130,.125)); d=cut(d,box(P,(0,-.13,1.32),(.2,.085,.10),.03),.012)
    d=sm(d,1.30-P[2],.01); d=cut(d,ell([np.abs(P[0]),P[1],P[2]],(.115,.012,1.34),(.03,.035,.042)),.01)
    r=np.random.RandomState(4+style)
    for i,x in enumerate(np.linspace(-.075,.075,9)):
        y=-.120*math.sqrt(max(.05,1-(x/.115)**2)); l=.032+.016*r.rand()
        sweep=.022 if style==1 else -.012+.024*r.rand()
        d=su(d,np.minimum(cone(P,(x,y+.014,1.452),(x+sweep*.5,y-.007,1.434),.013,.011),
                 cone(P,(x+sweep*.5,y-.007,1.434),(x+sweep,y-.010,1.434-l*.75),.011,.002)),.007)
    if style==1:                                         # buntut belakang
        for x in np.linspace(-.05,.05,6): d=su(d,cone(P,(x,.105,1.31),(x*1.2,.108,1.215-.02*r.rand()),.018,.004),.012)
    return d
def shirt(P,s2):
    D=torso(P,.020,.016 if s2 else .026)
    for s in 'LR': D=su(D,cone(P,S[s]['hip']+V(0,0,.06),S[s]['hip']-V(0,0,.12),.100,.106),.05)
    for s in 'LR':
        b=S[s]; e=b['sh']+(b['el']-b['sh'])*.72
        if s2: D=su(su(D,cone(P,b['sh'],b['el'],.062,.050),.045),cone(P,b['el'],b['wr']-hand_axes(s)*.015,.050,.041),.02)
        else:  D=su(D,cone(P,b['sh'],b['el'],.066,.068),.045)
    D=D+folds(P,3 if s2 else 8,.0065)*(.35+.65*np.clip((1.12-P[2])/.2,0,1))
    I=D+.009; D=sm(D,.665-P[2] if s2 else .640-P[2],.006)
    for s in 'LR':
        b=S[s]; d0=b['el']-b['sh']; d0=d0/np.linalg.norm(d0); e=b['sh']+d0*.150
        if s2: d0=hand_axes(s); e=b['wr']-d0*.012
        pl=sum((P[i]-e[i])*d0[i] for i in range(3)); q=1 if s=='L' else -1
        D=np.where(P[0]*q>.17,sm(D,pl,.006),D)
    D=sm(D,-I,.004)
    neck=cone(P,(0,-.012,1.16),(0,-.02,1.30),.050,.075); D=cut(D,neck,.006)
    if s2:   # tudung hoodie
        A=np.sqrt((P[0]/1.12)**2+(P[1]-.012)**2); th=np.clip((P[1]+.03)/.11,0,1)
        ring=np.sqrt((A-.079-.012*th)**2+((P[2]-1.195-.012*th)*.75)**2)-(.017+.020*th)
        D=su(D,ring+folds(P,5,.003),.014)
        D=su(D,cut(box(P,(0,-.118,.80),(.085,.016,.055),.014),box([np.abs(P[0]),P[1],P[2]],(.10,-.12,.845),(.032,.05,.035),.01),.01),.008)
    return D
def shorts(P,s2):
    D=su(torso(P,.006),ell(P,(0,0,.67),(.09,.085,.085)),.04); D=np.maximum(D,P[2]-.80)
    for s in 'LR':
        b=S[s]; D=su(D,cone(P,b['hip']+V(0,0,.02),b['kn'],.088,.079 if s2 else .088),.03)
    D=D+folds(P,12+s2,.0045); I=D+.009
    return sm(sm(D,(.455 if s2 else .425)-P[2],.006),-I,.004)
def soles(P,s):
    x=S[s]['an'][0];q=1 if s=='L' else -1
    f=[P[0],P[1],P[2]*0]; d=cone(f,(x,.045,0),(x+q*.007,-.095,0),.038,.047)
    return sm(d,np.abs(P[2]-.0105)-.0105,.006)
def sstrap(P,s):
    x=S[s]['an'][0];q=1 if s=='L' else -1; d=None
    zz=np.linspace(.02,.14,241)
    for ex,ey in((x-.040,.0),(x+.042,.0)):
        pts=[V(x-q*.014,-.118,.02)]
        for t in np.linspace(0,1,12):
            px=(x-q*.014)*(1-t)+ex*t; py=-.112*(1-t)+ey*t
            col=foot([np.full(241,px),np.full(241,py),zz],s); ins=np.where(col<0)[0]
            pts.append(V(px,py,max(zz[ins[-1]] if len(ins) else .02,.02+.045*(1-t))+.002))
        pts.append(V(ex,ey,.014)); e=path(P,pts,.0062); d=e if d is None else su(d,e,.004)
    return d
# ---------- tulang ----------
B={}
def bone(n,a,b,par,rad): B[n]=(V(*a),V(*b),par,rad)
bone('pinggul',(0,0,.74),(0,0,.86),None,.12);bone('perut',(0,0,.86),(0,0,1.0),'pinggul',.115)
bone('dada',(0,0,1.0),(0,0,1.17),'perut',.115);bone('leher',(0,.01,1.17),(0,.01,1.26),'dada',.05);bone('kepala',(0,.01,1.26),(0,.01,1.52),'leher',.12)
for s in 'LR':
    b=S[s];d0=hand_axes(s);k=b['wr']+d0*.073
    bone('lengan_atas.'+s,b['sh'],b['el'],'dada',.045);bone('lengan_bawah.'+s,b['el'],b['wr'],'lengan_atas.'+s,.035)
    bone('telapak.'+s,b['wr'],k,'lengan_bawah.'+s,.02);bone('jari1.'+s,k,k+d0*.032,'telapak.'+s,.01);bone('jari2.'+s,k+d0*.032,k+d0*.066,'jari1.'+s,.01)
    bone('paha.'+s,b['hip'],b['kn'],'pinggul',.07);bone('betis.'+s,b['kn'],b['an'],'paha.'+s,.04)
    bone('kaki.'+s,b['an'],(b['an'][0],-.12,.03),'betis.'+s,.03)
def make_rig(name,col):
    ad=bpy.data.armatures.new(name+'_rangka');o=bpy.data.objects.new(name+'_rangka',ad);col.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
    for n,(a,b,p,_) in B.items():
        e=ad.edit_bones.new(n);e.head=a;e.tail=b
        if p:e.parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT');o.hide_render=True;o.show_in_front=True;return o
def weights(v,f,names,soft,it):
    P=[v[:,0],v[:,1],v[:,2]];D=[]
    for n in names:
        a,b,_,r=B[n]
        if n in('pinggul','perut','dada'):
            d=torso([P[0],P[1],np.clip(P[2],.70,1.15)],.0); d=np.maximum(d,0)+np.maximum(np.maximum(a[2]-P[2],P[2]-b[2]),0)
        else: d=np.maximum(cone(P,a,b,r,r),-.02)
        D.append(d)
    D=np.array(D).T; W=np.exp(-(D-D.min(1,keepdims=True))/soft); W/=W.sum(1,keepdims=True)
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);N=len(v)
    A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(N,N)).tocsr()
    A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(it): W=.5*W+.5*(A@W)
    return W
def mat(name,rough=.6,sss=0,coat=0,bump=None,alpha=1,color=None,trans=0):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat;p.inputs['Transmission Weight'].default_value=trans
    if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(1,.35,.2);p.inputs['Subsurface Scale'].default_value=.012
    if color:p.inputs['Base Color'].default_value=(*color,1)
    else:
        a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Warna';nt.links.new(a.outputs[0],p.inputs['Base Color'])
    p.inputs['Alpha'].default_value=alpha
    if bump:
        t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump[0];t.inputs['Detail'].default_value=4
        c=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(c.outputs['Object'],t.inputs['Vector'])
        u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump[1];u.inputs['Distance'].default_value=.001
        nt.links.new(t.outputs[0],u.inputs['Height']);nt.links.new(u.outputs[0],p.inputs['Normal'])
    return m
lin=lambda h:np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4)])
def add(name,v,f,colr,m,rig,col,names,soft=.010,it=6):
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f.tolist());me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    C=np.ones((len(v),4),np.float32);C[:,:3]=colr
    at=me.color_attributes.new('Warna','FLOAT_COLOR','POINT');at.data.foreach_set('color',C.ravel())
    o=bpy.data.objects.new(name,me);col.objects.link(o)
    W=weights(v,f,names,soft,it) if len(names)>1 else np.ones((len(v),1))
    for j,n in enumerate(names):
        g=o.vertex_groups.new(name=n);w=np.round(W[:,j],3)
        for val in np.unique(w[w>0]): g.add(np.where(w==val)[0].tolist(),float(val),'REPLACE')
    md=o.modifiers.new('Rangka','ARMATURE');md.object=rig;md.use_deform_preserve_volume=True;o.parent=rig
    if any(k in name for k in('_baju','_celana','_tangan','_kaki.')):
        h=o.modifiers.new('Halus','SMOOTH');h.factor=.5;h.iterations=8 if ('_baju' in name or '_celana' in name) else 4
    return o
def mix(c,d,t): t=np.clip(t,0,1)[:,None]; return c*(1-t)+d*t
def sphere(c,r,n=48):
    import bmesh
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=r);bmesh.ops.triangulate(bm,faces=bm.faces)
    v=np.array([x.co[:] for x in bm.verts])+c;f=np.array([[x.index for x in q.verts] for q in bm.faces]);bm.free();return v,f
def build(name,c,s2):
    col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col);rig=make_rig(name,col)
    skin=lin(c['kulit']);ms=mat('kulit',.5,.12,0,(260,.12));mk=mat('kain',.88,0,0,(900,.35));mp=mat('plastik',.35);mh=mat('cat_helm',.22,0,1)
    hd=['leher','kepala'];K=['kepala']
    for shock in(0,1):
        v,f=grid_mesh(lambda P:head(P,shock),(-.14,-.17,1.17),(.14,.15,1.52),.0022);P=v.T
        C=np.tile(skin,(len(v),1));A=[abs(P[0]),P[1],P[2]]
        C=mix(C,lin('C4604A'),.22*np.exp(-(ell(A,(.066,-.10,1.318),(.02,.02,.016))/.014).clip(0)**2))
        C=mix(C,lin('C4604A'),.22*np.exp(-(ell(P,(0,-.136,1.328),(.012,.012,.01))/.010).clip(0)**2))
        m=mouth(P,shock);d0=-.112 if shock else -.108+9*P[0]**2;C=mix(C,lin('A8574A'),.6*(1-np.clip((np.abs(m)-.003)/.004,0,1))*(P[1]<-.075))
        C=mix(C,lin('2A0809'),((P[1]-d0)-.006)/.004*((m<.002)&(P[1]<-.055)))
        o=add(f"{name}_kepala_{'kaget' if shock else 'nyengir'}",v,f,C,ms,rig,col,hd,.02,20)
        def teeth(P):
            t=mouth(P,shock)+.0015; zz=P[2]-(0 if shock else 6.5*P[0]**2)
            arc=np.abs(np.sqrt(P[0]**2+(P[1]+.045)**2)-(.052 if shock else .053))-.004
            top=(1.2865 if shock else 1.2775)-zz
            d=np.maximum(np.maximum(t-.004,arc),top)
            return np.maximum(d,.0012-np.abs(((P[0]+.0)/.0105+100.5)%1-.5)*.0105) if not shock else d
        v,f=grid_mesh(teeth,(-.05,-.12,1.25),(.05,-.05,1.315),.0009)
        t=add(f"{name}_gigi_{'kaget' if shock else 'nyengir'}",v,f,lin('EFE8DA'),mat('gigi',.25),rig,col,K)
        def brow(P):
            A=[np.abs(P[0]),P[1],P[2]];u=.012 if shock else 0; q=-.006 if not shock else .004
            return np.minimum(cone(A,(.018,-.1235,1.402+u+q),(.045,-.119,1.409+u),.0052,.0058),cone(A,(.045,-.119,1.409+u),(.072,-.100,1.398+u),.0058,.0025))
        v,f=grid_mesh(brow,(-.085,-.14,1.375),(.085,-.085,1.435),.0014)
        b=add(f"{name}_alis_{'kaget' if shock else 'nyengir'}",v,f,lin('1C1310'),mat('rambut',.55),rig,col,K)
        def lid(P):
            A=[np.abs(P[0]),P[1],P[2]];d=np.abs(ell(A,EY,(.0315,)*3))-.0016
            t=.016 if shock else .008
            return sm(d,(EY[2]+t)-P[2]-.25*(P[1]-EY[1]),.002)
        v,f=grid_mesh(lid,(-.08,-.125,1.33),(.08,-.05,1.40),.0011)
        l=add(f"{name}_kelopak_{'kaget' if shock else 'nyengir'}",v,f,skin*.9,ms,rig,col,K)
        for x in(o,t,b,l): x.hide_render=x.hide_viewport=bool(shock)
    for s,q in(('L',1),('R',-1)):
        e=EY*V(q,1,1);v,f=sphere(e,.030,260);g=V(-.10*q,-1,-.02);g/=np.linalg.norm(g)
        a=np.degrees(np.arccos(np.clip(((v-e)/.030)@g,-1,1)))
        C=np.tile(lin('F2EEE8'),(len(v),1));C=mix(C,lin('1D0F08'),(28-a)/1.5);C=mix(C,lin('5A3319'),(25-a)/2);C=mix(C,lin('050404'),(14-a)/1.5)
        add(f"{name}_mata.{s}",v,f,C,mat('mata',.05,0,1),rig,col,K)
    v,f=grid_mesh(lambda P:hair(P,s2),(-.15,-.17,1.17),(.15,.17,1.53),.0024)
    C=mix(np.tile(lin('1B1310'),(len(v),1)),lin(c['rambut']),np.clip((-.09-v[:,1])/.02,0,1)*np.clip((1.452-v[:,2])/.02,0,1));add(name+'_rambut',v,f,C,mat('rambut',.55),rig,col,K)
    v,f=grid_mesh(helm,(-.17,-.18,1.23),(.17,.19,1.55),.0026);P=v.T
    C=np.tile(lin(c['helm']),(len(v),1));st=np.abs(P[0]) 
    C[(st<.030)]=lin(c['garis']);C[(st>.030)&(st<.036)]=lin('F4F1EA')
    inn=helm_o(P)<-.012;edge=(helm_open(P)<.010)|(P[2]<1.274-.10*np.clip(-P[1],0,.1));C[inn|edge]=lin('17181A')
    add(name+'_helm',v,f,C,mh,rig,col,K)
    v,f=grid_mesh(visor,(-.18,-.20,1.25),(.18,0,1.46),.0022)
    a=math.radians(-50);R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);pv=V(0,.0,1.355)
    v=(v-pv)@R.T+pv+V(0,-.004,.006)
    add(name+'_kaca_helm',v,f,lin('222222'),mat('kaca_'+c['kaca'],.03,0,0,None,.30,tuple(lin(c['kaca']))),rig,col,K)
    v,f=grid_mesh(lambda P:np.minimum(strap(P),np.minimum(ell(P,(.153,-.004,1.36),(.010,.016,.016)),ell(P,(-.153,-.004,1.36),(.010,.016,.016)))),(-.18,-.08,1.19),(.18,.03,1.39),.0022)
    add(name+'_tali_helm',v,f,lin('202124'),mp,rig,col,K)
    AL='dada lengan_atas.L lengan_bawah.L lengan_atas.R lengan_bawah.R'.split()
    v,f=grid_mesh(lambda P:shirt(P,s2),(-.50,-.18,.62),(.50,.18,1.29),.0034);P=v.T
    C=np.tile(lin(c['baju']),(len(v),1))
    if s2:
        A=[np.abs(P[0]),P[1],P[2]];b=S['L'];lg=np.minimum(cone(A,b['sh']+(b['el']-b['sh'])*.12,b['el'],.062,.050),cone(A,b['el'],b['wr'],.05,.041))<.008+.004*(P[2]<1.05); lg&=~((np.abs(P[0])<.178)&(P[2]<1.03)); C[lg]=lin(c['baju2']); C[(P[2]>.985)&(P[2]<1.03)&~lg]=lin('F4F1EA'); C[P[2]<.695]=lin(c['baju2'])
        C[(np.sqrt(((np.abs(P[0])-S['L']['wr'][0])**2+(P[2]-S['L']['wr'][2])**2))<.05)]=lin(c['baju'])
    else:
        z=np.where(np.abs(P[0])<.185-.35*np.clip(P[2]-.98,0,1),P[2],0); C[(z>.925)&(z<1.035)]=lin(c['baju2']); C[((z>.915)&(z<.925))|((z>1.035)&(z<1.045))]=lin('F4F1EA')
    add(name+'_baju',v,f,C,mk,rig,col,['pinggul','perut']+AL,.013,30)
    v,f=grid_mesh(lambda P:shorts(P,s2),(-.21,-.16,.40),(.21,.16,.82),.0034);P=v.T
    C=np.tile(lin(c['celana']),(len(v),1));C[(np.abs(P[0])>.12)&(np.abs(P[1])<.020)]=lin(c['baju2'] if not s2 else 'F4F1EA')
    add(name+'_celana',v,f,C,mk,rig,col,['pinggul','paha.L','paha.R'],.014,40)
    for s,q in(('L',1),('R',-1)):
        lo,hi=((.08,-.10,.66),(.58,.06,1.21)) if q>0 else ((-.58,-.10,.66),(-.08,.06,1.21))
        v,f=grid_mesh(lambda P:arm(P,s,s2),lo,hi,.0024)
        add(f'{name}_tangan.{s}',v,f,skin,ms,rig,col,[x+'.'+s for x in('lengan_atas','lengan_bawah','telapak','jari1','jari2')],.005,8)
        lo,hi=((0,-.17,.0),(.20,.10,.84)) if q>0 else ((-.20,-.17,.0),(0,.10,.84))
        v,f=grid_mesh(lambda P:leg(P,s),lo,hi,.0028);add(f'{name}_kaki.{s}',v,f,skin,ms,rig,col,[x+'.'+s for x in('paha','betis','kaki')],.010,20)
        lo=(lo[0]-.02,-.17,-.01);hi=(hi[0]+.02,.12,.12)
        v,f=grid_mesh(lambda P:soles(P,s),lo,hi,.0024);C=np.tile(lin(c['sandal']),(len(v),1));C[v[:,2]>.0135]=lin('F1EEE6')
        add(f'{name}_sol.{s}',v,f,C,mp,rig,col,['kaki.'+s])
        v,f=grid_mesh(lambda P:sstrap(P,s),lo,hi,.0020);add(f'{name}_tali_sandal.{s}',v,f,lin(c['sandal']),mp,rig,col,['kaki.'+s])
    return rig
# ---------- pose ----------
def aim(rig,n,d,roll=0):
    pb=rig.pose.bones[n];bpy.context.view_layer.update();M=pb.matrix.copy();y=M.to_3x3().col[1]
    q=y.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4();h=M.translation.copy()
    if roll:q=Matrix.Rotation(math.radians(roll),4,Vector(d).normalized())@q
    pb.matrix=Matrix.Translation(h)@q@M.to_3x3().to_4x4();bpy.context.view_layer.update()
def reset(rig):
    for p in rig.pose.bones:p.matrix_basis=Matrix()
def pose_naik(rig):
    reset(rig);aim(rig,'pinggul',(0,-.10,1));aim(rig,'perut',(0,-.22,1));aim(rig,'dada',(0,-.30,1));aim(rig,'leher',(0,-.25,1));aim(rig,'kepala',(0,-.03,1))
    for s,q in(('L',1),('R',-1)):
        aim(rig,'lengan_atas.'+s,(q*.50,-.62,-.72));aim(rig,'lengan_bawah.'+s,(-q*.02,-1,-.12));aim(rig,'telapak.'+s,(-q*.05,-1,.02))
        aim(rig,'jari1.'+s,(0,-.45,-1));aim(rig,'jari2.'+s,(0,.75,-.6))
        aim(rig,'paha.'+s,(q*.22,-1,-.20));aim(rig,'betis.'+s,(-q*.02,-.22,-1));aim(rig,'kaki.'+s,(q*.05,-1,-.36))
def pose_santai(rig):
    reset(rig)
    for s,q in(('L',1),('R',-1)):
        aim(rig,'lengan_atas.'+s,(q*.42,.02,-1));aim(rig,'lengan_bawah.'+s,(q*.22,-.22,-1));aim(rig,'telapak.'+s,(q*.12,-.15,-1))
        aim(rig,'jari1.'+s,(-q*.05,-.18,-1));aim(rig,'jari2.'+s,(-q*.3,-.1,-1))
def ekspresi(name,kaget):
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.name.endswith(('_kaget','_nyengir')): o.hide_render=o.hide_viewport=(o.name.endswith('_kaget')!=kaget)
C1=dict(kulit='B5794F',rambut='D9A23B',helm='B3261E',garis='1D1E20',kaca='F0B04A',baju='202226',baju2='E8622A',celana='5B6B7C',sandal='2A6FB0')
C2=dict(kulit='9C6340',rambut='7A2F22',helm='F0EDE4',garis='2A4D9C',kaca='6B7C8C',baju='2A4D9C',baju2='1E222B',celana='3C3C3B',sandal='2E8B57')
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    k=int(sys.argv[1]);pose_santai(build(f'Bokem{k}',(C1,C2)[k-1],k-1))
    bpy.ops.wm.save_as_mainfile(filepath=OUT+f'/bokem{k}.blend',compress=True)
