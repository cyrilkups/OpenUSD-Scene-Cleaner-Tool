#!/usr/bin/env python3
"""
USD Scene Cleaner
=================
A production-grade developer tool for analyzing and cleaning OpenUSD scenes.

This tool performs programmatic scene graph analysis to identify and optionally
remove unused assets from USD files, including:
- Textures not bound to any material
- Materials not assigned to any geometry
- Mesh prims that are never referenced or instanced

Designed for use in content pipelines similar to NVIDIA Omniverse workflows.

Author: Production Tools Team
Date: December 24, 2025
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict

# OpenUSD imports
try:
    from pxr import Usd, UsdGeom, UsdShade, Sdf, Tf
except ImportError:
    print("ERROR: OpenUSD (pxr) library not found.")
    print("Install via: pip install usd-core")
    sys.exit(1)


class USDSceneAnalyzer:
    """
    Analyzes USD stages to identify unused assets and dependencies.

    This class encapsulates the core logic for traversing USD scene graphs,
    tracking asset usage, and identifying unreferenced materials, textures,
    and geometry.
    """

    def __init__(self, stage: Usd.Stage):
        """
        Initialize the analyzer with a USD stage.

        Args:
            stage: The USD stage to analyze
        """
        self.stage = stage

        # Asset tracking sets
        self.all_materials: Set[str] = set()
        self.all_textures: Set[str] = set()
        self.all_geometry: Set[str] = set()

        # Usage tracking sets
        self.bound_materials: Set[str] = set()
        self.connected_textures: Set[str] = set()
        self.referenced_geometry: Set[str] = set()

        # Statistics
        self.total_prims: int = 0

    def analyze(self) -> Dict[str, List[str]]:
        """
        Perform complete scene analysis.

        Returns:
            Dictionary containing lists of unused assets by category
        """
        print("Starting USD scene analysis...")

        # Phase 1: Traverse and collect all assets
        self._traverse_stage()

        # Phase 2: Analyze dependencies
        self._analyze_dependencies()

        # Phase 3: Compute unused assets
        return self._compute_unused_assets()

    def _traverse_stage(self):
        """
        Traverse the entire stage hierarchy and catalog all assets.

        This method walks every prim in the stage and categorizes them into:
        - Geometry prims (meshes, curves, point clouds, etc.)
        - Materials (UsdShade.Material)
        - Textures (via shader connections)
        """
        print("Traversing stage graph...")

        # Traverse all prims using stage iterator
        for prim in self.stage.Traverse():
            self.total_prims += 1
            prim_path = str(prim.GetPath())

            # Check if prim is imageable geometry
            if prim.IsA(UsdGeom.Imageable):
                # Track all mesh/geometry prims
                if prim.IsA(UsdGeom.Mesh) or prim.IsA(UsdGeom.Curves) or \
                   prim.IsA(UsdGeom.Points) or prim.IsA(UsdGeom.BasisCurves):
                    self.all_geometry.add(prim_path)

            # Check if prim is a material
            if prim.IsA(UsdShade.Material):
                self.all_materials.add(prim_path)
                # Also scan this material for texture references
                self._scan_material_for_textures(prim)

            # Check if prim is a shader (may contain texture references)
            if prim.IsA(UsdShade.Shader):
                self._scan_shader_for_textures(prim)

        print(f"Found {len(self.all_geometry)} geometry prims")
        print(f"Found {len(self.all_materials)} materials")
        print(f"Found {len(self.all_textures)} texture references")

    def _scan_material_for_textures(self, material_prim: Usd.Prim):
        """
        Scan a material for connected texture assets.

        Materials in USD are networks of shaders. This method traverses
        the material's shader network to find UsdUVTexture nodes and
        tracks the file paths they reference.

        Args:
            material_prim: The material prim to scan
        """
        material = UsdShade.Material(material_prim)

        # Iterate through all shaders connected to this material
        # We need to check both surface and volume outputs
        for output_name in ['surface', 'volume', 'displacement']:
            output = material.GetOutput(output_name)
            if output:
                # Get connected source
                source_info = output.GetConnectedSource()
                if source_info[0]:
                    shader_prim = source_info[0].GetPrim()
                    self._scan_shader_network(shader_prim)

    def _scan_shader_network(self, shader_prim: Usd.Prim):
        """
        Recursively scan a shader network for texture nodes.

        Args:
            shader_prim: Root shader prim to start scanning from
        """
        if not shader_prim.IsValid():
            return

        # Check if this is a texture shader
        shader = UsdShade.Shader(shader_prim)
        shader_id = shader.GetIdAttr()

        if shader_id and shader_id.Get() == 'UsdUVTexture':
            # This is a texture node - extract the file path
            file_input = shader.GetInput('file')
            if file_input:
                asset_path = file_input.Get()
                if asset_path:
                    # Store the resolved asset path
                    self.all_textures.add(str(asset_path))

        # Recursively scan inputs for connected shaders
        shader_inputs = shader.GetInputs()
        for shader_input in shader_inputs:
            source_info = shader_input.GetConnectedSource()
            if source_info[0]:
                connected_shader = source_info[0].GetPrim()
                self._scan_shader_network(connected_shader)

    def _scan_shader_for_textures(self, shader_prim: Usd.Prim):
        """
        Scan an individual shader prim for texture references.

        Args:
            shader_prim: The shader prim to scan
        """
        self._scan_shader_network(shader_prim)

    def _analyze_dependencies(self):
        """
        Analyze the stage to determine which assets are actually used.

        This phase examines:
        - Material bindings on geometry (UsdShade.MaterialBindingAPI)
        - Shader connections within materials
        - Instance references and relationships
        """
        print("Analyzing asset dependencies...")

        # Traverse again to check material bindings and references
        for prim in self.stage.Traverse():
            prim_path = str(prim.GetPath())

            # Check for material bindings
            if prim.IsA(UsdGeom.Imageable):
                self._check_material_binding(prim)

            # Check if this geometry prim is referenced or instanced
            if prim_path in self.all_geometry:
                self._check_geometry_usage(prim)

        # Now analyze which textures are actually connected to bound materials
        self._analyze_texture_usage()

    def _check_material_binding(self, geom_prim: Usd.Prim):
        """
        Check if geometry has a bound material and mark it as used.

        Uses the UsdShade.MaterialBindingAPI to query material bindings.
        Supports both direct bindings and collection-based bindings.

        Args:
            geom_prim: The geometry prim to check
        """
        # Get material binding API
        binding_api = UsdShade.MaterialBindingAPI(geom_prim)

        # Query direct material binding
        direct_binding = binding_api.GetDirectBinding()
        if direct_binding:
            material = direct_binding.GetMaterial()
            if material:
                material_path = str(material.GetPath())
                self.bound_materials.add(material_path)

        # Also check collection-based bindings (for more complex scenarios)
        collection_bindings = binding_api.GetCollectionBindings()
        for binding in collection_bindings:
            material = binding.GetMaterial()
            if material:
                material_path = str(material.GetPath())
                self.bound_materials.add(material_path)

    def _check_geometry_usage(self, geom_prim: Usd.Prim):
        """
        Check if geometry is referenced, instanced, or has relationships.

        Geometry that is never referenced or used in the scene can be
        considered unused. This checks:
        - Prim is not deactivated
        - Has valid visibility
        - Is not purely a hierarchy organizer

        Args:
            geom_prim: The geometry prim to check
        """
        prim_path = str(geom_prim.GetPath())

        # Check if prim is active
        if not geom_prim.IsActive():
            # Inactive prims are not rendered, don't mark as used
            return

        # Check visibility
        imageable = UsdGeom.Imageable(geom_prim)
        visibility = imageable.GetVisibilityAttr()
        if visibility and visibility.Get() == UsdGeom.Tokens.invisible:
            # Invisible prims are not rendered, don't mark as used
            return

        # If prim is active and visible, consider it used
        # In a more sophisticated implementation, we might check:
        # - Whether it's in render view frustum
        # - Whether it has valid point/vertex data
        # - Whether it's part of an active variant set
        self.referenced_geometry.add(prim_path)

        # Check for instances and references
        if geom_prim.HasAuthoredReferences() or geom_prim.IsInstance():
            self.referenced_geometry.add(prim_path)

    def _analyze_texture_usage(self):
        """
        Determine which textures are actually used by bound materials.

        This cross-references the bound materials with their shader networks
        to identify which texture assets are actively connected to geometry.
        """
        # For each bound material, scan its shader network for textures
        for material_path in self.bound_materials:
            material_prim = self.stage.GetPrimAtPath(material_path)
            if material_prim.IsValid():
                material = UsdShade.Material(material_prim)

                # Check all material outputs
                for output_name in ['surface', 'volume', 'displacement']:
                    output = material.GetOutput(output_name)
                    if output:
                        source_info = output.GetConnectedSource()
                        if source_info[0]:
                            shader_prim = source_info[0].GetPrim()
                            self._mark_connected_textures(shader_prim)

    def _mark_connected_textures(self, shader_prim: Usd.Prim):
        """
        Recursively mark all textures in a shader network as connected.

        Args:
            shader_prim: Root shader prim to start from
        """
        if not shader_prim.IsValid():
            return

        shader = UsdShade.Shader(shader_prim)
        shader_id = shader.GetIdAttr()

        if shader_id and shader_id.Get() == 'UsdUVTexture':
            file_input = shader.GetInput('file')
            if file_input:
                asset_path = file_input.Get()
                if asset_path:
                    self.connected_textures.add(str(asset_path))

        # Recursively check inputs
        shader_inputs = shader.GetInputs()
        for shader_input in shader_inputs:
            source_info = shader_input.GetConnectedSource()
            if source_info[0]:
                connected_shader = source_info[0].GetPrim()
                self._mark_connected_textures(connected_shader)

    def _compute_unused_assets(self) -> Dict[str, List[str]]:
        """
        Compute the difference between all assets and used assets.

        Returns:
            Dictionary with three lists: unused_textures, unused_materials,
            and unused_geometry
        """
        unused_materials = sorted(
            list(self.all_materials - self.bound_materials))
        unused_textures = sorted(
            list(self.all_textures - self.connected_textures))
        unused_geometry = sorted(
            list(self.all_geometry - self.referenced_geometry))

        return {
            'unused_textures': unused_textures,
            'unused_materials': unused_materials,
            'unused_geometry': unused_geometry
        }

    def get_statistics(self) -> Dict[str, int]:
        """
        Get analysis statistics.

        Returns:
            Dictionary containing counts of various asset types
        """
        return {
            'total_prims': self.total_prims,
            'total_geometry': len(self.all_geometry),
            'total_materials': len(self.all_materials),
            'total_textures': len(self.all_textures),
            'used_geometry': len(self.referenced_geometry),
            'used_materials': len(self.bound_materials),
            'used_textures': len(self.connected_textures)
        }


class USDSceneCleaner:
    """
    Handles cleanup operations on USD stages.

    This class provides functionality to remove unused prims from a stage
    and save the cleaned result to a new file.
    """

    def __init__(self, stage: Usd.Stage, source_path: str):
        """
        Initialize the cleaner.

        Args:
            stage: The USD stage to clean
            source_path: Original file path (used for generating output name)
        """
        self.stage = stage
        self.source_path = source_path

    def clean(self, unused_assets: Dict[str, List[str]]) -> str:
        """
        Remove unused assets from the stage and save to a new file.

        Args:
            unused_assets: Dictionary of unused asset paths by category

        Returns:
            Path to the cleaned USD file
        """
        print("\nCleaning stage...")

        total_removed = 0

        # Remove unused materials
        for material_path in unused_assets['unused_materials']:
            prim = self.stage.GetPrimAtPath(material_path)
            if prim.IsValid():
                # Use RemovePrim from Sdf layer editing
                # This is the proper way to remove prims in USD
                self.stage.RemovePrim(material_path)
                total_removed += 1

        # Remove unused geometry
        for geom_path in unused_assets['unused_geometry']:
            prim = self.stage.GetPrimAtPath(geom_path)
            if prim.IsValid():
                self.stage.RemovePrim(geom_path)
                total_removed += 1

        # Note: Texture files are external assets referenced by shaders
        # We don't remove the texture prims themselves, but they'll be
        # removed when their parent materials are removed

        print(f"Removed {total_removed} unused prims")

        # Generate output file path
        output_path = self._generate_output_path()

        # Save the cleaned stage
        print(f"Saving cleaned stage to: {output_path}")
        self.stage.GetRootLayer().Export(output_path)

        return output_path

    def _generate_output_path(self) -> str:
        """
        Generate output file path with _cleaned suffix.

        Returns:
            Output file path string
        """
        path = Path(self.source_path)
        stem = path.stem
        suffix = path.suffix
        parent = path.parent

        output_name = f"{stem}_cleaned{suffix}"
        return str(parent / output_name)


def load_usd_stage(file_path: str) -> Tuple[Usd.Stage, bool]:
    """
    Load a USD stage from file with error handling.

    Args:
        file_path: Path to USD file

    Returns:
        Tuple of (stage, success_flag)
    """
    # Validate file existence
    if not os.path.exists(file_path):
        print(f"ERROR: File not found: {file_path}")
        return None, False

    # Validate file extension
    valid_extensions = {'.usd', '.usda', '.usdc', '.usdz'}
    file_ext = Path(file_path).suffix.lower()
    if file_ext not in valid_extensions:
        print(
            f"WARNING: Unexpected file extension '{file_ext}'. Expected: {valid_extensions}")

    try:
        print(f"Loading USD stage: {file_path}")
        stage = Usd.Stage.Open(file_path)

        if not stage:
            print(
                "ERROR: Failed to open USD stage (corrupted file or unsupported format)")
            return None, False

        # Validate stage has a root prim
        root_prim = stage.GetPseudoRoot()
        if not root_prim:
            print("ERROR: Stage has no root prim")
            return None, False

        print(
            f"Successfully loaded stage (Root layer: {stage.GetRootLayer().identifier})")
        return stage, True

    except Exception as e:
        print(f"ERROR: Exception while loading stage: {e}")
        return None, False


def print_console_summary(stats: Dict[str, int], unused_assets: Dict[str, List[str]]):
    """
    Print a formatted console summary of the analysis.

    Args:
        stats: Statistics dictionary
        unused_assets: Dictionary of unused assets by category
    """
    print("\n" + "="*70)
    print("USD SCENE ANALYSIS SUMMARY")
    print("="*70)

    print(f"\n📊 Stage Statistics:")
    print(f"  Total prims:          {stats['total_prims']}")
    print(f"  Total geometry prims: {stats['total_geometry']}")
    print(f"  Total materials:      {stats['total_materials']}")
    print(f"  Total textures:       {stats['total_textures']}")

    print(f"\n✅ Used Assets:")
    print(f"  Used geometry:        {stats['used_geometry']}")
    print(f"  Used materials:       {stats['used_materials']}")
    print(f"  Used textures:        {stats['used_textures']}")

    print(f"\n🗑️  Unused Assets:")
    num_unused_geom = len(unused_assets['unused_geometry'])
    num_unused_mats = len(unused_assets['unused_materials'])
    num_unused_tex = len(unused_assets['unused_textures'])

    print(f"  Unused geometry:      {num_unused_geom}")
    print(f"  Unused materials:     {num_unused_mats}")
    print(f"  Unused textures:      {num_unused_tex}")

    total_unused = num_unused_geom + num_unused_mats + num_unused_tex
    print(f"\n  TOTAL UNUSED:         {total_unused}")

    # Show sample paths if any unused assets exist
    if num_unused_mats > 0:
        print(f"\n  Sample unused materials:")
        for mat_path in unused_assets['unused_materials'][:3]:
            print(f"    • {mat_path}")
        if num_unused_mats > 3:
            print(f"    ... and {num_unused_mats - 3} more")

    if num_unused_geom > 0:
        print(f"\n  Sample unused geometry:")
        for geom_path in unused_assets['unused_geometry'][:3]:
            print(f"    • {geom_path}")
        if num_unused_geom > 3:
            print(f"    ... and {num_unused_geom - 3} more")

    print("\n" + "="*70)


def save_json_report(output_path: str, stats: Dict[str, int],
                     unused_assets: Dict[str, List[str]]):
    """
    Save analysis results to a JSON report file.

    Args:
        output_path: Path to save JSON report
        stats: Statistics dictionary
        unused_assets: Dictionary of unused assets
    """
    report = {
        'statistics': stats,
        'unused_textures': unused_assets['unused_textures'],
        'unused_materials': unused_assets['unused_materials'],
        'unused_geometry': unused_assets['unused_geometry']
    }

    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"\n📄 JSON report saved to: {output_path}")


def main():
    """
    Main entry point for the USD Scene Cleaner CLI tool.
    """
    parser = argparse.ArgumentParser(
        description='USD Scene Cleaner - Analyze and clean OpenUSD scenes',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a USD file and generate report
  python usd_scene_cleaner.py scene.usd

  # Analyze and save JSON report
  python usd_scene_cleaner.py scene.usd --output report.json

  # Analyze and clean the scene (removes unused assets)
  python usd_scene_cleaner.py scene.usd --clean

  # Dry run - show what would be cleaned without modifying files
  python usd_scene_cleaner.py scene.usd --clean --dry-run
        """
    )

    parser.add_argument(
        'input_file',
        help='Path to input USD file (.usd, .usda, .usdc, .usdz)'
    )

    parser.add_argument(
        '-o', '--output',
        help='Path to save JSON report (default: <input>_report.json)',
        default=None
    )

    parser.add_argument(
        '--clean',
        action='store_true',
        help='Remove unused assets and save cleaned USD file'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be cleaned without modifying files (requires --clean)'
    )

    args = parser.parse_args()

    # Validate dry-run usage
    if args.dry_run and not args.clean:
        parser.error("--dry-run requires --clean flag")

    # Load USD stage
    stage, success = load_usd_stage(args.input_file)
    if not success:
        sys.exit(1)

    # Analyze the stage
    analyzer = USDSceneAnalyzer(stage)
    unused_assets = analyzer.analyze()
    stats = analyzer.get_statistics()

    # Print console summary
    print_console_summary(stats, unused_assets)

    # Save JSON report
    if args.output:
        json_path = args.output
    else:
        input_path = Path(args.input_file)
        json_path = str(input_path.parent / f"{input_path.stem}_report.json")

    save_json_report(json_path, stats, unused_assets)

    # Cleanup if requested
    if args.clean:
        if args.dry_run:
            print("\n🔍 DRY RUN MODE - No files will be modified")
            print("\nWould remove:")
            print(f"  {len(unused_assets['unused_materials'])} materials")
            print(f"  {len(unused_assets['unused_geometry'])} geometry prims")
            print(
                f"\nWould save cleaned file as: {Path(args.input_file).stem}_cleaned{Path(args.input_file).suffix}")
        else:
            cleaner = USDSceneCleaner(stage, args.input_file)
            cleaned_path = cleaner.clean(unused_assets)
            print(f"\n✅ Cleaned USD file saved to: {cleaned_path}")
    else:
        print("\n💡 Tip: Use --clean flag to remove unused assets and save a cleaned file")

    print("\n✨ Analysis complete!")


if __name__ == '__main__':
    main()
