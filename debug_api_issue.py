#!/usr/bin/env python3
"""
Debug API Issue - Find out why our data doesn't match
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

def debug_single_date():
    """Debug a single date in detail"""
    shopify_url = os.getenv("SHOPIFY_SHOP_URL")
    shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    headers = {
        'X-Shopify-Access-Token': shopify_token,
        'Content-Type': 'application/json'
    }
    
    base_url = f"https://{shopify_url}/admin/api/{shopify_version}"
    
    # Debug Oct 6, 2025 (expected: 67 orders, ₹1,533.42 AOV)
    date_str = "2025-10-06"
    target_date = datetime.strptime(date_str, '%Y-%m-%d')
    start_time = target_date.replace(hour=0, minute=0, second=0)
    end_time = target_date.replace(hour=23, minute=59, second=59)
    
    print(f"🔍 DEBUGGING {date_str}")
    print("=" * 50)
    print(f"Expected: 67 orders, ₹1,533.42 AOV, ₹102,739.14 revenue")
    print("=" * 50)
    
    # Try different API approaches
    approaches = [
        {
            'name': 'All Orders (any status)',
            'params': {
                'status': 'any',
                'created_at_min': start_time.isoformat(),
                'created_at_max': end_time.isoformat(),
                'limit': 250
            }
        },
        {
            'name': 'Open Orders Only',
            'params': {
                'status': 'open',
                'created_at_min': start_time.isoformat(),
                'created_at_max': end_time.isoformat(),
                'limit': 250
            }
        },
        {
            'name': 'All Financial Status',
            'params': {
                'status': 'any',
                'financial_status': 'any',
                'created_at_min': start_time.isoformat(),
                'created_at_max': end_time.isoformat(),
                'limit': 250
            }
        }
    ]
    
    for approach in approaches:
        print(f"\n📊 {approach['name']}")
        print("-" * 30)
        
        try:
            response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params=approach['params']
            )
            
            if response.status_code == 200:
                data = response.json()
                orders = data.get("orders", [])
                
                print(f"Raw API Response: {len(orders)} orders")
                
                # Filter out test orders
                real_orders = [o for o in orders if not o.get('test', False)]
                print(f"After test filter: {len(real_orders)} orders")
                
                # Calculate revenue
                total_revenue = sum(float(o.get('total_price', 0)) for o in real_orders)
                aov = total_revenue / len(real_orders) if real_orders else 0
                
                print(f"Total Revenue: ₹{total_revenue:,.2f}")
                print(f"AOV: ₹{aov:.2f}")
                
                # Show financial status breakdown
                status_count = {}
                for order in real_orders:
                    status = order.get('financial_status', 'unknown')
                    status_count[status] = status_count.get(status, 0) + 1
                
                print("Financial Status Breakdown:")
                for status, count in status_count.items():
                    print(f"  {status}: {count}")
                
                # Show first few orders for inspection
                print("\nFirst 3 Orders:")
                for i, order in enumerate(real_orders[:3]):
                    print(f"  {i+1}. ID: {order.get('id')}, Price: ₹{order.get('total_price')}, Status: {order.get('financial_status')}")
                
            else:
                print(f"API Error: {response.status_code}")
                
        except Exception as e:
            print(f"Error: {str(e)}")
    
    # Check if there are more orders (pagination issue)
    print(f"\n🔍 CHECKING FOR PAGINATION ISSUES")
    print("-" * 40)
    
    try:
        # Get orders with higher limit
        response = requests.get(
            f"{base_url}/orders.json",
            headers=headers,
            params={
                'status': 'any',
                'created_at_min': start_time.isoformat(),
                'created_at_max': end_time.isoformat(),
                'limit': 250,  # Max limit
                'fields': 'id,total_price,financial_status,created_at'
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            orders = data.get("orders", [])
            
            print(f"With limit=250: {len(orders)} orders")
            
            # Check if we hit the limit (might need pagination)
            if len(orders) == 250:
                print("⚠️  Hit API limit! Need pagination to get all orders.")
            
            # Check response headers for pagination info
            if 'Link' in response.headers:
                print(f"Pagination available: {response.headers['Link']}")
        
    except Exception as e:
        print(f"Pagination check error: {str(e)}")

if __name__ == "__main__":
    debug_single_date()