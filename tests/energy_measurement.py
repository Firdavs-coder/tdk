import time
import psutil

class EnergyMeasurement:
    """Class to measure energy consumption and system resources"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.start_cpu_time = None
        self.end_cpu_time = None
        self.start_memory = None
        self.peak_memory = None
        self.process = psutil.Process()
    
    def start(self):
        """Start measurement"""
        self.start_time = time.time()
        self.start_cpu_time = self.process.cpu_times()
        self.start_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        self.peak_memory = self.start_memory
    
    def update_peak_memory(self):
        """Update peak memory if current usage is higher"""
        current_memory = self.process.memory_info().rss / 1024 / 1024
        if current_memory > self.peak_memory:
            self.peak_memory = current_memory
    
    def stop(self):
        """Stop measurement"""
        self.end_time = time.time()
        self.end_cpu_time = self.process.cpu_times()
        self.update_peak_memory()
    
    def get_results(self):
        """Calculate and return results"""
        total_time = self.end_time - self.start_time
        cpu_time = (self.end_cpu_time.user - self.start_cpu_time.user) + \
                   (self.end_cpu_time.system - self.start_cpu_time.system)
        
        # Estimate energy (simplified model)
        # Real implementation would use Intel RAPL via perf or pyRAPL
        # Assuming ~15 watts average power consumption per CPU second
        estimated_energy = cpu_time * 15  # joules
        
        return {
            'total_time': total_time,
            'cpu_time': cpu_time,
            'peak_memory_mb': self.peak_memory,
            'estimated_energy_joules': estimated_energy
        }

