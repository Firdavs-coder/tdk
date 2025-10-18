import gzip
import brotli
import json
import time
import psutil
from energy_measurement import EnergyMeasurement
from data_models import generate_sample_data

class CompressionTester:
    """Test compression strategies for APIs"""
    
    def __init__(self):
        self.users, self.posts, self.comments, self.likes = generate_sample_data()
        self.process = psutil.Process()
    
    def prepare_test_data(self, size='small'):
        """Prepare test data of different sizes"""
        if size == 'small':
            # Single user object
            data = {
                'id': self.users[0].id,
                'name': self.users[0].name,
                'email': self.users[0].email,
                'address': self.users[0].address,
                'phone': self.users[0].phone,
                'profile_bio': self.users[0].profile_bio
            }
        elif size == 'medium':
            # 100 users
            data = [{
                'id': u.id,
                'name': u.name,
                'email': u.email,
                'address': u.address,
                'phone': u.phone,
                'profile_bio': u.profile_bio
            } for u in self.users[:100]]
        elif size == 'large':
            # 1000 users
            data = [{
                'id': u.id,
                'name': u.name,
                'email': u.email,
                'address': u.address,
                'phone': u.phone,
                'profile_bio': u.profile_bio
            } for u in self.users]
        
        return data
    
    def test_no_compression(self, data, iterations=1000):
        """Test without compression (baseline)"""
        print("\n[No Compression] Testing baseline...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        total_bytes = 0
        
        for i in range(iterations):
            json_data = json.dumps(data)
            json_bytes = json_data.encode('utf-8')
            total_bytes += len(json_bytes)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_size = total_bytes / iterations / 1024  # KB
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Average payload size: {avg_size:.2f} KB")
        print(f"Total data transferred: {total_bytes / 1024 / 1024:.2f} MB")
        
        return {
            **results,
            'avg_size_kb': avg_size,
            'total_mb': total_bytes / 1024 / 1024,
            'compression_ratio': 1.0
        }
    
    def test_gzip_compression(self, data, iterations=1000, level=6):
        """Test with gzip compression"""
        print(f"\n[GZIP Compression - Level {level}] Testing...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        total_bytes_original = 0
        total_bytes_compressed = 0
        
        for i in range(iterations):
            json_data = json.dumps(data)
            json_bytes = json_data.encode('utf-8')
            total_bytes_original += len(json_bytes)
            
            compressed = gzip.compress(json_bytes, compresslevel=level)
            total_bytes_compressed += len(compressed)
            
            # Simulate decompression
            decompressed = gzip.decompress(compressed)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_size = total_bytes_compressed / iterations / 1024  # KB
        compression_ratio = total_bytes_original / total_bytes_compressed
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Average payload size: {avg_size:.2f} KB")
        print(f"Total compressed data: {total_bytes_compressed / 1024 / 1024:.2f} MB")
        print(f"Compression ratio: {compression_ratio:.2f}x")
        print(f"Size reduction: {(1 - 1/compression_ratio) * 100:.1f}%")
        
        return {
            **results,
            'avg_size_kb': avg_size,
            'total_mb': total_bytes_compressed / 1024 / 1024,
            'compression_ratio': compression_ratio
        }
    
    def test_brotli_compression(self, data, iterations=1000, level=6):
        """Test with brotli compression"""
        print(f"\n[Brotli Compression - Level {level}] Testing...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        total_bytes_original = 0
        total_bytes_compressed = 0
        
        for i in range(iterations):
            json_data = json.dumps(data)
            json_bytes = json_data.encode('utf-8')
            total_bytes_original += len(json_bytes)
            
            compressed = brotli.compress(json_bytes, quality=level)
            total_bytes_compressed += len(compressed)
            
            # Simulate decompression
            decompressed = brotli.decompress(compressed)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_size = total_bytes_compressed / iterations / 1024  # KB
        compression_ratio = total_bytes_original / total_bytes_compressed
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Average payload size: {avg_size:.2f} KB")
        print(f"Total compressed data: {total_bytes_compressed / 1024 / 1024:.2f} MB")
        print(f"Compression ratio: {compression_ratio:.2f}x")
        print(f"Size reduction: {(1 - 1/compression_ratio) * 100:.1f}%")
        
        return {
            **results,
            'avg_size_kb': avg_size,
            'total_mb': total_bytes_compressed / 1024 / 1024,
            'compression_ratio': compression_ratio
        }
    
    def run_compression_tests(self, payload_size='medium', iterations=1000):
        """Run all compression tests"""
        print("=" * 60)
        print(f"Compression Strategy Tests - Payload: {payload_size.upper()}")
        print("=" * 60)
        
        data = self.prepare_test_data(payload_size)
        
        results = {}
        
        # Test without compression
        results['no_compression'] = self.test_no_compression(data, iterations)
        
        # Test gzip with different levels
        results['gzip_level_6'] = self.test_gzip_compression(data, iterations, level=6)
        results['gzip_level_9'] = self.test_gzip_compression(data, iterations, level=9)
        
        # Test brotli
        results['brotli_level_6'] = self.test_brotli_compression(data, iterations, level=6)
        
        # Summary
        print("\n" + "=" * 60)
        print("COMPRESSION TEST SUMMARY")
        print("=" * 60)
        
        baseline_energy = results['no_compression']['estimated_energy_joules']
        baseline_size = results['no_compression']['avg_size_kb']
        
        for name, result in results.items():
            energy_diff = ((result['estimated_energy_joules'] - baseline_energy) / baseline_energy * 100) if baseline_energy > 0 else 0
            size_diff = ((result['avg_size_kb'] - baseline_size) / baseline_size * 100) if baseline_size > 0 else 0
            
            print(f"\n{name.upper()}:")
            print(f"  Energy: {result['estimated_energy_joules']:.2f} J ({energy_diff:+.1f}% vs baseline)")
            print(f"  CPU time: {result['cpu_time']:.2f} s")
            print(f"  Avg size: {result['avg_size_kb']:.2f} KB ({size_diff:+.1f}% vs baseline)")
            print(f"  Compression: {result['compression_ratio']:.2f}x")
        
        return results

def main():
    """Main test runner"""
    tester = CompressionTester()
    
    print("Testing compression strategies for REST/GraphQL APIs")
    print("\nThis will test:")
    print("- No compression (baseline)")
    print("- GZIP compression (levels 6 and 9)")
    print("- Brotli compression (level 6)")
    print("\nStarting tests...\n")
    
    # Test with small payload
    print("\n### SMALL PAYLOAD TEST (Single User) ###")
    results_small = tester.run_compression_tests('small', iterations=1000)
    
    # Test with medium payload
    print("\n\n### MEDIUM PAYLOAD TEST (100 Users) ###")
    results_medium = tester.run_compression_tests('medium', iterations=1000)
    
    # Test with large payload
    print("\n\n### LARGE PAYLOAD TEST (1000 Users) ###")
    results_large = tester.run_compression_tests('large', iterations=100)
    
    print("\n" + "=" * 60)
    print("ALL COMPRESSION TESTS COMPLETED")
    print("=" * 60)

if __name__ == '__main__':
    main()
