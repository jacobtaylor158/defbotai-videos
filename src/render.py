# Renders exported town scenes in Blender Cycles. usage: render.py scene.gz outdir idx|a:b samples
import bpy,sys,gzip,json,struct,time,os,subprocess
import numpy as np
from math import pi,radians
fn,out,sel,spp=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]);W,H=(int(sys.argv[5]),int(sys.argv[5])*16//9) if len(sys.argv)>5 else (1080,1920)
raw=gzip.open(fn).read();hl=struct.unpack('<I',raw[:4])[0];IDX=json.loads(raw[4:4+hl]);BL=raw[4+hl:]
a=[int(x) if x else None for x in sel.split(':')] if ':' in sel else None
FR=list(range(*slice(*a).indices(len(IDX)))) if a else [int(x) for x in sel.split(',')]
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tbox():
    S=np.array([-1,-.668,-.414,-.199,0,0,.199,.414,.668,1.]);G=np.array([-1]*5+[1]*5);n=[];c=[];q=[]
    for f in range(6):
        ax=f>>1;sg=1 if f&1 else -1;b=len(n)
        for i in range(10):
            for j in range(10):
                p=np.zeros(3);k=np.zeros(3);p[ax]=k[ax]=sg;p[(ax+1)%3]=S[i]*sg;k[(ax+1)%3]=G[i]*sg;p[(ax+2)%3]=S[j];k[(ax+2)%3]=G[j];n.append(p/np.linalg.norm(p));c.append(k)
        for i in range(9):
            for j in range(9): z=b+i*10+j;q.append((z,z+10,z+11,z+1))
    return np.array(n),np.array(c),np.array(q)
def tcyl(N=40):
    n=[];c=[];q=[]
    for i in range(N+1):
        t=i/N*2*pi;C,S=np.cos(t),np.sin(t);n+=[(C,0,S),(C,0,S),(0,1,0),(0,-1,0)];c+=[(C,-1,S),(C,1,S),(C,1,S),(C,-1,S)]
    o=len(n);n+=[(0,1,0),(0,-1,0)];c+=[(0,1,0),(0,-1,0)]
    for i in range(N): z=i*4;y=z+4;q+=[(z,z+1,y+1,y)]
    for i in range(0,N,2): z=i*4;q+=[(o,(z+8)+2,z+4+2,z+2),(o+1,z+3,z+4+3,z+8+3)]
    return np.array(n,float),np.array(c,float),np.array(q)
def tpri():
    n=[];c=[];q=[]
    for f in [[-1,-1,1,1,-1,1,1,1,1,-1,1,1],[1,-1,-1,-1,-1,-1,-1,1,-1,1,1,-1],[1,-1,1,1,-1,-1,1,1,-1,1,1,1],[-1,-1,-1,-1,-1,1,-1,1,1,-1,1,-1],[-1,1,1,1,1,1,1,1,-1,-1,1,-1],[-1,-1,-1,1,-1,-1,1,-1,1,-1,-1,1]]:
        b=len(c);f=np.array(f,float).reshape(4,3);c+=list(f);n+=[f.sum(0)/4]*4;q.append((b,b+1,b+2,b+3))
    return np.array(n),np.array(c),np.array(q)
T=[tbox(),tcyl(),tpri()]
def build(fr):
    n=fr['n'];A=np.frombuffer(BL,np.float32,sum(n)*24,fr['o']).reshape(-1,24).astype(np.float64);V=[];N=[];C=[];Q=[];b=0;s=0
    for k in range(3):
        a=A[s:s+n[k]];s+=n[k]
        if not len(a): continue
        tn,tc,tq=T[k];M=a[:,:16].reshape(-1,4,4);h=a[:,None,16:19]*1.;j=((np.arange(len(a))*7+k*3)%11*.0007)[:,None,None];h=np.maximum(h-j,h*.9);w=a[:,None,19:20];c=tc[None];m=np.broadcast_to(tn[None],(len(a),)+tn.shape)
        if k==0: w=np.minimum(w,h.min(-1,keepdims=True));p=c*(h-w)+m*w
        else:
            u=np.where(c[...,1:2]>0,w,1.);p=c*h*np.concatenate([u,np.ones_like(u),u if k==1 else np.ones_like(u)],-1)
            if k==1:
                sl=(1-w)*h[...,:1]/(2*h[...,1:2]);m=np.where(tn[None,:,1:2]==0,np.concatenate([m[...,:1],np.broadcast_to(sl,m[...,:1].shape),m[...,2:]],-1),m)
        R=M[:,:3,:3];P=np.einsum('oij,ovi->ovj',R,p)+M[:,None,3,:3]
        if k==2:
            f=P.reshape(len(a),6,4,3);g=np.cross(f[:,:,2]-f[:,:,0],f[:,:,3]-f[:,:,1]);nn=np.repeat(nz(g)[:,:,None],4,2).reshape(P.shape)
        else: nn=nz(np.einsum('oij,ovi->ovj',R,m))
        nv=len(tn);Q.append((tq[None]+(np.arange(len(a))*nv)[:,None,None]+b).reshape(-1,4));b+=len(a)*nv
        V.append(P.reshape(-1,3));N.append(nn.reshape(-1,3));C.append(np.repeat(a[:,20:24],nv,0))
    return [np.concatenate(x) for x in(V,N,C,Q)]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles
pr=bpy.context.preferences.addons['cycles'].preferences;kind='NONE'
for t in('OPTIX','CUDA'):
    try:
        pr.compute_device_type=t;pr.get_devices();ds=[d for d in pr.devices if d.type==t]
        if ds:
            for d in pr.devices:d.use=d.type==t
            kind=t;cy.device='GPU';print('device',t,ds[0].name,cy.denoiser,flush=True);break
    except Exception as e:print(e)
cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.denoising_use_gpu=True;cy.denoising_quality='BALANCED';cy.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE';cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.film_exposure=1
r=sc.render;r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100;r.use_persistent_data=True;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';sc.view_settings.view_transform='Raw'
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.clip_end=600;cam.clip_start=.05;cam.dof.use_dof=True
sl=bpy.data.lights.new('s','SUN');so=bpy.data.objects.new('s',sl);sc.collection.objects.link(so);sl.angle=radians(5)
from mathutils import Matrix,Vector
# material
mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;nd=nt.nodes;lk=nt.links.new;nd.clear()
O=nd.new('ShaderNodeOutputMaterial');B=nd.new('ShaderNodeBsdfPrincipled');ac=nd.new('ShaderNodeAttribute');ac.attribute_name='col';an=nd.new('ShaderNodeAttribute');an.attribute_name='nrm'
B.inputs['Roughness'].default_value=.62;B.inputs['Specular IOR Level'].default_value=.28;B.inputs['Coat Weight'].default_value=.0;B.inputs['Coat Roughness'].default_value=.22
hs=nd.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.25;lk(ac.outputs['Color'],hs.inputs['Color']);lpm=nd.new('ShaderNodeLightPath');mc=nd.new('ShaderNodeMix');mc.data_type='RGBA';lk(lpm.outputs['Is Diffuse Ray'],mc.inputs[0]);lk(ac.outputs['Color'],mc.inputs[6]);lk(hs.outputs[0],mc.inputs[7]);lk(mc.outputs[2],B.inputs['Base Color']);lk(an.outputs['Vector'],B.inputs['Normal']);lk(ac.outputs['Color'],B.inputs['Emission Color']);lk(ac.outputs['Alpha'],B.inputs['Emission Strength'])
cd=nd.new('ShaderNodeCameraData');mr=nd.new('ShaderNodeMapRange');pw=nd.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2;fg=nd.new('ShaderNodeEmission');mx=nd.new('ShaderNodeMixShader')
lk(cd.outputs['View Distance'],mr.inputs['Value']);lk(mr.outputs[0],pw.inputs[0]);lk(pw.outputs[0],mx.inputs[0]);lk(B.outputs[0],mx.inputs[1]);lk(fg.outputs[0],mx.inputs[2]);geo=nd.new('ShaderNodeNewGeometry');sx=nd.new('ShaderNodeSeparateXYZ');lk(geo.outputs['Position'],sx.inputs[0]);gt=nd.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=6.5;lk(sx.outputs['Y'],gt.inputs[0]);an2=nd.new('ShaderNodeMath');an2.operation='MULTIPLY';lk(gt.outputs[0],an2.inputs[0]);lk(lpm.outputs['Is Shadow Ray'],an2.inputs[1]);tb=nd.new('ShaderNodeBsdfTransparent');mz=nd.new('ShaderNodeMixShader');lk(an2.outputs[0],mz.inputs[0]);lk(mx.outputs[0],mz.inputs[1]);lk(tb.outputs[0],mz.inputs[2]);lk(mz.outputs[0],O.inputs[0])
# world: gradient sky for the camera, soft sky/ground light for everything else
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wt=wd.node_tree;wn=wt.nodes;wn.clear();wl=wt.links.new
def rgbmix(n):
    m=wn.new('ShaderNodeMix');m.data_type='RGBA';m.name=n;return m
wo=wn.new('ShaderNodeOutputWorld');tc=wn.new('ShaderNodeTexCoord');x1=wn.new('ShaderNodeSeparateXYZ');x2=wn.new('ShaderNodeSeparateXYZ');g1=wn.new('ShaderNodeMapRange');g2=wn.new('ShaderNodeMapRange');g2.inputs[1].default_value=-1
skc,env=rgbmix('sky'),rgbmix('env');b1,b2=wn.new('ShaderNodeBackground'),wn.new('ShaderNodeBackground');lp=wn.new('ShaderNodeLightPath');ms=wn.new('ShaderNodeMixShader')
wl(tc.outputs['Window'],x1.inputs[0]);wl(x1.outputs['Y'],g1.inputs[0]);wl(g1.outputs[0],skc.inputs[0]);wl(skc.outputs[2],b1.inputs[0]);wl(tc.outputs['Generated'],x2.inputs[0]);wl(x2.outputs['Y'],g2.inputs[0]);wl(g2.outputs[0],env.inputs[0]);wl(env.outputs[2],b2.inputs[0]);wl(lp.outputs['Is Camera Ray'],ms.inputs[0]);wl(b2.outputs[0],ms.inputs[1]);wl(b1.outputs[0],ms.inputs[2]);wl(ms.outputs[0],wo.inputs[0])
env.inputs[6].default_value=(.34,.31,.32,1);env.inputs[7].default_value=(.55,.66,.86,1)
FT=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'Inter900.ttf'));TM={};TO=[];TC={}
def tmat(c,e):
    k=(tuple(c),e)
    if k not in TM:
        m=bpy.data.materials.new('t');m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=.1
        b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;TM[k]=m
    return TM[k]
def texts(L):
    for o in TO:bpy.data.objects.remove(o)
    TO.clear()
    for x in L:
        k=(x['t'],x['s'],tuple(x['c']),x['e'],x['a'])
        if k not in TC:
            cu=bpy.data.curves.new('t','FONT');cu.body=x['t'];cu.font=FT;cu.size=x['s'];cu.align_x=x['a'];cu.align_y='CENTER';cu.space_character=.96;cu.extrude=.004;cu.materials.append(tmat(x['c'],x['e']));TC[k]=cu
        o=bpy.data.objects.new('t',TC[k]);o.matrix_world=Matrix(x['m']);sc.collection.objects.link(o);TO.append(o)
ob=None;os.makedirs(out,exist_ok=True);im=None
from PIL import Image
def tone(c):
    c=c*.98;l=c.mean(-1,keepdims=True);c=np.maximum(l+(c-l)*1.04,0);c=np.where(c<.6,c,.6+.4*(1-np.exp(-(c-.6)/.4)));return (np.clip(c,0,1)**(1/2.2)*255+.5).astype(np.uint8)
ff=None
if a: ff=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -framerate 30 -i - -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {out}/part_{FR[0]:04d}.tmp.mp4'.split(),stdin=subprocess.PIPE)
t00=time.time()
for i in FR:
    t0=time.time();fr=IDX[i];c=fr['cam'];V,N,C,Q=build(fr);me=bpy.data.meshes.new('f');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel())
    me.loops.add(Q.size);me.loops.foreach_set('vertex_index',Q.astype(np.int32).ravel());me.polygons.add(len(Q));me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool))
    at=me.attributes.new('col','FLOAT_COLOR','POINT');at.data.foreach_set('color',C.astype(np.float32).ravel());at=me.attributes.new('nrm','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',N.astype(np.float32).ravel())
    me.update(calc_edges=True);me.materials.append(mt)
    if ob is None: ob=bpy.data.objects.new('o',me);sc.collection.objects.link(ob)
    else: old=ob.data;ob.data=me;bpy.data.meshes.remove(old)
    texts(fr.get('tx',[]))
    e,t=np.array(c['e'],float),np.array(c['t'],float);z=nz(e-t);up=np.array([np.sin(c['roll']),np.cos(c['roll']),0]);x=nz(np.cross(up,z));y=np.cross(z,x);co.matrix_world=Matrix(np.vstack([np.column_stack([x,y,z,e]),[0,0,0,1]]).tolist())
    cam.angle=radians(c['fov']);cam.dof.focus_distance=float(np.linalg.norm(e-t))*.94;cam.dof.aperture_fstop=1.6
    L=nz(np.array(c['sun'],float));so.matrix_world=Vector(L).to_track_quat('Z','Y').to_matrix().to_4x4();s=np.array(c['suc']);sl.energy=float(s.max()*pi*.95);sl.color=(s/s.max()).tolist()
    b2.inputs[1].default_value=c['amb']*1.05;A_,B_=c['sky'];skc.inputs[6].default_value=(*B_,1);skc.inputs[7].default_value=(*A_,1);g1.inputs[1].default_value,g1.inputs[2].default_value=c['hz'];b1.inputs[1].default_value=1.15
    fg.inputs[0].default_value=(*B_,1);mr.inputs[1].default_value,mr.inputs[2].default_value=c['fog']
    r.filepath=f'/tmp/f{os.getpid()}.exr';bpy.ops.render.render(write_still=True)
    if im: bpy.data.images.remove(im)
    im=bpy.data.images.load(r.filepath);px=np.empty(W*H*im.channels,np.float32);im.pixels.foreach_get(px);px=tone(px.reshape(H,W,-1)[::-1,:,:3])
    if ff: ff.stdin.write(px.tobytes())
    else: Image.fromarray(px).save(f'{out}/f{i:04d}.jpg',quality=93)
    print(i,'objs',sum(fr['n']),'verts',len(V),'%.2fs'%(time.time()-t0),flush=True)
if ff: ff.stdin.close();assert ff.wait()==0;os.rename(f'{out}/part_{FR[0]:04d}.tmp.mp4',f'{out}/part_{FR[0]:04d}.mp4')
print('total %.1fs'%(time.time()-t00),flush=True)
