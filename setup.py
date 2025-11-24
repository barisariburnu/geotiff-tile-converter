"""
Tile to GeoTIFF Converter
High-performance asynchronous converter for Web Mercator tiles to GeoTIFF
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="tile-to-geotiff-converter",
    version="1.0.0",
    author="Baris Ariburnu",
    author_email="barisariburnu@gmail.com",
    description="Async converter for Web Mercator tiles to georeferenced GeoTIFF",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/barisariburnu/tile-to-geotiff-converter",
    project_urls={
        "Bug Tracker": "https://github.com/barisariburnu/tile-to-geotiff-converter/issues",
        "Documentation": "https://github.com/barisariburnu/tile-to-geotiff-converter#readme",
        "Source Code": "https://github.com/barisariburnu/tile-to-geotiff-converter",
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: GIS",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
        "Environment :: Console",
    ],
    keywords="gis geotiff gdal tiles web-mercator georeferencing async raster",
    python_requires=">=3.8",
    py_modules=["convert-tiles-to-geotiff"],
    entry_points={
        "console_scripts": [
            "tile-to-geotiff=convert-tiles-to-geotiff:main",
        ],
    },
    install_requires=[
        # No Python package dependencies
        # GDAL CLI tools must be installed separately
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    platforms=["any"],
)
