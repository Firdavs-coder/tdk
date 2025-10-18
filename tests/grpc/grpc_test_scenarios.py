import time
import sys
from energy_measurement import EnergyMeasurement
from grpc_client_test import GrpcClient

class GrpcTester:
    """Test runner for gRPC energy efficiency experiments"""
    
    def __init__(self, host='localhost:50051'):
        self.client = GrpcClient(host)
        self.api_type = "gRPC"
    
    def scenario_1_simple_retrieval(self, num_requests=10000):
        """Scenario 1: Fetch basic user data"""
        print(f"\n[{self.api_type}] Running Scenario 1: Simple Retrieval")
        print(f"Fetching user data {num_requests} times...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        latencies = []
        
        for i in range(num_requests):
            start = time.time()
            user = self.client.get_user(i % 1000)
            latencies.append((time.time() - start) * 1000)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        import statistics
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Average latency: {statistics.mean(latencies):.2f} ms")
        
        return results
    
    def scenario_2_large_payload(self, num_records=1000):
        """Scenario 2: Fetch large number of records"""
        print(f"\n[{self.api_type}] Running Scenario 2: Large Payload")
        print(f"Fetching {num_records} records...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        users = self.client.get_users(num_records)
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Records fetched: {len(users)}")
        
        return results
    
    def scenario_3_nested_query(self, user_id=1):
        """Scenario 3: Complex nested query"""
        print(f"\n[{self.api_type}] Running Scenario 3: Complex Nested Query")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        nested_data = self.client.get_nested_user(user_id)
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        
        return results
    
    def scenario_4_partial_selection(self, num_requests=10000):
        """Scenario 4: Partial field selection"""
        print(f"\n[{self.api_type}] Running Scenario 4: Partial Field Selection")
        print(f"Fetching only ID and name {num_requests} times...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        for i in range(num_requests):
            user = self.client.get_partial_user(i % 1000)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        
        return results
    
    def run_all_scenarios(self):
        """Run all test scenarios"""
        print("=" * 60)
        print("Testing gRPC API")
        print("=" * 60)
        
        results = {
            'scenario_1': self.scenario_1_simple_retrieval(num_requests=1000),
            'scenario_2': self.scenario_2_large_payload(num_records=1000),
            'scenario_3': self.scenario_3_nested_query(user_id=1),
            'scenario_4': self.scenario_4_partial_selection(num_requests=1000),
        }
        
        print(f"\n{'=' * 60}")
        print("gRPC Test Summary")
        print(f"{'=' * 60}")
        
        for scenario_name, scenario_results in results.items():
            print(f"\n{scenario_name}:")
            print(f"  Energy: {scenario_results['estimated_energy_joules']:.2f} J")
            print(f"  CPU time: {scenario_results['cpu_time']:.2f} s")
            print(f"  Memory: {scenario_results['peak_memory_mb']:.2f} MB")
        
        self.client.close()
        return results

if __name__ == "__main__":
    print("Starting gRPC tests...")
    print("Make sure gRPC server is running on port 50051!")
    print("\nPress Enter to continue...")
    input()
    
    tester = GrpcTester()
    tester.run_all_scenarios()

