#!/usr/bin/env python3
"""
Test Redis Connection for TRP Analytics
"""

import redis
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def test_redis_connection():
    """Test the Redis cloud connection"""
    try:
        # Connect to your Redis cloud instance
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", 6379))
        redis_username = os.getenv("REDIS_USERNAME", "default")
        redis_password = os.getenv("REDIS_PASSWORD")
        
        # Keep username as "default" if that's what's specified
        username = redis_username if redis_username == "default" else redis_username
        
        r = redis.Redis(
            host=redis_host,
            port=redis_port,
            username=username,
            password=redis_password,
            decode_responses=True
        )
        
        # Test basic operations
        print("🔄 Testing Redis connection...")
        
        # Ping test
        response = r.ping()
        print(f"✅ Ping successful: {response}")
        
        # Set/Get test
        test_key = "trp_test"
        test_value = {
            "message": "Hello from TRP Analytics!",
            "timestamp": datetime.now().isoformat(),
            "test_data": {
                "orders": 150,
                "revenue": 25000.50,
                "roas": 4.2
            }
        }
        
        # Store JSON data
        r.setex(test_key, 60, json.dumps(test_value))  # 60 seconds TTL
        print("✅ Data stored successfully")
        
        # Retrieve JSON data
        retrieved = r.get(test_key)
        if retrieved:
            parsed_data = json.loads(retrieved)
            print("✅ Data retrieved successfully:")
            print(f"   Message: {parsed_data['message']}")
            print(f"   Orders: {parsed_data['test_data']['orders']}")
            print(f"   Revenue: ₹{parsed_data['test_data']['revenue']:,.2f}")
            print(f"   ROAS: {parsed_data['test_data']['roas']}x")
        
        # Test key expiration
        ttl = r.ttl(test_key)
        print(f"✅ TTL working: {ttl} seconds remaining")
        
        # Clean up
        r.delete(test_key)
        print("✅ Cleanup completed")
        
        print("\n🎉 Redis connection test PASSED!")
        print("📋 Your Redis cloud instance is working perfectly")
        
        return True
        
    except redis.ConnectionError as e:
        print(f"❌ Redis connection failed: {str(e)}")
        print("💡 Check your Redis credentials and network connection")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False

def test_analytics_keys():
    """Test analytics-specific Redis operations"""
    try:
        # Extract Redis credentials
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", 6379))
        redis_username = os.getenv("REDIS_USERNAME", "default")
        redis_password = os.getenv("REDIS_PASSWORD")
        
        # Keep username as "default" if that's what's specified
        username = redis_username if redis_username == "default" else redis_username
        
        r = redis.Redis(
            host=redis_host,
            port=redis_port,
            username=username,
            password=redis_password,
            decode_responses=True
        )
        
        print("\n🔄 Testing analytics data structure...")
        
        # Sample daily analytics data
        sample_date = "2025-10-06"
        sample_analytics = {
            "total_orders": 45,
            "paid_orders": 42,
            "total_revenue": 67500.00,
            "gross_revenue": 71200.00,
            "avg_order_value": 1607.14,
            "ad_spend": 8500.00,
            "roas": 7.94,
            "top_products": [
                {"name": "CASIO AE 1200 LEATHER", "quantity": 15, "revenue": 29985.00},
                {"name": "BVL SERPENTINE ROSEGOLD", "quantity": 8, "revenue": 15992.00},
                {"name": "Cartier Baignoire Watch", "quantity": 6, "revenue": 14994.00}
            ]
        }
        
        # Store sample data
        analytics_key = f"trp_analytics:daily:{sample_date}"
        r.setex(analytics_key, 86400, json.dumps(sample_analytics))  # 24 hours
        print(f"✅ Stored sample analytics for {sample_date}")
        
        # Retrieve and verify
        retrieved = r.get(analytics_key)
        if retrieved:
            data = json.loads(retrieved)
            print("✅ Sample analytics retrieved:")
            print(f"   📦 Orders: {data['total_orders']} (Paid: {data['paid_orders']})")
            print(f"   💰 Revenue: ₹{data['total_revenue']:,.2f}")
            print(f"   📈 ROAS: {data['roas']}x")
            print(f"   🏆 Top Product: {data['top_products'][0]['name']}")
        
        # Test pattern matching
        pattern = "trp_analytics:daily:*"
        keys = r.keys(pattern)
        print(f"✅ Found {len(keys)} daily analytics keys")
        
        # Clean up
        r.delete(analytics_key)
        print("✅ Cleanup completed")
        
        print("\n🎉 Analytics Redis structure test PASSED!")
        
    except Exception as e:
        print(f"❌ Analytics test failed: {str(e)}")

if __name__ == "__main__":
    print("🚀 TRP ANALYTICS - REDIS CONNECTION TEST")
    print("="*50)
    
    # Test basic connection
    if test_redis_connection():
        # Test analytics structure
        test_analytics_keys()
    else:
        print("\n❌ Basic connection failed. Fix connection issues first.")
    
    print("\n" + "="*50)
    print("Test completed!")