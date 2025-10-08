#!/usr/bin/env python3
"""
Daily Analytics Processor for TRP Watch Analytics
Processes Shopify order data to generate per-day metrics
"""

import json
import redis
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Any
import requests
from dotenv import load_dotenv
import os
import pytz

load_dotenv()

class DailyAnalyticsProcessor:
    def __init__(self):
        """Initialize the daily analytics processor"""
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
        
        # Redis connection (using your cloud Redis)
        self.redis_host = os.getenv("REDIS_HOST", "localhost")
        self.redis_port = int(os.getenv("REDIS_PORT", 6379))
        self.redis_username = os.getenv("REDIS_USERNAME", "default")
        self.redis_password = os.getenv("REDIS_PASSWORD")
        
        # Keep username as "default" if that's what's specified
        redis_username = self.redis_username if self.redis_username == "default" else self.redis_username
        
        self.redis_client = redis.Redis(
            host=self.redis_host,
            port=self.redis_port,
            username=redis_username,
            password=self.redis_password,
            decode_responses=True
        )
        
        # Meta ads data for ROAS calculation
        self.meta_token = os.getenv("META_ACCESS_TOKEN")
        self.meta_ad_account = os.getenv("META_AD_ACCOUNT_ID")
    
    def get_daily_orders(self, days_back: int = 30) -> Dict[str, Any]:
        """Get orders data grouped by day using store timezone (Asia/Kolkata)"""
        try:
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            # Use store timezone (Asia/Kolkata) for accurate date ranges
            store_tz = pytz.timezone('Asia/Kolkata')
            utc_tz = pytz.UTC
            
            # Calculate date range in store timezone
            now_store = datetime.now(store_tz)
            end_date_store = now_store.replace(hour=23, minute=59, second=59, microsecond=0)
            start_date_store = (now_store - timedelta(days=days_back)).replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Convert to UTC for API calls
            end_date = end_date_store.astimezone(utc_tz)
            start_date = start_date_store.astimezone(utc_tz)
            
            print(f"📅 Fetching orders from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
            
            # Get all orders in the date range using store timezone
            all_orders = []
            
            # Iterate through each day in store timezone
            current_date_store = start_date_store.date()
            end_date_store_date = end_date_store.date()
            
            while current_date_store <= end_date_store_date:
                # Create day boundaries in store timezone
                day_start_store = store_tz.localize(datetime.combine(current_date_store, datetime.min.time()))
                day_end_store = store_tz.localize(datetime.combine(current_date_store, datetime.max.time()))
                
                # Convert to UTC for API
                day_start_utc = day_start_store.astimezone(utc_tz)
                day_end_utc = day_end_store.astimezone(utc_tz)
                
                orders_response = requests.get(
                    f"{base_url}/orders.json",
                    headers=headers,
                    params={
                        'status': 'any',
                        'created_at_min': day_start_utc.isoformat(),
                        'created_at_max': day_end_utc.isoformat(),
                        'limit': 250,
                        'fields': 'id,name,total_price,created_at,financial_status,line_items,customer'
                    }
                )
                
                if orders_response.status_code == 200:
                    day_orders = orders_response.json().get("orders", [])
                    # Filter orders (dashboard style: exclude test and cancelled orders)
                    real_orders = []
                    for order in day_orders:
                        # Skip test orders
                        if order.get('test', False):
                            continue
                        # Skip cancelled orders
                        if order.get('cancelled_at'):
                            continue
                        # Skip orders with test tags
                        tags = order.get('tags', '').lower()
                        if 'test' in tags or 'sample' in tags:
                            continue
                        real_orders.append(order)
                    all_orders.extend(real_orders)
                    
                    if real_orders:
                        print(f"   📦 {current_date_store.strftime('%Y-%m-%d')}: {len(real_orders)} orders")
                
                current_date_store += timedelta(days=1)
            
            return self.process_daily_data(all_orders)
            
        except Exception as e:
            print(f"❌ Error fetching daily orders: {str(e)}")
            return {}
    
    def process_daily_data(self, orders: List[Dict]) -> Dict[str, Any]:
        """Process orders into daily analytics"""
        daily_data = defaultdict(lambda: {
            'total_orders': 0,
            'paid_orders': 0,
            'total_revenue': 0.0,  # Net sales (after discounts, refunds)
            'gross_revenue': 0.0,  # Gross sales (before discounts, refunds)
            'gross_sales': 0.0,    # Alternative name for gross revenue
            'net_sales': 0.0,      # Alternative name for total revenue
            'avg_order_value': 0.0,
            'gross_aov': 0.0,      # AOV based on gross sales
            'net_aov': 0.0,        # AOV based on net sales
            'top_products': defaultdict(lambda: {'quantity': 0, 'revenue': 0.0, 'gross_revenue': 0.0})
        })
        
        # Use store timezone for date grouping
        store_tz = pytz.timezone('Asia/Kolkata')
        
        for order in orders:
            # Parse order date and convert to store timezone
            order_date_utc = datetime.fromisoformat(order['created_at'].replace('Z', '+00:00'))
            if order_date_utc.tzinfo is None:
                order_date_utc = pytz.UTC.localize(order_date_utc)
            
            order_date_store = order_date_utc.astimezone(store_tz)
            date_key = order_date_store.strftime('%Y-%m-%d')
            
            # Update daily metrics with both gross and net sales
            daily_data[date_key]['total_orders'] += 1
            
            # Get different price fields
            total_price = float(order.get('total_price', 0))  # Net price (after discounts)
            subtotal_price = float(order.get('subtotal_price', total_price))  # Gross price (before discounts)
            
            # Gross sales (before discounts, refunds)
            daily_data[date_key]['gross_revenue'] += subtotal_price
            daily_data[date_key]['gross_sales'] += subtotal_price
            
            # Net sales (after discounts, refunds) - use total_price
            daily_data[date_key]['total_revenue'] += total_price
            daily_data[date_key]['net_sales'] += total_price
            
            # Track paid orders separately for reference
            if order.get('financial_status') == 'paid':
                daily_data[date_key]['paid_orders'] += 1
            
            # Process line items for product data (both gross and net)
            for item in order.get('line_items', []):
                product_name = item.get('name', 'Unknown')
                quantity = int(item.get('quantity', 0))
                price = float(item.get('price', 0))  # Net price per item
                
                daily_data[date_key]['top_products'][product_name]['quantity'] += quantity
                daily_data[date_key]['top_products'][product_name]['revenue'] += price * quantity  # Net revenue
                daily_data[date_key]['top_products'][product_name]['gross_revenue'] += price * quantity  # Gross revenue (same for line items)
        
        # Calculate averages and format data
        formatted_data = {}
        for date, data in daily_data.items():
            # Calculate different AOV metrics
            if data['total_orders'] > 0:
                data['avg_order_value'] = data['total_revenue'] / data['total_orders']  # Net AOV
                data['net_aov'] = data['net_sales'] / data['total_orders']  # Net AOV (alternative)
                data['gross_aov'] = data['gross_sales'] / data['total_orders']  # Gross AOV
            
            # Format top products
            top_products = sorted(
                data['top_products'].items(),
                key=lambda x: x[1]['revenue'],
                reverse=True
            )[:5]
            
            data['top_products'] = [
                {
                    'name': name,
                    'quantity': info['quantity'],
                    'revenue': info['revenue']
                }
                for name, info in top_products
            ]
            
            formatted_data[date] = data
        
        return formatted_data
    
    def get_daily_ad_data(self, days_back: int = 30) -> Dict[str, Dict]:
        """Get daily ad spend and ROAS data from Meta"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            base_url = "https://graph.facebook.com/v18.0"
            insights_url = f"{base_url}/act_{self.meta_ad_account}/insights"
            
            params = {
                'access_token': self.meta_token,
                'fields': 'spend,date_start,purchase_roas,actions',
                'time_range': f'{{"since":"{start_date.strftime("%Y-%m-%d")}","until":"{end_date.strftime("%Y-%m-%d")}"}}',
                'time_increment': 1,  # Daily breakdown
                'level': 'account'
            }
            
            response = requests.get(insights_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                daily_ad_data = {}
                
                for insight in data.get("data", []):
                    date = insight.get("date_start")
                    spend = float(insight.get("spend", 0))
                    
                    # Get ROAS from Meta's purchase_roas field
                    purchase_roas_data = insight.get("purchase_roas", [])
                    if purchase_roas_data and len(purchase_roas_data) > 0:
                        roas = float(purchase_roas_data[0].get("value", 0))
                    else:
                        roas = 0
                    
                    # Get purchase actions for additional validation
                    actions = insight.get("actions", [])
                    purchases = 0
                    for action in actions:
                        if action.get("action_type") in ["purchase", "omni_purchase", "web_in_store_purchase"]:
                            purchases += int(action.get("value", 0))
                    
                    daily_ad_data[date] = {
                        'spend': spend,
                        'roas': roas,
                        'purchases': purchases
                    }
                
                return daily_ad_data
            else:
                print(f"❌ Meta API Error: {response.status_code}")
                return {}
                
        except Exception as e:
            print(f"❌ Error fetching daily ad data: {str(e)}")
            return {}
    
    def calculate_daily_roas(self, daily_orders: Dict, daily_ad_data: Dict) -> Dict[str, Any]:
        """Calculate ROAS for each day using Meta's ROAS data"""
        daily_analytics = {}
        
        for date in daily_orders.keys():
            revenue = daily_orders[date]['total_revenue']
            ad_data = daily_ad_data.get(date, {'spend': 0, 'roas': 0, 'purchases': 0})
            
            spend = ad_data['spend']
            meta_roas = ad_data['roas']  # Use Meta's calculated ROAS
            purchases = ad_data['purchases']
            
            # Use Meta's ROAS if available, otherwise calculate from revenue/spend
            if meta_roas > 0:
                roas = meta_roas
            else:
                roas = revenue / spend if spend > 0 else 0
            
            daily_analytics[date] = {
                **daily_orders[date],
                'ad_spend': spend,
                'roas': round(roas, 2),
                'meta_purchases': purchases
            }
        
        return daily_analytics
    
    def cache_daily_data(self, daily_analytics: Dict[str, Any]):
        """Cache daily analytics in Redis"""
        try:
            # Cache each day's data
            for date, data in daily_analytics.items():
                cache_key = f"trp_analytics:daily:{date}"
                self.redis_client.setex(
                    cache_key,
                    86400,  # 24 hours TTL
                    json.dumps(data, default=str)
                )
            
            # Cache summary data
            summary_key = "trp_analytics:daily:summary"
            summary_data = {
                'last_updated': datetime.now().isoformat(),
                'total_days': len(daily_analytics),
                'date_range': {
                    'start': min(daily_analytics.keys()) if daily_analytics else None,
                    'end': max(daily_analytics.keys()) if daily_analytics else None
                }
            }
            
            self.redis_client.setex(
                summary_key,
                3600,  # 1 hour TTL
                json.dumps(summary_data)
            )
            
            print(f"✅ Cached {len(daily_analytics)} days of data in Redis")
            
        except Exception as e:
            print(f"❌ Error caching data: {str(e)}")
    
    def get_cached_daily_data(self, date: str = None) -> Dict[str, Any]:
        """Get cached daily data from Redis"""
        try:
            if date:
                # Get specific date
                cache_key = f"trp_analytics:daily:{date}"
                cached_data = self.redis_client.get(cache_key)
                
                if cached_data:
                    return {date: json.loads(cached_data)}
                else:
                    return {}
            else:
                # Get all cached daily data
                pattern = "trp_analytics:daily:????-??-??"
                keys = self.redis_client.keys(pattern)
                
                daily_data = {}
                for key in keys:
                    date = key.split(':')[-1]
                    cached_data = self.redis_client.get(key)
                    if cached_data:
                        daily_data[date] = json.loads(cached_data)
                
                return daily_data
                
        except Exception as e:
            print(f"❌ Error getting cached data: {str(e)}")
            return {}
    
    def generate_daily_report(self, days_back: int = 7):
        """Generate and cache daily analytics report"""
        print("🔄 Generating daily analytics report...")
        
        # Get daily orders
        daily_orders = self.get_daily_orders(days_back)
        
        if not daily_orders:
            print("❌ No order data found")
            return
        
        # Get daily ad data (spend + ROAS)
        daily_ad_data = self.get_daily_ad_data(days_back)
        
        # Calculate ROAS using Meta's data
        daily_analytics = self.calculate_daily_roas(daily_orders, daily_ad_data)
        
        # Cache the data
        self.cache_daily_data(daily_analytics)
        
        # Print summary
        print("\n📊 DAILY ANALYTICS SUMMARY")
        print("=" * 50)
        
        for date in sorted(daily_analytics.keys(), reverse=True)[:7]:  # Last 7 days
            data = daily_analytics[date]
            print(f"\n📅 {date}")
            print(f"   📦 Orders: {data['total_orders']} (Paid: {data['paid_orders']})")
            print(f"   💰 Revenue: ₹{data['total_revenue']:,.2f}")
            print(f"   💸 Ad Spend: ₹{data['ad_spend']:,.2f}")
            print(f"   📈 ROAS: {data['roas']:.2f}x")
            print(f"   💳 AOV: ₹{data['avg_order_value']:,.2f}")
        
        return daily_analytics

def main():
    """Main function to run daily analytics"""
    processor = DailyAnalyticsProcessor()
    
    # Test Redis connection
    try:
        processor.redis_client.ping()
        print("✅ Redis connection successful")
    except Exception as e:
        print(f"❌ Redis connection failed: {str(e)}")
        return
    
    # Generate report for last 30 days
    daily_analytics = processor.generate_daily_report(30)
    
    if daily_analytics:
        print(f"\n✅ Generated analytics for {len(daily_analytics)} days")
        print("📋 Data cached in Redis with 24-hour TTL")
    else:
        print("❌ Failed to generate daily analytics")

if __name__ == "__main__":
    main()