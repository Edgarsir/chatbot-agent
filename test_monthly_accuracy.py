#!/usr/bin/env python3
"""
Test Monthly Data Accuracy
Test the fixed monthly data fetching for September
"""

from business_chatbot_real import APIConnector

def test_september_monthly_data():
    """Test September monthly data accuracy"""
    print("🚀 TESTING SEPTEMBER MONTHLY DATA ACCURACY")
    print("=" * 50)
    
    api_connector = APIConnector()
    
    try:
        # Get September data using the fixed method
        september_data = api_connector.get_monthly_data('september')
        
        shopify_data = september_data['shopify']
        
        print(f"📊 SEPTEMBER 2025 RESULTS:")
        print(f"   Total Orders: {shopify_data['orders_count']}")
        print(f"   Paid Orders: {shopify_data.get('paid_orders', 'N/A')}")
        print(f"   Total Sales: ₹{shopify_data['total_sales']:,.2f}")
        print(f"   Gross Sales: ₹{shopify_data.get('gross_sales', 'N/A'):,.2f}")
        print(f"   Average Order Value: ₹{shopify_data['average_order_value']:,.2f}")
        
        # Expected values
        expected_orders = 2636
        
        print(f"\n📋 ACCURACY CHECK:")
        print(f"   Expected Orders: {expected_orders}")
        print(f"   Fetched Orders: {shopify_data['orders_count']}")
        
        if shopify_data['orders_count'] == expected_orders:
            print("   ✅ PERFECT MATCH! 100% accuracy achieved!")
        else:
            difference = shopify_data['orders_count'] - expected_orders
            accuracy = (shopify_data['orders_count'] / expected_orders) * 100
            print(f"   ❌ Difference: {difference:+d} orders")
            print(f"   📊 Accuracy: {accuracy:.1f}%")
        
        return shopify_data['orders_count'] == expected_orders
        
    except Exception as e:
        print(f"❌ Error testing September data: {str(e)}")
        return False

def main():
    """Main test function"""
    success = test_september_monthly_data()
    
    if success:
        print("\n🎉 September monthly data is now 100% accurate!")
    else:
        print("\n⚠️  September monthly data still needs adjustment.")

if __name__ == "__main__":
    main()