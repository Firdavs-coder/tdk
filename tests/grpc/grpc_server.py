import grpc
from concurrent import futures
import time
from data_models import generate_sample_data

# Load sample data
USERS, POSTS, COMMENTS, LIKES = generate_sample_data()

# Note: In a real implementation, you would use compiled Protocol Buffer files
# This is a simplified version showing the structure

class UserServiceServicer:
    """gRPC service implementation"""
    
    def GetUser(self, request, context):
        """Get single user by ID"""
        user_id = request.user_id
        user = next((u for u in USERS if u.id == user_id), None)
        if user:
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'address': user.address,
                'phone': user.phone,
                'profile_bio': user.profile_bio
            }
        return None
    
    def GetUsers(self, request, context):
        """Get multiple users"""
        limit = request.limit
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
            return None
        
        user_posts = [p for p in POSTS if p.user_id == user_id]
        posts_data = []
        
        for post in user_posts:
            post_comments = [c for c in COMMENTS if c.post_id == post.id]
            comments_data = []
            
            for comment in post_comments:
                comment_likes = [l for l in LIKES if l.comment_id == comment.id]
                comments_data.append({
                    'id': comment.id,
                    'text': comment.text,
                    'likes_count': len(comment_likes)
                })
            
            posts_data.append({
                'id': post.id,
                'title': post.title,
                'content': post.content,
                'comments': comments_data
            })
        
        return {
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            },
            'posts': posts_data
        }

def serve():
    """Start gRPC server"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    # In real implementation: add_UserServiceServicer_to_server(UserServiceServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("gRPC server started on port 50051")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == '__main__':
    serve()

