#!/usr/bin/env python3
"""
Redis Cache Manager for TRP Analytics
Handles caching of API responses and business data
"""

import json
import redis
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

class RedisCache:
    """Redis cache manager for business analytics data"""
    
    def __init__(self):
        """Initialize Redis connection"""
        self.redis_host = os.getenv("REDIS_HOST", "localhost")
        self.redis_port = int(os.getenv("REDIS_PORT", 6379))
        self.redis_username = os.getenv("REDIS_USERNAME", "default")
        self.redis_password = os.getenv("REDIS_PASSWORD", None)
        self.redis_db = int(os.getenv("REDIS_DB", 0))
        self.cache_ttl = int(os.getenv("CACHE_TTL", 300))  # 5 minutes default
        
        self.redis_client = None
        self.connected = False
        
        self._connect()
    
    def _connect(self):
        """Establish Redis connection"""
        try:
            # Keep username as "default" if that's what's specified, otherwise use None for no username
            redis_username = self.redis_username if self.redis_username == "default" else (self.redis_username if self.redis_username else None)
            
            self.redis_client = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                username=redis_username,
                password=self.redis_password if self.redis_password else None,
                db=self.redis_db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            
            # Test connection
            self.redis_client.ping()
            self.connected = True
            print(f"✅ Redis connected: {self.redis_host}:{self.redis_port}")
            
        except redis.ConnectionError:
            print(f"⚠️  Redis not available at {self.redis_host}:{self.redis_port}")
            print("   Application will work without caching")
            self.connected = False
        except Exception as e:
            print(f"❌ Redis connection error: {str(e)}")
            self.connected = False
    
    def is_connected(self) -> bool:
        """Check if Redis is connected"""
        return self.connected and self.redis_client is not None
    
    def set_cache(self, key: str, data: Dict[str, Any], ttl: Optional[int] = None) -> bool:
        """Store data in Redis cache with data sanitization"""
        if not self.is_connected():
            return False
        
        try:
            # Sanitize sensitive data before caching
            sanitized_data = self._sanitize_data(data)
            
            cache_data = {
                "data": sanitized_data,
                "timestamp": datetime.now().isoformat(),
                "ttl": ttl or self.cache_ttl
            }
            
            json_data = json.dumps(cache_data, default=str)
            self.redis_client.setex(
                key, 
                ttl or self.cache_ttl, 
                json_data
            )
            
            print(f"📋 Cached: {key} (TTL: {ttl or self.cache_ttl}s)")
            return True
            
        except Exception as e:
            print(f"❌ Cache set error: {str(e)}")
            return False
    
    def _sanitize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove or mask sensitive data before caching"""
        if not isinstance(data, dict):
            return data
        
        sanitized = data.copy()
        
        # List of sensitive keys to mask
        sensitive_keys = [
            'customer_email', 'customer_phone', 'customer_address',
            'payment_details', 'credit_card', 'bank_details',
            'api_key', 'token', 'password', 'secret'
        ]
        
        for key, value in sanitized.items():
            # Mask sensitive keys
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                sanitized[key] = "[MASKED]"
            
            # Recursively sanitize nested dictionaries
            elif isinstance(value, dict):
                sanitized[key] = self._sanitize_data(value)
            
            # Sanitize lists of dictionaries
            elif isinstance(value, list) and value and isinstance(value[0], dict):
                sanitized[key] = [self._sanitize_data(item) for item in value]
        
        return sanitized
    
    def get_cache(self, key: str) -> Optional[Dict[str, Any]]:
        """Retrieve data from Redis cache"""
        if not self.is_connected():
            return None
        
        try:
            cached_data = self.redis_client.get(key)
            if not cached_data:
                return None
            
            cache_obj = json.loads(cached_data)
            
            # Check if cache is still valid
            cache_time = datetime.fromisoformat(cache_obj["timestamp"])
            ttl = cache_obj.get("ttl", self.cache_ttl)
            
            if datetime.now() - cache_time > timedelta(seconds=ttl):
                self.delete_cache(key)
                return None
            
            print(f"📋 Cache hit: {key}")
            return cache_obj["data"]
            
        except Exception as e:
            print(f"❌ Cache get error: {str(e)}")
            return None
    
    def delete_cache(self, key: str) -> bool:
        """Delete specific cache entry"""
        if not self.is_connected():
            return False
        
        try:
            result = self.redis_client.delete(key)
            if result:
                print(f"🗑️  Deleted cache: {key}")
            return bool(result)
        except Exception as e:
            print(f"❌ Cache delete error: {str(e)}")
            return False
    
    def clear_all_cache(self) -> bool:
        """Clear all cache entries"""
        if not self.is_connected():
            return False
        
        try:
            # Get all keys with our prefix
            keys = self.redis_client.keys("trp_analytics:*")
            if keys:
                self.redis_client.delete(*keys)
                print(f"🗑️  Cleared {len(keys)} cache entries")
            else:
                print("📋 No cache entries to clear")
            return True
        except Exception as e:
            print(f"❌ Cache clear error: {str(e)}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        if not self.is_connected():
            return {"connected": False, "keys": 0}
        
        try:
            keys = self.redis_client.keys("trp_analytics:*")
            info = self.redis_client.info()
            
            return {
                "connected": True,
                "keys": len(keys),
                "memory_used": info.get("used_memory_human", "N/A"),
                "uptime": info.get("uptime_in_seconds", 0),
                "redis_version": info.get("redis_version", "Unknown")
            }
        except Exception as e:
            print(f"❌ Cache stats error: {str(e)}")
            return {"connected": False, "error": str(e)}
    
    def cache_key(self, prefix: str, *args) -> str:
        """Generate cache key with consistent format"""
        key_parts = [str(arg) for arg in args if arg is not None]
        return f"trp_analytics:{prefix}:{':'.join(key_parts)}"
    
    def security_check(self) -> Dict[str, Any]:
        """Perform security check on Redis configuration"""
        if not self.is_connected():
            return {"status": "disconnected", "secure": True, "message": "Redis not connected - no security risks"}
        
        try:
            security_status = {
                "status": "connected",
                "secure": True,
                "issues": [],
                "recommendations": []
            }
            
            # Check if password is set
            try:
                info = self.redis_client.info()
                if not self.redis_password:
                    security_status["issues"].append("No Redis password set")
                    security_status["recommendations"].append("Set REDIS_PASSWORD in .env file")
                    security_status["secure"] = False
            except:
                pass
            
            # Check for external binding (basic check)
            if self.redis_host != "localhost" and self.redis_host != "127.0.0.1":
                security_status["issues"].append(f"Redis host is {self.redis_host} (not localhost)")
                security_status["recommendations"].append("Use localhost or 127.0.0.1 for Redis host")
                security_status["secure"] = False
            
            # Check cache TTL
            if self.cache_ttl > 3600:  # More than 1 hour
                security_status["issues"].append(f"Cache TTL is {self.cache_ttl}s (very long)")
                security_status["recommendations"].append("Consider shorter cache TTL for sensitive data")
            
            # Check for cached keys
            keys = self.redis_client.keys("trp_analytics:*")
            security_status["cached_keys"] = len(keys)
            
            if security_status["secure"]:
                security_status["message"] = "Redis configuration appears secure"
            else:
                security_status["message"] = f"Found {len(security_status['issues'])} security issues"
            
            return security_status
            
        except Exception as e:
            return {
                "status": "error",
                "secure": False,
                "message": f"Security check failed: {str(e)}"
            }

# Cache key constants
class CacheKeys:
    SHOPIFY_CURRENT = "shopify:current"
    SHOPIFY_MONTHLY = "shopify:monthly"
    SHIPROCKET_CURRENT = "shiprocket:current"
    SHIPROCKET_MONTHLY = "shiprocket:monthly"
    META_CURRENT = "meta:current"
    META_MONTHLY = "meta:monthly"
    AI_INSIGHTS = "ai:insights"
    BUSINESS_SUMMARY = "business:summary"

# Global cache instance
cache = RedisCache()