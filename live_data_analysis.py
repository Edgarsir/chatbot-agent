#!/usr/bin/env python3
"""
Live Data Analysis - Fetch Real Metrics from APIs
Calculate actual performance metrics using live credentials
"""

import requests
import json
from datetime import datetime, timedelta
import pytz
from dotenv import load_dotenv
import os

load_dotenv()

class LiveDataAnalyzer:
    def __init__(self):
        # Shopify credentials
        self.shopify_url = os.getenv("SHOPIFY_SHOP_URL")
        self.shopify_token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        self.shopify_version = os.getenv("SHOPIFY_API_VERSION", "2023-10")
        
        # Meta credentials
        self.meta_token = os.getenv("META_ACCESS_TOKEN")
        self.meta_ad_account = os.getenv("META_AD_ACCOUNT_ID")
        
        # Shiprocket credentials
        self.shiprocket_token = os.getenv("SHIPROCKET_API_TOKEN")
        
        # Store timezone
        self.store_tz = pytz.timezone('Asia/Kolkata')
        
    def fetch_shopify_current_data(self):
        """Fetch current Shopify data (last 30 days)"""
        try:
            headers = {
                'X-Shopify-Access-Token': self.shopify_token,
                'Content-Type': 'application/json'
            }
            
            base_url = f"https://{self.shopify_url}/admin/api/{self.shopify_version}"
            
            # Get last 30 days in store timezone
            now_store = datetime.now(self.store_tz)
            end_date = now_store.replace(hour=23, minute=59, second=59)
            start_date = (now_store - timedelta(days=30)).replace(hour=0, minute=0, second=0)
            
            # Convert to UTC for API
            start_utc = start_date.astimezone(pytz.UTC)
            end_utc = end_date.astimezone(pytz.UTC)
            
            print(f"📊 Fetching Shopify data from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')} IST")
            
            # Get orders
            orders_response = requests.get(
                f"{base_url}/orders.json",
                headers=headers,
                params={
                    'status': 'any',
                    'created_at_min': start_utc.isoformat(),
                    'created_at_max': end_utc.isoformat(),
                    'limit': 250,
                    'fields': 'id,name,total_price,subtotal_price,created_at,financial_status,line_items,test,tags'
                }
            )
            
            if orders_response.status_code == 200:
                orders = orders_response.json().get("orders", [])
                
                # Filter real orders (exclude test orders)
                real_orders = []
                for order in orders:
                    if order.get('test', False):
                        continue
                    tags = order.get('tags', '').lower()
                    if any(test_tag in tags for test_tag in ['test', 'sample', 'internal']):
                        continue
                    real_orders.append(order)
                
                # Calculate metrics
                total_orders = len(real_orders)
                paid_orders = len([o for o in real_orders if o.get('financial_status') == 'paid'])
                
                total_sales = sum(float(order.get("total_price", 0)) for order in real_orders)
                gross_sales = sum(float(order.get("subtotal_price", order.get("total_price", 0))) for order in real_orders)
                
                avg_order_value = total_sales / total_orders if total_orders > 0 else 0
                
                # Get top products
                product_sales = {}
                for order in real_orders:
                    for item in order.get("line_items", []):
                        product_name = item.get("name", "Unknown")
                        quantity = int(item.get("quantity", 0))
                        price = float(item.get("price", 0))
                        
                        if product_name not in product_sales:
                            product_sales[product_name] = {"sales": 0, "units": 0}
                        
                        product_sales[product_name]["sales"] += price * quantity
                        product_sales[product_name]["units"] += quantity
                
                top_products = sorted(product_sales.items(), key=lambda x: x[1]["sales"], reverse=True)[:5]
                
                return {
                    "status": "success",
                    "total_orders": total_orders,
                    "paid_orders": paid_orders,
                    "total_sales": total_sales,
                    "gross_sales": gross_sales,
                    "avg_order_value": avg_order_value,
                    "top_products": [{"name": name, "sales": data["sales"], "units": data["units"]} 
                                   for name, data in top_products],
                    "period": "Last 30 days"
                }
            else:
                return {"status": "error", "message": f"Shopify API error: {orders_response.status_code}"}
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def fetch_meta_current_data(self):
        """Fetch current Meta ads data (last 30 days)"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            
            base_url = "https://graph.facebook.com/v18.0"
            insights_url = f"{base_url}/act_{self.meta_ad_account}/insights"
            
            params = {
                'access_token': self.meta_token,
                'fields': 'spend,impressions,clicks,conversions,ctr,actions,purchase_roas',
                'time_range': f'{{"since":"{start_date.strftime("%Y-%m-%d")}","until":"{end_date.strftime("%Y-%m-%d")}"}}',
                'level': 'account'
            }
            
            print(f"📱 Fetching Meta ads data from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
            
            response = requests.get(insights_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                insights = data.get("data", [])
                
                if insights:
                    insight = insights[0]
                    spend = float(insight.get("spend", 0))
                    clicks = int(insight.get("clicks", 0))
                    impressions = int(insight.get("impressions", 0))
                    
                    ctr = (clicks / impressions * 100) if impressions > 0 else 0
                    
                    # Get ROAS
                    purchase_roas_data = insight.get("purchase_roas", [])
                    if purchase_roas_data and len(purchase_roas_data) > 0:
                        roas = float(purchase_roas_data[0].get("value", 0))
                    else:
                        roas = 0
                    
                    # Get conversions
                    actions = insight.get("actions", [])
                    conversions = 0
                    purchases = 0
                    
                    for action in actions:
                        action_type = action.get("action_type", "")
                        value = int(action.get("value", 0))
                        
                        if action_type in ["purchase", "omni_purchase", "onsite_web_purchase"]:
                            purchases += value
                        elif action_type in ["complete_registration", "lead"]:
                            conversions += value
                    
                    total_conversions = conversions + purchases
                    
                    return {
                        "status": "success",
                        "ad_spend": spend,
                        "impressions": impressions,
                        "clicks": clicks,
                        "ctr": round(ctr, 2),
                        "roas": round(roas, 2),
                        "conversions": total_conversions,
                        "purchases": purchases,
                        "period": "Last 30 days"
                    }
                else:
                    return {"status": "error", "message": "No Meta insights data found"}
            else:
                return {"status": "error", "message": f"Meta API error: {response.status_code} - {response.text}"}
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def fetch_shiprocket_current_data(self):
        """Fetch current Shiprocket data"""
        try:
            headers = {
                'Authorization': f'Bearer {self.shiprocket_token}',
                'Content-Type': 'application/json'
            }
            
            print(f"🚚 Fetching Shiprocket shipment data...")
            
            # Get shipments
            response = requests.get(
                "https://apiv2.shiprocket.in/v1/external/shipments",
                headers=headers,
                params={'per_page': 100}
            )
            
            if response.status_code == 200:
                shipments_data = response.json()
                shipments = shipments_data.get("data", [])
                
                total_shipments = len(shipments)
                
                # Status mapping
                delivered_statuses = ["DELIVERED", "RTO DELIVERED"]
                in_transit_statuses = ["SHIPPED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "PICKUP_SCHEDULED"]
                pending_statuses = ["NEW", "PICKUP_PENDING", "READY_TO_SHIP", "PENDING"]
                
                delivered = sum(1 for s in shipments if s.get("status") in delivered_statuses)
                in_transit = sum(1 for s in shipments if s.get("status") in in_transit_statuses)
                pending = sum(1 for s in shipments if s.get("status") in pending_statuses)
                
                delivery_rate = (delivered / total_shipments * 100) if total_shipments > 0 else 0
                
                return {
                    "status": "success",
                    "total_shipments": total_shipments,
                    "delivered": delivered,
                    "in_transit": in_transit,
                    "pending": pending,
                    "delivery_rate": round(delivery_rate, 1),
                    "period": "Current data"
                }
            else:
                return {"status": "error", "message": f"Shiprocket API error: {response.status_code}"}
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def calculate_business_metrics(self, shopify_data, meta_data, shiprocket_data):
        """Calculate comprehensive business metrics"""
        if shopify_data["status"] != "success":
            return {"error": "Shopify data unavailable"}
        
        metrics = {
            "period": "Last 30 Days",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S IST"),
            "shopify": {
                "total_orders": shopify_data["total_orders"],
                "paid_orders": shopify_data["paid_orders"],
                "total_sales": shopify_data["total_sales"],
                "gross_sales": shopify_data["gross_sales"],
                "avg_order_value": shopify_data["avg_order_value"],
                "top_products": shopify_data["top_products"][:3]
            }
        }
        
        if meta_data["status"] == "success":
            metrics["meta"] = {
                "ad_spend": meta_data["ad_spend"],
                "roas": meta_data["roas"],
                "impressions": meta_data["impressions"],
                "clicks": meta_data["clicks"],
                "ctr": meta_data["ctr"],
                "conversions": meta_data["conversions"]
            }
            
            # Calculate additional metrics
            if meta_data["ad_spend"] > 0:
                metrics["calculated"] = {
                    "cost_per_order": meta_data["ad_spend"] / shopify_data["total_orders"],
                    "cost_per_click": meta_data["ad_spend"] / meta_data["clicks"] if meta_data["clicks"] > 0 else 0,
                    "conversion_rate": (meta_data["conversions"] / meta_data["clicks"] * 100) if meta_data["clicks"] > 0 else 0
                }
        
        if shiprocket_data["status"] == "success":
            metrics["shiprocket"] = {
                "total_shipments": shiprocket_data["total_shipments"],
                "delivered": shiprocket_data["delivered"],
                "delivery_rate": shiprocket_data["delivery_rate"],
                "in_transit": shiprocket_data["in_transit"],
                "pending": shiprocket_data["pending"]
            }
        
        return metrics
    
    def analyze_performance(self):
        """Fetch and analyze all platform data"""
        print("🔄 Fetching live data from all platforms...")
        print("=" * 60)
        
        # Fetch data from all platforms
        shopify_data = self.fetch_shopify_current_data()
        meta_data = self.fetch_meta_current_data()
        shiprocket_data = self.fetch_shiprocket_current_data()
        
        print("\n📊 LIVE DATA RESULTS")
        print("=" * 60)
        
        # Display individual results
        print(f"\n🛍️  SHOPIFY: {shopify_data['status'].upper()}")
        if shopify_data["status"] == "success":
            print(f"   Orders: {shopify_data['total_orders']} (Paid: {shopify_data['paid_orders']})")
            print(f"   Sales: ₹{shopify_data['total_sales']:,.2f}")
            print(f"   AOV: ₹{shopify_data['avg_order_value']:,.2f}")
        else:
            print(f"   Error: {shopify_data['message']}")
        
        print(f"\n📱 META ADS: {meta_data['status'].upper()}")
        if meta_data["status"] == "success":
            print(f"   Spend: ₹{meta_data['ad_spend']:,.2f}")
            print(f"   ROAS: {meta_data['roas']:.2f}x")
            print(f"   CTR: {meta_data['ctr']:.2f}%")
            print(f"   Impressions: {meta_data['impressions']:,}")
        else:
            print(f"   Error: {meta_data['message']}")
        
        print(f"\n🚚 SHIPROCKET: {shiprocket_data['status'].upper()}")
        if shiprocket_data["status"] == "success":
            print(f"   Shipments: {shiprocket_data['total_shipments']}")
            print(f"   Delivered: {shiprocket_data['delivered']} ({shiprocket_data['delivery_rate']:.1f}%)")
            print(f"   In Transit: {shiprocket_data['in_transit']}")
        else:
            print(f"   Error: {shiprocket_data['message']}")
        
        # Calculate comprehensive metrics
        metrics = self.calculate_business_metrics(shopify_data, meta_data, shiprocket_data)
        
        if "error" not in metrics:
            print(f"\n💡 CALCULATED BUSINESS METRICS")
            print("=" * 60)
            print(f"📊 Period: {metrics['period']}")
            print(f"⏰ Updated: {metrics['timestamp']}")
            
            if "calculated" in metrics:
                calc = metrics["calculated"]
                print(f"\n📈 Performance Metrics:")
                print(f"   Cost per Order: ₹{calc['cost_per_order']:,.2f}")
                print(f"   Cost per Click: ₹{calc['cost_per_click']:,.2f}")
                print(f"   Conversion Rate: {calc['conversion_rate']:.2f}%")
            
            if "shiprocket" in metrics:
                ship = metrics["shiprocket"]
                print(f"\n🚚 Logistics Performance:")
                print(f"   Delivery Success Rate: {ship['delivery_rate']:.1f}%")
                print(f"   Orders in Transit: {ship['in_transit']}")
        
        return metrics

def main():
    analyzer = LiveDataAnalyzer()
    results = analyzer.analyze_performance()
    
    # Save results to file
    with open('live_metrics_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n✅ Results saved to 'live_metrics_results.json'")

if __name__ == "__main__":
    main()