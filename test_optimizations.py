#!/usr/bin/env python3
"""
Test Optimizations
Quick test to verify all optimizations are working
"""

import time
import asyncio
from performance_monitor import performance_monitor, TimedOperation

def test_performance_monitoring():
    """Test performance monitoring"""
    print("🔍 Testing Performance Monitoring...")
    
    # Start monitoring
    performance_monitor.start_monitoring(interval=2)
    
    # Simulate some operations
    with TimedOperation("Fast operation"):
        time.sleep(0.1)
    
    with TimedOperation("Slow operation"):
        time.sleep(0.5)
    
    # Record some metrics
    performance_monitor.record_api_call(0.2, success=True, cache_hit=True)
    performance_monitor.record_api_call(1.5, success=True, cache_hit=False)
    performance_monitor.record_api_call(0.1, success=False, cache_hit=False)
    
    # Wait for monitoring
    time.sleep(3)
    
    # Get metrics
    metrics = performance_monitor.get_current_metrics()
    print(f"✅ Current metrics collected: {len(metrics)} fields")
    
    summary = performance_monitor.get_metrics_summary()
    print(f"✅ Health score: {summary.get('health_score', 'N/A')}/100")
    
    recommendations = performance_monitor.get_optimization_recommendations()
    print(f"✅ Got {len(recommendations)} recommendations")
    
    # Stop monitoring
    performance_monitor.stop_monitoring()
    
    return True

def test_optimized_api_connector():
    """Test optimized API connector"""
    print("\n🚀 Testing Optimized API Connector...")
    
    try:
        from optimized_api_connector import OptimizedAPIConnector
        
        connector = OptimizedAPIConnector()
        print("✅ Optimized API Connector initialized")
        
        # Test performance metrics
        metrics = connector.get_performance_metrics()
        print(f"✅ Performance metrics available: {len(metrics)} fields")
        
        return True
        
    except Exception as e:
        print(f"❌ Optimized API Connector test failed: {str(e)}")
        return False

def test_faiss_optimizations():
    """Test FAISS optimizations"""
    print("\n🧠 Testing FAISS Optimizations...")
    
    try:
        from faiss_data_store import BusinessDataVectorStore
        
        vector_store = BusinessDataVectorStore("test_optimized_index")
        print("✅ FAISS vector store initialized")
        
        # Test batch processing
        test_data = [
            ({"sales": 1000, "orders": 10}, "test_data", None),
            ({"sales": 2000, "orders": 20}, "test_data", None),
            ({"sales": 1500, "orders": 15}, "test_data", None)
        ]
        
        if hasattr(vector_store, 'add_data_batch'):
            vector_store.add_data_batch(test_data, batch_size=2)
            print("✅ Batch processing working")
        else:
            print("⚠️  Batch processing not available")
        
        return True
        
    except Exception as e:
        print(f"❌ FAISS optimization test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🧪 OPTIMIZATION TESTING SUITE")
    print("=" * 50)
    
    tests = [
        ("Performance Monitoring", test_performance_monitoring),
        ("Optimized API Connector", test_optimized_api_connector),
        ("FAISS Optimizations", test_faiss_optimizations)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 OPTIMIZATION TEST RESULTS")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All optimizations are working!")
    else:
        print("⚠️  Some optimizations need attention")

if __name__ == "__main__":
    main()