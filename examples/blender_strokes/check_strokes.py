"""Independent Blender 5.2.1 demonstration. Run as a background job in a fresh process."""
import bpy
import json
import math
import sys
from pathlib import Path

LABEL = "stroke_key"
OUTPUT = "mesh_key"
EXPECTED = {1: [(17, 4), (42, 9)], 2: [(42, 5), (17, 11)]}
COUNT, SIDES = 16, 8


def check_ids(ids):
    if len(set(ids)) != len(ids):
        raise ValueError("Repeated stroke key")
    if set(ids) != {17, 42}:
        raise ValueError("Missing or unknown stroke key")


def make_source(scene):
    drawing_data = bpy.data.grease_pencils.new("Two drawings")
    original = bpy.data.objects.new("01 | Input strokes", drawing_data)
    scene.collection.objects.link(original)
    layer = drawing_data.layers.new("Ink")
    for frame_no, shapes in EXPECTED.items():
        drawing = layer.frames.new(frame_no).drawing
        drawing.add_strokes([n for _, n in shapes])
        attr = drawing.attributes.new(LABEL, 'INT', 'CURVE')
        for j, (key, count) in enumerate(shapes):
            attr.data[j].value = key
            for i, point in enumerate(drawing.strokes[j].points):
                u = i / (count - 1)
                # Separate spatial lanes allow an identity check independent of the attribute.
                side = -1 if key == 17 else 1
                x = 3.6*u-1.8
                y = side * (0.88 + 0.38*math.sin((u*1.5+frame_no*0.14)*math.pi))
                point.position = (x, y, 0.13*math.sin(2*math.pi*u))
                point.radius = 0.025
        drawing.tag_positions_changed()
    return original


def make_graph(scene, original):
    target = bpy.data.objects.new("02 | Evaluated tubes", bpy.data.meshes.new("Carrier"))
    scene.collection.objects.link(target)
    group = bpy.data.node_groups.new("Stroke keys | curve to point", "GeometryNodeTree")
    group.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    def add(kind, x, y=0):
        node = group.nodes.new(kind)
        node.location = x, y
        node.width = 176
        return node
    link = group.links.new
    info = add("GeometryNodeObjectInfo", -940)
    info.inputs["Object"].default_value = original
    curves = add("GeometryNodeGreasePencilToCurves", -708)
    curves.inputs["Layers as Instances"].default_value = False
    link(info.outputs["Geometry"], curves.inputs["Grease Pencil"])
    resample = add("GeometryNodeResampleCurve", -474)
    resample.inputs["Count"].default_value = COUNT
    link(curves.outputs["Curves"], resample.inputs["Curve"])
    name = add("GeometryNodeInputNamedAttribute", -474, -285)
    name.data_type = 'INT'
    name.inputs["Name"].default_value = LABEL
    store = add("GeometryNodeStoreNamedAttribute", -240)
    store.data_type = 'INT'
    store.domain = 'POINT'
    store.inputs["Name"].default_value = OUTPUT
    link(resample.outputs["Curve"], store.inputs["Geometry"])
    link(name.outputs["Attribute"], store.inputs["Value"])
    profile = add("GeometryNodeCurvePrimitiveCircle", -240, -335)
    profile.inputs["Resolution"].default_value = SIDES
    profile.inputs["Radius"].default_value = 0.065
    tube = add("GeometryNodeCurveToMesh", 0)
    tube.inputs["Fill Caps"].default_value = True
    link(store.outputs["Geometry"], tube.inputs["Curve"])
    link(profile.outputs["Curve"], tube.inputs["Profile Curve"])
    end = add("NodeGroupOutput", 235)
    link(tube.outputs["Mesh"], end.inputs["Geometry"])
    target.modifiers.new("Grease Pencil ID check", "NODES").node_group = group
    original.hide_render = True
    original.hide_set(True)
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    return target


def components(mesh):
    adj = [set() for _ in mesh.vertices]
    for edge in mesh.edges:
        x, y = edge.vertices
        adj[x].add(y)
        adj[y].add(x)
    unvisited = set(range(len(adj)))
    while unvisited:
        stack = [unvisited.pop()]
        current = []
        while stack:
            v = stack.pop()
            current.append(v)
            new = adj[v] & unvisited
            unvisited -= new
            stack.extend(new)
        yield current


def inspect_mesh(mesh):
    key = mesh.attributes.get(OUTPUT)
    if not key or key.data_type != 'INT' or key.domain != 'POINT':
        raise ValueError("Expected an integer point attribute")
    result = []
    for component in components(mesh):
        codes = {key.data[i].value for i in component}
        if len(codes) != 1:
            raise ValueError("Mixed IDs within connected tube")
        actual = codes.pop()
        ys = [mesh.vertices[i].co.y for i in component]
        if not ((actual == 17 and max(ys)<0) or (actual == 42 and min(ys)>0)):
            raise ValueError("Identity disagrees with spatial lane")
        if len(component) != COUNT * SIDES:
            raise ValueError("Unexpected tube vertex count")
        result.append({"key": actual, "vertices": len(component)})
    check_ids([row['key'] for row in result])
    return sorted(result, key=lambda a: a["key"])


def expect_failure(label, fn, expected):
    try:
        fn()
    except ValueError as e:
        if expected not in str(e):
            raise
        return label
    raise AssertionError("Missed negative control " + label)


def run():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Launch a new background process with --factory-startup and no input file.")
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args not in ([], ['--save-demo']):
        raise ValueError("Only --save-demo is supported")
    root = Path.cwd()
    if args and (root / "stroke_demo.blend").exists():
        raise FileExistsError('Refusing to replace stroke_demo.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 2
    source = make_source(scene)
    target = make_graph(scene, source)
    report = {"version": bpy.app.version_string, "frames": [], "caught": []}
    for frame_no, spec in EXPECTED.items():
        scene.frame_set(frame_no)
        frame = source.data.layers[0].current_frame()
        ids = [d.value for d in frame.drawing.attributes[LABEL].data]
        counts = [len(s.points) for s in frame.drawing.strokes]
        check_ids(ids)
        if list(zip(ids, counts)) != spec:
            raise ValueError("Input did not change as expected")
        evaluated = target.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.data
        report["frames"].append({"frame": frame_no,"ids":ids,"input_counts":counts,"tubes":inspect_mesh(mesh)})
    # Corrupt disposable copies of the real evaluated mesh. The graph stays intact.
    for mode, reason in [('swap', 'spatial lane'), ('mix', 'Mixed IDs'), ('erase', 'point attribute')]:
        copy = mesh.copy()
        try:
            field = copy.attributes[OUTPUT]
            if mode=='swap':
                for row in field.data:
                    row.value = 59-row.value
            elif mode=='mix':
                field.data[0].value = 59-field.data[0].value
            else:
                copy.attributes.remove(field)
            report["caught"].append(expect_failure(mode,lambda:inspect_mesh(copy),reason))
        finally:
            bpy.data.meshes.remove(copy)
    for ids, reason in [([17,17],'Repeated'),([17],'Missing')]:
        report["caught"].append(expect_failure(reason,lambda:check_ids(ids),reason))
    scene.frame_set(1)
    if args:
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'stroke_demo.blend'),compress=True)
    print("STROKE_REPORT " + json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    run()
