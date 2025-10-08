#!/usr/bin/env python3
"""
Test Shiprocket API Data Fetching
Check if Shiprocket API is working correctly and returning proper data
"""

from business_chatbot_real import APIConnector
from datetime import datetime, timedelta
import json

def test_shiprocket_current_data():
    """Test current Shiprocket data fetching"""
    print("🚚 TESTING SHIPROCKET CURRENT DATA")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    try:
        print("🔄 Fetching current Shiprocket data...")
        shiprocket_data = api_connector.get_shiprocket_data()
        
        print(f"📊 SHIPROCKET RESULTS:")
        print(f"   Total Shipments: {shiprocket_data['total_shipments']:,}")
        print(f"   Delivered: {shiprocket_data['delivered']:,}")
        print(f"   In Transit: {shiprocket_data['in_transit']:,}")
        print(f"   Pending: {shiprocket_data['pending']:,}")
        print(f"   Avg Delivery Time: {shiprocket_data.get('avg_delivery_time', 'N/A')}")
        
        # Calculate delivery rate
        if shiprocket_data['total_shipments'] > 0:
            delivery_rate = (shiprocket_data['delivered'] / shiprocket_data['total_shipments']) * 100
            print(f"   Delivery Rate: {delivery_rate:.1f}%")
        else:
            print(f"   Delivery Rate: N/A (no shipments)")
        
        # Check if data looks reasonable
        if shiprocket_data['total_shipments'] > 0:
            print("   ✅ Shipment data available")
        else:
            print("   ⚠️  No shipment data")
            
        if shiprocket_data['delivered'] >= 0:
            print("   ✅ Delivery data available")
        else:
            print("   ⚠️  No delivery data")
        
        return shiprocket_data
        
    except Exception as e:
        print(f"❌ Error testing Shiprocket current data: {str(e)}")
        return None

def test_shiprocket_period_data():
    """Test Shiprocket data for specific periods"""
    print(f"\n📅 TESTING SHIPROCKET PERIOD DATA")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    # Test last 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    try:
        print(f"🔄 Fetching Shiprocket data for last 30 days...")
        print(f"   Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        shiprocket_period_data = api_connector.get_shiprocket_data_for_period(start_date, end_date)
        
        print(f"📊 SHIPROCKET PERIOD RESULTS:")
        print(f"   Total Shipments: {shiprocket_period_data['total_shipments']:,}")
        print(f"   Delivered: {shiprocket_period_data['delivered']:,}")
        print(f"   In Transit: {shiprocket_period_data['in_transit']:,}")
        print(f"   Pending: {shiprocket_period_data['pending']:,}")
        print(f"   Avg Delivery Time: {shiprocket_period_data.get('avg_delivery_time', 'N/A')}")
        
        return shiprocket_period_data
        
    except Exception as e:
        print(f"❌ Error testing Shiprocket period data: {str(e)}")
        return None

def test_shiprocket_api_direct():
    """Test direct Shiprocket API call to see raw response"""
    print(f"\n🔍 TESTING DIRECT SHIPROCKET API CALL")
    print("=" * 40)
    
    import os
    import requests
    from dotenv import load_dotenv
    
    load_dotenv()
    
    shiprocket_token = os.getenv("SHIPROCKET_API_TOKEN")
    
    if not shiprocket_token:
        print("❌ Shiprocket token not found in .env file")
        return
    
    try:
        # Test API call
        headers = {
            'Authorization': f'Bearer {shiprocket_token}',
            'Content-Type': 'application/json'
        }
        
        print(f"🔄 Making direct API call...")
        print(f"   URL: https://apiv2.shiprocket.in/v1/external/shipments")
        
        response = requests.get(
            "https://apiv2.shiprocket.in/v1/external/shipments",
            headers=headers,
            params={'per_page': 10}  # Limit to 10 for testing
        )
        
        print(f"📊 API RESPONSE:")
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response Keys: {list(data.keys())}")
            
            shipments = data.get("data", [])
            print(f"   Shipments Count: {len(shipments)}")
            
            if shipments:
                # Show sample shipment data
                sample_shipment = shipments[0]
                print(f"   Sample Shipment Keys: {list(sample_shipment.keys())}")
                print(f"   Sample Status: {sample_shipment.get('status', 'N/A')}")
                print(f"   Sample AWB: {sample_shipment.get('awb_code', 'N/A')}")
                print(f"   Sample Order ID: {sample_shipment.get('order_id', 'N/A')}")
                
                # Count statuses
                status_counts = {}
                for shipment in shipments:
                    status = shipment.get('status', 'UNKNOWN')
                    status_counts[status] = status_counts.get(status, 0) + 1
                
                print(f"   Status Breakdown (sample):")
                for status, count in status_counts.items():
                    print(f"     {status}: {count}")
            else:
                print("   ⚠️  No shipments data returned")
                
        elif response.status_code == 401:
            print(f"   ❌ Authentication Error: Token might be expired")
        elif response.status_code == 429:
            print(f"   ❌ Rate Limit Error: Too many requests")
        else:
            print(f"   ❌ API Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Error with direct API call: {str(e)}")

def test_shiprocket_fallback():
    """Test Shiprocket fallback data"""
    print(f"\n🔄 TESTING SHIPROCKET FALLBACK DATA")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    try:
        # Get fallback data
        fallback_data = api_connector._get_fallback_shiprocket_data()
        
        print(f"📊 FALLBACK DATA:")
        print(f"   Total Shipments: {fallback_data['total_shipments']:,}")
        print(f"   Delivered: {fallback_data['delivered']:,}")
        print(f"   In Transit: {fallback_data['in_transit']:,}")
        print(f"   Pending: {fallback_data['pending']:,}")
        print(f"   Avg Delivery Time: {fallback_data.get('avg_delivery_time', 'N/A')}")
        
        delivery_rate = (fallback_data['delivered'] / fallback_data['total_shipments']) * 100
        print(f"   Delivery Rate: {delivery_rate:.1f}%")
        
        print("   ℹ️  This is fallback data used when API fails")
        
    except Exception as e:
        print(f"❌ Error testing fallback data: {str(e)}")

def compare_shiprocket_methods():
    """Compare different Shiprocket data fetching methods"""
    print(f"\n🔬 COMPARING SHIPROCKET METHODS")
    print("=" * 40)
    
    # Get current data
    current_data = test_shiprocket_current_data()
    
    # Get period data  
    period_data = test_shiprocket_period_data()
    
    if current_data and period_data:
        print(f"\n📊 COMPARISON:")
        print(f"   Current Total: {current_data['total_shipments']:,}")
        print(f"   Period Total: {period_data['total_shipments']:,}")
        print(f"   Current Delivered: {current_data['delivered']:,}")
        print(f"   Period Delivered: {period_data['delivered']:,}")
        
        if current_data['total_shipments'] != period_data['total_shipments']:
            print("   ⚠️  Shipment counts differ between methods")
        if current_data['delivered'] != period_data['delivered']:
            print("   ⚠️  Delivery counts differ between methods")
    
    # Test fallback
    test_shiprocket_fallback()

def test_shiprocket_integration():
    """Test Shiprocket integration in main app"""
    print(f"\n🔗 TESTING SHIPROCKET INTEGRATION")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    try:
        # Test as part of current business data
        print("🔄 Testing Shiprocket in current business data...")
        
        current_business_data = {
            "shiprocket": api_connector.get_shiprocket_data()
        }
        
        shiprocket = current_business_data["shiprocket"]
        
        print(f"📊 INTEGRATION TEST:")
        print(f"   Data Type: {type(shiprocket)}")
        print(f"   Has Required Keys: {all(key in shiprocket for key in ['total_shipments', 'delivered', 'in_transit', 'pending'])}")
        
        if shiprocket['total_shipments'] > 0:
            delivery_rate = (shiprocket['delivered'] / shiprocket['total_shipments']) * 100
            print(f"   Delivery Rate Calculation: {delivery_rate:.1f}%")
            print("   ✅ Integration working correctly")
        else:
            print("   ⚠️  No shipment data in integration")
        
    except Exception as e:
        print(f"❌ Error testing integration: {str(e)}")

def main():
    """Main test function"""
    print("🚚 SHIPROCKET API TESTING SUITE")
    print("=" * 60)
    print("Checking if Shiprocket API is working correctly")
    print("=" * 60)
    
    # Test current data
    test_shiprocket_current_data()
    
    # Test period data
    test_shiprocket_period_data()
    
    # Test direct API call
    test_shiprocket_api_direct()
    
    # Compare methods
    compare_shiprocket_methods()
    
    # Test integration
    test_shiprocket_integration()
    
    print(f"\n📋 DIAGNOSIS:")
    print("=" * 20)
    print("Common Shiprocket issues:")
    print("• API token expired (401 error)")
    print("• Rate limiting (429 error)")
    print("• No shipments in date range")
    print("• Incorrect API endpoint")
    print("• Network connectivity issues")

if __name__ == "__main__":
    main()