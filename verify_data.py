#!/usr/bin/env python3
"""
Data Verification Script for TRP Analytics
Compare fetched API data with actual Shopify dashboard data
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import json

load_dotenv()

class DataVerifier:
    def __init__(self):
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
        
        # Expected data from your screenshot
        self.expected_data = {
            "2025-09-30": {"orders": 113, "aov": 1458.80},
            "2025-10-01": {"orders": 99, "aov": 1443.23},
            "2025-10-02": {"orders": 105, "aov": 1449.61},
            "2025-10-03": {"orders": 105, "aov": 1570.20},
            "2025-10-04": {"orders": 119, "aov": 1480.00},
            "2025-10-05": {"orders": 128, "aov": 1504.33},
            "2025-10-06": {"orders": 67, "aov": 1533.42}
        }
    
    def fetch_shopify_orders_for_date(self, date_str):
        """Fetch orders for a specific date"""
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
            
            print(f"🔍 Fetching orders for {date_str}...")
            
            # Get orders for the specific date
            orders_response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params={
                    'status': 'any',
                    'created_at_min': start_time.isoformat(),
                    'created_at_max': end_time.isoformat(),
                    'limit': 250,
                    'fields': 'id,name,total_price,created_at,financial_status,line_items'
                }
            )
            
            if orders_response.status_code == 200:
                orders_data = orders_response.json()
                orders = orders_data.get("orders", [])
                
                # Filter out test orders
                real_orders = [o for o in orders if not o.get('test', False)]
                
                # Calculate metrics
                total_orders = len(real_orders)
                paid_orders = [o for o in real_orders if o.get('financial_status') == 'paid']
                
                total_revenue = sum(float(order.get("total_price", 0)) for order in paid_orders)
                aov = total_revenue / len(paid_orders) if paid_orders else 0
                
                return {
                    'total_orders': total_orders,
                    'paid_orders': len(paid_orders),
                    'total_revenue': total_revenue,
                    'aov': aov,
                    'api_response_count': len(orders)
                }
            else:
                print(f"❌ API Error {orders_response.status_code}: {orders_response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error fetching data for {date_str}: {str(e)}")
            return None
    
    def verify_all_dates(self):
        """Verify data for all dates in the expected data"""
        print("🔍 DATA VERIFICATION REPORT")
        print("=" * 60)
        print("Comparing API fetched data with Shopify dashboard data")
        print("=" * 60)
        
        matches = 0
        total_dates = len(self.expected_data)
        
        for date_str, expected in self.expected_data.items():
            print(f"\n📅 {date_str}")
            print("-" * 30)
            
            # Fetch actual data
            actual = self.fetch_shopify_orders_for_date(date_str)
            
            if actual:
                # Compare orders
                orders_match = actual['total_orders'] == expected['orders']
                aov_diff = abs(actual['aov'] - expected['aov'])
                aov_match = aov_diff < 10  # Allow small difference due to rounding
                
                print(f"📦 Orders:")
                print(f"   Expected: {expected['orders']}")
                print(f"   Fetched:  {actual['total_orders']} {'✅' if orders_match else '❌'}")
                
                print(f"💳 AOV:")
                print(f"   Expected: ₹{expected['aov']:.2f}")
                print(f"   Fetched:  ₹{actual['aov']:.2f} {'✅' if aov_match else '❌'}")
                
                print(f"💰 Revenue: ₹{actual['total_revenue']:,.2f}")
                print(f"💳 Paid Orders: {actual['paid_orders']}")
                
                if orders_match and aov_match:
                    matches += 1
                    print("✅ MATCH")
                else:
                    print("❌ MISMATCH")
                    
                    # Analyze potential reasons
                    if not orders_match:
                        print(f"   📊 Order count difference: {actual['total_orders'] - expected['orders']}")
                    if not aov_match:
                        print(f"   💰 AOV difference: ₹{aov_diff:.2f}")
            else:
                print("❌ Failed to fetch data")
        
        print(f"\n📋 SUMMARY")
        print("=" * 30)
        print(f"✅ Matches: {matches}/{total_dates}")
        print(f"❌ Mismatches: {total_dates - matches}/{total_dates}")
        print(f"📊 Accuracy: {(matches/total_dates)*100:.1f}%")
        
        if matches == total_dates:
            print("\n🎉 PERFECT MATCH! Our API fetching is accurate.")
        elif matches >= total_dates * 0.8:
            print("\n✅ GOOD MATCH! Minor differences may be due to:")
            print("   • Test orders filtering")
            print("   • Timezone differences")
            print("   • Order status filtering")
        else:
            print("\n⚠️  SIGNIFICANT DIFFERENCES detected.")
            print("   Please check API parameters and filtering logic.")
    
    def analyze_single_date(self, date_str):
        """Detailed analysis for a single date"""
        print(f"🔍 DETAILED ANALYSIS FOR {date_str}")
        print("=" * 50)
        
        actual = self.fetch_shopify_orders_for_date(date_str)
        expected = self.expected_data.get(date_str)
        
        if actual and expected:
            print(f"📊 Raw API Response: {actual['api_response_count']} orders")
            print(f"📦 Filtered Orders: {actual['total_orders']} orders")
            print(f"💳 Paid Orders: {actual['paid_orders']} orders")
            print(f"💰 Total Revenue: ₹{actual['total_revenue']:,.2f}")
            print(f"💳 Calculated AOV: ₹{actual['aov']:.2f}")
            
            print(f"\n📋 Expected vs Actual:")
            print(f"   Orders: {expected['orders']} vs {actual['total_orders']}")
            print(f"   AOV: ₹{expected['aov']:.2f} vs ₹{actual['aov']:.2f}")
            
            # Calculate what the revenue should be based on expected data
            expected_revenue = expected['orders'] * expected['aov']
            print(f"   Expected Revenue: ₹{expected_revenue:,.2f}")
            print(f"   Actual Revenue: ₹{actual['total_revenue']:,.2f}")

def main():
    """Main verification function"""
    verifier = DataVerifier()
    
    print("🚀 TRP ANALYTICS - DATA VERIFICATION")
    print("=" * 50)
    
    # Verify all dates
    verifier.verify_all_dates()
    
    # Detailed analysis for one date
    print("\n" + "=" * 50)
    verifier.analyze_single_date("2025-10-06")  # Latest date

if __name__ == "__main__":
    main()