"""patterns belong to the surface.  import anchor; anchor.anchor(objects)      call it once, in the rest pose, before any points are moved
Spots, grain and weave that read the place in the room (texture coordinate Object or Generated, geometry Position) stand still in the air while the cloth slides under them. Every point keeps its first place in the attribute 'rest', and the pattern reads that."""
import bpy,sys,numpy as np
def anchor(objects):
    n=0; objects=[o for o in objects if o.type=="MESH"]
    for o in objects:
        if "rest" in o.data.attributes: continue
        v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",v); o.data.attributes.new("rest","FLOAT_VECTOR","POINT").data.foreach_set("vector",v)
    for m in {s.material for o in objects for s in o.material_slots if s.material and s.material.use_nodes}:
        t=m.node_tree
        for l in list(t.links):
            f=l.from_node
            if (f.type=="TEX_COORD" and l.from_socket.name in("Object","Generated")) or (f.type=="NEW_GEOMETRY" and l.from_socket.name=="Position"):
                a=t.nodes.get("rest place") or t.nodes.new("ShaderNodeAttribute"); a.name="rest place"; a.attribute_name="rest"; to=l.to_socket; t.links.remove(l); t.links.new(a.outputs["Vector"],to); n+=1
    return n
def sliding(objects):
    """names of materials whose pattern would slide"""
    return sorted({m.name for o in objects if o.type=="MESH" for m in [s.material for s in o.material_slots] if m and m.use_nodes for l in m.node_tree.links if (l.from_node.type=="TEX_COORD" and l.from_socket.name in("Object","Generated")) or (l.from_node.type=="NEW_GEOMETRY" and l.from_socket.name=="Position")})
def _test():
    import tempfile; D=tempfile.mkdtemp(); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; r=sc.render; r.engine="BLENDER_EEVEE"; r.resolution_x=r.resolution_y=96; sc.view_settings.view_transform="Raw"; c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera=c; c.data.type="ORTHO"; c.data.ortho_scale=4; c.location=(0,0,10)
    N=24; v=np.array([(x*4/N-2,y*4/N-2,0) for y in range(N+1) for x in range(N+1)],np.float32); f=[(y*(N+1)+x,y*(N+1)+x+1,(y+1)*(N+1)+x+1,(y+1)*(N+1)+x) for y in range(N) for x in range(N)]; me=bpy.data.meshes.new("s"); me.from_pydata(v.tolist(),[],f); o=bpy.data.objects.new("s",me); sc.collection.objects.link(o)
    m=bpy.data.materials.new("m"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); tc=t.nodes.new("ShaderNodeTexCoord"); ns=t.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value=2.5; e=t.nodes.new("ShaderNodeEmission"); q=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(tc.outputs["Object"],ns.inputs["Vector"]); t.links.new(ns.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],q.inputs[0]); me.materials.append(m)
    def shot(dx):                                                # the points move, the object does not: as in a baked film. The camera goes with them
        w=v.copy(); w[:,0]+=dx; w[:,2]+=.6*dx; me.vertices.foreach_set("co",w.ravel()); me.update(); c.location.x=dx; r.filepath=D+"/a.png"; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(D+"/a.png",check_existing=False); p=np.empty(len(i.pixels),np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i); return p.reshape(96,96,4)[8:-8,8:-8,0]
    me.vertices.foreach_set("co",v.ravel()); assert sliding([o])==["m"]; a,b=shot(0.),shot(1.7); loose=np.corrcoef(a.ravel(),b.ravel())[0,1]; me.vertices.foreach_set("co",v.ravel()); me.update(); assert anchor([o])==1 and sliding([o])==[]; a2,b2=shot(0.),shot(1.7); tight=np.corrcoef(a2.ravel(),b2.ravel())[0,1]
    assert loose<.6,("the fault must show",loose); assert tight>.995,tight; assert np.corrcoef(a.ravel(),a2.ravel())[0,1]>.99,"the look itself stays"; print("OK anchor, before %.2f, now %.3f"%(loose,tight))
if __name__=="__main__" and "test" in sys.argv: _test()         # blender -b --factory-startup --python-exit-code 1 -P anchor.py -- test
