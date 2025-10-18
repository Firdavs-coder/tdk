# Setting Up gRPC for Testing

## Installation

Install required packages:
```bash
pip install grpcio grpcio-tools
```

## Step 1: Create Protocol Buffer File

Save the content from user_service.proto to a file named `user_service.proto`

## Step 2: Compile Protocol Buffer

Run the compilation script:
```bash
# On Linux/Mac
chmod +x compile_proto.sh
./compile_proto.sh

# Or manually:
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. user_service.proto
```

This generates:
- user_service_pb2.py (message definitions)
- user_service_pb2_grpc.py (service definitions)

## Step 3: Start gRPC Server

```bash
python grpc_server_full.py
```

Server will start on port 50051

## Step 4: Test gRPC Connection

In another terminal:
```bash
python grpc_client_test.py
```

## Step 5: Run Energy Tests

```bash
python grpc_test_scenarios.py
```

## Troubleshooting

If you get import errors after compiling proto:
1. Make sure user_service_pb2.py and user_service_pb2_grpc.py are in the same directory
2. Update imports in grpc_server_full.py to use the generated files
3. Restart the server

## Note

The current implementation uses a simplified structure for demonstration.
For production use, properly compile the proto file and use the generated classes.