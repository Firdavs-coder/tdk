import sqlite3
import time
import psutil
from energy_measurement import EnergyMeasurement
from data_models import generate_sample_data

class DatabaseQueryTester:
    """Test database query patterns and their energy impact"""
    
    def __init__(self, db_name='test_api.db'):
        self.db_name = db_name
        self.users, self.posts, self.comments, self.likes = generate_sample_data()
        self.setup_database()
        self.process = psutil.Process()
    
    def setup_database(self):
        """Create and populate test database"""
        print("Setting up test database...")
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT,
                address TEXT,
                phone TEXT,
                profile_bio TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                title TEXT,
                content TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                post_id INTEGER,
                user_id INTEGER,
                text TEXT,
                FOREIGN KEY (post_id) REFERENCES posts(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY,
                comment_id INTEGER,
                user_id INTEGER,
                FOREIGN KEY (comment_id) REFERENCES comments(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Clear existing data
        cursor.execute('DELETE FROM likes')
        cursor.execute('DELETE FROM comments')
        cursor.execute('DELETE FROM posts')
        cursor.execute('DELETE FROM users')
        
        # Insert users
        for user in self.users:
            cursor.execute('''
                INSERT INTO users (id, name, email, address, phone, profile_bio)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user.id, user.name, user.email, user.address, user.phone, user.profile_bio))
        
        # Insert posts
        for post in self.posts:
            cursor.execute('''
                INSERT INTO posts (id, user_id, title, content)
                VALUES (?, ?, ?, ?)
            ''', (post.id, post.user_id, post.title, post.content))
        
        # Insert comments
        for comment in self.comments:
            cursor.execute('''
                INSERT INTO comments (id, post_id, user_id, text)
                VALUES (?, ?, ?, ?)
            ''', (comment.id, comment.post_id, comment.user_id, comment.text))
        
        # Insert likes
        for like in self.likes:
            cursor.execute('''
                INSERT INTO likes (id, comment_id, user_id)
                VALUES (?, ?, ?)
            ''', (like.id, like.comment_id, like.user_id))
        
        conn.commit()
        conn.close()
        
        print(f"Database setup complete: {len(self.users)} users, {len(self.posts)} posts, {len(self.comments)} comments, {len(self.likes)} likes")
    
    def test_n_plus_one_problem(self, num_users=10):
        """Simulate N+1 query problem (bad pattern)"""
        print(f"\n[N+1 Problem] Testing with {num_users} users...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        query_count = 0
        
        # Get users
        cursor.execute('SELECT * FROM users LIMIT ?', (num_users,))
        users = cursor.fetchall()
        query_count += 1
        
        # For each user, get their posts (N+1 problem)
        for user in users:
            user_id = user[0]
            cursor.execute('SELECT * FROM posts WHERE user_id = ?', (user_id,))
            posts = cursor.fetchall()
            query_count += 1
            
            # For each post, get comments (another N+1)
            for post in posts:
                post_id = post[0]
                cursor.execute('SELECT * FROM comments WHERE post_id = ?', (post_id,))
                comments = cursor.fetchall()
                query_count += 1
            
            measurement.update_peak_memory()
        
        conn.close()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Total queries executed: {query_count}")
        
        return {
            **results,
            'query_count': query_count
        }
    
    def test_optimized_joins(self, num_users=10):
        """Test optimized query with JOINs"""
        print(f"\n[Optimized JOINs] Testing with {num_users} users...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        query_count = 0
        
        # Single query with JOINs
        cursor.execute('''
            SELECT 
                u.id as user_id, u.name, u.email,
                p.id as post_id, p.title, p.content,
                c.id as comment_id, c.text
            FROM users u
            LEFT JOIN posts p ON u.id = p.user_id
            LEFT JOIN comments c ON p.id = c.post_id
            WHERE u.id < ?
            ORDER BY u.id, p.id, c.id
        ''', (num_users,))
        
        results_data = cursor.fetchall()
        query_count += 1
        
        measurement.update_peak_memory()
        
        conn.close()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Total queries executed: {query_count}")
        print(f"Rows fetched: {len(results_data)}")
        
        return {
            **results,
            'query_count': query_count
        }
    
    def test_with_indexing(self, num_users=10):
        """Test query performance with proper indexing"""
        print(f"\n[With Indexing] Testing with {num_users} users...")
        
        # Create indexes
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_user_id ON posts(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_comments_post_id ON comments(post_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_likes_comment_id ON likes(comment_id)')
        conn.commit()
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        query_count = 0
        
        # Get users with their posts using indexed query
        cursor.execute('SELECT * FROM users LIMIT ?', (num_users,))
        users = cursor.fetchall()
        query_count += 1
        
        for user in users:
            user_id = user[0]
            # This query will use the index
            cursor.execute('SELECT * FROM posts WHERE user_id = ?', (user_id,))
            posts = cursor.fetchall()
            query_count += 1
            
            for post in posts:
                post_id = post[0]
                # This query will use the index
                cursor.execute('SELECT * FROM comments WHERE post_id = ?', (post_id,))
                comments = cursor.fetchall()
                query_count += 1
            
            measurement.update_peak_memory()
        
        conn.close()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Total queries executed: {query_count}")
        
        return {
            **results,
            'query_count': query_count
        }
    
    def test_batch_loading(self, num_users=10):
        """Test batch loading pattern (like DataLoader in GraphQL)"""
        print(f"\n[Batch Loading] Testing with {num_users} users...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        query_count = 0
        
        # Get users
        cursor.execute('SELECT * FROM users LIMIT ?', (num_users,))
        users = cursor.fetchall()
        query_count += 1
        
        # Batch load all posts for these users
        user_ids = [user[0] for user in users]
        placeholders = ','.join('?' * len(user_ids))
        cursor.execute(f'SELECT * FROM posts WHERE user_id IN ({placeholders})', user_ids)
        posts = cursor.fetchall()
        query_count += 1
        
        # Batch load all comments for these posts
        post_ids = [post[0] for post in posts]
        if post_ids:
            placeholders = ','.join('?' * len(post_ids))
            cursor.execute(f'SELECT * FROM comments WHERE post_id IN ({placeholders})', post_ids)
            comments = cursor.fetchall()
            query_count += 1
        
        measurement.update_peak_memory()
        
        conn.close()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Total queries executed: {query_count}")
        
        return {
            **results,
            'query_count': query_count
        }
    
    def test_caching_strategy(self, num_requests=100):
        """Test simple caching strategy"""
        print(f"\n[Caching Strategy] Testing {num_requests} requests...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Simple cache
        cache = {}
        cache_hits = 0
        cache_misses = 0
        query_count = 0
        
        # Simulate requests for users (with repetition)
        for i in range(num_requests):
            user_id = i % 10  # Request same 10 users repeatedly
            
            if user_id in cache:
                # Cache hit
                user_data = cache[user_id]
                cache_hits += 1
            else:
                # Cache miss - query database
                cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
                user_data = cursor.fetchone()
                cache[user_id] = user_data
                cache_misses += 1
                query_count += 1
            
            if i % 10 == 0:
                measurement.update_peak_memory()
        
        conn.close()
        
        measurement.stop()
        results = measurement.get_results()
        
        cache_hit_rate = (cache_hits / num_requests) * 100
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Total queries executed: {query_count}")
        print(f"Cache hits: {cache_hits} ({cache_hit_rate:.1f}%)")
        print(f"Cache misses: {cache_misses}")
        
        return {
            **results,
            'query_count': query_count,
            'cache_hits': cache_hits,
            'cache_misses': cache_misses,
            'cache_hit_rate': cache_hit_rate
        }
    
    def test_no_caching(self, num_requests=100):
        """Test without caching (baseline)"""
        print(f"\n[No Caching] Testing {num_requests} requests...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        query_count = 0
        
        # Every request hits the database
        for i in range(num_requests):
            user_id = i % 10  # Request same 10 users repeatedly
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            user_data = cursor.fetchone()
            query_count += 1
            
            if i % 10 == 0:
                measurement.update_peak_memory()
        
        conn.close()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Total queries executed: {query_count}")
        
        return {
            **results,
            'query_count': query_count
        }
    
    def run_all_tests(self):
        """Run all database query tests"""
        print("=" * 60)
        print("Database Query Impact Tests")
        print("=" * 60)
        
        results = {}
        
        # Test N+1 problem
        results['n_plus_one'] = self.test_n_plus_one_problem(num_users=10)
        
        # Test optimized joins
        results['optimized_joins'] = self.test_optimized_joins(num_users=10)
        
        # Test with indexing
        results['with_indexing'] = self.test_with_indexing(num_users=10)
        
        # Test batch loading
        results['batch_loading'] = self.test_batch_loading(num_users=10)
        
        # Test caching
        results['no_caching'] = self.test_no_caching(num_requests=100)
        results['with_caching'] = self.test_caching_strategy(num_requests=100)
        
        # Summary
        print("\n" + "=" * 60)
        print("DATABASE QUERY TEST SUMMARY")
        print("=" * 60)
        
        baseline_energy = results['n_plus_one']['estimated_energy_joules']
        
        print("\n### Query Pattern Comparison ###")
        for name in ['n_plus_one', 'optimized_joins', 'with_indexing', 'batch_loading']:
            result = results[name]
            energy_diff = ((result['estimated_energy_joules'] - baseline_energy) / baseline_energy * 100) if baseline_energy > 0 else 0
            
            print(f"\n{name.upper().replace('_', ' ')}:")
            print(f"  Energy: {result['estimated_energy_joules']:.2f} J ({energy_diff:+.1f}% vs N+1)")
            print(f"  CPU time: {result['cpu_time']:.2f} s")
            print(f"  Queries: {result['query_count']}")
        
        print("\n### Caching Comparison ###")
        no_cache = results['no_caching']
        with_cache = results['with_caching']
        
        energy_savings = ((no_cache['estimated_energy_joules'] - with_cache['estimated_energy_joules']) / no_cache['estimated_energy_joules'] * 100) if no_cache['estimated_energy_joules'] > 0 else 0
        query_savings = ((no_cache['query_count'] - with_cache['query_count']) / no_cache['query_count'] * 100) if no_cache['query_count'] > 0 else 0
        
        print(f"\nNO CACHING:")
        print(f"  Energy: {no_cache['estimated_energy_joules']:.2f} J")
        print(f"  Queries: {no_cache['query_count']}")
        
        print(f"\nWITH CACHING:")
        print(f"  Energy: {with_cache['estimated_energy_joules']:.2f} J ({energy_savings:+.1f}% savings)")
        print(f"  Queries: {with_cache['query_count']} ({query_savings:+.1f}% reduction)")
        print(f"  Cache hit rate: {with_cache['cache_hit_rate']:.1f}%")
        
        return results
    
    def cleanup(self):
        """Clean up database file"""
        import os
        if os.path.exists(self.db_name):
            os.remove(self.db_name)
            print(f"\nCleaned up database: {self.db_name}")

def main():
    """Main test runner"""
    tester = DatabaseQueryTester()
    
    print("Testing database query patterns and their energy impact")
    print("\nThis will test:")
    print("- N+1 query problem (inefficient)")
    print("- Optimized JOINs")
    print("- Query with proper indexing")
    print("- Batch loading (DataLoader pattern)")
    print("- Caching strategies")
    print("\nStarting tests...\n")
    
    try:
        results = tester.run_all_tests()
        
        print("\n" + "=" * 60)
        print("ALL DATABASE TESTS COMPLETED")
        print("=" * 60)
        
    finally:
        tester.cleanup()

if __name__ == '__main__':
    main()

