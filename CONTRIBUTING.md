# Contributing to Autoware Map Converter

First off, thank you for considering contributing to Autoware Map Converter! It's people like you that make this tool better for everyone.

## Code of Conduct

This project and everyone participating in it is governed by respect and professionalism. By participating, you are expected to uphold this standard.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When you create a bug report, include as many details as possible:

- **Use a clear and descriptive title**
- **Describe the exact steps to reproduce the problem**
- **Provide specific examples** (map files, commands, error messages)
- **Describe the behavior you observed** and what you expected
- **Include your environment details**:
  - OS and version
  - Python version
  - Library versions (pyproj, pyyaml, PyQt5)
  - Autoware version (if applicable)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion:

- **Use a clear and descriptive title**
- **Provide a detailed description** of the suggested enhancement
- **Explain why this enhancement would be useful**
- **List some examples** of how it would be used

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes**:
   - Follow the existing code style
   - Add comments for complex logic
   - Update documentation if needed
3. **Test your changes**:
   - Test with different map files
   - Verify both CLI and GUI still work
   - Check for any errors or warnings
4. **Commit your changes**:
   - Use clear commit messages
   - Reference related issues
5. **Push to your fork** and submit a pull request

## Development Setup

### Prerequisites

```bash
# Clone your fork
git clone https://github.com/yourusername/autoware-map-converter.git
cd autoware-map-converter

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install pytest black flake8
```

### Running Tests

```bash
# Run tests (if available)
pytest

# Check code style
flake8 *.py

# Format code
black *.py
```

### Testing Your Changes

Always test your changes with real map files before submitting:

```bash
# Test CLI version
python3 convert_map.py /path/to/test/map

# Test GUI version
python3 map_converter_gui.py
```

## Style Guidelines

### Python Code Style

- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings to functions
- Keep functions focused and small
- Use type hints where appropriate

Example:

```python
def convert_coordinates(lat: float, lon: float, zone: int) -> tuple[float, float]:
    """
    Convert latitude/longitude to UTM coordinates.

    Args:
        lat: Latitude in degrees
        lon: Longitude in degrees
        zone: UTM zone number

    Returns:
        tuple: (utm_x, utm_y) in meters
    """
    # Implementation here
    pass
```

### Commit Messages

- Use the present tense ("Add feature" not "Added feature")
- Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit the first line to 72 characters
- Reference issues and pull requests liberally

Good examples:
```
Add support for custom UTM zones
Fix coordinate conversion for southern hemisphere
Update README with installation instructions
```

### Documentation

- Update README.md if you change functionality
- Update docs/ if you add new features
- Add comments for complex code
- Include examples for new features

## Project Structure

Understanding the project structure helps with contributions:

```
autoware-map-converter/
├── convert_map.py           # Main CLI tool
├── fix_lanelet2_map.py     # Alternative version
├── map_converter_gui.py    # GUI application
├── run_gui.sh              # GUI launcher
├── install.sh              # Installation script
├── requirements.txt        # Dependencies
├── README.md               # Main documentation
├── README_CN.md            # Chinese documentation
├── CONTRIBUTING.md         # This file
├── LICENSE                 # MIT License
├── docs/                   # Detailed documentation
│   ├── MAP_CONVERSION_GUIDE.md
│   └── GUI_USAGE_GUIDE.md
└── examples/               # Example scripts
    ├── batch_convert.sh
    └── map_projector_info_example.yaml
```

## Feature Requests

We love feature requests! Here are some areas where contributions would be especially valuable:

- **Support for more coordinate systems**
- **Batch processing improvements**
- **Better error handling and validation**
- **Unit tests**
- **Performance optimizations**
- **Additional GUI features**
- **Documentation translations**

## Questions?

Feel free to open an issue with your question, or reach out to the maintainers.

## Recognition

Contributors will be recognized in:
- The project README
- Release notes
- Commit history

Thank you for contributing! 🎉
