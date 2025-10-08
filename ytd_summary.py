#!/usr/bin/env python3
"""
Year-to-Date Business Summary
Simple aggregated metrics without daily breakdowns
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

class YTDSummary:
    def __init__(self):
        # Shopify credentials
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
        
        # Meta credentials
        self.meta_token = os.getenv("META_ACCESS_TOKEN")
        self.meta_ad_account = os.getenv("META_AD_ACCOUNT_ID")
        
        # Store timezone
        self.store_tz = pytz.timezone('Asia/Kolkata')
        self.utc_tz = pytz.UTC

    def get_ytd_summary(self):
        """Get Year-to-Date summary - Jan 1, 2025 to current date only"""
        print("📊 Fetching Business Summary (Jan 1, 2025 to current date)...")
        
        # Get current date in store timezone
        now_store = datetime.now(self.store_tz)
        
        # 2025 YTD (Jan 1, 2025 to current date) - this is what you want
        year_2025_start = self.store_tz.localize(datetime(2025, 1, 1, 0, 0, 0))
        year_2025_end = now_store.replace(hour=23, minute=59, second=59, microsecond=0)
        
        # Get Shopify data (total sales)
        shopify_data = self._get_shopify_sales_for_period(year_2025_start, year_2025_end)
        
        # Get Meta ads data (spend + ROAS only)
        meta_data = self._get_meta_ytd_data(year_2025_start, year_2025_end)
        
        return {
            "period": "Jan 1, 2025 to Current Date",
            "data_as_of": now_store.strftime("%Y-%m-%d %H:%M IST"),
            "shopify": {
                "total_sales": shopify_data["total_sales"],
                "gross_sales": shopify_data["gross_sales"]
            },
            "meta": {
                "ad_spend": meta_data["ad_spend"],
                "roas": meta_data["roas"]
            }
        }

    def _get_shopify_sales_for_period(self, start_date, end_date):
        """Get total sales and gross sales for a specific period - using month-by-month approach"""
        try:
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            print(f"   📅 Fetching Shopify sales from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
            
            # Break down into monthly chunks to avoid pagination issues
            all_orders = []
            current_date = start_date
            
            import time
            
            while current_date < end_date:
                # Get month boundaries
                month_start = current_date
                if current_date.month == 12:
                    month_end = self.store_tz.localize(datetime(current_date.year + 1, 1, 1, 0, 0, 0)) - timedelta(seconds=1)
                else:
                    month_end = self.store_tz.localize(datetime(current_date.year, current_date.month + 1, 1, 0, 0, 0)) - timedelta(seconds=1)
                
                # Don't go beyond end_date
                if month_end > end_date:
                    month_end = end_date
                
                # Convert to UTC for API
                month_start_utc = month_start.astimezone(self.utc_tz)
                month_end_utc = month_end.astimezone(self.utc_tz)
                
                print(f"   📦 Fetching {month_start.strftime('%B %Y')}...")
                
                # Get orders for this month with proper pagination
                month_orders = []
                since_id = None
                
                while True:
                    params = {
                        'status': 'any',
                        'created_at_min': month_start_utc.isoformat(),
                        'created_at_max': month_end_utc.isoformat(),
                        'limit': 250,
                        'fields': 'id,total_price,subtotal_price,test'
                    }
                    
                    if since_id:
                        params['since_id'] = since_id
                    
                    response = requests.get(f"{base_url}/orders.json", headers=headers, params=params)
                    
                    if response.status_code == 200:
                        data = response.json()
                        orders = data.get("orders", [])
                        
                        if not orders:  # No more orders
                            break
                        
                        # Filter out test orders
                        real_orders = [o for o in orders if not o.get('test', False)]
                        month_orders.extend(real_orders)
                        
                        # Set since_id for next page
                        since_id = orders[-1]['id']
                        
                        # If we got less than 250, we're done with this month
                        if len(orders) < 250:
                            break
                        
                        # Safety check - if we've fetched too many, there might be more
                        if len(month_orders) >= 1000:
                            print(f"   ⚠️  {month_start.strftime('%B')}: Reached 1000+ orders, there might be more...")
                            break
                            
                    elif response.status_code == 429:
                        print(f"   ⏳ Rate limited, waiting...")
                        time.sleep(2)
                        continue
                    else:
                        print(f"   ❌ Error {response.status_code} for {month_start.strftime('%B')}")
                        break
                    
                    time.sleep(0.1)  # Small delay between requests
                
                all_orders.extend(month_orders)
                print(f"   ✅ {month_start.strftime('%B')}: {len(month_orders)} orders")
                
                # Move to next month
                if current_date.month == 12:
                    current_date = self.store_tz.localize(datetime(current_date.year + 1, 1, 1, 0, 0, 0))
                else:
                    current_date = self.store_tz.localize(datetime(current_date.year, current_date.month + 1, 1, 0, 0, 0))
            
            # Calculate total sales and gross sales
            total_sales = sum(float(order.get("total_price", 0)) for order in all_orders)
            gross_sales = sum(float(order.get("subtotal_price", order.get("total_price", 0))) for order in all_orders)
            
            print(f"   ✅ TOTAL: {len(all_orders)} orders across all months")
            print(f"   💰 Total Sales: ₹{total_sales:,.2f}")
            print(f"   💰 Gross Sales: ₹{gross_sales:,.2f}")
            
            return {
                "total_sales": total_sales,
                "gross_sales": gross_sales
            }
            
        except Exception as e:
            print(f"   ❌ Error fetching Shopify data: {str(e)}")
            return {"total_sales": 0, "gross_sales": 0}

    def _get_meta_ytd_data(self, start_date, end_date):
        """Get Meta ads YTD data - aggregated only"""
        try:
            base_url = "https://graph.facebook.com/v18.0"
            insights_url = f"{base_url}/act_{self.meta_ad_account}/insights"
            
            time_range = f'{{"since":"{start_date.strftime("%Y-%m-%d")}","until":"{end_date.strftime("%Y-%m-%d")}"}}' 
            
            params = {
                'access_token': self.meta_token,
                'fields': 'spend,purchase_roas',
                'time_range': time_range,
                'level': 'account'
            }
            
            response = requests.get(insights_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                insights = data.get("data", [])
                
                if insights:
                    insight = insights[0]
                    spend = float(insight.get("spend", 0))
                    
                    # Get ROAS
                    purchase_roas_data = insight.get("purchase_roas", [])
                    if purchase_roas_data and len(purchase_roas_data) > 0:
                        roas = float(purchase_roas_data[0].get("value", 0))
                    else:
                        roas = 0
                    
                    print(f"   ✅ Meta YTD: Spend ₹{spend:,.2f}, ROAS {roas:.2f}")
                    
                    return {
                        "ad_spend": spend,
                        "roas": round(roas, 2)
                    }
                else:
                    print("   ⚠️  No Meta insights data found")
                    return {"ad_spend": 0, "roas": 0}
            else:
                print(f"   ❌ Meta API Error: {response.status_code}")
                return {"ad_spend": 0, "roas": 0}
                
        except Exception as e:
            print(f"   ❌ Error fetching Meta data: {str(e)}")
            return {"ad_spend": 0, "roas": 0}

def main():
    """Main function to get business summary"""
    ytd = YTDSummary()
    summary = ytd.get_ytd_summary()
    
    print("\n" + "="*70)
    print("📊 BUSINESS SUMMARY - JAN 1, 2025 TO CURRENT DATE")
    print("="*70)
    print(f"Period: {summary['period']}")
    print(f"Data as of: {summary['data_as_of']}")
    print("-"*70)
    
    # Shopify Data
    shopify = summary['shopify']
    print("🛒 SHOPIFY SALES:")
    print(f"   Total Sales:     ₹{shopify['total_sales']:,.2f}")
    print(f"   Gross Sales:     ₹{shopify['gross_sales']:,.2f}")
    
    print("-"*70)
    
    # Meta Data
    meta = summary['meta']
    print("📱 META ADS:")
    print(f"   Ad Spend:        ₹{meta['ad_spend']:,.2f}")
    print(f"   ROAS:            {meta['roas']:.2f}x")
    
    print("="*70)

if __name__ == "__main__":
    main()