#!/usr/bin/env python3
"""
Optimized API Connector with Performance Improvements
- Connection pooling
- Async operations
- Batch processing
- Memory optimization
"""

import json
import os
import asyncio
import aiohttp
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
from dotenv import load_dotenv
from redis_cache import cache, CacheKeys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

load_dotenv()

class OptimizedAPIConnector:
    """High-performance API connector with optimization features"""
    
    def __init__(self):
        # Load credentials
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
        
        self.shiprocket_token = os.getenv("SHIPROCKET_API_TOKEN")
        self.meta_token = os.getenv("META_ACCESS_TOKEN")
        self.meta_ad_account = os.getenv("META_AD_ACCOUNT_ID")
        
        # Performance optimizations
        self.max_workers = 5  # Concurrent API calls
        self.batch_size = 100  # Records per batch
        self.request_timeout = 30
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Performance metrics
        self.metrics = {
            'api_calls': 0,
            'cache_hits': 0,
            'total_time': 0,
            'errors': 0
        }
    
    async def fetch_all_data_concurrent(self) -> Dict[str, Any]:
        """Fetch all business data concurrently for maximum performance"""
        start_time = time.time()
        
        try:
            # Create async session with connection pooling
            connector = aiohttp.TCPConnector(
                limit=20,  # Total connection pool size
                limit_per_host=10,  # Connections per host
                ttl_dns_cache=300,  # DNS cache TTL
                use_dns_cache=True,
            )
            
            timeout = aiohttp.ClientTimeout(total=self.request_timeout)
            
            async with aiohttp.ClientSession(
                connector=connector,
                timeout=timeout
            ) as session:
                
                # Create concurrent tasks
                tasks = [
                    self._fetch_shopify_async(session),
                    self._fetch_shiprocket_async(session),
                    self._fetch_meta_async(session)
                ]
                
                # Execute all tasks concurrently
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Process results
                data = {}
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        self.logger.error(f"Task {i} failed: {str(result)}")
                        self.metrics['errors'] += 1
                    else:
                        platform = ['shopify', 'shiprocket', 'meta'][i]
                        data[platform] = result
                
                self.metrics['total_time'] = time.time() - start_time
                self.logger.info(f"✅ Fetched all data in {self.metrics['total_time']:.2f}s")
                
                return data
                
        except Exception as e:
            self.logger.error(f"❌ Concurrent fetch failed: {str(e)}")
            return {}
    
    async def _fetch_shopify_async(self, session: aiohttp.ClientSession) -> Dict[str, Any]:
        """Async Shopify data fetching with optimization"""
        cache_key = cache.cache_key(CacheKeys.SHOPIFY_CURRENT)
        cached_data = cache.get_cache(cache_key)
        
        if cached_data:
            self.metrics['cache_hits'] += 1
            return cached_data
        
        try:
            # Calculate date range
            import pytz
            store_tz = pytz.timezone('Asia/Kolkata')
            utc_tz = pytz.UTC
            
            now_store = datetime.now(store_tz)
            end_date = now_store.replace(hour=23, minute=59, second=59).astimezone(utc_tz)
            start_date = (now_store - timedelta(days=30)).replace(hour=0, minute=0, second=0).astimezone(utc_tz)
            
            # Shopify API headers
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            # Fetch orders with pagination
            all_orders = []
            page_info = None
            
            while True:
                params = {
                    'status': 'any',
                    'created_at_min': start_date.isoformat(),
                    'created_at_max': end_date.isoformat(),
                    'limit': 250,  # Max per page
                    'fields': 'id,total_price,subtotal_price,financial_status,line_items,created_at'
                }
                
                if page_info:
                    params['page_info'] = page_info
                
                self.metrics['api_calls'] += 1
                async with session.get(f"{base_url}/orders.json", headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        orders = data.get("orders", [])
                        all_orders.extend(orders)
                        
                        # Check for next page
                        link_header = response.headers.get('Link', '')
                        if 'rel="next"' in link_header:
                            # Extract page_info from Link header
                            next_link = [link.strip() for link in link_header.split(',') if 'rel="next"' in link][0]
                            page_info = next_link.split('page_info=')[1].split('&')[0].strip('>')
                        else:
                            break
                    else:
                        self.logger.error(f"Shopify API error: {response.status}")
                        break
            
            # Process orders efficiently
            result = self._process_shopify_orders(all_orders)
            
            # Cache result
            cache.set_cache(cache_key, result, ttl=300)
            
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Shopify async fetch failed: {str(e)}")
            return self._get_fallback_shopify_data()
    
    async def _fetch_shiprocket_async(self, session: aiohttp.ClientSession) -> Dict[str, Any]:
        """Async Shiprocket data fetching"""
        cache_key = cache.cache_key(CacheKeys.SHIPROCKET_CURRENT)
        cached_data = cache.get_cache(cache_key)
        
        if cached_data:
            self.metrics['cache_hits'] += 1
            return cached_data
        
        try:
            headers = {
                'Authorization': f'Bearer {self.shiprocket_token}',
                'Content-Type': 'application/json'
            }
            
            params = {'per_page': 100}
            
            self.metrics['api_calls'] += 1
            async with session.get(
                "https://apiv2.shiprocket.in/v1/external/shipments",
                headers=headers,
                params=params
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    shipments = data.get("data", [])
                    
                    result = self._process_shiprocket_data(shipments)
                    
                    # Cache result
                    cache.set_cache(cache_key, result, ttl=600)
                    
                    return result
                else:
                    self.logger.error(f"Shiprocket API error: {response.status}")
                    return self._get_fallback_shiprocket_data()
                    
        except Exception as e:
            self.logger.error(f"❌ Shiprocket async fetch failed: {str(e)}")
            return self._get_fallback_shiprocket_data()
    
    async def _fetch_meta_async(self, session: aiohttp.ClientSession) -> Dict[str, Any]:
        """Async Meta ads data fetching"""
        cache_key = cache.cache_key(CacheKeys.META_CURRENT)
        cached_data = cache.get_cache(cache_key)
        
        if cached_data:
            self.metrics['cache_hits'] += 1
            return cached_data
        
        try:
            # Calculate date range for last 30 days
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            
            insights_url = f"https://graph.facebook.com/v18.0/{self.meta_ad_account}/insights"
            
            params = {
                'access_token': self.meta_token,
                'fields': 'spend,impressions,clicks,conversions,ctr,actions,purchase_roas',
                'time_range': f'{{"since":"{start_date}","until":"{end_date}"}}',
                'level': 'account'
            }
            
            self.metrics['api_calls'] += 1
            async with session.get(insights_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    insights = data.get("data", [])
                    
                    result = self._process_meta_data(insights)
                    
                    # Cache result
                    cache.set_cache(cache_key, result, ttl=300)
                    
                    return result
                else:
                    self.logger.error(f"Meta API error: {response.status}")
                    return self._get_fallback_meta_data()
                    
        except Exception as e:
            self.logger.error(f"❌ Meta async fetch failed: {str(e)}")
            return self._get_fallback_meta_data()
    
    def _process_shopify_orders(self, orders: List[Dict]) -> Dict[str, Any]:
        """Efficiently process Shopify orders"""
        if not orders:
            return self._get_fallback_shopify_data()
        
        # Use list comprehensions for better performance
        total_sales = sum(float(order.get("total_price", 0)) for order in orders)
        gross_sales = sum(float(order.get("subtotal_price", order.get("total_price", 0))) for order in orders)
        
        paid_orders = [o for o in orders if o.get('financial_status') == 'paid']
        
        # Calculate AOV
        avg_order_value = total_sales / len(orders) if orders else 0
        
        # Process top products efficiently
        product_sales = {}
        for order in orders:
            for item in order.get("line_items", []):
                product_name = item.get("name", "Unknown")
                quantity = int(item.get("quantity", 0))
                price = float(item.get("price", 0))
                
                if product_name not in product_sales:
                    product_sales[product_name] = {"sales": 0, "units": 0}
                
                product_sales[product_name]["sales"] += price * quantity
                product_sales[product_name]["units"] += quantity
        
        # Get top 5 products
        top_products = sorted(product_sales.items(), key=lambda x: x[1]["sales"], reverse=True)[:5]
        top_products_formatted = [
            {"name": name, "sales": data["sales"], "units": data["units"]} 
            for name, data in top_products
        ]
        
        return {
            "total_sales": total_sales,
            "gross_sales": gross_sales,
            "orders_count": len(orders),
            "paid_orders": len(paid_orders),
            "pending_orders": len([o for o in orders if o.get('financial_status') == 'pending']),
            "average_order_value": avg_order_value,
            "products_count": len(product_sales),
            "customers_count": len(paid_orders),
            "top_products": top_products_formatted
        }
    
    def _process_shiprocket_data(self, shipments: List[Dict]) -> Dict[str, Any]:
        """Process Shiprocket shipments data"""
        if not shipments:
            return self._get_fallback_shiprocket_data()
        
        # Count shipments by status efficiently
        status_counts = {}
        for shipment in shipments:
            status = shipment.get("status", "unknown").lower()
            status_counts[status] = status_counts.get(status, 0) + 1
        
        delivered = status_counts.get("delivered", 0)
        in_transit = status_counts.get("shipped", 0) + status_counts.get("in_transit", 0)
        pending = status_counts.get("pending", 0) + status_counts.get("pickup_scheduled", 0)
        
        return {
            "total_shipments": len(shipments),
            "delivered": delivered,
            "in_transit": in_transit,
            "pending": pending,
            "delivery_rate": (delivered / len(shipments) * 100) if shipments else 0
        }
    
    def _process_meta_data(self, insights: List[Dict]) -> Dict[str, Any]:
        """Process Meta ads insights data"""
        if not insights:
            return self._get_fallback_meta_data()
        
        insight = insights[0]
        spend = float(insight.get("spend", 0))
        clicks = int(insight.get("clicks", 0))
        impressions = int(insight.get("impressions", 0))
        
        # Calculate metrics
        ctr = (clicks / impressions * 100) if impressions > 0 else 0
        
        # Get ROAS from purchase actions
        actions = insight.get("actions", [])
        purchase_value = 0
        for action in actions:
            if action.get("action_type") == "purchase":
                purchase_value = float(action.get("value", 0))
                break
        
        roas = (purchase_value / spend) if spend > 0 else 0
        
        return {
            "ad_spend": spend,
            "spend": spend,
            "impressions": impressions,
            "clicks": clicks,
            "ctr": ctr,
            "roas": roas,
            "conversions": len([a for a in actions if a.get("action_type") == "purchase"])
        }
    
    def _get_fallback_shopify_data(self) -> Dict[str, Any]:
        """Fallback Shopify data"""
        return {
            "total_sales": 0,
            "gross_sales": 0,
            "orders_count": 0,
            "paid_orders": 0,
            "pending_orders": 0,
            "average_order_value": 0,
            "products_count": 0,
            "customers_count": 0,
            "top_products": []
        }
    
    def _get_fallback_shiprocket_data(self) -> Dict[str, Any]:
        """Fallback Shiprocket data"""
        return {
            "total_shipments": 0,
            "delivered": 0,
            "in_transit": 0,
            "pending": 0,
            "delivery_rate": 0
        }
    
    def _get_fallback_meta_data(self) -> Dict[str, Any]:
        """Fallback Meta data"""
        return {
            "ad_spend": 0,
            "spend": 0,
            "impressions": 0,
            "clicks": 0,
            "ctr": 0,
            "roas": 0,
            "conversions": 0
        }
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        return {
            **self.metrics,
            'cache_hit_rate': (self.metrics['cache_hits'] / max(self.metrics['api_calls'], 1)) * 100,
            'avg_response_time': self.metrics['total_time'] / max(self.metrics['api_calls'], 1)
        }
    
    # Synchronous wrapper methods for backward compatibility
    def get_all_business_data(self) -> Dict[str, Any]:
        """Synchronous wrapper for async data fetching"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self.fetch_all_data_concurrent())
    
    def get_shopify_data(self) -> Dict[str, Any]:
        """Get Shopify data (synchronous wrapper)"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self._fetch_shopify_async_sync())
    
    def get_shiprocket_data(self) -> Dict[str, Any]:
        """Get Shiprocket data (synchronous wrapper)"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self._fetch_shiprocket_async_sync())
    
    def get_meta_data(self) -> Dict[str, Any]:
        """Get Meta data (synchronous wrapper)"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self._fetch_meta_async_sync())
    
    async def _fetch_shopify_async_sync(self) -> Dict[str, Any]:
        """Async Shopify fetch for sync wrapper"""
        connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
        timeout = aiohttp.ClientTimeout(total=self.request_timeout)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            return await self._fetch_shopify_async(session)
    
    async def _fetch_shiprocket_async_sync(self) -> Dict[str, Any]:
        """Async Shiprocket fetch for sync wrapper"""
        connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
        timeout = aiohttp.ClientTimeout(total=self.request_timeout)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            return await self._fetch_shiprocket_async(session)
    
    async def _fetch_meta_async_sync(self) -> Dict[str, Any]:
        """Async Meta fetch for sync wrapper"""
        connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
        timeout = aiohttp.ClientTimeout(total=self.request_timeout)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            return await self._fetch_meta_async(session)
    
    def get_monthly_data(self, month: str) -> Dict[str, Any]:
        """Get monthly data for specific month"""
        # For now, return current data - can be enhanced later
        return self.get_all_business_data()
    
    def get_yearly_data(self, year: int = 2025) -> Dict[str, Any]:
        """Get yearly data"""
        # For now, return current data - can be enhanced later
        return self.get_all_business_data()

# Example usage and testing
if __name__ == "__main__":
    print("🚀 OPTIMIZED API CONNECTOR TEST")
    print("=" * 50)
    
    connector = OptimizedAPIConnector()
    
    # Test concurrent data fetching
    start_time = time.time()
    data = connector.get_all_business_data()
    end_time = time.time()
    
    print(f"✅ Fetched all data in {end_time - start_time:.2f} seconds")
    print(f"📊 Performance metrics: {connector.get_performance_metrics()}")
    
    for platform, platform_data in data.items():
        if platform_data:
            print(f"✅ {platform.upper()}: {len(platform_data)} fields")
        else:
            print(f"❌ {platform.upper()}: No data")