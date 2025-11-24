# Example Usage

This directory contains example usage patterns for the Tile to GeoTIFF Converter.

## Basic Examples

### 1. Single Zoom Level

```bash
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 \
  --workers 8
```

### 2. Multiple Zoom Levels

```bash
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 18 19 \
  --workers 16 \
  --skip-verify
```

### 3. With Mosaic Generation

```bash
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 \
  --build-mosaic \
  --workers 8
```

## Production Examples

### Large Dataset Processing

```bash
# 640K+ tiles across multiple zoom levels
python convert-tiles-to-geotiff.py \
  --root /production/tiles \
  --zooms 17 18 19 \
  --workers 16 \
  --resume \
  --skip-verify \
  --build-mosaic \
  --report production-report.json
```

### GeoServer Deployment

```bash
# Create mosaics for GeoServer ImageMosaic store
python convert-tiles-to-geotiff.py \
  --root /geoserver/data/tiles \
  --output /geoserver/data/geotiff \
  --zooms 12 13 14 15 16 17 18 19 \
  --build-mosaic \
  --workers 8 \
  --report geoserver-conversion.json
```

### Resume Interrupted Job

```bash
# Continue from where it stopped
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 18 19 \
  --resume \
  --workers 16
```

## Advanced Examples

### Custom GDAL Installation

```bash
# Using OSGeo4W GDAL
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 \
  --gdal-bin "C:\OSGeo4W64\bin" \
  --workers 8
```

### Separate Input/Output

```bash
# Input from network share, output to local SSD
python convert-tiles-to-geotiff.py \
  --root "\\network\tiles" \
  --output "D:\local\geotiff" \
  --zooms 17 18 \
  --workers 12
```

### Quality Control Mode

```bash
# Maximum verification, slower but safest
python convert-tiles-to-geotiff.py \
  --root /critical-data/tiles \
  --zooms 17 \
  --workers 4 \
  --report quality-control.json
# Note: --skip-verify is NOT used here
```

## Performance Tuning

### Maximum Speed

```bash
# Fastest possible conversion
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 \
  --workers 32 \
  --skip-verify \
  --resume
```

### Balanced Performance

```bash
# Good balance of speed and safety
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 18 19 \
  --workers 16 \
  --resume
# Verification enabled for safety
```

### Resource Constrained

```bash
# For systems with limited CPU/memory
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 \
  --workers 2 \
  --skip-verify
```

## Batch Processing

### Process Multiple Datasets

```bash
#!/bin/bash
# process-all-datasets.sh

DATASETS=("2021-12-21" "2022-01-15" "2022-06-30")

for dataset in "${DATASETS[@]}"; do
  echo "Processing $dataset..."
  python convert-tiles-to-geotiff.py \
    --root "/data/$dataset/tiles" \
    --output "/data/$dataset/geotiff" \
    --zooms 17 18 19 \
    --workers 16 \
    --resume \
    --build-mosaic \
    --report "/reports/$dataset-report.json"
done
```

### Sequential Zoom Processing

```bash
#!/bin/bash
# process-by-zoom.sh

for zoom in 17 18 19; do
  echo "Processing zoom $zoom..."
  python convert-tiles-to-geotiff.py \
    --root /data/tiles \
    --zooms $zoom \
    --workers 16 \
    --resume \
    --skip-verify \
    --build-mosaic
done
```

## Monitoring and Reporting

### With Progress Tracking

```bash
# Output redirected to log file
python convert-tiles-to-geotiff.py \
  --root /data/tiles \
  --zooms 17 18 19 \
  --workers 16 \
  --report conversion-report.json \
  2>&1 | tee conversion.log
```

### Check Report

```bash
# View conversion report
cat conversion-report.json | python -m json.tool

# or with jq
jq '.' conversion-report.json
```

## Platform-Specific

### Windows PowerShell

```powershell
python convert-tiles-to-geotiff.py `
  --root "D:\Tiles" `
  --output "D:\GeoTIFF" `
  --zooms 17 18 19 `
  --workers 16 `
  --build-mosaic `
  --resume
```

### Linux/macOS

```bash
python3 convert-tiles-to-geotiff.py \
  --root /mnt/data/tiles \
  --output /mnt/data/geotiff \
  --zooms 17 18 19 \
  --workers $(nproc) \
  --build-mosaic \
  --resume
```

## Error Handling

### Graceful Failure Handling

```bash
# Retry on failure
MAX_RETRIES=3
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
  python convert-tiles-to-geotiff.py \
    --root /data/tiles \
    --zooms 17 \
    --workers 16 \
    --resume \
    --report attempt-$RETRY_COUNT.json
  
  if [ $? -eq 0 ]; then
    echo "Success!"
    break
  fi
  
  RETRY_COUNT=$((RETRY_COUNT + 1))
  echo "Attempt $RETRY_COUNT failed, retrying..."
  sleep 60
done
```

---

Check [README.md](../README.md) for more information!
