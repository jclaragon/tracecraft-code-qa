# Do stroke IDs survive conversion to a mesh?

A drawing can look right even when two strokes have silently swapped identities. This small test follows two synthetic Grease Pencil strokes through a Geometry Nodes tree in **Blender 5.2.1 LTS**. The strokes trade places in the input list and both change their point count.

![The two evaluated meshes with source points overlaid on frame 2](preview.png)

The white dots mark the source points. The wireframe comes from the evaluated mesh. Colors distinguish the IDs in this diagram only.

| Frame | Input order | Input points in that order | Result |
| --- | --- | --- | --- |
| 1 | 17, 42 | 4, 9 | Two components of 128 vertices each |
| 2 | 42, 17 | 5, 11 | Two components of 128 vertices each |

## Rebuild locally

Use an empty working directory, save [check_strokes.py](check_strokes.py) there, and run the following command from that directory. Substitute the path to the Blender executable if needed.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python check_strokes.py -- --save-demo
```

The script uses only Blender and the Python standard library. It creates a new scene in the background process and refuses to overwrite an existing `stroke_demo.blend`. Omit `-- --save-demo` to check without writing a scene. Look for `STROKE_REPORT` and compare the values with [expected.json](expected.json). A failing check exits with an error.

To inspect the saved file, open `stroke_demo.blend` and select **02 | Evaluated tubes**. In the Geometry Nodes workspace, frame the node tree with Home. In the Spreadsheet editor, inspect the evaluated mesh on its point domain and look for `mesh_key`. Switch between frames 1 and 2. The input object is hidden from view to keep the output clear.

## What the test checks

The source drawing stores an integer key per curve. After resampling each curve to 16 points, the node tree copies the key onto the point domain. A profile with eight vertices creates the tubes. The checker walks the edges to find connected components and checks that each contains exactly one key. The lower stroke must always have ID 17 and the upper one ID 42. These independent spatial checks catch a swap even if the list of IDs still looks correct.

Five negative controls must fail. They swap the two IDs, mix values on one tube, remove the attribute, repeat an input ID and omit an input ID. The mesh changes are applied to disposable copies. On a separate reopen test in Blender 5.2.1, frames 2, 1 and 2 each produced 256 vertices and 244 faces.

The example assumes two spatially separated strokes and known input IDs. It does not generate missing IDs, infer correspondences between intersecting strokes, perform tweening or validate an external rig. This independent, AI-assisted sample contains no third-party production art or client data.
