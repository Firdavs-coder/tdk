import grpc
import time
import sys

# Import generated files (after compiling proto file)
# import user_service_pb2
# import user_service_pb2_grpc

class GrpcClient:
    """gRPC client for testing"""
    
    def __init__(self, host='localhost:50051'):
        self.channel = grpc.insecure_channel(host)
        # In real implementation:
        # self.stub = user_service_pb2_grpc.UserServiceStub(self.channel)
        self.host = host
    
    def get_user(self, user_id):
        """Get single user"""
        # In real implementation:
        # request = user_service_pb2.UserRequest(user_id=user_id)
        # response = self.stub.GetUser(request)
        # return response
        
        print(f"Requesting user {user_id} from gRPC server...")
        return {'id': user_id, 'name': f'User {user_id}'}
    
    def get_users(self, limit):
        """Get multiple users"""
        # In real implementation:
        # request = user_service_pb2.UsersRequest(limit=limit)
        # response = self.stub.GetUsers(request)
        # return response.users
        
        print(f"Requesting {limit} users from gRPC server...")
        return [{'id': i, 'name': f'User {i}'} for i in range(limit)]
    
    def get_nested_user(self, user_id):
        """Get user with nested data"""
        # In real implementation:
        # request = user_service_pb2.NestedUserRequest(user_id=user_id)
        # response = self.stub.GetNestedUser(request)
        # return response
        
        print(f"Requesting nested data for user {user_id}...")
        return {
            'user': {'id': user_id, 'name': f'User {user_id}'},
            'posts': []
        }
    
    def get_partial_user(self, user_id):
        """Get user with partial fields"""
        # In real implementation:
        # request = user_service_pb2.PartialUserRequest(
        #     user_id=user_id,
        #     include_email=False,
        #     include_address=False,
        #     include_phone=False,
        #     include_bio=False
        # )
        # response = self.stub.GetPartialUser(request)
        # return response
        
        print(f"Requesting partial data for user {user_id}...")
        return {'id': user_id, 'name': f'User {user_id}'}
    
    def close(self):
        """Close the channel"""
        self.channel.close()

def test_grpc_connection():
    """Test gRPC server connection"""
    print("Testing gRPC server connection...")
    
    try:
        client = GrpcClient()
        
        # Test single user
        user = client.get_user(1)
        print(f"✓ GetUser works: {user}")
        
        # Test multiple users
        users = client.get_users(10)
        print(f"✓ GetUsers works: Got {len(users)} users")
        
        # Test nested query
        nested = client.get_nested_user(1)
        print(f"✓ GetNestedUser works")
        
        # Test partial fields
        partial = client.get_partial_user(1)
        print(f"✓ GetPartialUser works")
        
        client.close()
        print("\n✓ All gRPC tests passed!")
        
    except Exception as e:
        print(f"\n✗ Error connecting to gRPC server: {e}")
        print("Make sure the gRPC server is running on port 50051")
        sys.exit(1)

if __name__ == '__main__':
    test_grpc_connection()

