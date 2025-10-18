# API Energy Efficiency Test Suite

This comprehensive test suite implements experimental setups for measuring energy efficiency across different API architectures, serialization methods, compression strategies, database query patterns, and more.

## Overview

The test suite includes the following test categories:
- **API Comparison Tests**: REST vs GraphQL vs gRPC energy efficiency
- **Serialization Tests**: JSON vs orjson vs ujson vs MessagePack performance
- **Compression Tests**: GZIP vs Brotli compression strategies
- **Database Query Tests**: N+1 problems, joins, indexing, caching patterns
- **Energy Measurement**: CPU time, memory usage, and estimated energy consumption

## Installation

### Prerequisites
- Python 3.8 or higher
- Windows/Linux/macOS

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Required Packages
- **Web Frameworks**: Flask (REST), Strawberry GraphQL
- **gRPC**: grpcio, grpcio-tools
- **Performance**: psutil (system monitoring), orjson, ujson, msgpack
- **Compression**: brotli
- **Testing**: requests

## Project Structure

```
tests/
├── data_models.py          # Sample data generation (1000 users, 5000 posts, etc.)
├── energy_measurement.py   # Energy monitoring utilities
├── test_runner.py          # REST vs GraphQL comparison tests
├── rest/
│   └── rest_server.py      # Flask REST API server
├── graphql/
│   └── graphql_server.py   # Strawberry GraphQL server  
├── grpc/
│   ├── setup_grpc.md       # gRPC setup instructions
│   ├── user_service.proto  # Protocol buffer definitions
│   ├── compile_proto.sh    # Proto compilation script
│   ├── grpc_server_full.py # gRPC server implementation
│   ├── grpc_client_test.py # gRPC client utilities
│   └── grpc_test_scenarios.py # gRPC energy efficiency tests
├── compression/
│   └── compression_test.py # Compression strategy tests
├── serilization/
│   └── serialization_test.py # Serialization format tests
└── database/
    └── database_query_test.py # Database query pattern tests
```

## Running Tests

### 1. REST vs GraphQL Comparison Tests

#### Step 1: Start API Servers

**Terminal 1 - REST Server:**
```bash
cd tests/rest
python rest_server.py
```

**Terminal 2 - GraphQL Server:**
```bash
cd tests/graphql  
python graphql_server.py
```

#### Step 2: Run REST vs GraphQL Tests

**Terminal 3:**
```bash
python tests/test_runner.py
```

**Test Scenarios:**
1. **Simple Retrieval**: Fetches basic user data (configurable requests, default 1000)
2. **Large Payload**: Fetches 1000 user records in one request
3. **Complex Nested Query**: Fetches users with posts, comments, and likes
4. **Partial Field Selection**: Tests selective field fetching efficiency

### 2. gRPC Testing (Separate)

#### Setup gRPC Server:
```bash
cd tests/grpc
# Compile proto files (Linux/Mac):
chmod +x compile_proto.sh
./compile_proto.sh

# Or manually:
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. user_service.proto

# Start server:
python grpc_server_full.py
```

#### Run gRPC Tests:
```bash
python tests/grpc/grpc_test_scenarios.py
```

#### Test gRPC Connection:
```bash
python tests/grpc/grpc_client_test.py
```

### 3. Serialization Performance Tests

```bash
python tests/serilization/serialization_test.py
```

**Test Formats:**
- Standard JSON (baseline)
- orjson (optimized JSON)
- ujson (ultra-fast JSON)
- MessagePack (binary format)

### 4. Compression Strategy Tests

```bash
python tests/compression/compression_test.py
```

**Compression Methods:**
- No compression (baseline)
- GZIP Level 6 (standard)
- GZIP Level 9 (maximum)
- Brotli Level 6 (modern)

### 5. Database Query Pattern Tests

```bash
python tests/database/database_query_test.py
```

**Query Patterns:**
- N+1 Problem (inefficient baseline)
- Optimized JOINs
- With Indexing
- Batch Loading (DataLoader pattern)
- Caching Strategy
