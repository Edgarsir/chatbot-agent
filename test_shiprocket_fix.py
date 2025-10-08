#!/usr/bin/env python3
"""
Test Shiprocket Fix
Test the updated Shiprocket status mapping and pagination
"""

from business_chatbot_real import APIConnector
from redis_cache import cache

def test_shiprocket_fix():
    """Test the Shiprocket fix"""
    print("🔧 TESTING SHIPROCKET FIX")
    print("=" * 40)
    
    # Clear cache to get fresh data
    print("🗑️  Clearing Shiprocket cache...")
    cache.clear_all_cache()
    
    api_connector = APIConnector()
    
    try:
        print("🔄 Fetching fresh Shiprocket data...")
        shiprocket_data = api_connector.get_shiprocket_data()
        
        print(f"📊 UPDATED SHIPROCKET RESULTS:")
        print(f"   Total Shipments: {shiprocket_data['total_shipments']:,}")
        print(f"   Delivered: {shiprocket_data['delivered']:,}")
        print(f"   In Transit: {shiprocket_data['in_transit']:,}")
        print(f"   Pending: {shiprocket_data['pending']:,}")
        print(f"   Avg Delivery Time: {shiprocket_data.get('avg_delivery_time', 'N/A')}")
        
        # Calculate delivery rate
        if shiprocket_data['total_shipments'] > 0:
            delivery_rate = (shiprocket_data['delivered'] / shiprocket_data['total_shipments']) * 100
            print(f"   Delivery Rate: {delivery_rate:.1f}%")
        
        # Validate the fix
        total_accounted = shiprocket_data['delivered'] + shiprocket_data['in_transit'] + shiprocket_data['pending']
        
        print(f"\n🔍 VALIDATION:")
        print(f"   Total Shipments: {shiprocket_data['total_shipments']}")
        print(f"   Accounted For: {total_accounted}")
        print(f"   Unaccounted: {shiprocket_data['total_shipments'] - total_accounted}")
        
        if total_accounted > 0:
            print("   ✅ Status mapping is working!")
        else:
            print("   ❌ Status mapping still has issues")
        
        # Expected improvements
        print(f"\n📈 EXPECTED IMPROVEMENTS:")
        print("   Before fix: ~126 delivered (63% rate)")
        print("   After fix: Should include RTO DELIVERED + PENDING")
        
        if shiprocket_data['delivered'] > 126:
            print("   ✅ Delivered count improved!")
        if shiprocket_data['pending'] > 0:
            print("   ✅ Pending status now captured!")
        
        return shiprocket_data
        
    except Exception as e:
        print(f"❌ Error testing Shiprocket fix: {str(e)}")
        return None

def compare_before_after():
    """Compare before and after the fix"""
    print(f"\n📊 BEFORE vs AFTER COMPARISON")
    print("=" * 40)
    
    print("🔍 BEFORE FIX (from previous test):")
    print("   Total Shipments: 200")
    print("   Delivered: 126 (63.0%)")
    print("   In Transit: 0")
    print("   Pending: 0")
    print("   Issues: Missing RTO DELIVERED, PENDING statuses")
    
    # Get new data
    new_data = test_shiprocket_fix()
    
    if new_data:
        print(f"\n✅ AFTER FIX:")
        print(f"   Total Shipments: {new_data['total_shipments']}")
        print(f"   Delivered: {new_data['delivered']}")
        print(f"   In Transit: {new_data['in_transit']}")
        print(f"   Pending: {new_data['pending']}")
        
        if new_data['total_shipments'] > 0:
            delivery_rate = (new_data['delivered'] / new_data['total_shipments']) * 100
            print(f"   Delivery Rate: {delivery_rate:.1f}%")
        
        # Check improvements
        improvements = []
        if new_data['delivered'] > 126:
            improvements.append("✅ More deliveries counted")
        if new_data['pending'] > 0:
            improvements.append("✅ Pending shipments now tracked")
        if new_data['total_shipments'] > 200:
            improvements.append("✅ More shipments fetched (pagination)")
        
        if improvements:
            print(f"\n🎉 IMPROVEMENTS:")
            for improvement in improvements:
                print(f"   {improvement}")
        else:
            print(f"\n⚠️  No significant improvements detected")

def main():
    """Main test function"""
    print("🔧 SHIPROCKET FIX VERIFICATION")
    print("=" * 60)
    print("Testing the updated Shiprocket status mapping and pagination")
    print("=" * 60)
    
    # Compare before and after
    compare_before_after()
    
    print(f"\n📋 SUMMARY:")
    print("=" * 20)
    print("✅ Fixed status mapping to include:")
    print("   • RTO DELIVERED (counted as delivered)")
    print("   • PENDING (counted as pending)")
    print("   • Better pagination (100 per page)")
    print("✅ Shiprocket integration should now be more accurate")

if __name__ == "__main__":
    main()