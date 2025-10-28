#!/usr/bin/env python3
"""
Example usage script for ALCF Tool Server
Demonstrates how to interact with the API programmatically
"""

import requests
import json
from datetime import datetime

# Base URL - adjust if running on a different host/port
BASE_URL = "http://localhost:8000"


def print_section(title):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def print_response(response):
    """Pretty print JSON response"""
    if response.status_code == 200:
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error {response.status_code}: {response.text}")


def test_time_utilities():
    """Test time-related endpoints"""
    print_section("Time Utilities")
    
    # Get current UTC time
    print("1. Current UTC Time:")
    response = requests.get(f"{BASE_URL}/time/current_utc")
    print_response(response)
    
    # Get current Chicago time (ALCF local)
    print("\n2. Current Chicago Time:")
    response = requests.get(f"{BASE_URL}/time/current_chicago")
    print_response(response)
    
    # Format time
    print("\n3. Format Time:")
    response = requests.post(
        f"{BASE_URL}/time/format",
        json={
            "format": "%Y-%m-%d %H:%M:%S %Z",
            "timezone": "America/Chicago"
        }
    )
    print_response(response)
    
    # Calculate duration
    print("\n4. Calculate Duration:")
    response = requests.post(
        f"{BASE_URL}/time/duration",
        json={
            "start": "2024-01-01T10:00:00Z",
            "end": "2024-01-01T14:30:00Z",
            "units": "hours"
        }
    )
    print_response(response)


def test_unit_conversions():
    """Test unit conversion endpoints"""
    print_section("Unit Conversions")
    
    # Storage conversion (binary to decimal)
    print("1. Storage: 100 GiB to GB:")
    response = requests.post(
        f"{BASE_URL}/convert/units",
        json={
            "value": 100,
            "from_unit": "GiB",
            "to_unit": "GB",
            "category": "storage"
        }
    )
    print_response(response)
    
    # Time conversion
    print("\n2. Time: 3600 seconds to hours:")
    response = requests.post(
        f"{BASE_URL}/convert/units",
        json={
            "value": 3600,
            "from_unit": "s",
            "to_unit": "h",
            "category": "time"
        }
    )
    print_response(response)
    
    # Frequency conversion
    print("\n3. Frequency: 2.5 GHz to MHz:")
    response = requests.post(
        f"{BASE_URL}/convert/units",
        json={
            "value": 2.5,
            "from_unit": "GHz",
            "to_unit": "MHz",
            "category": "frequency"
        }
    )
    print_response(response)
    
    # List available units
    print("\n4. Available Units:")
    response = requests.get(f"{BASE_URL}/convert/available_units")
    print_response(response)


def test_resource_estimation():
    """Test compute resource estimation"""
    print_section("Resource Estimation")
    
    # Estimate for Polaris job
    print("1. Polaris Job (10 nodes, 2.5 hours):")
    response = requests.post(
        f"{BASE_URL}/compute/estimate_resources",
        json={
            "nodes": 10,
            "cores_per_node": 64,
            "walltime_hours": 2.5,
            "node_type": "polaris"
        }
    )
    print_response(response)
    
    # Custom job estimation
    print("\n2. Custom Job (50 nodes, 128 cores, 6 hours):")
    response = requests.post(
        f"{BASE_URL}/compute/estimate_resources",
        json={
            "nodes": 50,
            "cores_per_node": 128,
            "walltime_hours": 6.0
        }
    )
    print_response(response)
    
    # List node types
    print("\n3. Available Node Types:")
    response = requests.get(f"{BASE_URL}/compute/node_types")
    print_response(response)


def test_scientific_constants():
    """Test scientific constants endpoints"""
    print_section("Scientific Constants")
    
    # Get speed of light
    print("1. Speed of Light:")
    response = requests.post(
        f"{BASE_URL}/constants/get",
        json={"constant_name": "speed_of_light"}
    )
    print_response(response)
    
    # Get Planck constant
    print("\n2. Planck Constant:")
    response = requests.post(
        f"{BASE_URL}/constants/get",
        json={"constant_name": "planck"}
    )
    print_response(response)
    
    # List all constants
    print("\n3. All Available Constants:")
    response = requests.get(f"{BASE_URL}/constants/list")
    print_response(response)


def test_health_check():
    """Test health check endpoint"""
    print_section("Health Check")
    response = requests.get(f"{BASE_URL}/")
    print_response(response)


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  ALCF Tool Server - Example Usage")
    print("  Make sure the server is running on http://localhost:8000")
    print("="*60)
    
    try:
        # Test health check first
        test_health_check()
        
        # Run all test suites
        test_time_utilities()
        test_unit_conversions()
        test_resource_estimation()
        test_scientific_constants()
        
        print("\n" + "="*60)
        print("  All tests completed!")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the server.")
        print("Make sure the ALCF Tool Server is running:")
        print("  cd servers/alcf")
        print("  uvicorn main:app --reload")
        print()
    except Exception as e:
        print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()

