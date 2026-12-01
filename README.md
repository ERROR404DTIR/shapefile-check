# shapefile-check

<p align="center"><img src="assets/banner.svg" alt="shapefile-check animated banner" width="100%"></p>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success)](#)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A read-only preflight for ESRI Shapefile geometry files. It checks the binary header and record framing before a GIS workflow attempts to load the data.

## Features
- Checks the 100-byte file header, version and declared byte length.
- Walks record headers and verifies content boundaries.
- Reports file-level and per-record shape types plus XY bounds.
- Does not modify or extract geometry from the source file.

## Run
Requires Python 3.9+. No packages to install.

```bash
python3 main.py roads.shp
python3 main.py roads.shp --json
python3 main.py --self-test
```

## Scope
The tool validates the .shp geometry container only. It does not parse the companion .shx index or .dbf attribute table, and it does not replace a full GIS validity check.

## Layout
```text
shapefile-check/
├── main.py
├── assets/banner.svg
├── LICENSE
└── .github/workflows/test.yml
```

Contributions should include a self-test for each new validation rule.

More tools and notes: [error404dt.ir](https://error404dt.ir).
