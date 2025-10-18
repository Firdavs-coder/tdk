from dataclasses import dataclass
from typing import List

@dataclass
class User:
    id: int
    name: str
    email: str
    address: str
    phone: str
    profile_bio: str

@dataclass
class Post:
    id: int
    user_id: int
    title: str
    content: str

@dataclass
class Comment:
    id: int
    post_id: int
    user_id: int
    text: str

@dataclass
class Like:
    id: int
    comment_id: int
    user_id: int

def generate_sample_data():
    """Generate sample data for testing"""
    users = []
    for i in range(1000):
        users.append(User(
            id=i,
            name=f"User {i}",
            email=f"user{i}@example.com",
            address=f"{i} Main St, City, Country",
            phone=f"+1-555-{i:04d}",
            profile_bio=f"This is the bio for user {i}. They like programming and testing APIs."
        ))
    
    posts = []
    for i in range(5000):
        posts.append(Post(
            id=i,
            user_id=i % 1000,
            title=f"Post {i} Title",
            content=f"This is the content of post {i}. It contains important information about the topic."
        ))
    
    comments = []
    for i in range(10000):
        comments.append(Comment(
            id=i,
            post_id=i % 5000,
            user_id=i % 1000,
            text=f"This is comment {i} on the post."
        ))
    
    likes = []
    for i in range(20000):
        likes.append(Like(
            id=i,
            comment_id=i % 10000,
            user_id=i % 1000
        ))
    
    return users, posts, comments, likes
