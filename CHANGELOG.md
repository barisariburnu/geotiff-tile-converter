# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2025-11-26

### Added
- Cross-platform support for Windows, Linux, and macOS
- Automatic GDAL binary detection from common installation paths
- `get_gdal_executable()` function for platform-agnostic GDAL tool discovery
- Auto-detection of GDAL from standard locations (/usr/bin, /usr/local/bin, C:\Program Files\GDAL, etc.)
- Support for macOS ARM (Apple Silicon) GDAL installations
- Development dependencies file (requirements-dev.txt)

### Changed
- Repository renamed from `tile-to-geotiff-converter` to `geotiff-tile-converter`
- Removed hardcoded Windows-specific `.exe` extensions from GDAL tool paths
- `--gdal-bin` argument now optional with intelligent auto-detection
- Improved error messages for GDAL installation issues
- LICENSE copyright updated to Baris Ariburnu

### Fixed
- GDAL binary detection now works on Unix-like systems (Linux, macOS)
- Path handling made platform-independent

## [1.0.0] - 2025-11-24

### Added
- Initial release of GeoTIFF Tile Converter
- Asynchronous parallel processing using Python asyncio and ProcessPoolExecutor
- Web Mercator (EPSG:3857) automatic georeferencing from z/x/y coordinates
- Mosaic generation creating single consolidated GeoTIFF per zoom level
- Resume capability to skip already converted tiles
- Real-time progress tracking with statistics
- LZW compression for output files
- Tiled GeoTIFF format for efficient access
- 300 DPI metadata embedding
- File size verification option
- Configurable parallel workers (1-64)
- JSON report generation
- Support for zoom levels 1-20
- Command-line interface with argparse
- Comprehensive error handling and reporting

### Documentation
- README.md with feature overview and usage examples
- LICENSE (MIT)
- CONTRIBUTING.md with development guidelines
- CHANGELOG.md for version tracking
- Example usage patterns
- Performance benchmarks

### Performance
- Processes ~35-58 tiles/second (depending on configuration)
- Tested with datasets up to 641,336 tiles
- Optimized for SSD storage
- Multi-core CPU utilization

## [Unreleased]

### Planned
- Cloud Optimized GeoTIFF (COG) output option
- Multiple projection support (EPSG:4326, 2154, etc.)
- GUI interface using tkinter or PyQt
- Docker containerization
- Configuration file support (YAML/JSON)
- Batch processing multiple datasets
- Tile validation before conversion
- Advanced verification with GDAL info parsing
- Progress bar using tqdm
- Logging to file option
- Email notifications for long-running jobs
- Python package distribution on PyPI

---

## Version History

### Version Format

`MAJOR.MINOR.PATCH`

- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality (backwards-compatible)
- **PATCH**: Bug fixes (backwards-compatible)

### Release Types

- **Added**: New features
- **Changed**: Changes in existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security improvements
