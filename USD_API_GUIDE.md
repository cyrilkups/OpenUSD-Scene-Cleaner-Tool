# OpenUSD API Reference Guide

This document provides detailed explanations of the OpenUSD APIs used in `usd_scene_cleaner.py`, demonstrating how they're applied in production content pipeline tools.

---

## Table of Contents

1. [Core USD Concepts](#core-usd-concepts)
2. [Stage Management](#stage-management)
3. [Prim Traversal](#prim-traversal)
4. [Geometry APIs (UsdGeom)](#geometry-apis-usdgeom)
5. [Shading APIs (UsdShade)](#shading-apis-usdshade)
6. [Material Binding](#material-binding)
7. [Asset Resolution](#asset-resolution)
8. [Stage Editing](#stage-editing)

---

## Core USD Concepts

### What is USD?

**Universal Scene Description (USD)** is Pixar's framework for encoding scalable, composable, 3D scene data.

Key principles:

- **Composition**: Layers combine non-destructively
- **Lazy Evaluation**: Data loaded on-demand
- **Schema-based**: Strongly-typed scene description

### Fundamental Types

```python
from pxr import Usd, UsdGeom, UsdShade, Sdf, Tf

# Stage: In-memory representation of composed scene
stage = Usd.Stage.Open("scene.usd")

# Prim: Node in scene graph hierarchy
prim = stage.GetPrimAtPath("/World/Geometry/Cube")

# Attribute: Property on a prim (can be animated)
visibility_attr = prim.GetAttribute("visibility")

# Relationship: Reference to another prim
material_rel = prim.GetRelationship("material:binding")
```

---

## Stage Management

### Opening Stages

```python
# Open existing stage (read-write by default)
stage = Usd.Stage.Open("scene.usd")

# Open in specific mode
stage = Usd.Stage.Open("scene.usd", Usd.Stage.LoadAll)

# Check if stage opened successfully
if not stage:
    print("Failed to open stage")
```

**Used in tool:**

```python
def load_usd_stage(file_path: str) -> Tuple[Usd.Stage, bool]:
    try:
        stage = Usd.Stage.Open(file_path)
        if not stage:
            return None, False
        return stage, True
    except Exception as e:
        return None, False
```

### Stage Properties

```python
# Get root layer (primary data source)
root_layer = stage.GetRootLayer()
print(f"Root layer: {root_layer.identifier}")

# Get pseudo root (virtual root prim)
pseudo_root = stage.GetPseudoRoot()

# Get stage metrics
meters_per_unit = UsdGeom.GetStageMetersPerUnit(stage)
up_axis = UsdGeom.GetStageUpAxis(stage)
```

### Creating New Stages

```python
# Create new stage in memory
stage = Usd.Stage.CreateInMemory()

# Create new stage with file
stage = Usd.Stage.CreateNew("new_scene.usd")

# Define default prim (entry point)
stage.SetDefaultPrim(stage.GetPrimAtPath("/World"))
```

---

## Prim Traversal

### Iterating Through Hierarchy

```python
# Depth-first traversal of entire stage
for prim in stage.Traverse():
    print(prim.GetPath())

# Traverse only active prims
for prim in stage.Traverse(Usd.PrimIsActive):
    print(prim.GetPath())

# Traverse with custom predicate
for prim in stage.Traverse(Usd.PrimIsLoaded):
    print(prim.GetPath())
```

**Used in tool:**

```python
def _traverse_stage(self):
    for prim in self.stage.Traverse():
        self.total_prims += 1

        if prim.IsA(UsdGeom.Mesh):
            self.all_geometry.add(str(prim.GetPath()))

        if prim.IsA(UsdShade.Material):
            self.all_materials.add(str(prim.GetPath()))
```

### Prim Inspection

```python
# Get prim by path
prim = stage.GetPrimAtPath("/World/Geometry/Cube")

# Check prim validity
if prim.IsValid():
    print("Prim exists")

# Check prim type
if prim.IsA(UsdGeom.Mesh):
    print("This is a mesh")

# Check active state
if prim.IsActive():
    print("Prim participates in scene")

# Check if prim is an instance
if prim.IsInstance():
    print("This is an instance of a prototype")
```

### Type Checking

```python
# Check schema type
is_mesh = prim.IsA(UsdGeom.Mesh)
is_material = prim.IsA(UsdShade.Material)
is_shader = prim.IsA(UsdShade.Shader)

# Get type name
type_name = prim.GetTypeName()
print(f"Prim type: {type_name}")
```

---

## Geometry APIs (UsdGeom)

### Imageable Prims

All renderable geometry inherits from `UsdGeom.Imageable`:

```python
# Check if prim is imageable
if prim.IsA(UsdGeom.Imageable):
    imageable = UsdGeom.Imageable(prim)

    # Query visibility
    vis_attr = imageable.GetVisibilityAttr()
    visibility = vis_attr.Get()

    # Check against tokens
    if visibility == UsdGeom.Tokens.invisible:
        print("Geometry is hidden")

    # Query purpose (default, render, proxy, guide)
    purpose = imageable.GetPurposeAttr().Get()
```

**Used in tool:**

```python
def _check_geometry_usage(self, geom_prim: Usd.Prim):
    if not geom_prim.IsActive():
        return

    imageable = UsdGeom.Imageable(geom_prim)
    visibility = imageable.GetVisibilityAttr()
    if visibility and visibility.Get() == UsdGeom.Tokens.invisible:
        return

    # If active and visible, mark as used
    self.referenced_geometry.add(str(geom_prim.GetPath()))
```

### Mesh Geometry

```python
# Create mesh schema adapter
mesh = UsdGeom.Mesh(prim)

# Get mesh attributes
points = mesh.GetPointsAttr().Get()
face_vertex_counts = mesh.GetFaceVertexCountsAttr().Get()
face_vertex_indices = mesh.GetFaceVertexIndicesAttr().Get()

# Check subdivision scheme
subdiv_scheme = mesh.GetSubdivisionSchemeAttr().Get()
```

### Other Geometry Types

```python
# Curves
if prim.IsA(UsdGeom.BasisCurves):
    curves = UsdGeom.BasisCurves(prim)

# Point clouds
if prim.IsA(UsdGeom.Points):
    points = UsdGeom.Points(prim)

# NURBS curves
if prim.IsA(UsdGeom.NurbsCurves):
    nurbs = UsdGeom.NurbsCurves(prim)
```

### Xform (Transform) Hierarchy

```python
# Check if prim is transformable
if prim.IsA(UsdGeom.Xformable):
    xformable = UsdGeom.Xformable(prim)

    # Get local transformation
    local_xform = xformable.GetLocalTransformation()

    # Get world transformation
    xform_cache = UsdGeom.XformCache()
    world_xform = xform_cache.GetLocalToWorldTransform(prim)
```

---

## Shading APIs (UsdShade)

### Materials

Materials are containers for shader networks:

```python
# Get material from prim
material = UsdShade.Material(material_prim)

# Query material outputs
surface_output = material.GetOutput('surface')
volume_output = material.GetOutput('volume')
displacement_output = material.GetOutput('displacement')

# Check if output is connected
if surface_output:
    source_info = surface_output.GetConnectedSource()
    if source_info[0]:
        shader = UsdShade.Shader(source_info[0].GetPrim())
```

**Used in tool:**

```python
def _scan_material_for_textures(self, material_prim: Usd.Prim):
    material = UsdShade.Material(material_prim)

    for output_name in ['surface', 'volume', 'displacement']:
        output = material.GetOutput(output_name)
        if output:
            source_info = output.GetConnectedSource()
            if source_info[0]:
                shader_prim = source_info[0].GetPrim()
                self._scan_shader_network(shader_prim)
```

### Shaders

Shaders are nodes in material networks:

```python
# Create shader schema
shader = UsdShade.Shader(shader_prim)

# Get shader ID (type)
shader_id = shader.GetIdAttr().Get()
print(f"Shader type: {shader_id}")

# Common shader IDs:
# - "UsdPreviewSurface" (PBR material)
# - "UsdUVTexture" (texture sampler)
# - "UsdPrimvarReader_float2" (UV coordinate reader)

# Get shader inputs
inputs = shader.GetInputs()
for input in inputs:
    print(f"Input: {input.GetBaseName()}")

# Get specific input
file_input = shader.GetInput('file')
if file_input:
    asset_path = file_input.Get()
```

### Shader Network Traversal

```python
def traverse_shader_network(shader_prim):
    """Recursively traverse connected shaders."""
    shader = UsdShade.Shader(shader_prim)

    # Process current shader
    shader_id = shader.GetIdAttr().Get()
    print(f"Shader: {shader_id}")

    # Traverse inputs
    for input in shader.GetInputs():
        # Check if input is connected to another shader
        source_info = input.GetConnectedSource()
        if source_info[0]:
            # Recursively traverse
            connected_shader = source_info[0].GetPrim()
            traverse_shader_network(connected_shader)
```

**Used in tool:**

```python
def _scan_shader_network(self, shader_prim: Usd.Prim):
    if not shader_prim.IsValid():
        return

    shader = UsdShade.Shader(shader_prim)
    shader_id = shader.GetIdAttr()

    if shader_id and shader_id.Get() == 'UsdUVTexture':
        file_input = shader.GetInput('file')
        if file_input:
            asset_path = file_input.Get()
            if asset_path:
                self.all_textures.add(str(asset_path))

    # Recurse through inputs
    for shader_input in shader.GetInputs():
        source_info = shader_input.GetConnectedSource()
        if source_info[0]:
            self._scan_shader_network(source_info[0].GetPrim())
```

### Texture Shaders

```python
# Identify texture shader
if shader.GetIdAttr().Get() == 'UsdUVTexture':
    # Get texture file path
    file_input = shader.GetInput('file')
    texture_asset = file_input.Get()

    # Get wrap modes
    wrapS = shader.GetInput('wrapS').Get()
    wrapT = shader.GetInput('wrapT').Get()

    # Get color space
    colorSpace = shader.GetInput('sourceColorSpace').Get()
```

---

## Material Binding

### MaterialBindingAPI

The authoritative way to query material assignments:

```python
from pxr import UsdShade

# Get binding API for geometry
binding_api = UsdShade.MaterialBindingAPI(geom_prim)

# Query direct binding (most common)
direct_binding = binding_api.GetDirectBinding()
if direct_binding:
    material = direct_binding.GetMaterial()
    material_path = material.GetPath()
    print(f"Bound to: {material_path}")
```

**Used in tool:**

```python
def _check_material_binding(self, geom_prim: Usd.Prim):
    binding_api = UsdShade.MaterialBindingAPI(geom_prim)

    # Check direct binding
    direct_binding = binding_api.GetDirectBinding()
    if direct_binding:
        material = direct_binding.GetMaterial()
        if material:
            self.bound_materials.add(str(material.GetPath()))

    # Check collection bindings
    collection_bindings = binding_api.GetCollectionBindings()
    for binding in collection_bindings:
        material = binding.GetMaterial()
        if material:
            self.bound_materials.add(str(material.GetPath()))
```

### Binding Purposes

Materials can be bound for different purposes:

```python
# Get binding for specific purpose
all_purpose_binding = binding_api.GetDirectBinding(
    materialPurpose=UsdShade.Tokens.allPurpose
)
preview_binding = binding_api.GetDirectBinding(
    materialPurpose=UsdShade.Tokens.preview
)
full_binding = binding_api.GetDirectBinding(
    materialPurpose=UsdShade.Tokens.full
)
```

### Creating Bindings

```python
# Bind material to geometry
binding_api = UsdShade.MaterialBindingAPI.Apply(geom_prim)
binding_api.Bind(material)

# Bind with purpose
binding_api.Bind(material,
    bindingStrength=UsdShade.Tokens.strongerThanDescendants,
    materialPurpose=UsdShade.Tokens.preview
)
```

---

## Asset Resolution

### Asset Paths

USD uses `Sdf.AssetPath` for external file references:

```python
from pxr import Sdf

# Create asset path
asset_path = Sdf.AssetPath("textures/color.png")

# Get resolved path (considers search paths)
resolved_path = asset_path.resolvedPath

# Get asset path as string
path_string = asset_path.path
```

### Resolver Context

```python
# Get asset resolver
from pxr import Ar
resolver = Ar.GetResolver()

# Resolve asset path
resolved = resolver.Resolve("@textures/albedo.png@")

# Configure search paths (in USD file)
# @defaultPrim = "World"
# (
#     assetInfo = {
#         string identifier = @./scene.usd@
#     }
# )
```

**Used in tool:**

```python
def _scan_shader_for_textures(self, shader_prim: Usd.Prim):
    shader = UsdShade.Shader(shader_prim)

    if shader.GetIdAttr().Get() == 'UsdUVTexture':
        file_input = shader.GetInput('file')
        if file_input:
            # Get asset path (may be relative or absolute)
            asset_path = file_input.Get()
            if asset_path:
                # Store as string for tracking
                self.all_textures.add(str(asset_path))
```

---

## Stage Editing

### Removing Prims

```python
# Remove prim from stage (in-memory operation)
stage.RemovePrim("/World/Geometry/UnusedCube")

# Check if removal was successful
removed_prim = stage.GetPrimAtPath("/World/Geometry/UnusedCube")
print(f"Still exists: {removed_prim.IsValid()}")
```

**Used in tool:**

```python
def clean(self, unused_assets: Dict[str, List[str]]) -> str:
    for material_path in unused_assets['unused_materials']:
        prim = self.stage.GetPrimAtPath(material_path)
        if prim.IsValid():
            self.stage.RemovePrim(material_path)

    for geom_path in unused_assets['unused_geometry']:
        prim = self.stage.GetPrimAtPath(geom_path)
        if prim.IsValid():
            self.stage.RemovePrim(geom_path)
```

### Creating Prims

```python
# Define new prim
new_prim = stage.DefinePrim("/World/NewGeometry", "Xform")

# Define typed prim
mesh_prim = stage.DefinePrim("/World/NewMesh", "Mesh")
mesh = UsdGeom.Mesh(mesh_prim)
```

### Exporting Stages

```python
# Export root layer to file
stage.GetRootLayer().Export("output.usd")

# Export to different format
stage.GetRootLayer().Export("output.usda")  # ASCII
stage.GetRootLayer().Export("output.usdc")  # Binary (Crate)

# Flatten stage (resolve all composition)
flattened = stage.Flatten()
flattened.Export("flattened.usd")
```

**Used in tool:**

```python
def _generate_output_path(self) -> str:
    path = Path(self.source_path)
    stem = path.stem
    suffix = path.suffix
    parent = path.parent

    output_name = f"{stem}_cleaned{suffix}"
    return str(parent / output_name)

# Export cleaned stage
output_path = self._generate_output_path()
self.stage.GetRootLayer().Export(output_path)
```

---

## Advanced Patterns

### Layer Composition

```python
# Add sublayer
root_layer = stage.GetRootLayer()
sublayer_path = "./materials/materials.usd"
root_layer.subLayerPaths.append(sublayer_path)

# Add reference
prim = stage.GetPrimAtPath("/World/Asset")
prim.GetReferences().AddReference("./assets/chair.usd")

# Add payload (lazy loading)
prim.GetPayloads().AddPayload("./heavy_geometry.usd")
```

### Variant Sets

```python
# Check if prim has variants
if prim.HasVariantSets():
    variant_sets = prim.GetVariantSets()

    # Get specific variant set
    lod_set = variant_sets.GetVariantSet("LOD")

    # Get current variant selection
    current_lod = lod_set.GetVariantSelection()

    # Set variant
    lod_set.SetVariantSelection("high")
```

### Time Samples

```python
# Get attribute value at specific time
value_at_frame_10 = attr.Get(time=10.0)

# Get all time samples
time_samples = attr.GetTimeSamples()

# Check if attribute is animated
is_animated = len(time_samples) > 1
```

---

## Performance Considerations

### Efficient Traversal

```python
# Use predicates to filter during traversal
for prim in stage.Traverse(Usd.PrimIsActive):
    # Only visit active prims
    pass

# Cache frequently accessed data
xform_cache = UsdGeom.XformCache()
for prim in stage.Traverse():
    world_xform = xform_cache.GetLocalToWorldTransform(prim)
```

### Lazy Loading

```python
# Open stage without loading payloads
stage = Usd.Stage.Open("scene.usd", Usd.Stage.LoadNone)

# Load specific prim's payload
prim = stage.GetPrimAtPath("/World/HeavyAsset")
prim.Load()

# Unload when done
prim.Unload()
```

---

## Error Handling

### Validation

```python
# Check stage validity
if not stage:
    print("Invalid stage")

# Check prim validity
if not prim.IsValid():
    print("Prim doesn't exist")

# Use TfErrorMark for USD errors
with Tf.ErrorMark() as error_mark:
    stage = Usd.Stage.Open("scene.usd")
    if error_mark.IsClean():
        print("No errors")
    else:
        print("USD reported errors")
```

---

This guide covers the essential OpenUSD APIs used in production tools. For complete documentation, visit [openusd.org](https://openusd.org/release/api/index.html).
