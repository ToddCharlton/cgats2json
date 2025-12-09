#!/usr/bin/env python3
"""
CGATS to JSON Converter
Converts CGATS curve files to JSON format (.cfcurve) for the CloudFlow RIP.
To use: python cgats_to_json.py <input.cgats> [output.json]
Example: python 25_Step.cgats NewCurve.cfcurve
Created by: Todd Charlton for Inovar Packaging
"""

import json
import re
from datetime import datetime
import sys


def parse_cgats_file(filepath):
    """Parse a CGATS file and extract the data."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Find the data format section
    format_match = re.search(r'BEGIN_DATA_FORMAT\s+(.*?)\s+END_DATA_FORMAT', content, re.DOTALL)
    if not format_match:
        raise ValueError("Could not find data format section")
    
    # Parse column headers
    headers = format_match.group(1).split()
    
    # Find the data section
    data_match = re.search(r'BEGIN_DATA\s+(.*?)\s+END_DATA', content, re.DOTALL)
    if not data_match:
        raise ValueError("Could not find data section")
    
    # Parse data rows
    data_lines = [line.strip() for line in data_match.group(1).strip().split('\n') if line.strip()]
    
    rows = []
    for line in data_lines:
        # Split by whitespace, but keep quoted strings together
        parts = re.findall(r'"[^"]*"|\S+', line)
        if len(parts) >= len(headers):
            row = {}
            for i, header in enumerate(headers):
                value = parts[i].strip('"')
                row[header] = value
            rows.append(row)
    
    return headers, rows


def convert_to_json(cgats_filepath, output_filepath=None):
    """Convert CGATS file to JSON format."""
    
    # Parse the CGATS file
    headers, rows = parse_cgats_file(cgats_filepath)
    
    # Define the mapping from CGATS columns to separation names
    column_mapping = {
        'CMYK_C': 'cyan',
        'CMYK_M': 'magenta',
        'CMYK_Y': 'yellow',
        'CMYK_K': 'black'
    }
    
    # Build the JSON structure
    current_time = datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ') if hasattr(datetime, 'UTC') else datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    
    json_data = {
        "document_type": "application/vnd.nixps-curve+json",
        "functions": [],
        "birth": current_time,
        "modification": current_time
    }
    
    # Add default function
    default_function = {
        "name": "Default",
        "direct": True,
        "zeroThreshold": 0.005000,
        "minimumDot": 0.010600,
        "minimumDotSmoothLimit": 0,
        "keep0At0": True,
        "minimumSystem": False,
        "hundredThreshold": 1,
        "maximumDot": 1,
        "maximumDotSmoothLimit": 1,
        "keep100At100": True,
        "maximumSystem": False,
        "description": "",
        "points": [[0, 0], [100, 100]]
    }
    json_data["functions"].append(default_function)
    
    # Process each separation (cyan, magenta, yellow, black)
    for cgats_col, separation_name in column_mapping.items():
        if cgats_col not in headers:
            print(f"Warning: Column {cgats_col} not found in CGATS file")
            continue
        
        points = []
        for row in rows:
            # Get the input value (from SAMPLE_NAME column)
            input_val = float(row['SAMPLE_NAME'])
            # Get the output value (from the specific CMYK column)
            output_val = float(row[cgats_col])
            points.append([input_val, output_val])
        
        # Create function for this separation
        function = {
            "points": points,
            "name": separation_name,
            "separation": separation_name,
            "direct": True,
            "zeroThreshold": 0.005000,
            "minimumDot": 0.010600,
            "minimumDotSmoothLimit": 0,
            "keep0At0": True,
            "minimumSystem": False,
            "hundredThreshold": 1,
            "maximumDot": 1,
            "maximumDotSmoothLimit": 1,
            "keep100At100": True,
            "maximumSystem": False,
            "description": ""
        }
        json_data["functions"].append(function)
    
    # Determine output filepath
    if output_filepath is None:
        output_filepath = cgats_filepath.rsplit('.', 1)[0] + '.json'
    
    # Write JSON file
    with open(output_filepath, 'w') as f:
        json.dump(json_data, f, indent='\t')
    
    return output_filepath


def main():
    """Main entry point for command-line usage."""
    if len(sys.argv) < 2:
        print("Usage: python cgats_to_json.py <input.cgats> [output.json]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        output_path = convert_to_json(input_file, output_file)
        print(f"Successfully converted {input_file} to {output_path}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
