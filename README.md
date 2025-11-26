# GeoTIFF Tile Converter

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GDAL](https://img.shields.io/badge/GDAL-3.0%2B-orange.svg)](https://gdal.org/)
[![CI](https://github.com/barisariburnu/geotiff-tile-converter/workflows/Python%20Lint%20and%20Test/badge.svg)](https://github.com/barisariburnu/geotiff-tile-converter/actions)

High-performance asynchronous converter for Web Mercator tile images (JPG) to georeferenced GeoTIFF format with EPSG:3857 projection.

## ✨ Features

- **🚀 Async Processing**: Parallel tile conversion using Python asyncio and ProcessPoolExecutor
- **🗺️ Web Mercator Support**: Automatic EPSG:3857 georeferencing from z/x/y tile coordinates
- **📦 Mosaic Generation**: Optional creation of single consolidated GeoTIFF per zoom level
- **💾 Resume Capability**: Skip already converted tiles for interrupted jobs
- **📊 Progress Tracking**: Real-time conversion progress with detailed statistics
- **🎯 Flexible Output**: LZW compression, tiled format, 300 DPI metadata
- **⚡ High Performance**: Process thousands of tiles efficiently with configurable workers

## 📋 Requirements

- Python 3.8 or higher
- GDAL 3.0 or higher with utilities:
  - `gdal_translate`
  - `gdalbuildvrt`
- Windows, Linux, or macOS

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/barisariburnu/geotiff-tile-converter.git
cd geotiff-tile-converter

# Install dependencies (minimal - only uses stdlib + GDAL CLI)
pip install -r requirements.txt
```

### Basic Usage

```bash
# Convert zoom level 17 tiles
python convert-tiles-to-geotiff.py \
  --root /path/to/tiles \
  --zooms 17 \
  --workers 8

# Convert multiple zoom levels with mosaic
python convert-tiles-to-geotiff.py \
  --root /path/to/tiles \
  --zooms 17 18 19 \
  --workers 16 \
  --build-mosaic \
  --skip-verify

# Resume interrupted conversion
python convert-tiles-to-geotiff.py \
  --root /path/to/tiles \
  --zooms 17 18 19 \
  --resume \
  --workers 16
```

## 📖 Usage

### Command Line Arguments

```
usage: convert-tiles-to-geotiff.py [-h] -r ROOT [-o OUTPUT]
                                   [-z ZOOMS [ZOOMS ...]]
                                   [--all-zooms] [--resume]
                                   [--skip-verify] [-w WORKERS]
                                   [--gdal-bin GDAL_BIN]
                                   [--build-mosaic]
                                   [--report REPORT]

required arguments:
  -r, --root ROOT       Root directory containing tile data

optional arguments:
  -h, --help            Show this help message and exit
  -o, --output OUTPUT   Output directory (default: same as root)
  -z, --zooms ZOOMS     Zoom levels to process (e.g., 17 18 19)
  --all-zooms           Process all zoom levels (1-20)
  --resume              Skip existing files (resume mode)
  --skip-verify         Skip file size verification (faster)
  -w, --workers N       Number of parallel workers (default: 8)
  --gdal-bin PATH       GDAL binary directory
  --build-mosaic        Build single TIF mosaic per zoom level
  --report FILE         Save detailed JSON report
```

### Input Structure

Tiles should follow the Web Mercator z/x/y pattern:

```
root/
├── 17/              # Zoom level
│   ├── 76113/       # X coordinate
│   │   ├── 49766.jpg    # Y coordinate
│   │   ├── 49767.jpg
│   │   └── ...
│   └── 76114/
│       └── ...
├── 18/
└── 19/
```

### Output Structure

```
root/
├── 17/
│   ├── 76113/
│   │   ├── 49766.tif    # Individual GeoTIFFs
│   │   └── 49767.tif
│   ├── 17.vrt           # Virtual raster (if --build-mosaic)
│   └── 17.tif           # Consolidated mosaic (if --build-mosaic)
├── 18/
└── 19/
```

## 🎯 Use Cases

### Large Dataset Conversion

```bash
# Convert 640K+ tiles with maximum performance
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 18 19 \
  --workers 16 \
  --skip-verify \
  --resume
```

### GeoServer Preparation

```bash
# Create mosaics for easy GeoServer publishing
python convert-tiles-to-geotiff.py \
  --root /geoserver-data/tiles \
  --zooms 12 13 14 15 16 17 18 19 \
  --build-mosaic \
  --workers 8
```

### Quality-Controlled Conversion

```bash
# Convert with verification (slower but safer)
python convert-tiles-to-geotiff.py \
  --root /critical-data/tiles \
  --zooms 17 \
  --workers 4 \
  --report conversion-report.json
```

## 📊 Performance

### Benchmarks

| Tiles | Workers | Skip Verify | Time | Speed |
|-------|---------|-------------|------|-------|
| 2,601 | 8 | No | ~60s | 43 tiles/s |
| 2,601 | 16 | Yes | ~45s | 58 tiles/s |
| 23,586 | 16 | Yes | ~11min | 36 tiles/s |
| 641,336 | 16 | Yes | ~5 hours | 35 tiles/s |

*Tested on: Windows 11, Intel i7-12700, 32GB RAM, NVMe SSD*

### Optimization Tips

1. **Increase workers**: Match your CPU core count
2. **Use --skip-verify**: 30-40% faster for trusted datasets
3. **Use --resume**: Restart interrupted jobs seamlessly
4. **SSD storage**: Significantly faster than HDD
5. **Local GDAL**: Avoid network-mounted GDAL binaries

## 🔧 Advanced Configuration

### Cross-Platform Usage

The tool automatically detects GDAL installation on all platforms:

**Windows (auto-detected)**:
```bash
# Auto-detects from C:\Program Files\GDAL, C:\OSGeo4W64\bin, etc.
python convert-tiles-to-geotiff.py --root /data/tiles --zooms 17
```

**Linux (auto-detected)**:
```bash
# Auto-detects from /usr/bin, /usr/local/bin
python3 convert-tiles-to-geotiff.py --root /data/tiles --zooms 17
```

**macOS (auto-detected)**:
```bash
# Auto-detects from /usr/local/bin, /opt/homebrew/bin (Apple Silicon)
python3 convert-tiles-to-geotiff.py --root /data/tiles --zooms 17
```

### Custom GDAL Path

```bash
# Specify custom GDAL installation
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 \
  --gdal-bin "/usr/local/bin"
```

### Custom Output Directory

```bash
# Separate input and output locations
python convert-tiles-to-geotiff.py \
  --root /input/tiles \
  --output /output/geotiff \
  --zooms 17 18 19
```

## 🐛 Troubleshooting

### GDAL Not Found

```
ERROR: GDAL not found at: C:\Program Files\GDAL
```

**Solution**: Specify GDAL path explicitly:
```bash
python convert-tiles-to-geotiff.py --gdal-bin "C:\OSGeo4W\bin" ...
```

### Permission Errors

**Solution**: Ensure write permissions on output directory:
```bash
chmod -R 755 /output/directory
```

### Out of Memory

**Solution**: Reduce workers:
```bash
python convert-tiles-to-geotiff.py --workers 4 ...
```

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Clone repository
git clone https://github.com/barisariburnu/geotiff-tile-converter.git
cd geotiff-tile-converter

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **GDAL**: Geospatial Data Abstraction Library
- **Web Mercator**: Tile coordinate system (EPSG:3857)
- Inspired by various tile processing tools in the GIS community

## 📮 Support

- **Issues**: [GitHub Issues](https://github.com/barisariburnu/geotiff-tile-converter/issues)
- **Discussions**: [GitHub Discussions](https://github.com/barisariburnu/geotiff-tile-converter/discussions)

## 🗺️ Roadmap

- [x] ~~Linux/macOS GDAL support (non-.exe)~~ ✅ Completed in v1.1.0
- [x] ~~Auto-detection of GDAL installation~~ ✅ Completed in v1.1.0
- [ ] COG (Cloud Optimized GeoTIFF) output option
- [ ] Multiple projection support (4326, 2154, etc.)
- [ ] GUI interface
- [ ] Docker containerization
- [ ] Batch processing configuration files
- [ ] Progress bar using tqdm
- [ ] Tile validation before conversion

## 📊 Project Status

**Status**: Active Development

**Version**: 1.1.0

**Last Updated**: November 2025

---

Made with ❤️ for the GIS community
