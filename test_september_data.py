#!/usr/bin/env python3
"""
Test September Data Accuracy
Verify that we're fetching the correct September data (Aug 31 - Sep 30)
Expected: 2636 total orders, with Aug 31 having 126 orders
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

class SeptemberDataTester:
    def __init__(self):
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
        
        # Expected data
        self.expected_aug_31_orders = 126
        self.expected_total_orders = 2636
    
    def test_august_31_orders(self):
        """Test August 31st orders specifically"""
        try:
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            # Use store timezone (Asia/Kolkata) for August 31, 2025
            store_tz = pytz.timezone('Asia/Kolkata')
            utc_tz = pytz.UTC
            
            # August 31, 2025 in store timezone
            aug_31_start = store_tz.localize(datetime(2025, 8, 31, 0, 0, 0))
            aug_31_end = store_tz.localize(datetime(2025, 8, 31, 23, 59, 59))
            
            # Convert to UTC for API
            aug_31_start_utc = aug_31_start.astimezone(utc_tz)
            aug_31_end_utc = aug_31_end.astimezone(utc_tz)
            
            print(f"🔍 Testing August 31, 2025 orders")
            print(f"   Store timezone: {aug_31_start} to {aug_31_end}")
            print(f"   UTC timezone: {aug_31_start_utc} to {aug_31_end_utc}")
            
            # Fetch orders for August 31
            orders_response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params={
                    'status': 'any',
                    'created_at_min': aug_31_start_utc.isoformat(),
                    'created_at_max': aug_31_end_utc.isoformat(),
                    'limit': 250,
                    'fields': 'id,name,total_price,created_at,financial_status,test,tags'
                }
            )
            
            if orders_response.status_code == 200:
                orders_data = orders_response.json()
                all_orders = orders_data.get("orders", [])
                
                # Filter out test orders
                real_orders = []
                for order in all_orders:
                    # Skip test orders
                    if order.get('test', False):
                        continue
                    # Skip orders with test tags
                    tags = order.get('tags', '').lower()
                    if any(test_tag in tags for test_tag in ['test', 'sample', 'internal']):
                        continue
                    real_orders.append(order)
                
                print(f"\n📊 AUGUST 31, 2025 RESULTS:")
                print(f"   Raw API response: {len(all_orders)} orders")
                print(f"   Filtered orders: {len(real_orders)} orders")
                print(f"   Expected orders: {self.expected_aug_31_orders} orders")
                
                if len(real_orders) == self.expected_aug_31_orders:
                    print("   ✅ PERFECT MATCH!")
                else:
                    print(f"   ❌ MISMATCH: Difference of {len(real_orders) - self.expected_aug_31_orders} orders")
                
                # Show some sample orders for verification
                print(f"\n📋 Sample orders (first 5):")
                for i, order in enumerate(real_orders[:5]):
                    order_date = datetime.fromisoformat(order['created_at'].replace('Z', '+00:00'))
                    order_date_store = order_date.astimezone(store_tz)
                    print(f"   {i+1}. Order #{order['name']} - {order_date_store.strftime('%Y-%m-%d %H:%M:%S')} IST")
                
                return len(real_orders)
            else:
                print(f"❌ API Error: {orders_response.status_code}")
                return 0
                
        except Exception as e:
            print(f"❌ Error testing August 31: {str(e)}")
            return 0
    
    def test_september_month_total(self):
        """Test total September orders (Aug 31 - Sep 30)"""
        try:
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            # Use store timezone for September range
            store_tz = pytz.timezone('Asia/Kolkata')
            utc_tz = pytz.UTC
            
            # September range: Aug 31 to Sep 30 in store timezone
            sep_start = store_tz.localize(datetime(2025, 8, 31, 0, 0, 0))
            sep_end = store_tz.localize(datetime(2025, 9, 30, 23, 59, 59))
            
            # Convert to UTC
            sep_start_utc = sep_start.astimezone(utc_tz)
            sep_end_utc = sep_end.astimezone(utc_tz)
            
            print(f"\n🔍 Testing September month total (Aug 31 - Sep 30)")
            print(f"   Store timezone: {sep_start} to {sep_end}")
            print(f"   UTC timezone: {sep_start_utc} to {sep_end_utc}")
            
            # Fetch all orders for September - iterate by store timezone dates
            all_orders = []
            current_date_store = sep_start.date()
            end_date_store = sep_end.date()
            
            while current_date_store <= end_date_store:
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
                        'fields': 'id,name,total_price,created_at,financial_status,test,tags'
                    }
                )
                
                print(f"   🔍 API call for {current_date_store.strftime('%m-%d')}: {day_start_utc.isoformat()} to {day_end_utc.isoformat()}")
                
                if orders_response.status_code == 200:
                    day_orders = orders_response.json().get("orders", [])
                    
                    # Filter out test orders
                    real_orders = []
                    for order in day_orders:
                        if order.get('test', False):
                            continue
                        tags = order.get('tags', '').lower()
                        if any(test_tag in tags for test_tag in ['test', 'sample', 'internal']):
                            continue
                        real_orders.append(order)
                    
                    all_orders.extend(real_orders)
                    
                    if real_orders:
                        print(f"   📦 {current_date_store.strftime('%m-%d')}: {len(real_orders)} orders")
                
                current_date_store += timedelta(days=1)
            
            print(f"\n📊 SEPTEMBER MONTH RESULTS:")
            print(f"   Total fetched orders: {len(all_orders)} orders")
            print(f"   Expected total orders: {self.expected_total_orders} orders")
            
            if len(all_orders) == self.expected_total_orders:
                print("   ✅ PERFECT MATCH!")
            else:
                difference = len(all_orders) - self.expected_total_orders
                print(f"   ❌ MISMATCH: Difference of {difference} orders")
                accuracy = (len(all_orders) / self.expected_total_orders) * 100
                print(f"   📊 Accuracy: {accuracy:.1f}%")
            
            return len(all_orders)
            
        except Exception as e:
            print(f"❌ Error testing September total: {str(e)}")
            return 0
    
    def run_tests(self):
        """Run all September data tests"""
        print("🚀 SEPTEMBER DATA ACCURACY TEST")
        print("=" * 50)
        
        # Test August 31 specifically
        aug_31_count = self.test_august_31_orders()
        
        # Test September month total
        sep_total_count = self.test_september_month_total()
        
        print(f"\n📋 FINAL SUMMARY:")
        print("=" * 30)
        print(f"August 31 orders: {aug_31_count} (expected: {self.expected_aug_31_orders})")
        print(f"September total: {sep_total_count} (expected: {self.expected_total_orders})")
        
        aug_31_accurate = aug_31_count == self.expected_aug_31_orders
        sep_total_accurate = sep_total_count == self.expected_total_orders
        
        if aug_31_accurate and sep_total_accurate:
            print("🎉 ALL TESTS PASSED! September data is 100% accurate.")
        else:
            print("⚠️  Some tests failed. Data fetching needs adjustment.")
            
            if not aug_31_accurate:
                print(f"   • August 31: {aug_31_count - self.expected_aug_31_orders:+d} orders difference")
            if not sep_total_accurate:
                print(f"   • September total: {sep_total_count - self.expected_total_orders:+d} orders difference")

def main():
    """Main test function"""
    tester = SeptemberDataTester()
    tester.run_tests()

if __name__ == "__main__":
    main()