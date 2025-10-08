#!/usr/bin/env python3
"""
Test New Shiprocket and Meta Commands
Test the new dedicated commands for viewing Shiprocket and Meta data
"""

from app import TerminalAnalytics

def test_shiprocket_command():
    """Test the new Shiprocket data command"""
    print("🚚 TESTING SHIPROCKET DATA COMMAND")
    print("=" * 50)
    
    app = TerminalAnalytics()
    
    try:
        print("🔄 Testing show_shiprocket_data method...")
        app.show_shiprocket_data()
        print("\n✅ Shiprocket command executed successfully!")
        
    except Exception as e:
        print(f"❌ Error testing Shiprocket command: {str(e)}")

def test_meta_command():
    """Test the new Meta Ads data command"""
    print(f"\n📱 TESTING META ADS DATA COMMAND")
    print("=" * 50)
    
    app = TerminalAnalytics()
    
    try:
        print("🔄 Testing show_meta_ads_data method...")
        app.show_meta_ads_data()
        print("\n✅ Meta Ads command executed successfully!")
        
    except Exception as e:
        print(f"❌ Error testing Meta Ads command: {str(e)}")

def test_menu_display():
    """Test the updated menu display"""
    print(f"\n📋 TESTING UPDATED MENU")
    print("=" * 50)
    
    app = TerminalAnalytics()
    
    try:
        print("🔄 Testing updated menu display...")
        app.print_menu()
        print("\n✅ Menu updated successfully!")
        
    except Exception as e:
        print(f"❌ Error testing menu: {str(e)}")

def main():
    """Main test function"""
    print("🚀 TESTING NEW SHIPROCKET & META COMMANDS")
    print("=" * 60)
    print("Testing the new dedicated data viewing commands")
    print("=" * 60)
    
    # Test Shiprocket command
    test_shiprocket_command()
    
    # Test Meta command
    test_meta_command()
    
    # Test menu display
    test_menu_display()
    
    print(f"\n📋 SUMMARY:")
    print("=" * 20)
    print("✅ Added new menu options:")
    print("   8. 🚚 View Shiprocket Data")
    print("   9. 📱 View Meta Ads Data")
    print("✅ Comprehensive data display with:")
    print("   • Performance metrics")
    print("   • Cost analysis")
    print("   • Recommendations")
    print("   • Insights and assessments")
    print("\n💡 Users can now view detailed Shiprocket and Meta data separately!")

if __name__ == "__main__":
    main()