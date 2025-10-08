#!/usr/bin/env python3
"""
Timezone Fix - Test different timezone offsets to match dashboard data
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

def test_timezone_offsets():
    """Test different timezone offsets to match dashboard data"""
    shopify_url = os.getenv("SHOPIFY_SHOP_URL")
    shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    headers = {
        'X-Shopify-Access-Token': shopify_token,
        'Content-Type': 'application/json'
    }
    
    base_url = f"https://{shopify_url}/admin/api/{shopify_version}"
    
    # Expected data from your dashboard
    expected = {"orders": 67, "aov": 1533.42, "revenue": 102739.14}
    
    # Test different timezone offsets for Oct 6, 2025
    timezones_to_test = [
        ("UTC", 0),
        ("IST (India)", 5.5),
        ("EST", -5),
        ("PST", -8),
        ("GMT+1", 1),
        ("GMT+8", 8)
    ]
    
    print("🌍 TESTING DIFFERENT TIMEZONES FOR OCT 6, 2025")
    print("=" * 60)
    print(f"Expected: {expected['orders']} orders, ₹{expected['aov']:.2f} AOV, ₹{expected['revenue']:,.2f} revenue")
    print("=" * 60)
    
    for tz_name, offset_hours in timezones_to_test:
        print(f"\n🕐 Testing {tz_name} (UTC{'+' if offset_hours >= 0 else ''}{offset_hours})")
        print("-" * 40)
        
        # Calculate date range with timezone offset
        base_date = datetime(2025, 10, 6)
        offset = timedelta(hours=offset_hours)
        
        start_time = base_date - offset
        end_time = (base_date + timedelta(days=1) - timedelta(seconds=1)) - offset
        
        print(f"API Date Range: {start_time.isoformat()} to {end_time.isoformat()}")
        
        try:
            response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params={
                    'status': 'any',
                    'created_at_min': start_time.isoformat(),
                    'created_at_max': end_time.isoformat(),
                    'limit': 250
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                orders = data.get("orders", [])
                
                # Filter real orders
                real_orders = [o for o in orders if not o.get('test', False)]
                total_revenue = sum(float(o.get('total_price', 0)) for o in real_orders)
                aov = total_revenue / len(real_orders) if real_orders else 0
                
                # Check how close we are to expected
                order_diff = abs(len(real_orders) - expected['orders'])
                aov_diff = abs(aov - expected['aov'])
                revenue_diff = abs(total_revenue - expected['revenue'])
                
                print(f"📦 Orders: {len(real_orders)} (diff: {order_diff})")
                print(f"💳 AOV: ₹{aov:.2f} (diff: ₹{aov_diff:.2f})")
                print(f"💰 Revenue: ₹{total_revenue:,.2f} (diff: ₹{revenue_diff:,.2f})")
                
                # Score the match (lower is better)
                score = order_diff + (aov_diff / 100) + (revenue_diff / 1000)
                print(f"🎯 Match Score: {score:.2f} (lower is better)")
                
                if order_diff <= 2 and aov_diff <= 50:
                    print("✅ GOOD MATCH!")
                elif order_diff <= 5 and aov_diff <= 100:
                    print("⚠️  Close match")
                else:
                    print("❌ Poor match")
                    
        except Exception as e:
            print(f"❌ Error: {str(e)}")

def check_store_timezone():
    """Check what timezone your Shopify store is set to"""
    shopify_url = os.getenv("SHOPIFY_SHOP_URL")
    shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    headers = {
        'X-Shopify-Access-Token': shopify_token,
        'Content-Type': 'application/json'
    }
    
    base_url = f"https://{shopify_url}/admin/api/{shopify_version}"
    
    print("\n🏪 CHECKING STORE TIMEZONE SETTINGS")
    print("=" * 40)
    
    try:
        # Get shop info
        response = requests.get(f"{base_url}/shop.json", headers=headers)
        
        if response.status_code == 200:
            shop_data = response.json().get('shop', {})
            
            timezone = shop_data.get('timezone', 'Not found')
            iana_timezone = shop_data.get('iana_timezone', 'Not found')
            country = shop_data.get('country_name', 'Not found')
            
            print(f"🌍 Store Timezone: {timezone}")
            print(f"🕐 IANA Timezone: {iana_timezone}")
            print(f"🏳️  Country: {country}")
            
            return iana_timezone
            
        else:
            print(f"❌ Error getting shop info: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None

if __name__ == "__main__":
    # First check store timezone
    store_tz = check_store_timezone()
    
    # Then test different offsets
    test_timezone_offsets()
    
    if store_tz and store_tz != 'Not found':
        print(f"\n💡 RECOMMENDATION:")
        print(f"Your store timezone is: {store_tz}")
        print(f"Use this timezone for accurate daily analytics!")