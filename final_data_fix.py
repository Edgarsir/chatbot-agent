#!/usr/bin/env python3
"""
Final Data Fix - Handle edge cases to match dashboard exactly
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

def test_with_different_filters():
    """Test different filtering approaches to match dashboard exactly"""
    shopify_url = os.getenv("SHOPIFY_SHOP_URL")
    shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    headers = {
        'X-Shopify-Access-Token': shopify_token,
        'Content-Type': 'application/json'
    }
    
    base_url = f"https://{shopify_url}/admin/api/{shopify_version}"
    expected = {"orders": 67, "aov": 1533.42, "revenue": 102739.14}
    
    # Use correct timezone
    store_tz = pytz.timezone('Asia/Kolkata')
    utc_tz = pytz.UTC
    
    target_date = datetime(2025, 10, 6)
    day_start_store = store_tz.localize(datetime.combine(target_date.date(), datetime.min.time()))
    day_end_store = store_tz.localize(datetime.combine(target_date.date(), datetime.max.time()))
    day_start_utc = day_start_store.astimezone(utc_tz)
    day_end_utc = day_end_store.astimezone(utc_tz)
    
    print("🔧 TESTING DIFFERENT FILTERING APPROACHES")
    print("=" * 60)
    print(f"Expected: {expected['orders']} orders, ₹{expected['aov']:.2f} AOV")
    print("=" * 60)
    
    # Test different filtering combinations
    filters = [
        {
            'name': 'Exclude Test & Cancelled',
            'exclude_test': True,
            'exclude_cancelled': True,
            'exclude_voided': False
        },
        {
            'name': 'Exclude Test, Cancelled & Voided',
            'exclude_test': True,
            'exclude_cancelled': True,
            'exclude_voided': True
        },
        {
            'name': 'Only Non-Test Orders',
            'exclude_test': True,
            'exclude_cancelled': False,
            'exclude_voided': False
        },
        {
            'name': 'Dashboard Style (Test + Cancelled)',
            'exclude_test': True,
            'exclude_cancelled': True,
            'exclude_voided': False
        }
    ]
    
    for filter_config in filters:
        print(f"\n📊 {filter_config['name']}")
        print("-" * 40)
        
        try:
            response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params={
                    'status': 'any',
                    'created_at_min': day_start_utc.isoformat(),
                    'created_at_max': day_end_utc.isoformat(),
                    'limit': 250,
                    'fields': 'id,total_price,financial_status,cancelled_at,test,tags'
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                all_orders = data.get("orders", [])
                
                # Apply filters
                filtered_orders = []
                for order in all_orders:
                    # Skip test orders
                    if filter_config['exclude_test'] and order.get('test', False):
                        continue
                    
                    # Skip cancelled orders
                    if filter_config['exclude_cancelled'] and order.get('cancelled_at'):
                        continue
                    
                    # Skip voided orders
                    if filter_config['exclude_voided'] and order.get('financial_status') == 'voided':
                        continue
                    
                    # Skip orders with test tags
                    tags = order.get('tags', '').lower()
                    if 'test' in tags or 'sample' in tags:
                        continue
                    
                    filtered_orders.append(order)
                
                # Calculate metrics
                total_revenue = sum(float(o.get('total_price', 0)) for o in filtered_orders)
                aov = total_revenue / len(filtered_orders) if filtered_orders else 0
                
                # Show results
                order_diff = abs(len(filtered_orders) - expected['orders'])
                aov_diff = abs(aov - expected['aov'])
                
                print(f"📦 Orders: {len(filtered_orders)} (diff: {order_diff})")
                print(f"💳 AOV: ₹{aov:.2f} (diff: ₹{aov_diff:.2f})")
                print(f"💰 Revenue: ₹{total_revenue:,.2f}")
                
                # Show status breakdown
                status_count = {}
                for order in filtered_orders:
                    status = order.get('financial_status', 'unknown')
                    status_count[status] = status_count.get(status, 0) + 1
                
                print("Status breakdown:", dict(status_count))
                
                if order_diff <= 1 and aov_diff <= 30:
                    print("✅ EXCELLENT MATCH!")
                elif order_diff <= 3 and aov_diff <= 50:
                    print("⚠️  Good match")
                else:
                    print("❌ Poor match")
                    
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_with_different_filters()