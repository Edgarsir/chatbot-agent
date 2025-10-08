#!/usr/bin/env python3
"""
Test Meta API Data Fetching
Check if Meta API is working correctly and returning proper data
"""

from business_chatbot_real import APIConnector
from datetime import datetime, timedelta
import json

def test_meta_current_data():
    """Test current Meta data fetching"""
    print("📱 TESTING META CURRENT DATA")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    try:
        print("🔄 Fetching current Meta data (last 30 days)...")
        meta_data = api_connector.get_meta_data()
        
        print(f"📊 META RESULTS:")
        print(f"   Ad Spend: ₹{meta_data['ad_spend']:,.2f}")
        print(f"   ROAS: {meta_data['roas']:.2f}x")
        print(f"   CTR: {meta_data['ctr']:.2f}%")
        print(f"   Impressions: {meta_data['impressions']:,}")
        print(f"   Clicks: {meta_data['clicks']:,}")
        print(f"   Conversions: {meta_data.get('conversions', 'N/A')}")
        
        # Check if data looks reasonable
        if meta_data['ad_spend'] > 0:
            print("   ✅ Ad spend data available")
        else:
            print("   ⚠️  No ad spend data")
            
        if meta_data['roas'] > 0:
            print("   ✅ ROAS data available")
        else:
            print("   ⚠️  ROAS is 0 - might be an issue")
            
        if meta_data['impressions'] > 0:
            print("   ✅ Impressions data available")
        else:
            print("   ⚠️  No impressions data")
        
        return meta_data
        
    except Exception as e:
        print(f"❌ Error testing Meta current data: {str(e)}")
        return None

def test_meta_period_data():
    """Test Meta data for specific periods"""
    print(f"\n📅 TESTING META PERIOD DATA")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    # Test last 7 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    try:
        print(f"🔄 Fetching Meta data for last 7 days...")
        print(f"   Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        meta_period_data = api_connector.get_meta_data_for_period(start_date, end_date)
        
        print(f"📊 META PERIOD RESULTS:")
        print(f"   Ad Spend: ₹{meta_period_data['ad_spend']:,.2f}")
        print(f"   ROAS: {meta_period_data['roas']:.2f}x")
        print(f"   CTR: {meta_period_data['ctr']:.2f}%")
        print(f"   Impressions: {meta_period_data['impressions']:,}")
        print(f"   Clicks: {meta_period_data['clicks']:,}")
        print(f"   Conversions: {meta_period_data.get('conversions', 'N/A')}")
        
        return meta_period_data
        
    except Exception as e:
        print(f"❌ Error testing Meta period data: {str(e)}")
        return None

def test_meta_api_direct():
    """Test direct Meta API call to see raw response"""
    print(f"\n🔍 TESTING DIRECT META API CALL")
    print("=" * 40)
    
    import os
    import requests
    from dotenv import load_dotenv
    
    load_dotenv()
    
    meta_token = os.getenv("META_ACCESS_TOKEN")
    meta_ad_account = os.getenv("META_AD_ACCOUNT_ID")
    
    if not meta_token or not meta_ad_account:
        print("❌ Meta credentials not found in .env file")
        return
    
    try:
        # Test API call
        base_url = "https://graph.facebook.com/v18.0"
        insights_url = f"{base_url}/act_{meta_ad_account}/insights"
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        time_range = f'{{"since":"{start_date.strftime("%Y-%m-%d")}","until":"{end_date.strftime("%Y-%m-%d")}"}}' 
        
        params = {
            'access_token': meta_token,
            'fields': 'spend,impressions,clicks,conversions,ctr,actions,purchase_roas',
            'time_range': time_range,
            'level': 'account'
        }
        
        print(f"🔄 Making direct API call...")
        print(f"   URL: {insights_url}")
        print(f"   Time Range: {time_range}")
        
        response = requests.get(insights_url, params=params)
        
        print(f"📊 API RESPONSE:")
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response Keys: {list(data.keys())}")
            
            insights = data.get("data", [])
            print(f"   Insights Count: {len(insights)}")
            
            if insights:
                insight = insights[0]
                print(f"   Raw Insight Keys: {list(insight.keys())}")
                print(f"   Raw Spend: {insight.get('spend', 'N/A')}")
                print(f"   Raw Impressions: {insight.get('impressions', 'N/A')}")
                print(f"   Raw Clicks: {insight.get('clicks', 'N/A')}")
                print(f"   Raw Actions: {insight.get('actions', 'N/A')}")
                print(f"   Raw Purchase ROAS: {insight.get('purchase_roas', 'N/A')}")
            else:
                print("   ⚠️  No insights data returned")
                
        else:
            print(f"   ❌ API Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Error with direct API call: {str(e)}")

def compare_meta_methods():
    """Compare different Meta data fetching methods"""
    print(f"\n🔬 COMPARING META METHODS")
    print("=" * 40)
    
    api_connector = APIConnector()
    
    # Get current data
    current_data = test_meta_current_data()
    
    # Get period data  
    period_data = test_meta_period_data()
    
    if current_data and period_data:
        print(f"\n📊 COMPARISON:")
        print(f"   Current ROAS: {current_data['roas']:.2f}x")
        print(f"   Period ROAS: {period_data['roas']:.2f}x")
        print(f"   Current Spend: ₹{current_data['ad_spend']:,.2f}")
        print(f"   Period Spend: ₹{period_data['ad_spend']:,.2f}")
        
        if current_data['roas'] != period_data['roas']:
            print("   ⚠️  ROAS values differ between methods")
        if current_data['ad_spend'] != period_data['ad_spend']:
            print("   ⚠️  Ad spend values differ between methods")

def main():
    """Main test function"""
    print("📱 META API TESTING SUITE")
    print("=" * 60)
    print("Checking if Meta API is fetching correct data")
    print("=" * 60)
    
    # Test current data
    test_meta_current_data()
    
    # Test period data
    test_meta_period_data()
    
    # Test direct API call
    test_meta_api_direct()
    
    # Compare methods
    compare_meta_methods()
    
    print(f"\n📋 DIAGNOSIS:")
    print("=" * 20)
    print("If ROAS shows as 0.00x, possible issues:")
    print("• Meta API credentials expired")
    print("• No purchase conversion data in the period")
    print("• API rate limiting")
    print("• Incorrect date range format")

if __name__ == "__main__":
    main()