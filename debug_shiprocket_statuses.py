#!/usr/bin/env python3
"""
Debug Shiprocket Status Mapping
Check what statuses are actually returned by Shiprocket API
"""

import os
import requests
from dotenv import load_dotenv
from collections import Counter

def debug_shiprocket_statuses():
    """Debug Shiprocket status values"""
    print("🔍 DEBUGGING SHIPROCKET STATUSES")
    print("=" * 40)
    
    load_dotenv()
    shiprocket_token = os.getenv("SHIPROCKET_API_TOKEN")
    
    if not shiprocket_token:
        print("❌ Shiprocket token not found")
        return
    
    try:
        headers = {
            'Authorization': f'Bearer {shiprocket_token}',
            'Content-Type': 'application/json'
        }
        
        # Get more shipments to see all statuses
        response = requests.get(
            "https://apiv2.shiprocket.in/v1/external/shipments",
            headers=headers,
            params={'per_page': 100}  # Get more data
        )
        
        if response.status_code == 200:
            data = response.json()
            shipments = data.get("data", [])
            
            print(f"📊 FETCHED {len(shipments)} SHIPMENTS")
            
            # Count all statuses
            statuses = [s.get('status', 'UNKNOWN') for s in shipments]
            status_counts = Counter(statuses)
            
            print(f"\n📋 ALL STATUS VALUES:")
            for status, count in status_counts.most_common():
                print(f"   {status}: {count}")
            
            # Check what our current mapping catches
            delivered = sum(1 for s in shipments if s.get("status") == "DELIVERED")
            in_transit = sum(1 for s in shipments if s.get("status") in ["SHIPPED", "IN_TRANSIT"])
            pending = sum(1 for s in shipments if s.get("status") in ["NEW", "PICKUP_SCHEDULED"])
            
            print(f"\n🔍 CURRENT MAPPING RESULTS:")
            print(f"   Delivered (DELIVERED): {delivered}")
            print(f"   In Transit (SHIPPED, IN_TRANSIT): {in_transit}")
            print(f"   Pending (NEW, PICKUP_SCHEDULED): {pending}")
            print(f"   Unmapped: {len(shipments) - delivered - in_transit - pending}")
            
            # Show sample shipment details
            if shipments:
                print(f"\n📦 SAMPLE SHIPMENT DETAILS:")
                sample = shipments[0]
                print(f"   Status: {sample.get('status')}")
                print(f"   Order ID: {sample.get('order_id')}")
                print(f"   Created: {sample.get('created_at')}")
                print(f"   AWB: {sample.get('awb')}")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def suggest_status_mapping():
    """Suggest improved status mapping"""
    print(f"\n💡 SUGGESTED STATUS MAPPING:")
    print("=" * 30)
    print("Based on common Shiprocket statuses:")
    print("✅ DELIVERED:")
    print("   - DELIVERED")
    print("   - RTO DELIVERED")
    print("🚛 IN TRANSIT:")
    print("   - SHIPPED")
    print("   - IN_TRANSIT") 
    print("   - OUT_FOR_DELIVERY")
    print("   - PICKUP_SCHEDULED")
    print("⏳ PENDING:")
    print("   - NEW")
    print("   - PICKUP_PENDING")
    print("   - READY_TO_SHIP")
    print("❌ FAILED/RETURNED:")
    print("   - RTO_INITIATED")
    print("   - RTO_IN_TRANSIT")
    print("   - CANCELLED")
    print("   - LOST")

if __name__ == "__main__":
    debug_shiprocket_statuses()
    suggest_status_mapping()