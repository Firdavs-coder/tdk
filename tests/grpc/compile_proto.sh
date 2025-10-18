#!/bin/bash

# Script to compile Protocol Buffer file

echo "Compiling Protocol Buffer definitions..."

python -m grpc_tools.protoc \
    -I. \
    --python_out=. \
    --grpc_python_out=. \
    user_service.proto

if [ $? -eq 0 ]; then
    echo "✓ Successfully compiled user_service.proto"
    echo "Generated files:"
    echo "  - user_service_pb2.py"
    echo "  - user_service_pb2_grpc.py"
else
    echo "✗ Error compiling proto file"
    exit 1
fi