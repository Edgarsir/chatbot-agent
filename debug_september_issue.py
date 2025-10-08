#!/usr/bin/env python3
"""
Debug September Issue
Check what's causing the massive difference in order counts
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

def debug_september_orders():
    """Debug why we're missing so many September orders"""
    shopify_url = os.getenv("SHOPIFY_SHOP_URL")
    shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    headers = {
        'X-Shopify-Access-Token': shopify_token,
        'Content-Type': 'application/json'
    }
    
    base_url = f"https://{shopify_url}/admin/api/{shopify_version}"
    
    # Test different approaches for September 1st
    store_tz = pytz.timezone('Asia/Kolkata')
    utc_tz = pytz.UTC
    
    # September 1, 2025
    sep_1_start = store_tz.localize(datetime(2025, 9, 1, 0, 0, 0))
    sep_1_end = store_tz.localize(datetime(2025, 9, 1, 23, 59, 59))
    
    sep_1_start_utc = sep_1_start.astimezone(utc_tz)
    sep_1_end_utc = sep_1_end.astimezone(utc_tz)
    
    print("🔍 DEBUGGING SEPTEMBER 1ST ORDERS")
    print("=" * 50)
    print(f"Date range: {sep_1_start} to {sep_1_end}")
    print(f"UTC range: {sep_1_start_utc} to {sep_1_end_utc}")
    
    # Test 1: Get ALL orders (no status filter)
    print(f"\n📊 TEST 1: All orders (no status filter)")
    response1 = requests.get(
        f"{base_url}/orders.json",
        headers=headers,
        params={
            'created_at_min': sep_1_start_utc.isoformat(),
            'created_at_max': sep_1_end_utc.isoformat(),
            'limit': 250,
            'fields': 'id,name,total_price,created_at,financial_status,test,tags'
        }
    )
    
    if response1.status_code == 200:
        orders1 = response1.json().get("orders", [])
        print(f"   Raw orders: {len(orders1)}")
        
        # Analyze financial statuses
        status_counts = {}
        for order in orders1:
            status = order.get('financial_status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print(f"   Financial status breakdown:")
        for status, count in status_counts.items():
            print(f"     {status}: {count}")
    
    # Test 2: Get orders with status='any'
    print(f"\n📊 TEST 2: Orders with status='any'")
    response2 = requests.get(
        f"{base_url}/orders.json",
        headers=headers,
        params={
            'status': 'any',
            'created_at_min': sep_1_start_utc.isoformat(),
            'created_at_max': sep_1_end_utc.isoformat(),
            'limit': 250,
            'fields': 'id,name,total_price,created_at,financial_status,test,tags'
        }
    )
    
    if response2.status_code == 200:
        orders2 = response2.json().get("orders", [])
        print(f"   Raw orders: {len(orders2)}")
    
    # Test 3: Check if we need pagination
    print(f"\n📊 TEST 3: Check pagination (limit=250)")
    response3 = requests.get(
        f"{base_url}/orders.json",
        headers=headers,
        params={
            'status': 'any',
            'created_at_min': sep_1_start_utc.isoformat(),
            'created_at_max': sep_1_end_utc.isoformat(),
            'limit': 250,
            'fields': 'id,name,total_price,created_at,financial_status,test,tags'
        }
    )
    
    if response3.status_code == 200:
        orders3 = response3.json().get("orders", [])
        print(f"   Orders returned: {len(orders3)}")
        
        # Check if there are more orders (pagination needed)
        if len(orders3) == 250:
            print("   ⚠️  Hit limit! Need pagination for accurate count")
            
            # Try to get next page
            if orders3:
                last_order_id = orders3[-1]['id']
                response_next = requests.get(
                    f"{base_url}/orders.json",
                    headers=headers,
                    params={
                        'status': 'any',
                        'created_at_min': sep_1_start_utc.isoformat(),
                        'created_at_max': sep_1_end_utc.isoformat(),
                        'limit': 250,
                        'since_id': last_order_id,
                        'fields': 'id,name,total_price,created_at,financial_status,test,tags'
                    }
                )
                
                if response_next.status_code == 200:
                    orders_next = response_next.json().get("orders", [])
                    print(f"   Next page orders: {len(orders_next)}")
                    total_with_pagination = len(orders3) + len(orders_next)
                    print(f"   Total with pagination: {total_with_pagination}")
        else:
            print("   ✅ No pagination needed")
    
    # Test 4: Try a broader date range to see if timezone is still an issue
    print(f"\n📊 TEST 4: Broader date range (Aug 31 - Sep 2)")
    broad_start = store_tz.localize(datetime(2025, 8, 31, 0, 0, 0))
    broad_end = store_tz.localize(datetime(2025, 9, 2, 23, 59, 59))
    
    broad_start_utc = broad_start.astimezone(utc_tz)
    broad_end_utc = broad_end.astimezone(utc_tz)
    
    response4 = requests.get(
        f"{base_url}/orders.json",
        headers=headers,
        params={
            'status': 'any',
            'created_at_min': broad_start_utc.isoformat(),
            'created_at_max': broad_end_utc.isoformat(),
            'limit': 250,
            'fields': 'id,name,total_price,created_at,financial_status,test,tags'
        }
    )
    
    if response4.status_code == 200:
        orders4 = response4.json().get("orders", [])
        print(f"   Orders in 3-day range: {len(orders4)}")
        
        # Group by date
        date_counts = {}
        for order in orders4:
            order_date = datetime.fromisoformat(order['created_at'].replace('Z', '+00:00'))
            order_date_store = order_date.astimezone(store_tz)
            date_key = order_date_store.strftime('%Y-%m-%d')
            date_counts[date_key] = date_counts.get(date_key, 0) + 1
        
        print(f"   Date breakdown:")
        for date, count in sorted(date_counts.items()):
            print(f"     {date}: {count} orders")

if __name__ == "__main__":
    debug_september_orders()