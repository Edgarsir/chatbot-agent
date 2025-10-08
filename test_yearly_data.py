#!/usr/bin/env python3
"""
Test Yearly Data Fetching
Test the new yearly data fetching functionality
"""

from business_chatbot_real import APIConnector
from datetime import datetime

def test_yearly_data():
    """Test yearly data fetching for 2025"""
    print("🚀 TESTING YEARLY DATA FETCHING")
    print("=" * 50)
    
    api_connector = APIConnector()
    
    try:
        print("⚠️  This test will fetch complete 2025 data - may take a few minutes...")
        
        # Get 2025 yearly data
        start_time = datetime.now()
        yearly_data = api_connector.get_yearly_data(2025)
        end_time = datetime.now()
        
        duration = (end_time - start_time).total_seconds()
        
        shopify_data = yearly_data['shopify']
        meta_data = yearly_data['meta']
        shiprocket_data = yearly_data['shiprocket']
        
        print(f"\n📊 2025 YEARLY DATA RESULTS:")
        print("=" * 40)
        
        # Shopify Results
        print(f"🛍️  SHOPIFY:")
        print(f"   Total Orders: {shopify_data['orders_count']:,}")
        print(f"   Paid Orders: {shopify_data.get('paid_orders', 'N/A'):,}")
        print(f"   Total Sales: ₹{shopify_data['total_sales']:,.2f}")
        print(f"   Gross Sales: ₹{shopify_data.get('gross_sales', 'N/A'):,.2f}")
        print(f"   Average AOV: ₹{shopify_data['average_order_value']:,.2f}")
        print(f"   Top Products: {len(shopify_data.get('top_products', []))}")
        
        # Meta Results
        print(f"\n📱 META ADS:")
        print(f"   Total Ad Spend: ₹{meta_data['ad_spend']:,.2f}")
        print(f"   ROAS: {meta_data['roas']:.2f}x")
        print(f"   CTR: {meta_data['ctr']:.2f}%")
        print(f"   Impressions: {meta_data['impressions']:,}")
        print(f"   Clicks: {meta_data['clicks']:,}")
        
        # Shiprocket Results
        print(f"\n🚚 SHIPROCKET:")
        print(f"   Total Shipments: {shiprocket_data['total_shipments']:,}")
        print(f"   Delivered: {shiprocket_data['delivered']:,}")
        print(f"   Delivery Rate: {(shiprocket_data['delivered']/shiprocket_data['total_shipments']*100):.1f}%")
        
        # Performance Stats
        print(f"\n⏱️  PERFORMANCE:")
        print(f"   Fetch Duration: {duration:.1f} seconds")
        print(f"   Data Points: {shopify_data['orders_count']:,} orders processed")
        
        # Show top products
        top_products = shopify_data.get('top_products', [])
        if top_products:
            print(f"\n🏆 TOP 3 PRODUCTS (2025):")
            for i, product in enumerate(top_products[:3], 1):
                print(f"   {i}. {product['name']}")
                print(f"      Sales: ₹{product['sales']:,.2f} | Units: {product['units']:,}")
        
        # Calculate some yearly KPIs
        if shopify_data['orders_count'] > 0:
            print(f"\n📈 YEARLY KPIs:")
            avg_daily_orders = shopify_data['orders_count'] / 365
            avg_daily_revenue = shopify_data['total_sales'] / 365
            print(f"   Avg Daily Orders: {avg_daily_orders:.1f}")
            print(f"   Avg Daily Revenue: ₹{avg_daily_revenue:,.2f}")
            
            if meta_data['ad_spend'] > 0:
                cost_per_order = meta_data['ad_spend'] / shopify_data['orders_count']
                print(f"   Cost Per Order: ₹{cost_per_order:.2f}")
        
        print(f"\n✅ Yearly data fetching completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing yearly data: {str(e)}")
        return False

def test_custom_year():
    """Test custom year data fetching"""
    print("\n🔍 TESTING CUSTOM YEAR FETCHING")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    try:
        # Test with 2024 (partial data expected)
        print("Testing 2024 data fetching...")
        yearly_data_2024 = api_connector.get_yearly_data(2024)
        
        shopify_2024 = yearly_data_2024['shopify']
        
        print(f"📊 2024 RESULTS:")
        print(f"   Total Orders: {shopify_2024['orders_count']:,}")
        print(f"   Total Sales: ₹{shopify_2024['total_sales']:,.2f}")
        
        if shopify_2024['orders_count'] > 0:
            print("✅ 2024 data fetching works!")
        else:
            print("ℹ️  No 2024 data found (expected if business started in 2025)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing 2024 data: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🚀 YEARLY DATA TESTING SUITE")
    print("=" * 60)
    
    # Test 2025 yearly data
    test1_success = test_yearly_data()
    
    # Test custom year
    test2_success = test_custom_year()
    
    print(f"\n📋 TEST SUMMARY:")
    print("=" * 30)
    print(f"2025 Yearly Data: {'✅ PASS' if test1_success else '❌ FAIL'}")
    print(f"Custom Year Data: {'✅ PASS' if test2_success else '❌ FAIL'}")
    
    if test1_success and test2_success:
        print("\n🎉 All yearly data tests passed!")
        print("💡 You can now use option 4 in the main app for yearly data")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()