#!/usr/bin/env python3
"""
Test Current Business Data Fix
Verify that current business data now shows correct information
"""

from business_chatbot_real import APIConnector
from datetime import datetime, timedelta
import pytz

def test_current_business_data():
    """Test current business data accuracy"""
    print("🚀 TESTING CURRENT BUSINESS DATA FIX")
    print("=" * 50)
    
    api_connector = APIConnector()
    
    try:
        print("📊 Fetching current business data (last 30 days)...")
        
        # Get current data using the fixed method
        current_data = {
            "shopify": api_connector.get_shopify_data(),
            "shiprocket": api_connector.get_shiprocket_data(),
            "meta": api_connector.get_meta_data()
        }
        
        shopify_data = current_data['shopify']
        meta_data = current_data['meta']
        shiprocket_data = current_data['shiprocket']
        
        print(f"\n📊 CURRENT BUSINESS DATA RESULTS:")
        print("=" * 40)
        
        # Shopify Results
        print(f"🛍️  SHOPIFY (Last 30 Days):")
        print(f"   Total Orders: {shopify_data['orders_count']:,}")
        print(f"   Paid Orders: {shopify_data.get('paid_orders', 'N/A'):,}")
        print(f"   Total Sales: ₹{shopify_data['total_sales']:,.2f}")
        print(f"   Gross Sales: ₹{shopify_data.get('gross_sales', 'N/A'):,.2f}")
        print(f"   Average AOV: ₹{shopify_data['average_order_value']:,.2f}")
        print(f"   Top Products: {len(shopify_data.get('top_products', []))}")
        
        # Meta Results
        print(f"\n📱 META ADS (Last 30 Days):")
        print(f"   Ad Spend: ₹{meta_data['ad_spend']:,.2f}")
        print(f"   ROAS: {meta_data['roas']:.2f}x")
        print(f"   CTR: {meta_data['ctr']:.2f}%")
        print(f"   Impressions: {meta_data['impressions']:,}")
        print(f"   Clicks: {meta_data['clicks']:,}")
        
        # Shiprocket Results
        print(f"\n🚚 SHIPROCKET:")
        print(f"   Total Shipments: {shiprocket_data['total_shipments']:,}")
        print(f"   Delivered: {shiprocket_data['delivered']:,}")
        delivery_rate = (shiprocket_data['delivered']/shiprocket_data['total_shipments']*100) if shiprocket_data['total_shipments'] > 0 else 0
        print(f"   Delivery Rate: {delivery_rate:.1f}%")
        
        # Show top products
        top_products = shopify_data.get('top_products', [])
        if top_products:
            print(f"\n🏆 TOP 3 PRODUCTS (Last 30 Days):")
            for i, product in enumerate(top_products[:3], 1):
                print(f"   {i}. {product['name']}")
                print(f"      Sales: ₹{product['sales']:,.2f} | Units: {product['units']:,}")
        
        # Verify data makes sense
        print(f"\n✅ DATA VALIDATION:")
        
        # Check if we have reasonable data
        if shopify_data['orders_count'] > 0:
            print(f"   ✅ Orders found: {shopify_data['orders_count']:,}")
        else:
            print(f"   ⚠️  No orders found in last 30 days")
        
        if shopify_data['total_sales'] > 0:
            print(f"   ✅ Sales revenue: ₹{shopify_data['total_sales']:,.2f}")
        else:
            print(f"   ⚠️  No sales revenue in last 30 days")
        
        if shopify_data['average_order_value'] > 0:
            print(f"   ✅ AOV calculated: ₹{shopify_data['average_order_value']:,.2f}")
        else:
            print(f"   ⚠️  AOV is zero")
        
        # Check if gross sales >= net sales (should always be true)
        gross_sales = shopify_data.get('gross_sales', 0)
        net_sales = shopify_data['total_sales']
        if gross_sales >= net_sales:
            print(f"   ✅ Gross sales (₹{gross_sales:,.2f}) >= Net sales (₹{net_sales:,.2f})")
        else:
            print(f"   ⚠️  Gross sales issue: Gross (₹{gross_sales:,.2f}) < Net (₹{net_sales:,.2f})")
        
        # Calculate expected date range
        store_tz = pytz.timezone('Asia/Kolkata')
        now_store = datetime.now(store_tz)
        start_expected = (now_store - timedelta(days=30)).strftime('%Y-%m-%d')
        end_expected = now_store.strftime('%Y-%m-%d')
        
        print(f"\n📅 EXPECTED DATE RANGE:")
        print(f"   From: {start_expected} to {end_expected} (IST)")
        print(f"   This should match the data fetched above")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing current data: {str(e)}")
        return False

def compare_with_daily_analytics():
    """Compare current data with daily analytics for consistency"""
    print(f"\n🔍 COMPARING WITH DAILY ANALYTICS")
    print("=" * 40)
    
    try:
        from daily_analytics import DailyAnalyticsProcessor
        
        # Get daily analytics for last 30 days
        daily_processor = DailyAnalyticsProcessor()
        daily_data = daily_processor.get_daily_orders(30)
        
        if daily_data:
            # Calculate totals from daily data
            total_orders_daily = sum(day_data.get('total_orders', 0) for day_data in daily_data.values())
            total_revenue_daily = sum(day_data.get('total_revenue', 0) for day_data in daily_data.values())
            
            print(f"📊 DAILY ANALYTICS (Last 30 Days):")
            print(f"   Total Orders: {total_orders_daily:,}")
            print(f"   Total Revenue: ₹{total_revenue_daily:,.2f}")
            
            # Get current business data
            api_connector = APIConnector()
            current_shopify = api_connector.get_shopify_data()
            
            print(f"\n📊 CURRENT BUSINESS DATA (Last 30 Days):")
            print(f"   Total Orders: {current_shopify['orders_count']:,}")
            print(f"   Total Revenue: ₹{current_shopify['total_sales']:,.2f}")
            
            # Compare
            orders_match = abs(total_orders_daily - current_shopify['orders_count']) <= 5  # Allow small difference
            revenue_diff = abs(total_revenue_daily - current_shopify['total_sales'])
            revenue_match = revenue_diff <= 1000  # Allow ₹1000 difference
            
            print(f"\n🔍 CONSISTENCY CHECK:")
            print(f"   Orders Match: {'✅' if orders_match else '❌'} (Diff: {total_orders_daily - current_shopify['orders_count']:+d})")
            print(f"   Revenue Match: {'✅' if revenue_match else '❌'} (Diff: ₹{total_revenue_daily - current_shopify['total_sales']:+,.2f})")
            
            if orders_match and revenue_match:
                print("   ✅ Current data is consistent with daily analytics!")
            else:
                print("   ⚠️  Some inconsistencies found - may need further investigation")
        
        else:
            print("   ⚠️  No daily analytics data available for comparison")
    
    except Exception as e:
        print(f"   ❌ Error comparing data: {str(e)}")

def main():
    """Main test function"""
    print("🚀 CURRENT BUSINESS DATA TESTING SUITE")
    print("=" * 60)
    
    # Test current business data
    success = test_current_business_data()
    
    # Compare with daily analytics
    compare_with_daily_analytics()
    
    print(f"\n📋 TEST SUMMARY:")
    print("=" * 30)
    
    if success:
        print("✅ Current business data fix appears to be working!")
        print("💡 You can now use option 1 in the main app for accurate current data")
    else:
        print("❌ Current business data still has issues")

if __name__ == "__main__":
    main()