#!/bin/bash
# Example: Batch conversion of multiple maps

# This script demonstrates how to convert multiple maps in batch

# Array of map directories to convert
MAP_DIRS=(
    "/path/to/map1"
    "/path/to/map2"
    "/path/to/map3"
)

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
# Get the parent directory (project root)
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=========================================="
echo "  Batch Map Conversion"
echo "=========================================="
echo ""

# Counter for statistics
total=0
success=0
failed=0

# Loop through each map directory
for map_dir in "${MAP_DIRS[@]}"; do
    echo "----------------------------------------"
    echo "Processing: $map_dir"
    echo "----------------------------------------"

    total=$((total + 1))

    # Check if directory exists
    if [ ! -d "$map_dir" ]; then
        echo "ERROR: Directory does not exist: $map_dir"
        failed=$((failed + 1))
        continue
    fi

    # Run conversion
    if python3 "$PROJECT_ROOT/convert_map.py" "$map_dir"; then
        echo "✓ Successfully converted: $map_dir"
        success=$((success + 1))
    else
        echo "✗ Failed to convert: $map_dir"
        failed=$((failed + 1))
    fi

    echo ""
done

# Print summary
echo "=========================================="
echo "  Conversion Summary"
echo "=========================================="
echo "Total maps:      $total"
echo "Successful:      $success"
echo "Failed:          $failed"
echo "=========================================="
