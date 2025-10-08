#!/usr/bin/env python3
"""
Test Timezone Fix - Verify that Asia/Kolkata timezone gives correct results
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

def test_oct_6_with_timezone():
    """Test Oct 6, 2025 with proper Asia/Kolkata timezone"""
    shopify_url = os.getenv("SHOPIFY_SHOP_URL")
    shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    headers = {
        'X-Shopify-Access-Token': shopify_token,
        'Content-Type': 'application/json'
    }
    
    base_url = f"https://{shopify_url}/admin/api/{shopify_version}"
    
    # Expected from your dashboard
    expected = {"orders": 67, "aov": 1533.42, "revenue": 102739.14}
    
    print("🕐 TESTING WITH ASIA/KOLKATA TIMEZONE")
    print("=" * 50)
    print(f"Expected: {expected['orders']} orders, ₹{expected['aov']:.2f} AOV, ₹{expected['revenue']:,.2f} revenue")
    print("=" * 50)
    
    # Use Asia/Kolkata timezone
    store_tz = pytz.timezone('Asia/Kolkata')
    utc_tz = pytz.UTC
    
    # Create Oct 6, 2025 boundaries in store timezone
    target_date = datetime(2025, 10, 6)
    day_start_store = store_tz.localize(datetime.combine(target_date.date(), datetime.min.time()))
    day_end_store = store_tz.localize(datetime.combine(target_date.date(), datetime.max.time()))
    
    # Convert to UTC for API
    day_start_utc = day_start_store.astimezone(utc_tz)
    day_end_utc = day_end_store.astimezone(utc_tz)
    
    print(f"🌍 Store Time Range: {day_start_store} to {day_end_store}")
    print(f"🌐 UTC API Range: {day_start_utc.isoformat()} to {day_end_utc.isoformat()}")
    
    try:
        response = requests.get(
            f"{base_url}/orders.json",
            headers=headers,
            params={
                'status': 'any',
                'created_at_min': day_start_utc.isoformat(),
                'created_at_max': day_end_utc.isoformat(),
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
            
            print(f"\n📊 RESULTS:")
            print(f"📦 Orders: {len(real_orders)} (Expected: {expected['orders']})")
            print(f"💳 AOV: ₹{aov:.2f} (Expected: ₹{expected['aov']:.2f})")
            print(f"💰 Revenue: ₹{total_revenue:,.2f} (Expected: ₹{expected['revenue']:,.2f})")
            
            # Calculate differences
            order_diff = abs(len(real_orders) - expected['orders'])
            aov_diff = abs(aov - expected['aov'])
            revenue_diff = abs(total_revenue - expected['revenue'])
            
            print(f"\n📈 DIFFERENCES:")
            print(f"📦 Order Diff: {order_diff}")
            print(f"💳 AOV Diff: ₹{aov_diff:.2f}")
            print(f"💰 Revenue Diff: ₹{revenue_diff:,.2f}")
            
            # Check if it's a good match
            if order_diff <= 2 and aov_diff <= 50:
                print("\n✅ EXCELLENT MATCH! Timezone fix worked!")
            elif order_diff <= 5 and aov_diff <= 100:
                print("\n⚠️  Good match - minor differences likely due to test orders or API limits")
            else:
                print("\n❌ Still not matching - may need further investigation")
                
            # Show order timestamps for debugging
            print(f"\n🕐 SAMPLE ORDER TIMESTAMPS (first 3):")
            for i, order in enumerate(real_orders[:3]):
                order_time_utc = datetime.fromisoformat(order['created_at'].replace('Z', '+00:00'))
                order_time_store = pytz.UTC.localize(order_time_utc).astimezone(store_tz)
                print(f"   {i+1}. UTC: {order_time_utc} → Store: {order_time_store}")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_oct_6_with_timezone()