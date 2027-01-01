"""measured pictures of a place for envlines.py: depth, surface direction, object and part.  Use inside Blender:  import envpass as E; E.save(path)"""
import bpy,math,json,os,numpy as np
GROUND,WOOD,SNOW,LEAF,HOUSE,ROCK,MAN,NONE=range(8)            # kind of thing: pass_index = kind*64 + running number
_n=[0]*8
def kind(o,k): _n[k]=(_n[k]+1)%64; o.pass_index=k*64+_n[k]; return o
def parts(o):
    """every loose piece of a mesh (board, log, tile) gets its own part number, so a line stands where two of them meet"""
    me=o.data; n=len(me.vertices); e=np.empty(len(me.edges)*2,np.int64); me.edges.foreach_get("vertices",e); e=e.reshape(-1,2); lab=np.arange(n)
    while True:                                                  # the smallest number spreads over each piece
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]); new=lab.copy(); np.minimum.at(new,e[:,0],m); np.minimum.at(new,e[:,1],m); new=new[new]
        if (new==lab).all(): break
        lab=new
    _,k=np.unique(lab,return_inverse=True); a=me.attributes.get("pid") or me.attributes.new("pid","FLOAT","POINT"); a.data.foreach_set("value",((k*7)%29+1).astype(np.float32)/64); return int(k.max())+1
def _mat(name,build):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0],o.inputs[0]); c=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(c.outputs[0],e.inputs[0]); build(t,c); return m
def _math(t,op,*a):
    n=t.nodes.new("ShaderNodeMath"); n.operation=op
    for i,q in enumerate(a): t.links.new(q,n.inputs[i]) if hasattr(q,"links") else setattr(n.inputs[i],"default_value",q)
    return n.outputs[0]
def _depth(t,c):                                                # two numbers, because the renderer keeps only 11 bits: whole steps of 8 units and the rest
    z=_math(t,"DIVIDE",t.nodes.new("ShaderNodeCameraData").outputs["View Z Depth"],8.); f=_math(t,"FLOOR",z); t.links.new(f,c.inputs[0]); t.links.new(_math(t,"SUBTRACT",z,f),c.inputs[1]); t.links.new(t.nodes.new("ShaderNodeObjectInfo").outputs["Object Index"],c.inputs[2])
def _dir(t,c):
    s=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Normal"],s.inputs[0]); [t.links.new(_math(t,"MULTIPLY_ADD",s.outputs[i],.5,.5),c.inputs[i]) for i in (0,1)]
    a=t.nodes.new("ShaderNodeAttribute"); a.attribute_name="pid"; t.links.new(_math(t,"ADD",_math(t,"MULTIPLY",a.outputs["Fac"],2.),_math(t,"GREATER_THAN",s.outputs[2],0.)),c.inputs[2])      # part number and the sign of the upward direction in one value
def save(path,scale=200):
    """renders both measured pictures with the current camera -> path.npz"""
    sc=bpy.context.scene; r=sc.render; vl=bpy.context.view_layer; f=r.image_settings; c=sc.camera; keep=(r.film_transparent,r.filter_size,sc.eevee.taa_render_samples,r.resolution_percentage,f.file_format,f.color_mode,f.color_depth,r.filepath,vl.material_override,c.data.dof.use_dof); r.film_transparent=True; r.filter_size=.01; sc.eevee.taa_render_samples=1; r.resolution_percentage=scale; f.file_format="OPEN_EXR"; f.color_mode="RGBA"; f.color_depth="16"; c.data.dof.use_dof=False; out=[]
    for n,b in (("E depth",_depth),("E dir",_dir)):
        vl.material_override=_mat(n,b); e=f"{path}.{n[-3:]}.exr"; r.filepath=e; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(e); i.colorspace_settings.name="Non-Color"; q=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(q); out.append(q.reshape(i.size[1],i.size[0],4)[::-1]); bpy.data.images.remove(i); os.remove(e)
    r.film_transparent,r.filter_size,sc.eevee.taa_render_samples,r.resolution_percentage,f.file_format,f.color_mode,f.color_depth,r.filepath,vl.material_override,c.data.dof.use_dof=keep
    a,b=out; on=a[...,3]>.5; h,w=on.shape; bpy.context.view_layer.update()
    tmp=path+".tmp.npz"; np.savez(tmp,coarse=np.where(on,np.round(a[...,0]),2040).astype(np.uint16),fine=(np.where(on,a[...,1],0)*65535).clip(0,65535).astype(np.uint16),obj=np.where(on,np.round(a[...,2]),NONE*64).astype(np.uint16),nx=(b[...,0]*255).clip(0,255).astype(np.uint8),ny=(b[...,1]*255).clip(0,255).astype(np.uint8),pid=np.round(b[...,2]*64).clip(0,65535).astype(np.uint16),cam=np.array(c.matrix_world,np.float32),f=np.float32(c.data.lens/c.data.sensor_width*w)); os.replace(tmp,path+".npz")
if __name__=="__main__" and "test" in __import__("sys").argv:    # blender -b --factory-startup --python-exit-code 1 -P envpass.py -- test
    import tempfile; D=tempfile.mkdtemp(); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=320,180; w=bpy.data.worlds.new("w"); sc.world=w
    c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera=c; c.data.lens=36; c.data.sensor_width=36; c.data.clip_end=9999      # looks down; 100 units above a sheet of 30 strips, every strip another part number
    c.location=(0,0,100); v=[(x*3.-45,y,0) for x in range(31) for y in(-25,25)]; me=bpy.data.meshes.new("s"); me.from_pydata(v,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(30)]); a=me.attributes.new("pid","FLOAT","FACE"); a.data.foreach_set("value",[i/64 for i in range(30)]); o=bpy.data.objects.new("s",me); sc.collection.objects.link(o); kind(o,HOUSE)
    me=bpy.data.meshes.new("far"); me.from_pydata([(-900,-900,-903.3),(900,-900,-903.3),(900,900,-903.3),(-900,900,-903.3)],[],[(0,1,2,3)]); q=bpy.data.objects.new("far",me); sc.collection.objects.link(q); kind(q,GROUND); save(D+"/a")
    z=np.load(D+"/a.npz"); d=(z["coarse"].astype(np.float32)+z["fine"].astype(np.float32)/65535)*8; h,w_=d.shape; near=z["obj"]==o.pass_index; r=z["pid"].astype(np.float32)/64; up=(r%2)>=.98; p=np.round((r-up)*32)
    assert abs(d[near]-100).max()<.02,abs(d[near]-100).max(); assert abs(d[~near]-1003.3).max()<.1; assert up[near].all(); X=(np.arange(w_)+.5-w_/2)/z["f"]*100; row=h//2; want=np.floor((X+45)/3); ok=near[row]&(abs((X+45)/3%1-.5)<.42); assert (p[row][ok]==want[ok]).all() and ok.sum()>300
    v=[(x+10*i,y,z) for i in range(5) for x in (0,1) for y in (0,1) for z in (0,1)]; f=[tuple(8*i+q for q in w) for i in range(5) for w in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]; me=bpy.data.meshes.new("b"); me.from_pydata(v,[],f); q=bpy.data.objects.new("b",me); assert parts(q)==5; k=np.round(np.array([x.value for x in me.attributes["pid"].data])*64).reshape(5,8); assert (k==k[:,:1]).all() and len(set(k[:,0]))==5 and k.min()>=1 and k.max()<=29; print("OK envpass",ok.sum())
