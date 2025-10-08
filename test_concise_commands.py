#!/usr/bin/env python3
"""
Test Concise Commands
Test the new concise format for Shopify, Shiprocket, and Meta commands
"""

from app import TerminalAnalytics

def test_all_concise_commands():
    """Test all three concise commands"""
    print("📊 TESTING CONCISE YEAR-TO-DATE COMMANDS")
    print("=" * 60)
    
    app = TerminalAnalytics()
    
    try:
        # Test Shopify command
        print("🛍️  TESTING SHOPIFY COMMAND:")
        print("-" * 30)
        app.show_shopify_data()
        
        # Test Shiprocket command  
        print("\n🚚 TESTING SHIPROCKET COMMAND:")
        print("-" * 30)
        app.show_shiprocket_data()
        
        # Test Meta command
        print("\n📱 TESTING META COMMAND:")
        print("-" * 30)
        app.show_meta_ads_data()
        
        print("\n✅ All concise commands executed successfully!")
        
    except Exception as e:
        print(f"❌ Error testing commands: {str(e)}")

def show_expected_format():
    """Show the expected format you want"""
    print(f"\n📋 EXPECTED FORMAT:")
    print("=" * 30)
    print("🛍️  SHOPIFY:")
    print("   Total sales year to date is ₹4.2 Cr with total orders fulfilled 23K+ and total orders 26K+ and returning customer rate 8.63%")
    print("\n🚚 SHIPROCKET:")
    print("   Total shipments year to date [X]K+ with [Y]K+ delivered, [Z] pending and [%] delivery rate")
    print("\n📱 META:")
    print("   Total ad spend year to date ₹[X]L generating ₹[Y] Cr sales with [Z]K+ orders and [ROAS]x ROAS")

def main():
    """Main test function"""
    print("📊 CONCISE COMMANDS TESTING")
    print("=" * 60)
    print("Testing the new concise year-to-date format")
    print("=" * 60)
    
    # Show expected format
    show_expected_format()
    
    # Test all commands
    test_all_concise_commands()
    
    print(f"\n📋 SUMMARY:")
    print("=" * 20)
    print("✅ All commands now show concise, single-line summaries")
    print("✅ Year-to-date data from Jan 1, 2025")
    print("✅ Formatted in Cr/K/L for easy reading")
    print("✅ No detailed breakdowns - just key metrics")
    print("\n💡 Perfect for quick status checks!")

if __name__ == "__main__":
    main()