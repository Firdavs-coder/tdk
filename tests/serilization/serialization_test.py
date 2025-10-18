import json
import time
import psutil
from energy_measurement import EnergyMeasurement
from data_models import generate_sample_data

# Try to import optional faster JSON libraries
try:
    import orjson
    HAS_ORJSON = True
except ImportError:
    HAS_ORJSON = False
    print("Warning: orjson not installed. Install with: pip install orjson")

try:
    import ujson
    HAS_UJSON = True
except ImportError:
    HAS_UJSON = False
    print("Warning: ujson not installed. Install with: pip install ujson")

try:
    import msgpack
    HAS_MSGPACK = True
except ImportError:
    HAS_MSGPACK = False
    print("Warning: msgpack not installed. Install with: pip install msgpack")

class SerializationTester:
    """Test serialization performance for different formats"""
    
    def __init__(self):
        self.users, self.posts, self.comments, self.likes = generate_sample_data()
        self.process = psutil.Process()
    
    def prepare_test_data(self, size='medium'):
        """Prepare test data"""
        if size == 'small':
            return {
                'id': self.users[0].id,
                'name': self.users[0].name,
                'email': self.users[0].email,
                'address': self.users[0].address,
                'phone': self.users[0].phone,
                'profile_bio': self.users[0].profile_bio
            }
        elif size == 'medium':
            return [{
                'id': u.id,
                'name': u.name,
                'email': u.email,
                'address': u.address,
                'phone': u.phone,
                'profile_bio': u.profile_bio
            } for u in self.users[:100]]
        elif size == 'large':
            return [{
                'id': u.id,
                'name': u.name,
                'email': u.email,
                'address': u.address,
                'phone': u.phone,
                'profile_bio': u.profile_bio
            } for u in self.users]
    
    def test_standard_json(self, data, iterations=1000):
        """Test standard library json"""
        print("\n[Standard JSON] Testing...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        serialize_times = []
        deserialize_times = []
        
        for i in range(iterations):
            # Serialize
            start = time.time()
            serialized = json.dumps(data)
            serialize_times.append(time.time() - start)
            
            # Deserialize
            start = time.time()
            deserialized = json.loads(serialized)
            deserialize_times.append(time.time() - start)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_serialize = sum(serialize_times) / len(serialize_times) * 1000  # ms
        avg_deserialize = sum(deserialize_times) / len(deserialize_times) * 1000  # ms
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Avg serialize time: {avg_serialize:.4f} ms")
        print(f"Avg deserialize time: {avg_deserialize:.4f} ms")
        
        return {
            **results,
            'avg_serialize_ms': avg_serialize,
            'avg_deserialize_ms': avg_deserialize
        }
    
    def test_orjson(self, data, iterations=1000):
        """Test orjson (faster JSON library)"""
        if not HAS_ORJSON:
            print("\n[orjson] SKIPPED - not installed")
            return None
        
        print("\n[orjson] Testing...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        serialize_times = []
        deserialize_times = []
        
        for i in range(iterations):
            # Serialize
            start = time.time()
            serialized = orjson.dumps(data)
            serialize_times.append(time.time() - start)
            
            # Deserialize
            start = time.time()
            deserialized = orjson.loads(serialized)
            deserialize_times.append(time.time() - start)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_serialize = sum(serialize_times) / len(serialize_times) * 1000  # ms
        avg_deserialize = sum(deserialize_times) / len(deserialize_times) * 1000  # ms
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Avg serialize time: {avg_serialize:.4f} ms")
        print(f"Avg deserialize time: {avg_deserialize:.4f} ms")
        
        return {
            **results,
            'avg_serialize_ms': avg_serialize,
            'avg_deserialize_ms': avg_deserialize
        }
    
    def test_ujson(self, data, iterations=1000):
        """Test ujson (ultra JSON)"""
        if not HAS_UJSON:
            print("\n[ujson] SKIPPED - not installed")
            return None
        
        print("\n[ujson] Testing...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        serialize_times = []
        deserialize_times = []
        
        for i in range(iterations):
            # Serialize
            start = time.time()
            serialized = ujson.dumps(data)
            serialize_times.append(time.time() - start)
            
            # Deserialize
            start = time.time()
            deserialized = ujson.loads(serialized)
            deserialize_times.append(time.time() - start)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_serialize = sum(serialize_times) / len(serialize_times) * 1000  # ms
        avg_deserialize = sum(deserialize_times) / len(deserialize_times) * 1000  # ms
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Avg serialize time: {avg_serialize:.4f} ms")
        print(f"Avg deserialize time: {avg_deserialize:.4f} ms")
        
        return {
            **results,
            'avg_serialize_ms': avg_serialize,
            'avg_deserialize_ms': avg_deserialize
        }
    
    def test_msgpack(self, data, iterations=1000):
        """Test msgpack (binary format)"""
        if not HAS_MSGPACK:
            print("\n[MessagePack] SKIPPED - not installed")
            return None
        
        print("\n[MessagePack] Testing...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        serialize_times = []
        deserialize_times = []
        
        for i in range(iterations):
            # Serialize
            start = time.time()
            serialized = msgpack.packb(data)
            serialize_times.append(time.time() - start)
            
            # Deserialize
            start = time.time()
            deserialized = msgpack.unpackb(serialized)
            deserialize_times.append(time.time() - start)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        avg_serialize = sum(serialize_times) / len(serialize_times) * 1000  # ms
        avg_deserialize = sum(deserialize_times) / len(deserialize_times) * 1000  # ms
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Avg serialize time: {avg_serialize:.4f} ms")
        print(f"Avg deserialize time: {avg_deserialize:.4f} ms")
        
        return {
            **results,
            'avg_serialize_ms': avg_serialize,
            'avg_deserialize_ms': avg_deserialize
        }
    
    def run_serialization_tests(self, payload_size='medium', iterations=1000):
        """Run all serialization tests"""
        print("=" * 60)
        print(f"Serialization Performance Tests - Payload: {payload_size.upper()}")
        print("=" * 60)
        
        data = self.prepare_test_data(payload_size)
        
        results = {}
        
        # Test standard JSON
        results['standard_json'] = self.test_standard_json(data, iterations)
        
        # Test orjson
        orjson_result = self.test_orjson(data, iterations)
        if orjson_result:
            results['orjson'] = orjson_result
        
        # Test ujson
        ujson_result = self.test_ujson(data, iterations)
        if ujson_result:
            results['ujson'] = ujson_result
        
        # Test msgpack
        msgpack_result = self.test_msgpack(data, iterations)
        if msgpack_result:
            results['msgpack'] = msgpack_result
        
        # Summary
        print("\n" + "=" * 60)
        print("SERIALIZATION TEST SUMMARY")
        print("=" * 60)
        
        baseline_energy = results['standard_json']['estimated_energy_joules']
        baseline_serialize = results['standard_json']['avg_serialize_ms']
        baseline_deserialize = results['standard_json']['avg_deserialize_ms']
        
        for name, result in results.items():
            if result:
                energy_diff = ((result['estimated_energy_joules'] - baseline_energy) / baseline_energy * 100) if baseline_energy > 0 else 0
                serialize_diff = ((result['avg_serialize_ms'] - baseline_serialize) / baseline_serialize * 100) if baseline_serialize > 0 else 0
                deserialize_diff = ((result['avg_deserialize_ms'] - baseline_deserialize) / baseline_deserialize * 100) if baseline_deserialize > 0 else 0
                
                print(f"\n{name.upper()}:")
                print(f"  Energy: {result['estimated_energy_joules']:.2f} J ({energy_diff:+.1f}% vs JSON)")
                print(f"  CPU time: {result['cpu_time']:.2f} s")
                print(f"  Serialize: {result['avg_serialize_ms']:.4f} ms ({serialize_diff:+.1f}% vs JSON)")
                print(f"  Deserialize: {result['avg_deserialize_ms']:.4f} ms ({deserialize_diff:+.1f}% vs JSON)")
        
        return results

def main():
    """Main test runner"""
    tester = SerializationTester()
    
    print("Testing serialization performance")
    print("\nThis will test:")
    print("- Standard JSON (baseline)")
    print("- orjson (optimized JSON)")
    print("- ujson (ultra JSON)")
    print("- MessagePack (binary format)")
    print("\nStarting tests...\n")
    
    # Test with medium payload
    print("\n### MEDIUM PAYLOAD TEST (100 Users) ###")
    results_medium = tester.run_serialization_tests('medium', iterations=1000)
    
    # Test with large payload
    print("\n\n### LARGE PAYLOAD TEST (1000 Users) ###")
    results_large = tester.run_serialization_tests('large', iterations=100)
    
    print("\n" + "=" * 60)
    print("ALL SERIALIZATION TESTS COMPLETED")
    print("=" * 60)

if __name__ == '__main__':
    main()