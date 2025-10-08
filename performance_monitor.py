#!/usr/bin/env python3
"""
Performance Monitor for Business Analytics
Tracks memory usage, API performance, and system metrics
"""

import psutil
import time
import json
from datetime import datetime
from typing import Dict, Any, List
import threading
import logging
from dataclasses import dataclass, asdict

@dataclass
class PerformanceMetrics:
    """Performance metrics data structure"""
    timestamp: str
    memory_usage_mb: float
    memory_percent: float
    cpu_percent: float
    api_calls_count: int
    cache_hit_rate: float
    avg_response_time: float
    active_connections: int
    errors_count: int

class PerformanceMonitor:
    """Real-time performance monitoring system"""
    
    def __init__(self, log_file: str = "performance.log"):
        self.log_file = log_file
        self.metrics_history: List[PerformanceMetrics] = []
        self.monitoring = False
        self.monitor_thread = None
        
        # Performance counters
        self.api_calls = 0
        self.cache_hits = 0
        self.errors = 0
        self.response_times = []
        self.active_connections = 0
        
        # Setup logging
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Thread lock for thread-safe operations
        self._lock = threading.Lock()
    
    def start_monitoring(self, interval: int = 30):
        """Start continuous performance monitoring"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        self.logger.info("Performance monitoring started")
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        self.logger.info("Performance monitoring stopped")
    
    def _monitor_loop(self, interval: int):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                metrics = self._collect_metrics()
                self._store_metrics(metrics)
                self._check_alerts(metrics)
                time.sleep(interval)
            except Exception as e:
                self.logger.error(f"Monitoring error: {str(e)}")
    
    def _collect_metrics(self) -> PerformanceMetrics:
        """Collect current system metrics"""
        with self._lock:
            # System metrics
            memory = psutil.virtual_memory()
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Application metrics
            cache_hit_rate = (self.cache_hits / max(self.api_calls, 1)) * 100
            avg_response_time = sum(self.response_times) / max(len(self.response_times), 1)
            
            metrics = PerformanceMetrics(
                timestamp=datetime.now().isoformat(),
                memory_usage_mb=memory.used / 1024 / 1024,
                memory_percent=memory.percent,
                cpu_percent=cpu_percent,
                api_calls_count=self.api_calls,
                cache_hit_rate=cache_hit_rate,
                avg_response_time=avg_response_time,
                active_connections=self.active_connections,
                errors_count=self.errors
            )
            
            return metrics
    
    def _store_metrics(self, metrics: PerformanceMetrics):
        """Store metrics in history"""
        self.metrics_history.append(metrics)
        
        # Keep only last 100 entries to prevent memory bloat
        if len(self.metrics_history) > 100:
            self.metrics_history = self.metrics_history[-100:]
        
        # Log metrics
        self.logger.info(f"Metrics: {asdict(metrics)}")
    
    def _check_alerts(self, metrics: PerformanceMetrics):
        """Check for performance alerts"""
        alerts = []
        
        # Memory alerts
        if metrics.memory_percent > 80:
            alerts.append(f"High memory usage: {metrics.memory_percent:.1f}%")
        
        # CPU alerts
        if metrics.cpu_percent > 80:
            alerts.append(f"High CPU usage: {metrics.cpu_percent:.1f}%")
        
        # Response time alerts
        if metrics.avg_response_time > 5.0:
            alerts.append(f"Slow response time: {metrics.avg_response_time:.2f}s")
        
        # Cache hit rate alerts
        if metrics.cache_hit_rate < 50 and metrics.api_calls_count > 10:
            alerts.append(f"Low cache hit rate: {metrics.cache_hit_rate:.1f}%")
        
        # Error rate alerts
        error_rate = (metrics.errors_count / max(metrics.api_calls_count, 1)) * 100
        if error_rate > 10:
            alerts.append(f"High error rate: {error_rate:.1f}%")
        
        # Log alerts
        for alert in alerts:
            self.logger.warning(f"ALERT: {alert}")
    
    def record_api_call(self, response_time: float, success: bool = True, cache_hit: bool = False):
        """Record an API call for metrics"""
        with self._lock:
            self.api_calls += 1
            self.response_times.append(response_time)
            
            if cache_hit:
                self.cache_hits += 1
            
            if not success:
                self.errors += 1
            
            # Keep only last 100 response times
            if len(self.response_times) > 100:
                self.response_times = self.response_times[-100:]
    
    def record_connection(self, active: bool = True):
        """Record active connection count"""
        with self._lock:
            if active:
                self.active_connections += 1
            else:
                self.active_connections = max(0, self.active_connections - 1)
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return asdict(self._collect_metrics())
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get performance metrics summary"""
        if not self.metrics_history:
            return {"error": "No metrics available"}
        
        recent_metrics = self.metrics_history[-10:]  # Last 10 entries
        
        return {
            "current": asdict(self.metrics_history[-1]),
            "averages": {
                "memory_percent": sum(m.memory_percent for m in recent_metrics) / len(recent_metrics),
                "cpu_percent": sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics),
                "cache_hit_rate": sum(m.cache_hit_rate for m in recent_metrics) / len(recent_metrics),
                "avg_response_time": sum(m.avg_response_time for m in recent_metrics) / len(recent_metrics),
            },
            "totals": {
                "api_calls": self.api_calls,
                "cache_hits": self.cache_hits,
                "errors": self.errors,
                "active_connections": self.active_connections
            },
            "health_score": self._calculate_health_score()
        }
    
    def _calculate_health_score(self) -> int:
        """Calculate overall system health score (0-100)"""
        if not self.metrics_history:
            return 50
        
        latest = self.metrics_history[-1]
        score = 100
        
        # Deduct points for high resource usage
        if latest.memory_percent > 80:
            score -= 20
        elif latest.memory_percent > 60:
            score -= 10
        
        if latest.cpu_percent > 80:
            score -= 20
        elif latest.cpu_percent > 60:
            score -= 10
        
        # Deduct points for slow response times
        if latest.avg_response_time > 5:
            score -= 15
        elif latest.avg_response_time > 2:
            score -= 5
        
        # Deduct points for low cache hit rate
        if latest.cache_hit_rate < 30:
            score -= 15
        elif latest.cache_hit_rate < 50:
            score -= 5
        
        # Deduct points for errors
        error_rate = (latest.errors_count / max(latest.api_calls_count, 1)) * 100
        if error_rate > 10:
            score -= 20
        elif error_rate > 5:
            score -= 10
        
        return max(0, score)
    
    def export_metrics(self, filename: str = None) -> str:
        """Export metrics to JSON file"""
        if not filename:
            filename = f"metrics_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        export_data = {
            "export_time": datetime.now().isoformat(),
            "summary": self.get_metrics_summary(),
            "history": [asdict(m) for m in self.metrics_history]
        }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        return filename
    
    def get_optimization_recommendations(self) -> List[str]:
        """Get performance optimization recommendations"""
        recommendations = []
        
        if not self.metrics_history:
            return ["Start monitoring to get recommendations"]
        
        latest = self.metrics_history[-1]
        
        # Memory recommendations
        if latest.memory_percent > 70:
            recommendations.append("Consider implementing data pagination to reduce memory usage")
            recommendations.append("Add garbage collection optimization")
        
        # Response time recommendations
        if latest.avg_response_time > 3:
            recommendations.append("Implement async API calls for better performance")
            recommendations.append("Consider adding connection pooling")
        
        # Cache recommendations
        if latest.cache_hit_rate < 60:
            recommendations.append("Increase cache TTL for frequently accessed data")
            recommendations.append("Implement smarter caching strategies")
        
        # Error rate recommendations
        error_rate = (latest.errors_count / max(latest.api_calls_count, 1)) * 100
        if error_rate > 5:
            recommendations.append("Add retry mechanisms for failed API calls")
            recommendations.append("Implement better error handling")
        
        # Connection recommendations
        if latest.active_connections > 50:
            recommendations.append("Implement connection pooling")
            recommendations.append("Add connection timeout management")
        
        return recommendations if recommendations else ["System is performing well!"]

# Global performance monitor instance
performance_monitor = PerformanceMonitor()

# Context manager for timing operations
class TimedOperation:
    """Context manager for timing operations"""
    
    def __init__(self, operation_name: str = "operation"):
        self.operation_name = operation_name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        success = exc_type is None
        
        performance_monitor.record_api_call(duration, success)
        
        if success:
            print(f"✅ {self.operation_name} completed in {duration:.2f}s")
        else:
            print(f"❌ {self.operation_name} failed after {duration:.2f}s")

# Example usage
if __name__ == "__main__":
    print("🔍 PERFORMANCE MONITOR TEST")
    print("=" * 40)
    
    # Start monitoring
    performance_monitor.start_monitoring(interval=5)
    
    # Simulate some operations
    with TimedOperation("Test API call"):
        time.sleep(1)  # Simulate API call
    
    with TimedOperation("Test cache operation"):
        performance_monitor.record_api_call(0.1, success=True, cache_hit=True)
    
    # Get metrics
    metrics = performance_monitor.get_current_metrics()
    print(f"📊 Current metrics: {metrics}")
    
    # Get recommendations
    recommendations = performance_monitor.get_optimization_recommendations()
    print(f"💡 Recommendations: {recommendations}")
    
    # Stop monitoring
    time.sleep(2)
    performance_monitor.stop_monitoring()
    
    print("✅ Performance monitoring test complete!")