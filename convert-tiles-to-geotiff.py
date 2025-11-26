#!/usr/bin/env python3
"""
Web Mercator Tiles to GeoTIFF Converter
Asynchronous parallel processing using asyncio
"""

import asyncio
import argparse
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

# Constants
WORLD_MERCATOR_HALF_EXTENT = 20037508.342789244
MIN_ZOOM = 1
MAX_ZOOM = 20
GEOTIFF_DPI = 300


@dataclass
class TileInfo:
    """Tile coordinate information"""
    z: int
    x: int
    y: int
    input_path: Path
    output_path: Path


@dataclass
class ConversionStats:
    """Conversion statistics"""
    scanned: int = 0
    converted: int = 0
    skipped: int = 0
    failed: int = 0
    failures: list = None

    def __post_init__(self):
        if self.failures is None:
            self.failures = []


def get_web_mercator_bounds(z: int, x: int, y: int) -> Tuple[float, float, float, float]:
    """Calculate EPSG:3857 bounds for a tile"""
    world_extent = WORLD_MERCATOR_HALF_EXTENT
    tiles_at_zoom = 2 ** z
    tile_size_meters = (2 * world_extent) / tiles_at_zoom
    
    ulx = -world_extent + (tile_size_meters * x)
    lrx = ulx + tile_size_meters
    uly = world_extent - (tile_size_meters * y)
    lry = uly - tile_size_meters
    
    return (ulx, uly, lrx, lry)


def parse_tile_coordinates(file_path: Path) -> Optional[Tuple[int, int, int]]:
    """Extract z/x/y coordinates from file path"""
    parts = file_path.parts
    
    # Find numeric parts
    numeric_parts = []
    for part in parts:
        # Check if whole part is numeric
        if part.isdigit():
            numeric_parts.append(int(part))
        # Check if filename has pattern: number.jpg
        elif match := re.match(r'^(\d+)\.(jpg|jpeg|tif|tiff)$', part, re.IGNORECASE):
            numeric_parts.append(int(match.group(1)))
    
    if len(numeric_parts) < 3:
        return None
    
    # Find valid z/x/y pattern
    for i in range(len(numeric_parts) - 2):
        z = numeric_parts[i]
        if MIN_ZOOM <= z <= MAX_ZOOM:
            x = numeric_parts[i + 1]
            y = numeric_parts[i + 2]
            return (z, x, y)
    
    return None


def initialize_gdal_environment(gdal_bin: Path, qgis_path: Optional[Path] = None):
    """Initialize GDAL environment variables (PROJ_LIB, GDAL_DATA)"""
    import os
    
    # PROJ_LIB setup
    proj_candidates = [
        gdal_bin / 'projlib',
        gdal_bin / 'share' / 'proj',
    ]
    
    if qgis_path:
        proj_candidates.insert(0, qgis_path / 'share' / 'proj')
    
    for candidate in proj_candidates:
        if candidate.exists():
            os.environ['PROJ_LIB'] = str(candidate)
            os.environ['PROJ_DATA'] = str(candidate)
            print(f"[env] PROJ_LIB = {candidate}")
            break
    
    # GDAL_DATA setup
    gdal_data_candidates = [
        gdal_bin / 'gdal-data',
        gdal_bin / 'share' / 'gdal',
    ]
    
    if qgis_path:
        # QGIS-specific paths
        gdal_data_candidates.insert(0, qgis_path / 'apps' / 'gdal' / 'share' / 'gdal')
        gdal_data_candidates.insert(0, qgis_path / 'apps' / 'qgis' / 'share' / 'gdal')
        gdal_data_candidates.insert(0, qgis_path / 'share' / 'gdal')
    
    for candidate in gdal_data_candidates:
        if candidate.exists():
            os.environ['GDAL_DATA'] = str(candidate)
            print(f"[env] GDAL_DATA = {candidate}")
            break
    
    if 'PROJ_LIB' not in os.environ:
        print("[WARN] PROJ_LIB not set - GDAL may fail!")
    if 'GDAL_DATA' not in os.environ:
        print("[WARN] GDAL_DATA not set - GDAL may fail!")


def get_gdal_executable(gdal_bin: Path, tool_name: str) -> Path:
    """Find GDAL executable (cross-platform: Windows .exe or Unix binary)"""
    # Try Windows executable first
    exe_path = gdal_bin / f'{tool_name}.exe'
    if exe_path.exists():
        return exe_path
    
    # Try Unix binary
    bin_path = gdal_bin / tool_name
    if bin_path.exists():
        return bin_path
    
    raise FileNotFoundError(f"GDAL tool '{tool_name}' not found in {gdal_bin}")


def convert_tile_sync(tile: TileInfo, gdal_bin: Path, skip_verify: bool) -> dict:
    """Synchronous tile conversion (called in process pool)"""
    try:
        # Create output directory
        tile.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Calculate bounds
        ulx, uly, lrx, lry = get_web_mercator_bounds(tile.z, tile.x, tile.y)
        
        # Build gdal_translate command
        gdal_translate = get_gdal_executable(gdal_bin, 'gdal_translate')
        
        cmd = [
            str(gdal_translate),
            '-of', 'GTiff',
            '-a_srs', 'EPSG:3857',
            '-a_ullr', str(ulx), str(uly), str(lrx), str(lry),
            '-co', 'COMPRESS=LZW',
            '-co', 'TILED=YES',
            '-co', 'PHOTOMETRIC=RGB',
            '-mo', f'TIFFTAG_XRESOLUTION={GEOTIFF_DPI}',
            '-mo', f'TIFFTAG_YRESOLUTION={GEOTIFF_DPI}',
            '-mo', 'TIFFTAG_RESOLUTIONUNIT=2',
            str(tile.input_path),
            str(tile.output_path)
        ]
        
        # Run conversion
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            return {
                'success': False,
                'tile': f'{tile.z}/{tile.x}/{tile.y}',
                'error': f'gdal_translate failed: {result.stderr[:200]}'
            }
        
        # Verify if requested
        if not skip_verify and tile.output_path.exists():
            # Quick verification - check file size
            if tile.output_path.stat().st_size < 100:
                return {
                    'success': False,
                    'tile': f'{tile.z}/{tile.x}/{tile.y}',
                    'error': 'Output file too small'
                }
        
        return {
            'success': True,
            'tile': f'{tile.z}/{tile.x}/{tile.y}'
        }
        
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'tile': f'{tile.z}/{tile.x}/{tile.y}',
            'error': 'Conversion timeout (>30s)'
        }
    except Exception as e:
        return {
            'success': False,
            'tile': f'{tile.z}/{tile.x}/{tile.y}',
            'error': str(e)
        }


async def convert_tile_async(tile: TileInfo, gdal_bin: Path, skip_verify: bool, executor: ProcessPoolExecutor) -> dict:
    """Async wrapper for tile conversion"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, convert_tile_sync, tile, gdal_bin, skip_verify)


async def process_zoom_level(
    root: Path,
    output_root: Path,
    zoom: int,
    gdal_bin: Path,
    resume: bool,
    skip_verify: bool,
    workers: int,
    stats: ConversionStats
):
    """Process all tiles for a zoom level"""
    print(f"\n{'='*50}")
    print(f"Processing Zoom Level: {zoom}")
    print(f"{'='*50}")
    
    # Find source directory
    source_dir = root / str(zoom)
    if not source_dir.exists():
        print(f"[WARN] Missing zoom directory: {source_dir}")
        return
    
    print(f"[scan] Source: {source_dir}")
    
    # Collect tiles
    tiles = []
    extensions = ['*.jpg', '*.jpeg']
    
    for ext in extensions:
        for jpg_file in source_dir.rglob(ext):
            coords = parse_tile_coordinates(jpg_file)
            if coords:
                z, x, y = coords
                output_file = output_root / str(z) / str(x) / f"{y}.tif"
                
                # Resume check
                if resume and output_file.exists():
                    stats.skipped += 1
                    continue
                
                tiles.append(TileInfo(
                    z=z, x=x, y=y,
                    input_path=jpg_file,
                    output_path=output_file
                ))
    
    total_tiles = len(tiles)
    print(f"[scan] Found {total_tiles} tiles to process")
    stats.scanned += total_tiles
    
    if total_tiles == 0:
        return
    
    #Parallel processing with ProcessPoolExecutor
    print(f"[process] Starting parallel conversion ({workers} workers)...")
    
    executor = ProcessPoolExecutor(max_workers=workers)
    
    try:
        # Create tasks
        tasks = [
            convert_tile_async(tile, gdal_bin, skip_verify, executor)
            for tile in tiles
        ]
        
        # Process with progress
        completed = 0
        for coro in asyncio.as_completed(tasks):
            result = await coro
            completed += 1
            
            if result['success']:
                stats.converted += 1
            else:
                stats.failed += 1
                stats.failures.append(f"{result['tile']}: {result['error']}")
            
            # Progress every 100 tiles
            if completed % 100 == 0:
                print(f"[progress] {completed}/{total_tiles} tiles processed "
                      f"(Success: {stats.converted}, Failed: {stats.failed})")
        
        print(f"[process] Completed zoom {zoom}")
        print(f"  Converted: {stats.converted}")
        print(f"  Failed: {stats.failed}")
        
    finally:
        executor.shutdown(wait=True)


def build_mosaic(zoom: int, output_root: Path, gdal_bin: Path) -> bool:
    """Build mosaic (single TIF) from all tiles in a zoom level"""
    print(f"\n[mosaic] Building mosaic for zoom {zoom}...")
    
    zoom_dir = output_root / str(zoom)
    if not zoom_dir.exists():
        print(f"[mosaic] WARN: Zoom directory not found: {zoom_dir}")
        return False
    
    # Find all TIF files
    tif_files = list(zoom_dir.rglob('*.tif'))
    if not tif_files:
        print(f"[mosaic] WARN: No TIF files found in {zoom_dir}")
        return False
    
    print(f"[mosaic] Found {len(tif_files)} TIF files")
    
    # Create file list
    list_file = zoom_dir / f'{zoom}_mosaic_list.txt'
    with open(list_file, 'w') as f:
        for tif in tif_files:
            f.write(f'{tif}\n')
    
    # Build VRT
    vrt_file = zoom_dir / f'{zoom}.vrt'
    gdalbuildvrt = get_gdal_executable(gdal_bin, 'gdalbuildvrt')
    
    vrt_cmd = [
        str(gdalbuildvrt),
        '-overwrite',
        '-input_file_list', str(list_file),
        str(vrt_file)
    ]
    
    print(f"[mosaic] Creating VRT...")
    result = subprocess.run(vrt_cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"[mosaic] ERROR: VRT creation failed: {result.stderr[:200]}")
        return False
    
    # Convert VRT to TIF
    mosaic_file = zoom_dir / f'{zoom}.tif'
    gdal_translate = get_gdal_executable(gdal_bin, 'gdal_translate')
    
    tif_cmd = [
        str(gdal_translate),
        '-of', 'GTiff',
        '-co', 'COMPRESS=LZW',
        '-co', 'TILED=YES',
        '-co', 'BIGTIFF=YES',
        '-mo', f'TIFFTAG_XRESOLUTION={GEOTIFF_DPI}',
        '-mo', f'TIFFTAG_YRESOLUTION={GEOTIFF_DPI}',
        '-mo', 'TIFFTAG_RESOLUTIONUNIT=2',
        str(vrt_file),
        str(mosaic_file)
    ]
    
    print(f"[mosaic] Converting VRT to TIF...")
    result = subprocess.run(tif_cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"[mosaic] ERROR: TIF creation failed: {result.stderr[:200]}")
        return False
    
    # Get file size
    size_mb = mosaic_file.stat().st_size / (1024 * 1024)
    print(f"[mosaic] SUCCESS: Created {mosaic_file} ({size_mb:.1f} MB)")
    
    # Cleanup
    list_file.unlink()
    
    return True


async def main():
    """Main async entry point"""
    parser = argparse.ArgumentParser(
        description='Convert Web Mercator tiles to GeoTIFF with async processing'
    )
    parser.add_argument('-r', '--root', required=True, help='Root directory with tiles')
    parser.add_argument('-o', '--output', help='Output directory (default: <root>)')
    parser.add_argument('-z', '--zooms', type=int, nargs='+', help='Zoom levels to process')
    parser.add_argument('--all-zooms', action='store_true', help='Process all zoom levels 12-19')
    parser.add_argument('--resume', action='store_true', help='Skip existing files')
    parser.add_argument('--skip-verify', action='store_true', help='Skip verification')
    parser.add_argument('-w', '--workers', type=int, default=8, help='Number of parallel workers')
    parser.add_argument('--gdal-bin', help='GDAL bin directory (default: auto-detect from PATH)')
    parser.add_argument('--qgis-path', help='QGIS installation path (for PROJ/GDAL data)')
    parser.add_argument('--report', help='Report output file (JSON)')
    parser.add_argument('--build-mosaic', action='store_true', help='Build single TIF mosaic per zoom level')
    
    args = parser.parse_args()
    
    # Setup paths
    root = Path(args.root)
    if not root.exists():
        print(f"ERROR: Root directory not found: {root}")
        sys.exit(1)
    
    output_root = Path(args.output) if args.output else root
    output_root.mkdir(parents=True, exist_ok=True)
    
    # Detect GDAL binary path
    if args.gdal_bin:
        gdal_bin = Path(args.gdal_bin)
    else:
        # Auto-detect GDAL from common locations
        common_paths = [
            Path(r'C:\Program Files\GDAL'),
            Path(r'C:\OSGeo4W64\bin'),
            Path(r'C:\OSGeo4W\bin'),
            Path('/usr/bin'),
            Path('/usr/local/bin'),
            Path('/opt/homebrew/bin'),  # macOS ARM
        ]
        gdal_bin = None
        for path in common_paths:
            try:
                get_gdal_executable(path, 'gdal_translate')
                gdal_bin = path
                break
            except (FileNotFoundError, OSError):
                continue
        
        if not gdal_bin:
            print("ERROR: GDAL not found. Please specify --gdal-bin path")
            sys.exit(1)
    
    # Validate GDAL installation
    try:
        get_gdal_executable(gdal_bin, 'gdal_translate')
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    
    qgis_path = Path(args.qgis_path) if args.qgis_path else None
    
    # Initialize GDAL environment BEFORE any GDAL calls
    print("Initializing GDAL environment...")
    initialize_gdal_environment(gdal_bin, qgis_path)
    
    # Determine zoom levels
    if args.zooms:
        zooms = args.zooms
    elif args.all_zooms:
        zooms = list(range(MIN_ZOOM, MAX_ZOOM + 1))
    else:
        zooms = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    
    # Print configuration
    print("="*50)
    print("  Tile to GeoTIFF Converter (Python Async)")
    print("="*50)
    print(f"Root: {root}")
    print(f"Output: {output_root}")
    print(f"Zoom levels: {', '.join(map(str, zooms))}")
    print(f"Workers: {args.workers}")
    print(f"Resume: {args.resume}")
    print(f"Skip verify: {args.skip_verify}")
    print()
    
    # Process
    stats = ConversionStats()
    start_time = datetime.now()
    
    for zoom in zooms:
        await process_zoom_level(
            root=root,
            output_root=output_root,
            zoom=zoom,
            gdal_bin=gdal_bin,
            resume=args.resume,
            skip_verify=args.skip_verify,
            workers=args.workers,
            stats=stats
        )
        
        # Build mosaic if requested
        if args.build_mosaic:
            build_mosaic(zoom, output_root, gdal_bin)
    
    # Final statistics
    duration = (datetime.now() - start_time).total_seconds()
    
    print("\n" + "="*50)
    print("  Conversion Complete")
    print("="*50)
    print(f"Total scanned: {stats.scanned}")
    print(f"Converted: {stats.converted}")
    print(f"Skipped: {stats.skipped}")
    print(f"Failed: {stats.failed}")
    print(f"Duration: {duration:.1f}s")
    print("="*50)
    
    # Save report
    if args.report or stats.failed > 0:
        report = {
            'root': str(root),
            'output': str(output_root),
            'scanned': stats.scanned,
            'converted': stats.converted,
            'skipped': stats.skipped,
            'failed': stats.failed,
            'failures': stats.failures[:100],  # Limit to first 100
            'duration_seconds': duration,
            'timestamp': datetime.now().isoformat()
        }
        
        report_file = Path(args.report) if args.report else output_root / 'conversion-report.json'
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\nReport saved: {report_file}")
        
        if stats.failures:
            print(f"\nFirst 10 failures:")
            for failure in stats.failures[:10]:
                print(f"  - {failure}")


if __name__ == '__main__':
    asyncio.run(main())
