# ALCF Tool Server - Feature Overview

## 🎯 Overview

The ALCF Tool Server is a centralized OpenAPI-based utility service designed specifically for ALCF (Argonne Leadership Computing Facility) users. It provides essential tools for scientific computing, HPC job management, and LLM-assisted workflows.

## 🛠️ Current Features

### 1. Time Utilities (5 endpoints)

Essential for managing distributed computing jobs, tracking execution times, and handling timezone conversions across global collaborations.

**Endpoints:**
- `GET /time/current_utc` - Current time in UTC (standard for HPC)
- `GET /time/current_chicago` - Current ALCF local time (America/Chicago)
- `POST /time/format` - Format current time with custom format strings
- `POST /time/convert` - Convert timestamps between timezones
- `POST /time/duration` - Calculate duration between two timestamps

**Use Cases:**
- Calculate job runtime from start/end timestamps
- Convert between local time and UTC for job scheduling
- Format timestamps for logs and reports
- Coordinate across international research teams

### 2. Unit Conversion (2 endpoints + 5 categories)

Critical for scientific computing where different systems and software may use different units.

**Endpoints:**
- `POST /convert/units` - Convert between units
- `GET /convert/available_units` - List all available units

**Categories:**
- **Storage**: B, KB, MB, GB, TB, PB (and binary: KiB, MiB, GiB, TiB, PiB)
- **Memory**: Same as storage
- **Time**: ns, μs, ms, s, min, h, day
- **Frequency**: Hz, KHz, MHz, GHz, THz
- **Energy**: J, kJ, MJ, eV, keV, MeV

**Use Cases:**
- Convert between binary (GiB) and decimal (GB) storage units
- Convert simulation timesteps between different units
- Calculate energy consumption in various units
- Normalize data from different measurement systems

### 3. Compute Resource Estimation (2 endpoints)

Helps users plan and estimate resource requirements for HPC jobs.

**Endpoints:**
- `POST /compute/estimate_resources` - Estimate resource usage
- `GET /compute/node_types` - List ALCF node specifications

**Supported Systems:**
- **Polaris**: 64 cores/node, 512GB RAM, 4× NVIDIA A100 GPUs
- **Aurora**: 104 cores/node, 512GB RAM, 6× Intel GPUs
- **Custom**: Support for user-defined configurations

**Calculations:**
- Total cores = nodes × cores_per_node
- Core-hours = total_cores × walltime
- Node-hours = nodes × walltime
- Total memory (GB)
- Total GPUs (if applicable)
- GPU-hours (if applicable)

**Use Cases:**
- Estimate allocation usage before submitting jobs
- Compare resource requirements across different configurations
- Calculate costs or credits needed for jobs
- Plan optimal node configurations

### 4. Scientific Constants (2 endpoints + 8 constants)

Quick reference for fundamental physical constants used in scientific computing.

**Endpoints:**
- `POST /constants/get` - Retrieve specific constant
- `GET /constants/list` - List all available constants

**Available Constants:**
- Speed of light (c): 299,792,458 m/s
- Planck constant (h): 6.626×10⁻³⁴ J⋅s
- Boltzmann constant (k_B): 1.381×10⁻²³ J/K
- Avogadro constant (N_A): 6.022×10²³ 1/mol
- Gravitational constant (G): 6.674×10⁻¹¹ m³/(kg⋅s²)
- Electron mass (m_e): 9.109×10⁻³¹ kg
- Proton mass (m_p): 1.673×10⁻²⁷ kg
- Elementary charge (e): 1.602×10⁻¹⁹ C

**Use Cases:**
- Quick reference in calculations
- LLM-assisted scientific computing
- Unit conversion and dimensional analysis
- Educational purposes

## 🤖 LLM Integration

All endpoints are designed for seamless integration with Large Language Models:

### OpenAPI Schema
- Automatically generates tool schemas for function calling
- Each endpoint has detailed descriptions for LLM understanding
- Pydantic models ensure type safety and validation

### Example LLM Queries
```
"Calculate how many core-hours I'll use for 100 nodes running for 3 hours"
→ Calls /compute/estimate_resources

"Convert 500 GiB to GB"
→ Calls /convert/units

"What's the current time in Chicago?"
→ Calls /time/current_chicago

"Give me the value of Planck's constant"
→ Calls /constants/get
```

### Structured Responses
All endpoints return well-structured JSON perfect for:
- LLM processing and reasoning
- Chaining multiple tool calls
- Extracting specific information
- Generating reports

## 📊 Statistics

**Total Endpoints**: 14 (+ 1 health check)
- Time: 5 endpoints
- Unit Conversion: 2 endpoints (5 categories)
- Compute Resources: 2 endpoints
- Scientific Constants: 2 endpoints
- Health/Info: 1 endpoint

**Zero External Dependencies**: 
- No API keys required
- No external service calls
- Works offline
- Fast response times

**Production Ready**:
- Docker support
- Error handling
- Input validation
- CORS enabled
- Type safety

## 🔮 Future Enhancements

### Planned Features

1. **RAG-based Documentation Search**
   - Query ALCF user guides and documentation
   - Search example codes and tutorials
   - Get system-specific information

2. **Job Queue Integration**
   - Check PBS queue status
   - Get job wait time estimates
   - View system load

3. **Resource Usage Analytics**
   - Historical usage patterns
   - Optimization recommendations
   - Cost analysis

4. **Authentication**
   - ALCF credential management
   - User-specific preferences
   - Access control

5. **Facility Status**
   - Real-time system availability
   - Maintenance schedules
   - System health metrics

6. **Additional Utilities**
   - File size calculators
   - Parallel efficiency estimators
   - Job script generators
   - Benchmarking tools

### Easy Extension

The modular design makes it easy to add new tools:

```python
# Add a new endpoint
@app.post("/new_tool", summary="New Tool")
def new_tool(data: NewToolInput):
    """Tool description for LLM"""
    # Implementation
    return {"result": "data"}
```

## 🎯 Design Principles

1. **Zero Dependencies**: Only standard scientific Python libraries
2. **Fast**: No external API calls, instant responses
3. **Type Safe**: Pydantic validation on all inputs/outputs
4. **LLM-First**: Designed for function calling and agent workflows
5. **Extensible**: Easy to add new tools and features
6. **Self-Documenting**: OpenAPI spec auto-generated from code
7. **Production Ready**: Docker, error handling, CORS

## 🌟 Why These Tools?

These specific tools were chosen because they:
- Address common HPC user needs
- Don't require external APIs or credentials
- Can be centrally hosted without security concerns
- Are useful for LLM-assisted workflows
- Complement existing ALCF services
- Are fast and reliable
- Work offline

## 📈 Usage Examples

See `example_usage.py` for complete Python examples, or use the interactive docs at `/docs` when the server is running.

---

**Ready to extend?** Add your custom tools following the same patterns!

