<div align="center">

# 🔧 USD Scene Cleaner

### Professional OpenUSD Scene Analysis & Optimization Tool

[![USD](https://img.shields.io/badge/OpenUSD-23.11-blue.svg)](https://openusd.org)
[![Python](https://img.shields.io/badge/Python-3.7+-green.svg)](https://www.python.org)
[![Omniverse](https://img.shields.io/badge/NVIDIA-Omniverse-76B900.svg)](https://developer.nvidia.com/omniverse)
[![License](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

**A production-grade CLI tool for analyzing, reporting, and cleaning OpenUSD scene graphs**

Built for content pipeline workflows • Inspired by NVIDIA Omniverse tooling

[Features](#features) • [Quick Start](#quick-start) • [Documentation](#documentation) • [Examples](#usage-examples)

---

</div>

## Overview

USD Scene Cleaner is a developer tool that performs **deep programmatic analysis** of Universal Scene Description (USD) files to identify and optionally remove unused assets. Designed for integration into content pipelines, this tool helps maintain clean, optimized USD scenes in production environments.

### What It Does

```
📂 Load USD Scene → 🔍 Analyze Dependencies → 📊 Generate Report → 🧹 Clean (Optional)
```

- **Analyzes** complex USD stage hierarchies and shader networks
- **Identifies** unreferenced materials, textures, and geometry
- **Reports** detailed statistics in console and JSON formats
- **Cleans** unused assets with safe, non-destructive workflows

> **Perfect for:** Pipeline TDs, Technical Artists, Content Engineers working with OpenUSD workflows in Omniverse, Blender, Maya, Houdini, or custom toolchains.

---

## Features

<table>
<tr>
<td width="50%">

### 🎯 Scene Analysis

- Deep USD stage traversal
- Material binding detection
- Shader network analysis
- Texture dependency tracking
- Geometry reference validation

</td>
<td width="50%">

### 🛠️ Production Ready

- Robust error handling
- Corrupted file detection
- Dry-run safety mode
- JSON output for automation
- CI/CD pipeline integration

</td>
</tr>
</table>

### Asset Detection

| Asset Type           | Detection Method                                    |
| -------------------- | --------------------------------------------------- |
| **Unused Materials** | Not bound to any geometry via `MaterialBindingAPI`  |
| **Unused Textures**  | Not connected to shader networks of bound materials |
| **Unused Geometry**  | Inactive, invisible, or never referenced mesh prims |

### Workflow Modes

- **🔍 Analysis Mode** (default) - Read-only inspection with detailed reporting
- **🧹 Clean Mode** (`--clean`) - Removes unused assets, exports optimized USD
- **👁️ Dry-Run Mode** (`--dry-run`) - Preview cleanup without file modifications

---

## Quick Start

### Prerequisites

| Requirement | Version | Installation                         |
| ----------- | ------- | ------------------------------------ |
| **Python**  | 3.7+    | [python.org](https://www.python.org) |
| **OpenUSD** | 23.11+  | `pip install usd-core`               |

### Installation

```bash
# 1. Install OpenUSD Python bindings
pip install usd-core

# 2. Clone or download this tool
cd "OpenUSD Scene Cleaner Tool"

# 3. Verify installation
python usd_scene_cleaner.py --help
```

### First Run

```bash
# Analyze a USD scene (read-only)
python usd_scene_cleaner.py path/to/your/scene.usd
```

**That's it!** The tool will generate a console summary and JSON report.

---

## Usage Examples

### 📊 Basic Analysis

Analyze a scene and generate reports:

```bash
python usd_scene_cleaner.py scene.usd
```

**Output:**

```
✓ Successfully loaded stage
✓ Found 45 geometry prims, 12 materials, 8 textures
✓ Identified 6 unused assets
📄 Report saved to: scene_report.json
```

### 🧹 Clean Unused Assets

Remove unused assets and save optimized scene:

```bash
python usd_scene_cleaner.py scene.usd --clean
```

Creates `scene_cleaned.usd` with unused prims removed.

### 👁️ Preview Changes (Dry Run)

See what would be cleaned without modifying files:

```bash
python usd_scene_cleaner.py scene.usd --clean --dry-run
```

### 📋 Custom Report Path

```bash
python usd_scene_cleaner.py scene.usd --output reports/analysis.json
```

<details>
<summary><b>View Sample Console Output</b></summary>

```
Loading USD stage: warehouse_scene.usd
Successfully loaded stage (Root layer: warehouse_scene.usd)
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

📄 JSON report saved to: warehouse_scene_report.json
✨ Analysis complete!
```

</details>

<details>
<summary><b>View Sample JSON Report</b></summary>

```json
{
  "statistics": {
    "total_prims": 156,
    "total_geometry": 45,
    "total_materials": 12,
    "total_textures": 8,
    "used_geometry": 42,
    "used_materials": 10,
    "used_textures": 7
  },
  "unused_textures": [
    "@textures/unused_normal.png",
    "@textures/debug_grid.png"
  ],
  "unused_materials": [
    "/World/Materials/UnusedMetal",
    "/World/Materials/ObsoletePlastic"
  ],
  "unused_geometry": [
    "/World/Geometry/HiddenMesh",
    "/World/Geometry/InactiveCube"
  ]
}
```

</details>

> **💡 Tip:** For more examples including CI/CD integration and batch processing, see [EXAMPLES.md](EXAMPLES.md)

---

## Documentation

### 📖 Available Resources

| Document                                 | Description                                           |
| ---------------------------------------- | ----------------------------------------------------- |
| **[README.md](README.md)**               | This file - Quick start and overview                  |
| **[EXAMPLES.md](EXAMPLES.md)**           | Comprehensive usage examples and integration patterns |
| **[USD_API_GUIDE.md](USD_API_GUIDE.md)** | Deep dive into OpenUSD API usage                      |

### 🎓 OpenUSD Concepts Demonstrated

#### Stage & Prim Management

```python
stage = Usd.Stage.Open(file_path)          # Load USD stages
for prim in stage.Traverse():              # Traverse scene graph
    if prim.IsA(UsdGeom.Mesh): ...         # Type checking
```

#### Material Binding Detection

```python
binding_api = UsdShade.MaterialBindingAPI(geom_prim)
direct_binding = binding_api.GetDirectBinding()
material = direct_binding.GetMaterial()    # Query bound materials
```

#### Shader Network Analysis

```python
material = UsdShade.Material(material_prim)
surface_output = material.GetOutput('surface')
source_info = surface_output.GetConnectedSource()
shader = UsdShade.Shader(source_info[0].GetPrim())  # Traverse network
```

#### Geometry & Visibility

```python
imageable = UsdGeom.Imageable(prim)
visibility = imageable.GetVisibilityAttr().Get()
if visibility == UsdGeom.Tokens.invisible: ...  # Check render state
```

> **📘 For detailed API explanations**, see [USD_API_GUIDE.md](USD_API_GUIDE.md)

---

## Architecture

### Analysis Pipeline

```mermaid
graph LR
    A[Load Stage] --> B[Traverse Prims]
    B --> C[Collect Assets]
    C --> D[Analyze Dependencies]
    D --> E[Compute Unused]
    E --> F[Generate Report]
    F --> G{Clean Mode?}
    G -->|Yes| H[Remove Prims]
    G -->|No| I[Done]
    H --> J[Export Cleaned USD]
    J --> I
```

### Class Structure

<table>
<tr>
<td width="50%">

**`USDSceneAnalyzer`**

- `_traverse_stage()` - Walks all prims
- `_scan_material_for_textures()` - Extracts texture refs
- `_scan_shader_network()` - Recursively traverses shaders
- `_analyze_dependencies()` - Identifies usage patterns
- `_check_material_binding()` - Tracks bound materials
- `_check_geometry_usage()` - Validates geometry references
- `_compute_unused_assets()` - Set-based difference calculation

</td>
<td width="50%">

**`USDSceneCleaner`**

- `clean()` - Removes unused prims
- `_generate_output_path()` - Creates `_cleaned.usd` filename

**Helper Functions**

- `load_usd_stage()` - File loading with error handling
- `print_console_summary()` - Formatted output
- `save_json_report()` - Structured export

</td>
</tr>
</table>

### Data Flow

```python
# Phase 1: Collection
all_materials, all_textures, all_geometry = traverse_stage()

# Phase 2: Usage Analysis
bound_materials = check_material_bindings()
connected_textures = analyze_shader_networks()
referenced_geometry = check_visibility_and_activity()

# Phase 3: Computation
unused = all_assets - used_assets
```

---

## Production Considerations

### ✅ Error Handling

- File validation before processing
- Graceful handling of corrupted USD files
- Invalid prim path protection
- Comprehensive exception catching

### ⚡ Performance

- Single-pass traversal for collection
- Set-based operations for fast lookups
- Lazy evaluation of shader networks
- Minimal memory overhead

### 🔌 Extensibility

- Modular class design
- Separate analysis and cleanup concerns
- Easy to add new asset types (volumes, lights, cameras)
- Plugin-ready architecture

### 🔗 Integration

- JSON output for pipeline automation
- Exit codes for CI/CD integration
- Dry-run mode for safe validation
- Batch processing support

---

## Advanced Usage

### CI/CD Pipeline Integration

```bash
#!/bin/bash
# Validate scene cleanliness in CI pipeline

python usd_scene_cleaner.py assets/scene.usd --output report.json

# Parse JSON and fail if too many unused assets
unused_count=$(jq '.statistics.total_prims - (.statistics.used_geometry + .statistics.used_materials)' report.json)

if [ "$unused_count" -gt 10 ]; then
    echo "❌ ERROR: Scene has $unused_count unused assets"
    exit 1
fi

echo "✅ Scene validation passed"
```

### Batch Processing

```bash
#!/bin/bash
# Clean all USD files in a directory

for file in assets/**/*.usd; do
    echo "Processing: $file"
    python usd_scene_cleaner.py "$file" --clean
done
```

### Python Integration

```python
import subprocess
import json

def analyze_usd_scene(file_path):
    """Analyze USD scene and return unused assets."""
    result = subprocess.run(
        ['python', 'usd_scene_cleaner.py', file_path, '--output', 'temp.json'],
        capture_output=True
    )

    with open('temp.json') as f:
        return json.load(f)

# Usage
report = analyze_usd_scene('scene.usd')
print(f"Found {len(report['unused_materials'])} unused materials")
```

---

## Roadmap & Future Enhancements

### Planned Features

- [ ] **Layer Composition Support** - Analyze referenced/sublayered content
- [ ] **Payload Handling** - Smart traversal of unloaded payloads
- [ ] **Variant Set Analysis** - Track asset usage across variants
- [ ] **Size Estimation** - Calculate disk space savings
- [ ] **Parallel Processing** - Multi-threaded traversal for large scenes
- [ ] **Custom Rules Engine** - Plugin system for studio-specific logic
- [ ] **Interactive TUI** - Terminal UI for selective cleanup
- [ ] **Omniverse Integration** - Direct Kit extension support

### Contribution Ideas

Want to contribute? Consider adding:

- Support for additional USD schemas (UsdLux, UsdVol)
- Performance profiling and optimization
- Unit tests with sample USD files
- Integration examples for popular DCCs

---

## Technical Specifications

### Supported USD Types

| Category     | Types                                              |
| ------------ | -------------------------------------------------- |
| **Geometry** | Mesh, BasisCurves, NurbsCurves, Points             |
| **Shading**  | Material, Shader (UsdPreviewSurface, UsdUVTexture) |
| **Assets**   | Texture files (PNG, JPG, EXR) via SdfAssetPath     |

### Dependencies

```
pxr.Usd          # Core USD stage management
pxr.UsdGeom      # Geometry schemas
pxr.UsdShade     # Material and shader schemas
pxr.Sdf          # Scene description foundation
pxr.Tf           # Tools foundation (error handling)
```

### Tested Environments

- **Python**: 3.7, 3.8, 3.9, 3.10, 3.11
- **OpenUSD**: 22.11, 23.05, 23.11
- **Platforms**: macOS, Linux, Windows

---

## Learning Resources

### OpenUSD Documentation

- [OpenUSD Introduction](https://openusd.org/release/intro.html)
- [API Documentation](https://openusd.org/release/api/index.html)
- [UsdShade Overview](https://openusd.org/release/api/usd_shade_page_front.html)
- [Glossary of Terms](https://openusd.org/release/glossary.html)

### NVIDIA Omniverse

- [Omniverse USD Documentation](https://docs.omniverse.nvidia.com/usd/latest/index.html)
- [Material & Rendering Workflows](https://docs.omniverse.nvidia.com/materials-and-rendering/latest/index.html)
- [Kit SDK Extensions](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/index.html)

### Community

- [USD Interest Google Group](https://groups.google.com/g/usd-interest)
- [Omniverse Discord](https://discord.gg/nvidiaomniverse)
- [Academy Software Foundation](https://www.aswf.io/)

---

## FAQ

<details>
<summary><b>Why does the tool report materials as unused even though I see them in my DCC?</b></summary>

The tool uses `UsdShade.MaterialBindingAPI` to detect bindings, which is the USD-native method. Some DCCs may display materials in their UI without actually creating proper USD bindings. Check your export settings.

</details>

<details>
<summary><b>Can this tool handle large production scenes with millions of prims?</b></summary>

Yes, but traversal time scales linearly with prim count. For very large scenes, consider using payloads and analyzing per-layer. Future versions will support parallel processing.

</details>

<details>
<summary><b>Will this work with Omniverse Kit extensions?</b></summary>

Currently this is a standalone CLI tool. Omniverse Kit integration is planned for future releases. For now, you can call it as a subprocess from Python extensions.

</details>

<details>
<summary><b>Does it support USDZ files?</b></summary>

Yes! The tool supports `.usd`, `.usda`, `.usdc`, and `.usdz` formats.

</details>

---

<div align="center">

## 🤝 Contributing

Contributions are welcome! This tool demonstrates OpenUSD best practices for the community.

**Guidelines:**

- Maintain clear separation of concerns
- Add inline comments explaining USD concepts
- Follow existing traversal → analysis → report pattern
- Preserve JSON report format compatibility

---

## 📄 License

This is educational/demonstration code showcasing OpenUSD API usage patterns.

**MIT License** - See LICENSE file for details

---

## 🙏 Acknowledgments

Built with ❤️ for the USD and Omniverse communities

**Special Thanks:**

- Pixar Animation Studios for OpenUSD
- NVIDIA for Omniverse and ecosystem tools
- Academy Software Foundation for USD stewardship
- The amazing USD community

---

### ⭐ If this tool helps your workflow, consider starring the repository!

**Questions? Ideas? Issues?** Open a discussion or issue on GitHub

</div>

# Export modified stage to new file

stage.GetRootLayer().Export(output_path)

```

**Key Concepts:**

- **Non-destructive Editing**: Original file unchanged until export
- **Layer Export**: Saves root layer with all modifications
- **Composition**: USD's powerful layering system for non-destructive workflows

```
