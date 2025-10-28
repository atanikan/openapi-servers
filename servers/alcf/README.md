# 🖥️ ALCF Tool Server

A centralized OpenAPI tool server for ALCF (Argonne Leadership Computing Facility) users, providing essential utilities for scientific computing, time management, unit conversions, and resource estimation.

📦 Built with:  
⚡️ FastAPI • 📜 OpenAPI • 🧰 Python • 🔬 Scientific Computing

---

## 🚀 Quickstart

Clone the repo and get started in seconds:

```bash
git clone https://github.com/open-webui/openapi-servers
cd openapi-servers/servers/alcf

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --host 0.0.0.0 --reload
```

🖥️ Your ALCF Tool Server will be live at:  
http://localhost:8000/docs

---

## 🛠️ Available Tools

### ⏰ Time Utilities

Perfect for managing jobs, tracking execution times, and timezone conversions:

- **`GET /time/current_utc`** - Get current UTC time (standard for HPC scheduling)
- **`GET /time/current_chicago`** - Get current ALCF local time (America/Chicago)
- **`POST /time/format`** - Format current time in any timezone with custom format strings
- **`POST /time/convert`** - Convert timestamps between timezones
- **`POST /time/duration`** - Calculate duration between timestamps (for job runtime analysis)

### 🔄 Unit Conversion

Essential for scientific computing and data management:

- **`POST /convert/units`** - Convert between units in multiple categories:
  - **Storage**: B, KB, MB, GB, TB, PB (and binary: KiB, MiB, GiB, TiB, PiB)
  - **Memory**: Same as storage units
  - **Time**: ns, us, ms, s, min, h, day
  - **Frequency**: Hz, KHz, MHz, GHz, THz
  - **Energy**: J, kJ, MJ, eV, keV, MeV

- **`GET /convert/available_units`** - List all available units by category

### 💻 Compute Resource Estimation

Plan your HPC jobs effectively:

- **`POST /compute/estimate_resources`** - Estimate resource usage:
  - Calculate core-hours and node-hours
  - Estimate total memory and GPU requirements
  - Support for Polaris and Aurora node specifications
  - Custom node configurations

- **`GET /compute/node_types`** - View available ALCF node types and specs:
  - Polaris: 64 cores/node, 512GB RAM, 4x NVIDIA A100 GPUs
  - Aurora: 104 cores/node, 512GB RAM, 6x Intel GPUs

### 🔬 Scientific Constants

Quick access to fundamental physical constants:

- **`POST /constants/get`** - Retrieve specific constant
- **`GET /constants/list`** - List all available constants

Available constants:
- Speed of light (`speed_of_light`)
- Planck constant (`planck`)
- Boltzmann constant (`boltzmann`)
- Avogadro constant (`avogadro`)
- Gravitational constant (`gravitational`)
- Electron mass (`electron_mass`)
- Proton mass (`proton_mass`)
- Elementary charge (`elementary_charge`)

---

## 📡 Example Usage

### Time Operations

```bash
# Get current UTC time
curl http://localhost:8000/time/current_utc

# Get Chicago time (ALCF local)
curl http://localhost:8000/time/current_chicago

# Calculate job duration
curl -X POST http://localhost:8000/time/duration \
  -H "Content-Type: application/json" \
  -d '{
    "start": "2024-01-01T10:00:00Z",
    "end": "2024-01-01T14:30:00Z",
    "units": "hours"
  }'
```

### Unit Conversions

```bash
# Convert storage units (binary to decimal)
curl -X POST http://localhost:8000/convert/units \
  -H "Content-Type: application/json" \
  -d '{
    "value": 100,
    "from_unit": "GiB",
    "to_unit": "GB",
    "category": "storage"
  }'

# Convert time units
curl -X POST http://localhost:8000/convert/units \
  -H "Content-Type: application/json" \
  -d '{
    "value": 3600,
    "from_unit": "s",
    "to_unit": "h",
    "category": "time"
  }'
```

### Resource Estimation

```bash
# Estimate resources for a Polaris job
curl -X POST http://localhost:8000/compute/estimate_resources \
  -H "Content-Type: application/json" \
  -d '{
    "nodes": 10,
    "cores_per_node": 64,
    "walltime_hours": 2.5,
    "node_type": "polaris"
  }'
```

### Scientific Constants

```bash
# Get speed of light
curl -X POST http://localhost:8000/constants/get \
  -H "Content-Type: application/json" \
  -d '{"constant_name": "speed_of_light"}'

# List all constants
curl http://localhost:8000/constants/list
```

---

## 🌐 API Documentation

Once running, explore the interactive API documentation:

🖥️ **Swagger UI**: http://localhost:8000/docs  
📄 **OpenAPI JSON**: http://localhost:8000/openapi.json  
❤️ **Health Check**: http://localhost:8000/

---

## 🐳 Docker Support

Run locally with Docker Compose:

```bash
cd servers/alcf
docker compose up
```

---

## ☸️ Kubernetes Deployment

Deploy to ALCF Kubernetes cluster:

```bash
cd servers/alcf/helm-chart
./deploy.sh v1.0.0
```

See [helm-chart/README.md](helm-chart/README.md) for detailed deployment instructions.

**Your Environment:**
- Context: `alcf-cloud-testbed-mdclimsim`
- Namespace: `alcf-cloud-testbed-dataserviceprototype`
- Registry: `goharbor.alcf.anl.gov/alcf-dataserviceprototype`

---

## 🔮 Future Enhancements

Planned additions for centralized ALCF services:

- 📊 **RAG-based Documentation Search** - Query ALCF documentation and user guides
- 🔍 **Job Queue Status** - Check PBS job queue status and estimates
- 📈 **Resource Usage Analytics** - Historical usage patterns and recommendations
- 🔐 **Authentication Integration** - ALCF credential management
- 🌐 **Facility Status** - Real-time system availability and maintenance schedules
- 📚 **Code Examples Repository** - Searchable example codes and snippets

---

## 🤖 Integration with LLMs

This tool server is designed for seamless integration with Large Language Models:

- **OpenAPI Standard**: Automatically generates tool schemas for LLM function calling
- **Clear Descriptions**: Each endpoint has detailed descriptions for LLM understanding
- **Type Safety**: Pydantic models ensure proper input validation
- **Helpful Responses**: Structured JSON responses perfect for LLM processing

Example LLM integration scenarios:
- "Calculate how many core-hours I'll use for 100 nodes running for 3 hours"
- "Convert 500 GiB to GB"
- "What's the current time in Chicago?"
- "Give me the value of Planck's constant"

---

## 📝 Contributing

Contributions are welcome! To add new tools:

1. Add endpoint functions to `main.py`
2. Define Pydantic models for request/response validation
3. Update this README with new tool documentation
4. Test with the interactive docs at `/docs`

---

## 🌟 Why This Server?

- **Centralized**: One place for common HPC utilities
- **Standardized**: OpenAPI ensures compatibility with any client
- **Fast**: Built on FastAPI for high performance
- **Extensible**: Easy to add new tools and integrations
- **LLM-Ready**: Perfect for AI-assisted HPC workflows

---

Made with ❤️ for the ALCF community  
Explore more tools ➡️ https://github.com/open-webui/openapi-servers

