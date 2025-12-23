# Autoware Lanelet2 Map Converter

A comprehensive toolkit for converting and fixing Lanelet2 maps for Autoware Universe. This tool converts local Cartesian coordinates to WGS84 latitude/longitude coordinates, making maps compatible with Autoware's map loader.

## Features

- **Automatic Conversion**: Converts local_x/local_y coordinates to lat/lon
- **GUI Interface**: User-friendly graphical interface for easy operation
- **Command-Line Tool**: Scriptable CLI for batch processing
- **Safe Operations**: Automatic backup before modifying original files
- **Multiple Formats**: Supports both interactive and non-interactive modes

## Problem It Solves

Autoware requires Lanelet2 maps with latitude/longitude coordinates. However, many map-making tools only output local Cartesian coordinates (local_x, local_y), causing this error:

```
ERROR: Longitude 0d more than 60d from center of UTM zone XX
```

This tool automatically converts those coordinates using the map origin information from `map_projector_info.yaml`.

## Requirements

- Python 3.8+
- pyproj
- pyyaml
- PyQt5 (for GUI version only)

## Installation

### Quick Install

```bash
git clone https://github.com/yourusername/autoware-map-converter.git
cd autoware-map-converter
pip install -r requirements.txt
```

### Manual Install

```bash
pip install pyproj pyyaml PyQt5
```

## Usage

### GUI Version (Recommended for Beginners)

```bash
./run_gui.sh
```

Or:

```bash
python3 map_converter_gui.py
```

### Command-Line Version

#### Basic Usage

```bash
python3 convert_map.py <path_to_map_directory>
```

#### Example

```bash
python3 convert_map.py /path/to/autoware_map/main
```

The map directory should contain:
- `lanelet2_map.osm` - The map file to convert
- `map_projector_info.yaml` - Contains map origin coordinates

#### What It Does

1. Reads the map origin (latitude, longitude) from `map_projector_info.yaml`
2. Calculates the appropriate UTM zone
3. Converts local coordinates to UTM, then to WGS84 lat/lon
4. Saves the converted map to `lanelet2_map_fixed.osm`
5. Optionally backs up and replaces the original file

## Project Structure

```
autoware-map-converter/
├── README.md                      # This file
├── README_CN.md                   # Chinese documentation
├── LICENSE                        # License file
├── requirements.txt               # Python dependencies
├── convert_map.py                 # CLI conversion tool
├── fix_lanelet2_map.py           # Fixed-parameter version
├── map_converter_gui.py          # GUI application
├── run_gui.sh                    # GUI launcher script
├── docs/                         # Documentation
│   ├── MAP_CONVERSION_GUIDE.md   # Detailed guide
│   └── GUI_USAGE_GUIDE.md        # GUI manual
└── examples/                     # Example files
    └── batch_convert.sh          # Batch conversion script
```

## How It Works

### Coordinate Transformation Process

```
Local Cartesian (meters) → UTM Projection → WGS84 (lat/lon)
```

1. **Read map origin** from `map_projector_info.yaml`
2. **Calculate UTM zone**: `zone = int((longitude + 180) / 6) + 1`
3. **Convert origin to UTM**: Get absolute UTM coordinates of origin
4. **For each node**:
   - Add local offsets to origin UTM coordinates
   - Convert UTM to WGS84 latitude/longitude
   - Update node attributes in OSM file

### Example

If your map origin is at:
- Latitude: 26.748°N
- Longitude: 106.668°E
- A node at local_x=100m, local_y=200m

The tool will:
1. Calculate UTM Zone 48N
2. Convert origin to UTM: (X=241234.56, Y=2960123.45)
3. Add offsets: (X=241334.56, Y=2960323.45)
4. Convert to lat/lon: (26.74980°N, 106.66912°E)

## Verification

After conversion, verify the map loads correctly in Autoware:

```bash
# Should see this message:
[map.lanelet2_map_loader]: Succeeded to load lanelet2_map. Map is published.
```

## Troubleshooting

### No nodes converted?

Check if your map already has lat/lon values:

```bash
head -n 10 lanelet2_map.osm | grep "<node"
```

If you see `lat="XX.XX"` and `lon="YY.YY"`, conversion is not needed.

### Missing dependencies?

```bash
pip install pyproj pyyaml PyQt5
```

### Autoware still shows errors?

1. Ensure the converted file was properly renamed to `lanelet2_map.osm`
2. Restart Autoware after replacing the map file
3. Verify `map_projector_info.yaml` contains correct origin coordinates
4. Check file permissions

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built for [Autoware Universe](https://github.com/autowarefoundation/autoware.universe)
- Uses [pyproj](https://github.com/pyproj4/pyproj) for coordinate transformations
- Compatible with Lanelet2 OSM format

## Support

- Issues: [GitHub Issues](https://github.com/yourusername/autoware-map-converter/issues)
- Documentation: See `docs/` directory
- Examples: See `examples/` directory

## Reference Coordinates (China)

For verification purposes:

| City     | Latitude Range | Longitude Range | UTM Zone |
|----------|----------------|-----------------|----------|
| Guiyang  | 26.5° - 27.0°N | 106.5° - 107.0°E | 48N     |
| Shanghai | 31.0° - 31.5°N | 121.0° - 122.0°E | 51N     |
| Beijing  | 39.5° - 40.5°N | 116.0° - 117.0°E | 50N     |
| Shenzhen | 22.0° - 23.0°N | 113.5° - 114.5°E | 49N     |

---

**Version**: 1.0.0
**Last Updated**: 2024-12-23
**Maintainer**: Your Name <your.email@example.com>
