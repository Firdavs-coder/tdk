import strawberry
from strawberry.flask.views import GraphQLView
from flask import Flask
from typing import List, Optional
from data_models import generate_sample_data

# Load sample data
USERS, POSTS, COMMENTS, LIKES = generate_sample_data()

@strawberry.type
class UserType:
    id: int
    name: str
    email: str
    address: str
    phone: str
    profile_bio: str

@strawberry.type
class PostType:
    id: int
    user_id: int
    title: str
    content: str

@strawberry.type
class CommentWithLikes:
    id: int
    text: str
    likes_count: int

@strawberry.type
class PostWithComments:
    id: int
    title: str
    content: str
    comments: List[CommentWithLikes]

@strawberry.type
class UserWithPosts:
    id: int
    name: str
    email: str
    posts: List[PostWithComments]

@strawberry.type
class Query:
    @strawberry.field
    def user(self, user_id: int) -> Optional[UserType]:
        """Get single user by ID"""
        user = next((u for u in USERS if u.id == user_id), None)
        if user:
            return UserType(
                id=user.id,
                name=user.name,
                email=user.email,
                address=user.address,
                phone=user.phone,
                profile_bio=user.profile_bio
            )
        return None
    
    @strawberry.field
    def users(self, limit: int = 1000) -> List[UserType]:
        """Get multiple users with limit"""
        return [UserType(
            id=u.id,
            name=u.name,
            email=u.email,
            address=u.address,
            phone=u.phone,
            profile_bio=u.profile_bio
        ) for u in USERS[:limit]]
    
    @strawberry.field
    def user_with_posts(self, user_id: int) -> Optional[UserWithPosts]:
        """Get user with nested posts, comments, and likes"""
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
                comments_data.append(CommentWithLikes(
                    id=comment.id,
                    text=comment.text,
                    likes_count=len(comment_likes)
                ))
            
            posts_data.append(PostWithComments(
                id=post.id,
                title=post.title,
                content=post.content,
                comments=comments_data
            ))
        
        return UserWithPosts(
            id=user.id,
            name=user.name,
            email=user.email,
            posts=posts_data
        )

schema = strawberry.Schema(query=Query)

app = Flask(__name__)
app.add_url_rule(
    '/graphql',
    view_func=GraphQLView.as_view('graphql_view', schema=schema)
)

if __name__ == '__main__':
    print("Starting GraphQL API server on http://localhost:5001")
    print("GraphQL endpoint: http://localhost:5001/graphql")
    app.run(host='0.0.0.0', port=5001, debug=False)

