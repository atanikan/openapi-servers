from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional, Literal, Dict, Any
import pytz
from dateutil import parser as dateutil_parser

app = FastAPI(
    title="ALCF Tool Server",
    version="1.0.0",
    description="Centralized tool server for ALCF users providing time utilities, unit conversions, resource calculations, and scientific constants.",
)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------
# Pydantic Models
# -------------------------------

class TimeFormatInput(BaseModel):
    format: str = Field(
        "%Y-%m-%d %H:%M:%S", 
        description="Python strftime format string"
    )
    timezone: str = Field(
        "UTC", 
        description="IANA timezone name (e.g., UTC, America/Chicago)"
    )


class TimeConversionInput(BaseModel):
    timestamp: str = Field(
        ..., 
        description="ISO 8601 formatted time string"
    )
    from_tz: str = Field(
        ..., 
        description="Source timezone (IANA format)"
    )
    to_tz: str = Field(
        ..., 
        description="Target timezone (IANA format)"
    )


class DurationInput(BaseModel):
    start: str = Field(..., description="Start timestamp (ISO 8601)")
    end: str = Field(..., description="End timestamp (ISO 8601)")
    units: Literal["seconds", "minutes", "hours", "days"] = Field(
        "hours", 
        description="Unit for duration calculation"
    )


class UnitConversionInput(BaseModel):
    value: float = Field(..., description="Value to convert")
    from_unit: str = Field(..., description="Source unit (e.g., 'GB', 'TB', 'GiB', 'TiB')")
    to_unit: str = Field(..., description="Target unit")
    category: Literal["storage", "memory", "time", "energy", "frequency"] = Field(
        ..., 
        description="Unit category"
    )


class ResourceEstimationInput(BaseModel):
    nodes: int = Field(..., ge=1, description="Number of compute nodes")
    cores_per_node: int = Field(
        ..., 
        ge=1, 
        description="Cores per node (e.g., 64 for Polaris)"
    )
    walltime_hours: float = Field(
        ..., 
        ge=0, 
        description="Expected walltime in hours"
    )
    node_type: Optional[str] = Field(
        None, 
        description="Node type (e.g., 'polaris', 'aurora')"
    )


class ScientificConstantRequest(BaseModel):
    constant_name: str = Field(
        ..., 
        description="Name of the scientific constant (e.g., 'speed_of_light', 'planck')"
    )


# -------------------------------
# Time Utilities
# -------------------------------

@app.get("/time/current_utc", summary="Get current UTC time")
def get_current_utc():
    """Returns the current time in UTC (ISO 8601 format)."""
    return {
        "utc_time": datetime.now(timezone.utc).isoformat(),
        "timestamp": datetime.now(timezone.utc).timestamp()
    }


@app.get("/time/current_chicago", summary="Get current Chicago time")
def get_current_chicago():
    """Returns the current time in America/Chicago timezone (ALCF local time)."""
    chicago_tz = pytz.timezone("America/Chicago")
    chicago_time = datetime.now(chicago_tz)
    return {
        "chicago_time": chicago_time.isoformat(),
        "timezone": "America/Chicago",
        "timezone_abbreviation": chicago_time.strftime("%Z")
    }


@app.post("/time/format", summary="Format current time")
def format_time(data: TimeFormatInput):
    """Format the current time in a specific timezone and format."""
    try:
        tz = pytz.timezone(data.timezone)
        now = datetime.now(tz)
        return {
            "formatted_time": now.strftime(data.format),
            "timezone": data.timezone,
            "iso_format": now.isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error formatting time: {str(e)}")


@app.post("/time/convert", summary="Convert time between timezones")
def convert_time(data: TimeConversionInput):
    """Convert a timestamp from one timezone to another."""
    try:
        from_zone = pytz.timezone(data.from_tz)
        to_zone = pytz.timezone(data.to_tz)
        
        dt = dateutil_parser.parse(data.timestamp)
        if dt.tzinfo is None:
            dt = from_zone.localize(dt)
        else:
            dt = dt.astimezone(from_zone)
        
        converted = dt.astimezone(to_zone)
        return {
            "converted_time": converted.isoformat(),
            "from_timezone": data.from_tz,
            "to_timezone": data.to_tz
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Conversion error: {str(e)}")


@app.post("/time/duration", summary="Calculate duration between timestamps")
def calculate_duration(data: DurationInput):
    """Calculate the duration between two timestamps."""
    try:
        start_dt = dateutil_parser.parse(data.start)
        end_dt = dateutil_parser.parse(data.end)
        delta = end_dt - start_dt
        
        seconds = delta.total_seconds()
        conversions = {
            "seconds": seconds,
            "minutes": seconds / 60,
            "hours": seconds / 3600,
            "days": seconds / 86400
        }
        
        return {
            "duration": conversions[data.units],
            "unit": data.units,
            "all_units": conversions
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Duration calculation error: {str(e)}")


# -------------------------------
# Unit Conversion
# -------------------------------

CONVERSION_FACTORS = {
    "storage": {
        "B": 1,
        "KB": 1000,
        "MB": 1000**2,
        "GB": 1000**3,
        "TB": 1000**4,
        "PB": 1000**5,
        "KiB": 1024,
        "MiB": 1024**2,
        "GiB": 1024**3,
        "TiB": 1024**4,
        "PiB": 1024**5,
    },
    "memory": {
        "B": 1,
        "KB": 1000,
        "MB": 1000**2,
        "GB": 1000**3,
        "TB": 1000**4,
        "KiB": 1024,
        "MiB": 1024**2,
        "GiB": 1024**3,
        "TiB": 1024**4,
    },
    "time": {
        "ns": 1e-9,
        "us": 1e-6,
        "ms": 1e-3,
        "s": 1,
        "min": 60,
        "h": 3600,
        "day": 86400,
    },
    "frequency": {
        "Hz": 1,
        "KHz": 1e3,
        "MHz": 1e6,
        "GHz": 1e9,
        "THz": 1e12,
    },
    "energy": {
        "J": 1,
        "kJ": 1e3,
        "MJ": 1e6,
        "eV": 1.602176634e-19,
        "keV": 1.602176634e-16,
        "MeV": 1.602176634e-13,
    }
}


@app.post("/convert/units", summary="Convert between units")
def convert_units(data: UnitConversionInput):
    """Convert values between different units (storage, memory, time, frequency, energy)."""
    try:
        if data.category not in CONVERSION_FACTORS:
            raise ValueError(f"Unknown category: {data.category}")
        
        factors = CONVERSION_FACTORS[data.category]
        
        if data.from_unit not in factors:
            raise ValueError(f"Unknown source unit: {data.from_unit}")
        if data.to_unit not in factors:
            raise ValueError(f"Unknown target unit: {data.to_unit}")
        
        # Convert to base unit, then to target unit
        base_value = data.value * factors[data.from_unit]
        result = base_value / factors[data.to_unit]
        
        return {
            "original_value": data.value,
            "original_unit": data.from_unit,
            "converted_value": result,
            "converted_unit": data.to_unit,
            "category": data.category
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Conversion error: {str(e)}")


@app.get("/convert/available_units", summary="List available unit conversions")
def list_available_units():
    """List all available units for conversion by category."""
    return {
        category: list(units.keys()) 
        for category, units in CONVERSION_FACTORS.items()
    }


# -------------------------------
# Resource Estimation
# -------------------------------

NODE_SPECS = {
    "polaris": {
        "cores_per_node": 64,
        "memory_per_node_gb": 512,
        "gpus_per_node": 4,
        "description": "Polaris compute node (AMD EPYC + NVIDIA A100)"
    },
    "aurora": {
        "cores_per_node": 104,
        "memory_per_node_gb": 512,
        "gpus_per_node": 6,
        "description": "Aurora compute node (Intel Xeon + Intel GPU)"
    }
}


@app.post("/compute/estimate_resources", summary="Estimate compute resources")
def estimate_resources(data: ResourceEstimationInput):
    """
    Estimate total compute resources for a job.
    Provides core-hours, node-hours, and other useful metrics.
    """
    total_cores = data.nodes * data.cores_per_node
    core_hours = total_cores * data.walltime_hours
    node_hours = data.nodes * data.walltime_hours
    
    result = {
        "nodes": data.nodes,
        "cores_per_node": data.cores_per_node,
        "total_cores": total_cores,
        "walltime_hours": data.walltime_hours,
        "node_hours": node_hours,
        "core_hours": core_hours,
    }
    
    if data.node_type and data.node_type.lower() in NODE_SPECS:
        spec = NODE_SPECS[data.node_type.lower()]
        result["node_type"] = data.node_type
        result["node_specs"] = spec
        result["total_memory_gb"] = data.nodes * spec["memory_per_node_gb"]
        if "gpus_per_node" in spec:
            result["total_gpus"] = data.nodes * spec["gpus_per_node"]
            result["gpu_hours"] = result["total_gpus"] * data.walltime_hours
    
    return result


@app.get("/compute/node_types", summary="List available node types")
def list_node_types():
    """List available ALCF node types and their specifications."""
    return NODE_SPECS


# -------------------------------
# Scientific Constants
# -------------------------------

SCIENTIFIC_CONSTANTS = {
    "speed_of_light": {
        "value": 299792458,
        "unit": "m/s",
        "description": "Speed of light in vacuum",
        "symbol": "c"
    },
    "planck": {
        "value": 6.62607015e-34,
        "unit": "J⋅s",
        "description": "Planck constant",
        "symbol": "h"
    },
    "boltzmann": {
        "value": 1.380649e-23,
        "unit": "J/K",
        "description": "Boltzmann constant",
        "symbol": "k_B"
    },
    "avogadro": {
        "value": 6.02214076e23,
        "unit": "1/mol",
        "description": "Avogadro constant",
        "symbol": "N_A"
    },
    "gravitational": {
        "value": 6.67430e-11,
        "unit": "m³/(kg⋅s²)",
        "description": "Gravitational constant",
        "symbol": "G"
    },
    "electron_mass": {
        "value": 9.1093837015e-31,
        "unit": "kg",
        "description": "Electron mass",
        "symbol": "m_e"
    },
    "proton_mass": {
        "value": 1.67262192369e-27,
        "unit": "kg",
        "description": "Proton mass",
        "symbol": "m_p"
    },
    "elementary_charge": {
        "value": 1.602176634e-19,
        "unit": "C",
        "description": "Elementary charge",
        "symbol": "e"
    }
}


@app.post("/constants/get", summary="Get scientific constant")
def get_constant(data: ScientificConstantRequest):
    """Retrieve a scientific constant by name."""
    if data.constant_name not in SCIENTIFIC_CONSTANTS:
        raise HTTPException(
            status_code=404, 
            detail=f"Constant '{data.constant_name}' not found. Use /constants/list to see available constants."
        )
    return SCIENTIFIC_CONSTANTS[data.constant_name]


@app.get("/constants/list", summary="List all scientific constants")
def list_constants():
    """List all available scientific constants."""
    return SCIENTIFIC_CONSTANTS


# -------------------------------
# Health Check
# -------------------------------

@app.get("/", summary="Health check")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "ALCF Tool Server",
        "version": "1.0.0",
        "endpoints": {
            "time": ["/time/current_utc", "/time/current_chicago", "/time/format", "/time/convert", "/time/duration"],
            "conversion": ["/convert/units", "/convert/available_units"],
            "compute": ["/compute/estimate_resources", "/compute/node_types"],
            "constants": ["/constants/get", "/constants/list"]
        }
    }

