#!/usr/bin/env python3
"""
Fix Data Matching - Adjust API logic to match Shopify dashboard
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class FixedDataFetcher:
    def __init__(self):
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
    
    def fetch_orders_dashboard_style(self, date_str):
        """Fetch orders using dashboard-style logic"""
        try:
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            # Parse date
            target_date = datetime.strptime(date_str, '%Y-%m-%d')
            start_time = target_date.replace(hour=0, minute=0, second=0)
            end_time = target_date.replace(hour=23, minute=59, second=59)
            
            print(f"🔍 Fetching orders for {date_str} (Dashboard Style)...")
            
            # Get ALL orders (not just paid ones)
            orders_response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params={
                    'status': 'any',  # Get all order statuses
                    'financial_status': 'any',  # Get all financial statuses
                    'created_at_min': start_time.isoformat(),
                    'created_at_max': end_time.isoformat(),
                    'limit': 250,
                    'fields': 'id,name,total_price,created_at,financial_status,fulfillment_status,cancelled_at'
                }
            )
            
            if orders_response.status_code == 200:
                orders_data = orders_response.json()
                all_orders = orders_data.get("orders", [])
                
                # Filter out test orders and cancelled orders
                real_orders = [
                    o for o in all_orders 
                    if not o.get('test', False) and not o.get('cancelled_at')
                ]
                
                # Calculate total revenue from ALL non-cancelled orders
                total_revenue = sum(float(order.get("total_price", 0)) for order in real_orders)
                total_orders = len(real_orders)
                aov = total_revenue / total_orders if total_orders > 0 else 0
                
                # Breakdown by financial status
                status_breakdown = {}
                for order in real_orders:
                    status = order.get('financial_status', 'unknown')
                    if status not in status_breakdown:
                        status_breakdown[status] = 0
                    status_breakdown[status] += 1
                
                return {
                    'total_orders': total_orders,
                    'total_revenue': total_revenue,
                    'aov': aov,
                    'status_breakdown': status_breakdown,
                    'raw_count': len(all_orders)
                }
            else:
                print(f"❌ API Error {orders_response.status_code}: {orders_response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return None
    
    def test_dashboard_matching(self):
        """Test if dashboard-style fetching matches better"""
        expected_data = {
            "2025-10-06": {"orders": 67, "aov": 1533.42},
            "2025-10-05": {"orders": 128, "aov": 1504.33},
            "2025-10-04": {"orders": 119, "aov": 1480.00}
        }
        
        print("🔧 TESTING DASHBOARD-STYLE DATA FETCHING")
        print("=" * 50)
        
        for date_str, expected in expected_data.items():
            print(f"\n📅 {date_str}")
            print("-" * 30)
            
            actual = self.fetch_orders_dashboard_style(date_str)
            
            if actual:
                orders_match = abs(actual['total_orders'] - expected['orders']) <= 2
                aov_diff = abs(actual['aov'] - expected['aov'])
                aov_match = aov_diff < 50
                
                print(f"📦 Orders: {actual['total_orders']} (Expected: {expected['orders']}) {'✅' if orders_match else '❌'}")
                print(f"💳 AOV: ₹{actual['aov']:.2f} (Expected: ₹{expected['aov']:.2f}) {'✅' if aov_match else '❌'}")
                print(f"💰 Revenue: ₹{actual['total_revenue']:,.2f}")
                print(f"📊 Raw API Count: {actual['raw_count']}")
                
                print("📋 Order Status Breakdown:")
                for status, count in actual['status_breakdown'].items():
                    print(f"   {status}: {count}")
                
                if orders_match and aov_match:
                    print("✅ GOOD MATCH!")
                else:
                    print("❌ Still mismatched")

def main():
    fixer = FixedDataFetcher()
    fixer.test_dashboard_matching()

if __name__ == "__main__":
    main()