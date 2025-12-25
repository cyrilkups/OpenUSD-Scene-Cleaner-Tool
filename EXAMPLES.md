# Example Usage and Sample Output

## Example 1: Basic Analysis

### Command

```bash
python usd_scene_cleaner.py sample_scene.usd
```

### Console Output

```
Loading USD stage: sample_scene.usd
Successfully loaded stage (Root layer: sample_scene.usd)
Starting USD scene analysis...
Traversing stage graph...
Found 24 geometry prims
Found 8 materials
Found 12 texture references
Analyzing asset dependencies...

======================================================================
USD SCENE ANALYSIS SUMMARY
======================================================================

📊 Stage Statistics:
  Total prims:          89
  Total geometry prims: 24
  Total materials:      8
  Total textures:       12

✅ Used Assets:
  Used geometry:        20
  Used materials:       6
  Used textures:        9

🗑️  Unused Assets:
  Unused geometry:      4
  Unused materials:     2
  Unused textures:      3

  TOTAL UNUSED:         9

  Sample unused materials:
    • /World/Looks/UnusedChrome
    • /World/Looks/TestMaterial

  Sample unused geometry:
    • /World/Props/HiddenBox
    • /World/Props/InactiveSphere
    • /World/Props/TestCube
    ... and 1 more

======================================================================

📄 JSON report saved to: sample_scene_report.json

💡 Tip: Use --clean flag to remove unused assets and save a cleaned file

✨ Analysis complete!
```

### Generated JSON Report (sample_scene_report.json)

```json
{
  "statistics": {
    "total_prims": 89,
    "total_geometry": 24,
    "total_materials": 8,
    "total_textures": 12,
    "used_geometry": 20,
    "used_materials": 6,
    "used_textures": 9
  },
  "unused_textures": [
    "@textures/debug_grid.png",
    "@textures/old_normal_map.png",
    "@textures/unused_roughness.png"
  ],
  "unused_materials": [
    "/World/Looks/TestMaterial",
    "/World/Looks/UnusedChrome"
  ],
  "unused_geometry": [
    "/World/Props/HiddenBox",
    "/World/Props/InactiveSphere",
    "/World/Props/TestCube",
    "/World/Props/DebugMarker"
  ]
}
```

---

## Example 2: Custom Output Path

### Command

```bash
python usd_scene_cleaner.py warehouse_scene.usda --output reports/warehouse_analysis.json
```

### Console Output

```
Loading USD stage: warehouse_scene.usda
Successfully loaded stage (Root layer: warehouse_scene.usda)
Starting USD scene analysis...
Traversing stage graph...
Found 156 geometry prims
Found 24 materials
Found 48 texture references
Analyzing asset dependencies...

======================================================================
USD SCENE ANALYSIS SUMMARY
======================================================================

📊 Stage Statistics:
  Total prims:          412
  Total geometry prims: 156
  Total materials:      24
  Total textures:       48

✅ Used Assets:
  Used geometry:        152
  Used materials:       22
  Used textures:        45

🗑️  Unused Assets:
  Unused geometry:      4
  Unused materials:     2
  Unused textures:      3

  TOTAL UNUSED:         9

======================================================================

📄 JSON report saved to: reports/warehouse_analysis.json

💡 Tip: Use --clean flag to remove unused assets and save a cleaned file

✨ Analysis complete!
```

---

## Example 3: Clean Mode (Removing Unused Assets)

### Command

```bash
python usd_scene_cleaner.py bloated_scene.usd --clean
```

### Console Output

```
Loading USD stage: bloated_scene.usd
Successfully loaded stage (Root layer: bloated_scene.usd)
Starting USD scene analysis...
Traversing stage graph...
Found 78 geometry prims
Found 32 materials
Found 64 texture references
Analyzing asset dependencies...

======================================================================
USD SCENE ANALYSIS SUMMARY
======================================================================

📊 Stage Statistics:
  Total prims:          324
  Total geometry prims: 78
  Total materials:      32
  Total textures:       64

✅ Used Assets:
  Used geometry:        45
  Used materials:       18
  Used textures:        36

🗑️  Unused Assets:
  Unused geometry:      33
  Unused materials:     14
  Unused textures:      28

  TOTAL UNUSED:         75

  Sample unused materials:
    • /World/Materials/Obsolete_Metal_01
    • /World/Materials/Obsolete_Metal_02
    • /World/Materials/Test_Glass
    ... and 11 more

  Sample unused geometry:
    • /World/Geometry/OldProps/Cube_001
    • /World/Geometry/OldProps/Cube_002
    • /World/Geometry/OldProps/Sphere_Test
    ... and 30 more

======================================================================

📄 JSON report saved to: bloated_scene_report.json

Cleaning stage...
Removed 47 unused prims
Saving cleaned stage to: bloated_scene_cleaned.usd

✅ Cleaned USD file saved to: bloated_scene_cleaned.usd

✨ Analysis complete!
```

**Result:** A new file `bloated_scene_cleaned.usd` is created with 47 fewer prims.

---

## Example 4: Dry Run Mode

### Command

```bash
python usd_scene_cleaner.py production_asset.usdc --clean --dry-run
```

### Console Output

```
Loading USD stage: production_asset.usdc
Successfully loaded stage (Root layer: production_asset.usdc)
Starting USD scene analysis...
Traversing stage graph...
Found 203 geometry prims
Found 45 materials
Found 89 texture references
Analyzing asset dependencies...

======================================================================
USD SCENE ANALYSIS SUMMARY
======================================================================

📊 Stage Statistics:
  Total prims:          678
  Total geometry prims: 203
  Total materials:      45
  Total textures:       89

✅ Used Assets:
  Used geometry:        198
  Used materials:       43
  Used textures:        87

🗑️  Unused Assets:
  Unused geometry:      5
  Unused materials:     2
  Unused textures:      2

  TOTAL UNUSED:         9

======================================================================

📄 JSON report saved to: production_asset_report.json

🔍 DRY RUN MODE - No files will be modified

Would remove:
  2 materials
  5 geometry prims

Would save cleaned file as: production_asset_cleaned.usdc

✨ Analysis complete!
```

**Result:** No files are modified. You can review what would be cleaned before committing to the operation.

---

## Example 5: Scene with No Unused Assets

### Command

```bash
python usd_scene_cleaner.py optimized_scene.usd
```

### Console Output

```
Loading USD stage: optimized_scene.usd
Successfully loaded stage (Root layer: optimized_scene.usd)
Starting USD scene analysis...
Traversing stage graph...
Found 45 geometry prims
Found 15 materials
Found 30 texture references
Analyzing asset dependencies...

======================================================================
USD SCENE ANALYSIS SUMMARY
======================================================================

📊 Stage Statistics:
  Total prims:          145
  Total geometry prims: 45
  Total materials:      15
  Total textures:       30

✅ Used Assets:
  Used geometry:        45
  Used materials:       15
  Used textures:        30

🗑️  Unused Assets:
  Unused geometry:      0
  Unused materials:     0
  Unused textures:      0

  TOTAL UNUSED:         0

======================================================================

📄 JSON report saved to: optimized_scene_report.json

💡 Tip: Use --clean flag to remove unused assets and save a cleaned file

✨ Analysis complete!
```

**Result:** Scene is already optimized! All assets are in use.

---

## Example 6: Error Handling - Invalid File

### Command

```bash
python usd_scene_cleaner.py nonexistent.usd
```

### Console Output

```
ERROR: File not found: nonexistent.usd
```

**Exit Code:** 1

---

## Example 7: Error Handling - Corrupted File

### Command

```bash
python usd_scene_cleaner.py corrupted.usd
```

### Console Output

```
Loading USD stage: corrupted.usd
ERROR: Failed to open USD stage (corrupted file or unsupported format)
```

**Exit Code:** 1

---

## Command-Line Reference

```
usage: usd_scene_cleaner.py [-h] [-o OUTPUT] [--clean] [--dry-run] input_file

USD Scene Cleaner - Analyze and clean OpenUSD scenes

positional arguments:
  input_file            Path to input USD file (.usd, .usda, .usdc, .usdz)

optional arguments:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        Path to save JSON report (default: <input>_report.json)
  --clean               Remove unused assets and save cleaned USD file
  --dry-run             Show what would be cleaned without modifying files (requires --clean)

Examples:
  # Analyze a USD file and generate report
  python usd_scene_cleaner.py scene.usd

  # Analyze and save JSON report
  python usd_scene_cleaner.py scene.usd --output report.json

  # Analyze and clean the scene (removes unused assets)
  python usd_scene_cleaner.py scene.usd --clean

  # Dry run - show what would be cleaned without modifying files
  python usd_scene_cleaner.py scene.usd --clean --dry-run
```

---

## Understanding the Output

### Console Summary Sections

1. **📊 Stage Statistics**: Overall counts of all prims and assets in the scene
2. **✅ Used Assets**: Assets that are actively used (bound, connected, visible)
3. **🗑️ Unused Assets**: Assets that can be safely removed
4. **Sample Lists**: Shows up to 3 examples of each unused asset type

### JSON Report Structure

```json
{
  "statistics": {
    "total_prims": <int>,        // Total number of prims in stage
    "total_geometry": <int>,     // All geometry prims found
    "total_materials": <int>,    // All materials found
    "total_textures": <int>,     // All texture references found
    "used_geometry": <int>,      // Geometry that's active and visible
    "used_materials": <int>,     // Materials bound to geometry
    "used_textures": <int>       // Textures connected to bound materials
  },
  "unused_textures": [<string>],   // List of texture asset paths
  "unused_materials": [<string>],  // List of material prim paths
  "unused_geometry": [<string>]    // List of geometry prim paths
}
```

### What Makes an Asset "Unused"?

**Unused Geometry:**

- Prim is marked as inactive (`prim.IsActive() == False`)
- Prim visibility is set to invisible
- Prim exists but is never referenced

**Unused Materials:**

- Material exists but has no geometry bindings
- No `UsdShade.MaterialBindingAPI` connections found

**Unused Textures:**

- Texture file referenced in shader network
- But shader network not connected to any bound material
- Or parent material is unused

---

## Integration Examples

### CI/CD Pipeline Usage

```bash
#!/bin/bash
# Validate scene cleanliness in CI

python usd_scene_cleaner.py assets/scene.usd --output reports/scene_report.json

# Parse JSON and fail if too many unused assets
unused_count=$(jq '.statistics.total_prims - (.statistics.used_geometry + .statistics.used_materials + .statistics.used_textures)' reports/scene_report.json)

if [ "$unused_count" -gt 10 ]; then
    echo "ERROR: Scene has $unused_count unused assets. Please optimize."
    exit 1
fi

echo "Scene validation passed ✅"
```

### Batch Processing

```bash
#!/bin/bash
# Clean all USD files in a directory

for file in assets/*.usd; do
    echo "Processing: $file"
    python usd_scene_cleaner.py "$file" --clean
done

echo "Batch cleaning complete!"
```

### Python Integration

```python
import subprocess
import json

def analyze_usd_scene(file_path):
    """Analyze USD scene and return unused assets."""

    # Run the cleaner tool
    result = subprocess.run(
        ['python', 'usd_scene_cleaner.py', file_path, '--output', 'temp_report.json'],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"Error analyzing {file_path}")
        return None

    # Load JSON report
    with open('temp_report.json', 'r') as f:
        report = json.load(f)

    return report

# Usage
report = analyze_usd_scene('my_scene.usd')
if report:
    print(f"Found {len(report['unused_materials'])} unused materials")
```

---

This examples file demonstrates the tool's capabilities across various scenarios and shows how it can be integrated into production workflows.
