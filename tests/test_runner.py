import requests
import time
import statistics
from energy_measurement import EnergyMeasurement

class APITester:
    """Test runner for API energy efficiency experiments"""
    
    def __init__(self, api_type, base_url):
        self.api_type = api_type
        self.base_url = base_url
    
    def scenario_1_simple_retrieval(self, num_requests=10000):
        """Scenario 1: Fetch basic user data"""
        print(f"\n[{self.api_type}] Running Scenario 1: Simple Retrieval")
        print(f"Fetching user data {num_requests} times...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        latencies = []
        network_bytes = 0
        
        for i in range(num_requests):
            start = time.time()
            
            if self.api_type == "REST":
                response = requests.get(f"{self.base_url}/api/users/{i % 1000}")
                network_bytes += len(response.content)
            
            elif self.api_type == "GraphQL":
                query = """
                query {
                    user(userId: %d) {
                        id
                        name
                        email
                    }
                }
                """ % (i % 1000)
                response = requests.post(
                    f"{self.base_url}/graphql",
                    json={'query': query}
                )
                network_bytes += len(response.content)
            
            latencies.append((time.time() - start) * 1000)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Average latency: {statistics.mean(latencies):.2f} ms")
        print(f"Network transferred: {network_bytes / 1024 / 1024:.2f} MB")
        
        return results
    
    def scenario_2_large_payload(self, num_records=1000):
        """Scenario 2: Fetch large number of records"""
        print(f"\n[{self.api_type}] Running Scenario 2: Large Payload")
        print(f"Fetching {num_records} records...")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        network_bytes = 0
        
        if self.api_type == "REST":
            response = requests.get(f"{self.base_url}/api/users?limit={num_records}")
            network_bytes = len(response.content)
        
        elif self.api_type == "GraphQL":
            query = """
            query {
                users(limit: %d) {
                    id
                    name
                    email
                    address
                    phone
                    profileBio
                }
            }
            """ % num_records
            response = requests.post(
                f"{self.base_url}/graphql",
                json={'query': query}
            )
            network_bytes = len(response.content)
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Network transferred: {network_bytes / 1024 / 1024:.2f} MB")
        
        return results
    
    def scenario_3_nested_query(self, user_id=1):
        """Scenario 3: Complex nested query"""
        print(f"\n[{self.api_type}] Running Scenario 3: Complex Nested Query")
        
        measurement = EnergyMeasurement()
        measurement.start()
        
        if self.api_type == "REST":
            user_resp = requests.get(f"{self.base_url}/api/users/{user_id}")
            posts_resp = requests.get(f"{self.base_url}/api/users/{user_id}/posts")
            
            for post in posts_resp.json()[:5]:  # Limit to 5 posts
                comments_resp = requests.get(
                    f"{self.base_url}/api/posts/{post['id']}/comments"
                )
        
        elif self.api_type == "GraphQL":
            query = """
            query {
                userWithPosts(userId: %d) {
                    id
                    name
                    email
                    posts {
                        id
                        title
                        content
                        comments {
                            id
                            text
                            likesCount
                        }
                    }
                }
            }
            """ % user_id
            response = requests.post(
                f"{self.base_url}/graphql",
                json={'query': query}
            )
        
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
        
        network_bytes = 0
        
        for i in range(num_requests):
            if self.api_type == "REST":
                response = requests.get(f"{self.base_url}/api/users/{i % 1000}")
                network_bytes += len(response.content)
            
            elif self.api_type == "GraphQL":
                query = """
                query {
                    user(userId: %d) {
                        id
                        name
                    }
                }
                """ % (i % 1000)
                response = requests.post(
                    f"{self.base_url}/graphql",
                    json={'query': query}
                )
                network_bytes += len(response.content)
            
            if i % 100 == 0:
                measurement.update_peak_memory()
        
        measurement.stop()
        results = measurement.get_results()
        
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"CPU time: {results['cpu_time']:.2f} seconds")
        print(f"Peak memory: {results['peak_memory_mb']:.2f} MB")
        print(f"Estimated energy: {results['estimated_energy_joules']:.2f} joules")
        print(f"Network transferred: {network_bytes / 1024 / 1024:.2f} MB")
        
        return results

def run_all_tests():
    """Run all test scenarios for each API type"""
    
    print("=" * 60)
    print("API Energy Efficiency Test Suite")
    print("=" * 60)
    
    apis = [
        # ("REST", "http://localhost:5000"),
        ("GraphQL", "http://localhost:5001"),
    ]
    
    all_results = {}
    
    for api_type, base_url in apis:
        print(f"\n{'=' * 60}")
        print(f"Testing {api_type} API")
        print(f"{'=' * 60}")
        
        tester = APITester(api_type, base_url)
        
        all_results[api_type] = {
            'scenario_1': tester.scenario_1_simple_retrieval(num_requests=1000),
            'scenario_2': tester.scenario_2_large_payload(num_records=1000),
            'scenario_3': tester.scenario_3_nested_query(user_id=1),
            'scenario_4': tester.scenario_4_partial_selection(num_requests=1000),
        }
        
        print("\nWaiting 5 seconds before next API test...")
        time.sleep(5)
    
    print(f"\n{'=' * 60}")
    print("SUMMARY OF RESULTS")
    print(f"{'=' * 60}")
    
    for api_type, scenarios in all_results.items():
        print(f"\n{api_type}:")
        for scenario_name, results in scenarios.items():
            print(f"  {scenario_name}:")
            print(f"    Energy: {results['estimated_energy_joules']:.2f} J")
            print(f"    CPU time: {results['cpu_time']:.2f} s")
            print(f"    Memory: {results['peak_memory_mb']:.2f} MB")

if __name__ == "__main__":
    print("Starting tests...")
    print("Make sure both REST and GraphQL servers are running!")
    print("REST: http://localhost:5000")
    print("GraphQL: http://localhost:5001")
    print("\nPress Enter to continue...")
    input()
    
    run_all_tests()

