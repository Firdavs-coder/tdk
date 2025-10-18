from flask import Flask, jsonify, request
from data_models import generate_sample_data

app = Flask(__name__)

# Load sample data
USERS, POSTS, COMMENTS, LIKES = generate_sample_data()

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get single user by ID"""
    user = next((u for u in USERS if u.id == user_id), None)
    if user:
        return jsonify({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'address': user.address,
            'phone': user.phone,
            'profile_bio': user.profile_bio
        })
    return jsonify({'error': 'User not found'}), 404

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get multiple users with limit"""
    limit = int(request.args.get('limit', 1000))
    users_data = []
    for user in USERS[:limit]:
        users_data.append({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'address': user.address,
            'phone': user.phone,
            'profile_bio': user.profile_bio
        })
    return jsonify(users_data)

@app.route('/api/users/<int:user_id>/posts', methods=['GET'])
def get_user_posts(user_id):
    """Get all posts for a user"""
    user_posts = [p for p in POSTS if p.user_id == user_id]
    return jsonify([{
        'id': p.id,
        'user_id': p.user_id,
        'title': p.title,
        'content': p.content
    } for p in user_posts])

@app.route('/api/posts/<int:post_id>/comments', methods=['GET'])
def get_post_comments(post_id):
    """Get all comments for a post"""
    post_comments = [c for c in COMMENTS if c.post_id == post_id]
    return jsonify([{
        'id': c.id,
        'post_id': c.post_id,
        'user_id': c.user_id,
        'text': c.text
    } for c in post_comments])

@app.route('/api/comments/<int:comment_id>/likes', methods=['GET'])
def get_comment_likes(comment_id):
    """Get all likes for a comment"""
    comment_likes = [l for l in LIKES if l.comment_id == comment_id]
    return jsonify([{
        'id': l.id,
        'comment_id': l.comment_id,
        'user_id': l.user_id
    } for l in comment_likes])

if __name__ == '__main__':
    print("Starting REST API server on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)

