#!/usr/bin/env python3
"""
Test Shiprocket Data Accuracy
Check if the API is really returning different data for different dates
"""

from business_chatbot_real import APIConnector
from datetime import datetime, timedelta
import pytz

def test_shiprocket_data_accuracy():
    """Test if Shiprocket API date filtering actually works"""
    
    connector = APIConnector()
    print('🔍 CHECKING ACTUAL SHIPROCKET API DATA')
    print('=' * 50)

    # Test 1: Get regular data
    print('\n1️⃣ Regular get_shiprocket_data():')
    regular_data = connector.get_shiprocket_data()
    reg_total = regular_data.get('total_shipments', 0)
    reg_delivered = regular_data.get('delivered', 0)
    print(f'   Total shipments: {reg_total}')
    print(f'   Delivered: {reg_delivered}')

    # Test 2: Get data for today
    print('\n2️⃣ get_shiprocket_data_for_period (TODAY):')
    store_tz = pytz.timezone('Asia/Kolkata')
    utc_tz = pytz.UTC
    now_store = datetime.now(store_tz)
    today_start = now_store.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = now_store.replace(hour=23, minute=59, second=59, microsecond=0)
    start_date_utc = today_start.astimezone(utc_tz)
    end_date_utc = today_end.astimezone(utc_tz)

    print(f'   Date range: {today_start.strftime("%Y-%m-%d")} (IST)')
    print(f'   UTC range: {start_date_utc.strftime("%Y-%m-%d %H:%M")} to {end_date_utc.strftime("%Y-%m-%d %H:%M")}')

    today_data = connector.get_shiprocket_data_for_period(start_date_utc, end_date_utc)
    today_total = today_data.get('total_shipments', 0)
    today_delivered = today_data.get('delivered', 0)
    print(f'   Total shipments: {today_total}')
    print(f'   Delivered: {today_delivered}')

    # Test 3: Get data for yesterday
    print('\n3️⃣ get_shiprocket_data_for_period (YESTERDAY):')
    yesterday_start = (now_store - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_end = (now_store - timedelta(days=1)).replace(hour=23, minute=59, second=59, microsecond=0)
    start_date_utc = yesterday_start.astimezone(utc_tz)
    end_date_utc = yesterday_end.astimezone(utc_tz)

    print(f'   Date range: {yesterday_start.strftime("%Y-%m-%d")} (IST)')
    yesterday_data = connector.get_shiprocket_data_for_period(start_date_utc, end_date_utc)
    yesterday_total = yesterday_data.get('total_shipments', 0)
    yesterday_delivered = yesterday_data.get('delivered', 0)
    print(f'   Total shipments: {yesterday_total}')
    print(f'   Delivered: {yesterday_delivered}')

    # Test 4: Get data for a week ago
    print('\n4️⃣ get_shiprocket_data_for_period (WEEK AGO):')
    week_ago_start = (now_store - timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago_end = (now_store - timedelta(days=7)).replace(hour=23, minute=59, second=59, microsecond=0)
    start_date_utc = week_ago_start.astimezone(utc_tz)
    end_date_utc = week_ago_end.astimezone(utc_tz)

    print(f'   Date range: {week_ago_start.strftime("%Y-%m-%d")} (IST)')
    week_data = connector.get_shiprocket_data_for_period(start_date_utc, end_date_utc)
    week_total = week_data.get('total_shipments', 0)
    week_delivered = week_data.get('delivered', 0)
    print(f'   Total shipments: {week_total}')
    print(f'   Delivered: {week_delivered}')

    # Analysis
    print('\n🔍 ANALYSIS:')
    print('=' * 30)
    print(f'Regular API: {reg_total} shipments, {reg_delivered} delivered')
    print(f'Today API: {today_total} shipments, {today_delivered} delivered')
    print(f'Yesterday API: {yesterday_total} shipments, {yesterday_delivered} delivered')
    print(f'Week Ago API: {week_total} shipments, {week_delivered} delivered')

    # Check if all data is the same
    all_totals = [reg_total, today_total, yesterday_total, week_total]
    all_delivered = [reg_delivered, today_delivered, yesterday_delivered, week_delivered]

    if len(set(all_totals)) == 1 and len(set(all_delivered)) == 1:
        print('\n❌ CRITICAL ISSUE: ALL DATA IS IDENTICAL!')
        print('💡 The Shiprocket API date filtering is NOT working')
        print('🔧 Possible reasons:')
        print('   • API parameters are incorrect')
        print('   • API doesn\'t support date filtering')
        print('   • Date format is wrong')
        print('   • API always returns recent shipments regardless of dates')
        
        print('\n🛠️  RECOMMENDED SOLUTION:')
        print('   • Use the regular API and show honest "Recent Data" labels')
        print('   • Don\'t pretend to have daily breakdowns')
        print('   • Focus on overall trends and performance')
        
        return False
    else:
        print('\n✅ Date filtering appears to be working!')
        print('📊 Different dates return different data')
        return True

if __name__ == "__main__":
    test_shiprocket_data_accuracy()