#!/usr/bin/env python3
"""
Test the YTD Summary functionality
"""

from ytd_summary import YTDSummary

def test_ytd_summary():
    """Test YTD summary with your actual API credentials"""
    print("🧪 Testing YTD Summary...")
    
    try:
        ytd = YTDSummary()
        summary = ytd.get_ytd_summary()
        
        print("\n✅ Business Summary Retrieved Successfully!")
        print(f"Period: {summary['period']}")
        print(f"Data as of: {summary['data_as_of']}")
        
        shopify = summary['shopify']
        meta = summary['meta']
        print(f"\n📊 Business Metrics:")
        print(f"   Shopify Total Sales: ₹{shopify['total_sales']:,.2f}")
        print(f"   Shopify Gross Sales: ₹{shopify['gross_sales']:,.2f}")
        print(f"   Meta Ad Spend: ₹{meta['ad_spend']:,.2f}")
        print(f"   Meta ROAS: {meta['roas']:.2f}x")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False

if __name__ == "__main__":
    test_ytd_summary()