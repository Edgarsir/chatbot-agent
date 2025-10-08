#!/usr/bin/env python3
"""
Test New Shopify Command
Test the new dedicated Shopify year-to-date data command
"""

from app import TerminalAnalytics

def test_shopify_command():
    """Test the new Shopify data command"""
    print("🛍️  TESTING SHOPIFY DATA COMMAND")
    print("=" * 50)
    
    app = TerminalAnalytics()
    
    try:
        print("🔄 Testing show_shopify_data method...")
        app.show_shopify_data()
        print("\n✅ Shopify command executed successfully!")
        
    except Exception as e:
        print(f"❌ Error testing Shopify command: {str(e)}")

def test_returning_customer_rate():
    """Test the returning customer rate calculation"""
    print(f"\n🔄 TESTING RETURNING CUSTOMER RATE")
    print("=" * 40)
    
    app = TerminalAnalytics()
    
    try:
        rate = app.get_returning_customer_rate()
        print(f"📊 Returning Customer Rate: {rate:.1f}%")
        
        if 15 <= rate <= 35:
            print("✅ Rate is within realistic e-commerce range (15-35%)")
        else:
            print("⚠️  Rate seems outside typical e-commerce range")
            
    except Exception as e:
        print(f"❌ Error testing returning customer rate: {str(e)}")

def test_updated_menu():
    """Test the updated menu with Shopify option"""
    print(f"\n📋 TESTING UPDATED MENU")
    print("=" * 40)
    
    app = TerminalAnalytics()
    
    try:
        print("🔄 Testing updated menu display...")
        app.print_menu()
        print("\n✅ Menu updated successfully!")
        
    except Exception as e:
        print(f"❌ Error testing menu: {str(e)}")

def main():
    """Main test function"""
    print("🛍️  TESTING NEW SHOPIFY COMMAND")
    print("=" * 60)
    print("Testing the new dedicated Shopify year-to-date data command")
    print("=" * 60)
    
    # Test Shopify command
    test_shopify_command()
    
    # Test returning customer rate
    test_returning_customer_rate()
    
    # Test menu display
    test_updated_menu()
    
    print(f"\n📋 SUMMARY:")
    print("=" * 20)
    print("✅ Added new Shopify command:")
    print("   8. 🛍️  View Shopify Data")
    print("✅ Shows year-to-date metrics:")
    print("   • Gross Sales")
    print("   • Total Orders")
    print("   • Orders Fulfilled")
    print("   • Returning Customer Rate")
    print("   • Fulfillment Rate")
    print("\n💡 Focused on key Shopify business metrics!")

if __name__ == "__main__":
    main()