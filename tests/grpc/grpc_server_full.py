import grpc
from concurrent import futures
import time
import sys

# Import generated files (after compiling proto file)
# import user_service_pb2
# import user_service_pb2_grpc

# For demonstration without compiled proto, we'll create the structure manually
from data_models import generate_sample_data

# Load sample data
USERS, POSTS, COMMENTS, LIKES = generate_sample_data()

# Manual implementation (normally you'd use compiled proto files)
class UserServiceServicer:
    """gRPC service implementation"""
    
    def GetUser(self, request, context):
        """Get single user by ID"""
        user_id = request.user_id
        user = next((u for u in USERS if u.id == user_id), None)
        
        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details('User not found')
            return None
        
        # Return user (in real implementation, return proto message)
        return {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'address': user.address,
            'phone': user.phone,
            'profile_bio': user.profile_bio
        }
    
    def GetUsers(self, request, context):
        """Get multiple users with limit"""
        limit = request.limit if hasattr(request, 'limit') else 1000
        
        users_list = []
        for user in USERS[:limit]:
            users_list.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'address': user.address,
                'phone': user.phone,
                'profile_bio': user.profile_bio
            })
        
        return {'users': users_list}
    
    def GetNestedUser(self, request, context):
        """Get user with nested posts, comments, and likes"""
        user_id = request.user_id
        user = next((u for u in USERS if u.id == user_id), None)
        
        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details('User not found')
            return None
        
        # Get user posts
        user_posts = [p for p in POSTS if p.user_id == user_id]
        posts_data = []
        
        for post in user_posts:
            # Get comments for this post
            post_comments = [c for c in COMMENTS if c.post_id == post.id]
            comments_data = []
            
            for comment in post_comments:
                # Count likes for this comment
                comment_likes = [l for l in LIKES if l.comment_id == comment.id]
                comments_data.append({
                    'id': comment.id,
                    'post_id': comment.post_id,
                    'user_id': comment.user_id,
                    'text': comment.text,
                    'likes_count': len(comment_likes)
                })
            
            posts_data.append({
                'id': post.id,
                'user_id': post.user_id,
                'title': post.title,
                'content': post.content,
                'comments': comments_data
            })
        
        return {
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'address': user.address,
                'phone': user.phone,
                'profile_bio': user.profile_bio
            },
            'posts': posts_data
        }
    
    def GetPartialUser(self, request, context):
        """Get user with only requested fields"""
        user_id = request.user_id
        user = next((u for u in USERS if u.id == user_id), None)
        
        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details('User not found')
            return None
        
        # Return only requested fields
        result = {
            'id': user.id,
            'name': user.name,
        }
        
        if hasattr(request, 'include_email') and request.include_email:
            result['email'] = user.email
        if hasattr(request, 'include_address') and request.include_address:
            result['address'] = user.address
        if hasattr(request, 'include_phone') and request.include_phone:
            result['phone'] = user.phone
        if hasattr(request, 'include_bio') and request.include_bio:
            result['profile_bio'] = user.profile_bio
        
        return result

def serve():
    """Start gRPC server"""
    print("Initializing gRPC server...")
    
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # In real implementation with compiled proto:
    # user_service_pb2_grpc.add_UserServiceServicer_to_server(UserServiceServicer(), server)
    
    server.add_insecure_port('[::]:50051')
    server.start()
    
    print("=" * 60)
    print("gRPC server started successfully!")
    print("Listening on port 50051")
    print("=" * 60)
    print("\nAvailable methods:")
    print("  - GetUser(user_id)")
    print("  - GetUsers(limit)")
    print("  - GetNestedUser(user_id)")
    print("  - GetPartialUser(user_id, fields)")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        while True:
            time.sleep(86400)  # Keep server running
    except KeyboardInterrupt:
        print("\nShutting down gRPC server...")
        server.stop(0)

if __name__ == '__main__':
    serve()
