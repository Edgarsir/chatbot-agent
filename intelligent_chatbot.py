#!/usr/bin/env python3
"""
Intelligent Business Chatbot with Prediction System
Enhanced chatbot that can answer specific questions and make predictions
"""

import os
import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import pytz
from business_chatbot_real import APIConnector
from daily_analytics import DailyAnalyticsProcessor
import google.generativeai as genai
from dotenv import load_dotenv

# Enhanced date parsing
try:
    import dateparser
    DATEPARSER_AVAILABLE = True
except ImportError:
    DATEPARSER_AVAILABLE = False
    print("💡 Install 'dateparser' for enhanced date parsing: pip install dateparser")

load_dotenv()

class IntelligentBusinessChatbot:
    def __init__(self):
        """Initialize the intelligent chatbot"""
        self.api_connector = APIConnector()
        self.daily_processor = DailyAnalyticsProcessor()
        
        # Configure Gemini AI
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Store timezone
        self.store_tz = pytz.timezone('Asia/Kolkata')
        
        # Initialize data cache
        self.data_cache = {}
        self.cache_timestamp = None
        
    def get_yesterday_data(self) -> Dict[str, Any]:
        """Get yesterday's business data"""
        try:
            # Calculate yesterday in store timezone
            now_store = datetime.now(self.store_tz)
            yesterday = (now_store - timedelta(days=1)).date()
            
            # Get cached daily data
            daily_data = self.daily_processor.get_cached_daily_data(yesterday.strftime('%Y-%m-%d'))
            
            if daily_data and yesterday.strftime('%Y-%m-%d') in daily_data:
                return daily_data[yesterday.strftime('%Y-%m-%d')]
            else:
                # Generate fresh data if not cached
                self.daily_processor.generate_daily_report(7)
                daily_data = self.daily_processor.get_cached_daily_data(yesterday.strftime('%Y-%m-%d'))
                return daily_data.get(yesterday.strftime('%Y-%m-%d'), {})
                
        except Exception as e:
            print(f"Error getting yesterday's data: {str(e)}")
            return {}
    
    def get_specific_date_data(self, date_str: str) -> Dict[str, Any]:
        """Get data for a specific date"""
        try:
            # Validate and parse date
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Get cached daily data
            daily_data = self.daily_processor.get_cached_daily_data(date_str)
            
            if daily_data and date_str in daily_data:
                return daily_data[date_str]
            else:
                # Generate fresh data if not cached
                days_back = (datetime.now().date() - date_obj).days + 5
                self.daily_processor.generate_daily_report(min(days_back, 365))
                daily_data = self.daily_processor.get_cached_daily_data(date_str)
                return daily_data.get(date_str, {})
                
        except Exception as e:
            print(f"Error getting data for {date_str}: {str(e)}")
            return {}
    
    def get_period_data(self, days: int) -> Dict[str, Any]:
        """Get aggregated data for a period"""
        try:
            # Get daily data for the period
            daily_data = self.daily_processor.get_cached_daily_data()
            
            if not daily_data:
                self.daily_processor.generate_daily_report(days)
                daily_data = self.daily_processor.get_cached_daily_data()
            
            # Get last N days
            sorted_dates = sorted(daily_data.keys(), reverse=True)[:days]
            
            # Aggregate data
            total_orders = sum(daily_data[date].get('total_orders', 0) for date in sorted_dates)
            total_revenue = sum(daily_data[date].get('total_revenue', 0) for date in sorted_dates)
            total_ad_spend = sum(daily_data[date].get('ad_spend', 0) for date in sorted_dates)
            
            avg_roas = (total_revenue / total_ad_spend) if total_ad_spend > 0 else 0
            avg_aov = (total_revenue / total_orders) if total_orders > 0 else 0
            
            return {
                'period_days': len(sorted_dates),
                'total_orders': total_orders,
                'total_revenue': total_revenue,
                'total_ad_spend': total_ad_spend,
                'avg_roas': avg_roas,
                'avg_aov': avg_aov,
                'daily_avg_orders': total_orders / len(sorted_dates) if sorted_dates else 0,
                'daily_avg_revenue': total_revenue / len(sorted_dates) if sorted_dates else 0
            }
            
        except Exception as e:
            print(f"Error getting period data: {str(e)}")
            return {}
    
    def predict_future_performance(self, days_ahead: int = 30) -> Dict[str, Any]:
        """Predict future business performance based on historical data"""
        try:
            # Get historical data for analysis (last 30 days)
            historical_data = self.get_period_data(30)
            
            if not historical_data or historical_data['total_orders'] == 0:
                return {"error": "Insufficient historical data for prediction"}
            
            # Calculate growth trends
            daily_data = self.daily_processor.get_cached_daily_data()
            sorted_dates = sorted(daily_data.keys(), reverse=True)[:30]
            
            # Calculate weekly trends
            weekly_orders = []
            weekly_revenue = []
            
            for i in range(0, len(sorted_dates), 7):
                week_dates = sorted_dates[i:i+7]
                week_orders = sum(daily_data[date].get('total_orders', 0) for date in week_dates)
                week_revenue = sum(daily_data[date].get('total_revenue', 0) for date in week_dates)
                weekly_orders.append(week_orders)
                weekly_revenue.append(week_revenue)
            
            # Calculate growth rates
            if len(weekly_orders) >= 2:
                order_growth_rate = (weekly_orders[0] - weekly_orders[-1]) / weekly_orders[-1] if weekly_orders[-1] > 0 else 0
                revenue_growth_rate = (weekly_revenue[0] - weekly_revenue[-1]) / weekly_revenue[-1] if weekly_revenue[-1] > 0 else 0
            else:
                order_growth_rate = 0
                revenue_growth_rate = 0
            
            # Make predictions
            current_daily_orders = historical_data['daily_avg_orders']
            current_daily_revenue = historical_data['daily_avg_revenue']
            current_roas = historical_data['avg_roas']
            current_aov = historical_data['avg_aov']
            
            # Apply growth rate (conservative approach)
            growth_factor = 1 + (order_growth_rate * 0.5)  # 50% of observed growth
            
            predicted_daily_orders = current_daily_orders * growth_factor
            predicted_daily_revenue = current_daily_revenue * (1 + revenue_growth_rate * 0.5)
            
            # Future predictions
            predicted_total_orders = predicted_daily_orders * days_ahead
            predicted_total_revenue = predicted_daily_revenue * days_ahead
            predicted_ad_spend = predicted_total_revenue / current_roas if current_roas > 0 else 0
            
            return {
                'prediction_period': days_ahead,
                'historical_period': 30,
                'current_metrics': {
                    'daily_orders': current_daily_orders,
                    'daily_revenue': current_daily_revenue,
                    'roas': current_roas,
                    'aov': current_aov
                },
                'growth_rates': {
                    'order_growth': order_growth_rate * 100,
                    'revenue_growth': revenue_growth_rate * 100
                },
                'predictions': {
                    'total_orders': predicted_total_orders,
                    'total_revenue': predicted_total_revenue,
                    'required_ad_spend': predicted_ad_spend,
                    'daily_orders': predicted_daily_orders,
                    'daily_revenue': predicted_daily_revenue,
                    'projected_roas': current_roas,
                    'projected_aov': current_aov
                },
                'confidence': 'Medium' if abs(order_growth_rate) < 0.2 else 'Low'
            }
            
        except Exception as e:
            print(f"Error making predictions: {str(e)}")
            return {"error": str(e)}
    
    def parse_user_question(self, question: str) -> Dict[str, Any]:
        """Parse user question to understand intent and extract parameters"""
        question_lower = question.lower()
        
        # Date patterns
        yesterday_patterns = ['yesterday', 'last day', 'previous day']
        today_patterns = ['today', 'current day']
        week_patterns = ['last week', 'past week', 'this week', '7 days']
        month_patterns = ['last month', 'past month', 'this month', '30 days']
        
        # Metric patterns
        sales_patterns = ['sales', 'revenue', 'income', 'earnings']
        orders_patterns = ['orders', 'purchases', 'transactions']
        roas_patterns = ['roas', 'return on ad spend', 'ad performance']
        aov_patterns = ['aov', 'average order value', 'order value']
        prediction_patterns = ['predict', 'forecast', 'future', 'projection', 'will be', 'expect']
        
        # Parse intent
        intent = {
            'type': 'unknown',
            'metric': 'general',
            'timeframe': 'yesterday',
            'prediction': False
        }
        
        # Check for prediction intent
        if any(pattern in question_lower for pattern in prediction_patterns):
            intent['prediction'] = True
            intent['type'] = 'prediction'
        
        # Check for specific metrics first
        if any(pattern in question_lower for pattern in sales_patterns):
            intent['metric'] = 'sales'
        elif any(pattern in question_lower for pattern in orders_patterns):
            intent['metric'] = 'orders'
        elif any(pattern in question_lower for pattern in roas_patterns):
            intent['metric'] = 'roas'
        elif any(pattern in question_lower for pattern in aov_patterns):
            intent['metric'] = 'aov'
        
        # Extract specific dates FIRST - Enhanced parsing (highest priority)
        # Try to extract date from the full question
        specific_date = self.extract_date_from_question(question_lower)
        if specific_date:
            intent['specific_date'] = specific_date
            intent['type'] = 'specific_date'
            return intent  # Return early if we found a specific date
        
        # Check for timeframe only if no specific date found
        if any(pattern in question_lower for pattern in yesterday_patterns):
            intent['timeframe'] = 'yesterday'
            intent['type'] = 'historical' if not intent['prediction'] else 'prediction'
        elif any(pattern in question_lower for pattern in today_patterns):
            intent['timeframe'] = 'today'
            intent['type'] = 'current' if not intent['prediction'] else 'prediction'
        elif any(pattern in question_lower for pattern in week_patterns):
            intent['timeframe'] = 'week'
            intent['type'] = 'period' if not intent['prediction'] else 'prediction'
        elif any(pattern in question_lower for pattern in month_patterns):
            intent['timeframe'] = 'month'
            intent['type'] = 'period' if not intent['prediction'] else 'prediction'
        
        return intent
    
    def parse_human_date(self, text: str, base_date=None) -> Optional[str]:
        """Parse human-friendly date strings like '2oct', 'next friday', 'tmrw', 'in 3 days', etc.
        Returns a datetime object or None if unrecognized."""
        
        # Use enhanced dateparser if available
        if DATEPARSER_AVAILABLE:
            return self.parse_with_dateparser(text, base_date)
        else:
            # Fallback to custom parsing
            return self.parse_natural_date_custom(text)
    
    def parse_with_dateparser(self, text: str, base_date=None) -> Optional[str]:
        """Enhanced parsing using dateparser library"""
        try:
            # Optional: base date for relative expressions
            base_date = base_date or datetime.now()
            
            # Normalize text
            text = text.lower().strip()
            text = text.replace("tmrw", "tomorrow")  # common slang fix
            text = text.replace("tomm", "tomorrow")
            text = text.replace("2oct", "2 october")  # handle compact formats
            text = text.replace("3oct", "3 october")
            text = text.replace("4oct", "4 october")
            text = text.replace("5oct", "5 october")
            
            # Parse using dateparser
            date = dateparser.parse(text, settings={
                'RELATIVE_BASE': base_date,
                'PREFER_DATES_FROM': 'past',  # prefer past dates for business data
                'RETURN_AS_TIMEZONE_AWARE': False
            })
            
            # Return standardized format if found
            if date:
                return date.strftime("%Y-%m-%d")
            return None
            
        except Exception as e:
            print(f"Error with dateparser: {str(e)}")
            return self.parse_natural_date_custom(text)
    
    def parse_natural_date_custom(self, question_lower: str) -> Optional[str]:
        """Custom date parsing (fallback when dateparser not available)"""
        try:
            from datetime import datetime
            import re
            
            # Standard format (YYYY-MM-DD)
            standard_match = re.search(r'\b(\d{4}-\d{2}-\d{2})\b', question_lower)
            if standard_match:
                return standard_match.group(1)
            
            # Current year (assume 2025 for current business)
            current_year = 2025
            
            # Month name patterns
            month_names = {
                'january': 1, 'jan': 1,
                'february': 2, 'feb': 2,
                'march': 3, 'mar': 3,
                'april': 4, 'apr': 4,
                'may': 5,
                'june': 6, 'jun': 6,
                'july': 7, 'jul': 7,
                'august': 8, 'aug': 8,
                'september': 9, 'sep': 9, 'sept': 9,
                'october': 10, 'oct': 10,
                'november': 11, 'nov': 11,
                'december': 12, 'dec': 12
            }
            
            # Pattern 1: "2 october", "2nd october", "october 2", "oct 2"
            for month_name, month_num in month_names.items():
                # "2 october" or "2nd october"
                pattern1 = rf'\b(\d{{1,2}})(?:st|nd|rd|th)?\s+{month_name}\b'
                match1 = re.search(pattern1, question_lower)
                if match1:
                    day = int(match1.group(1))
                    if 1 <= day <= 31:
                        return f"{current_year}-{month_num:02d}-{day:02d}"
                
                # "october 2" or "oct 2"
                pattern2 = rf'\b{month_name}\s+(\d{{1,2}})(?:st|nd|rd|th)?\b'
                match2 = re.search(pattern2, question_lower)
                if match2:
                    day = int(match2.group(1))
                    if 1 <= day <= 31:
                        return f"{current_year}-{month_num:02d}-{day:02d}"
            
            # Pattern 2: "2/10", "02/10", "2-10", "02-10" (assuming DD/MM or DD-MM)
            date_pattern = re.search(r'\b(\d{1,2})[/-](\d{1,2})\b', question_lower)
            if date_pattern:
                day = int(date_pattern.group(1))
                month = int(date_pattern.group(2))
                if 1 <= day <= 31 and 1 <= month <= 12:
                    return f"{current_year}-{month:02d}-{day:02d}"
            
            return None
            
        except Exception as e:
            print(f"Error parsing date: {str(e)}")
            return None
    
    def extract_date_from_question(self, question_lower: str) -> Optional[str]:
        """Extract date from a full question sentence"""
        import re
        
        # Try to find date-like patterns in the question
        date_patterns = [
            r'\b(\d{1,2}oct)\b',  # 2oct, 3oct
            r'\b(\d{1,2}nov)\b',  # 2nov, 3nov
            r'\b(\d{1,2}dec)\b',  # 2dec, 3dec
            r'\b(\d{1,2}jan)\b',  # 2jan, 3jan
            r'\b(\d{1,2}feb)\b',  # 2feb, 3feb
            r'\b(\d{1,2}mar)\b',  # 2mar, 3mar
            r'\b(\d{1,2}apr)\b',  # 2apr, 3apr
            r'\b(\d{1,2}may)\b',  # 2may, 3may
            r'\b(\d{1,2}jun)\b',  # 2jun, 3jun
            r'\b(\d{1,2}jul)\b',  # 2jul, 3jul
            r'\b(\d{1,2}aug)\b',  # 2aug, 3aug
            r'\b(\d{1,2}sep)\b',  # 2sep, 3sep
            r'\byesterday\b',
            r'\btoday\b',
            r'\btomorrow\b',
            r'\btmrw\b',
            r'\btomm\b',
            r'\b(\d+)\s+days?\s+ago\b',  # 3 days ago
            r'\ba?\s+week\s+ago\b',      # a week ago
            r'\blast\s+monday\b',
            r'\blast\s+tuesday\b',
            r'\blast\s+wednesday\b',
            r'\blast\s+thursday\b',
            r'\blast\s+friday\b',
            r'\blast\s+saturday\b',
            r'\blast\s+sunday\b',
        ]
        
        # Find any date pattern in the question
        for pattern in date_patterns:
            match = re.search(pattern, question_lower)
            if match:
                date_text = match.group(0)
                # Try to parse this extracted date
                parsed_date = self.parse_human_date(date_text)
                if parsed_date:
                    return parsed_date
        
        # If no specific patterns found, try parsing the whole question
        return self.parse_human_date(question_lower)
    
    def parse_natural_date(self, question_lower: str) -> Optional[str]:
        """Main date parsing function - uses enhanced parser"""
        return self.parse_human_date(question_lower)
    
    def generate_response(self, question: str) -> str:
        """Generate intelligent response based on user question"""
        try:
            # Parse the question
            intent = self.parse_user_question(question)
            
            # Handle different types of questions
            if intent['type'] == 'historical' and intent['timeframe'] == 'yesterday':
                return self.handle_yesterday_question(intent)
            elif intent['type'] == 'specific_date':
                return self.handle_specific_date_question(intent)
            elif intent['type'] == 'period':
                return self.handle_period_question(intent)
            elif intent['type'] == 'prediction':
                return self.handle_prediction_question(intent)
            elif intent['type'] == 'current':
                return self.handle_current_question(intent)
            else:
                # For any general question, provide comprehensive intelligent insights
                return self.generate_intelligent_insights()
                
        except Exception as e:
            return f"I encountered an error while analyzing your business: {str(e)}. Let me try to provide basic insights."
    
    def get_smart_business_summary(self) -> str:
        """Get a smart, proactive business summary without specific questions"""
        return self.generate_intelligent_insights()
    
    def handle_yesterday_question(self, intent: Dict) -> str:
        """Handle questions about yesterday's performance"""
        yesterday_data = self.get_yesterday_data()
        
        if not yesterday_data:
            return "I don't have yesterday's data available. Let me generate a fresh report for you."
        
        yesterday_date = (datetime.now(self.store_tz) - timedelta(days=1)).strftime('%Y-%m-%d')
        
        if intent['metric'] == 'sales':
            revenue = yesterday_data.get('total_revenue', 0)
            return f"Yesterday ({yesterday_date}), your sales were ₹{revenue:,.2f}. You had {yesterday_data.get('total_orders', 0)} orders with an average order value of ₹{yesterday_data.get('avg_order_value', 0):.2f}."
        
        elif intent['metric'] == 'orders':
            orders = yesterday_data.get('total_orders', 0)
            return f"Yesterday ({yesterday_date}), you received {orders} orders. Your total revenue was ₹{yesterday_data.get('total_revenue', 0):,.2f}."
        
        elif intent['metric'] == 'roas':
            roas = yesterday_data.get('roas', 0)
            ad_spend = yesterday_data.get('ad_spend', 0)
            return f"Yesterday ({yesterday_date}), your ROAS was {roas:.2f}x with an ad spend of ₹{ad_spend:,.2f}."
        
        elif intent['metric'] == 'aov':
            aov = yesterday_data.get('avg_order_value', 0)
            return f"Yesterday ({yesterday_date}), your average order value was ₹{aov:.2f}."
        
        else:
            # General summary
            orders = yesterday_data.get('total_orders', 0)
            revenue = yesterday_data.get('total_revenue', 0)
            roas = yesterday_data.get('roas', 0)
            aov = yesterday_data.get('avg_order_value', 0)
            
            return f"""Yesterday ({yesterday_date}) Performance Summary:
📦 Orders: {orders}
💰 Revenue: ₹{revenue:,.2f}
📈 ROAS: {roas:.2f}x
💳 AOV: ₹{aov:.2f}
💸 Ad Spend: ₹{yesterday_data.get('ad_spend', 0):,.2f}"""
    
    def handle_specific_date_question(self, intent: Dict) -> str:
        """Handle questions about specific dates"""
        date_str = intent.get('specific_date')
        date_data = self.get_specific_date_data(date_str)
        
        if not date_data:
            return f"I don't have data available for {date_str}. This might be outside our data range or the date might not exist."
        
        if intent['metric'] == 'sales':
            revenue = date_data.get('total_revenue', 0)
            return f"On {date_str}, your sales were ₹{revenue:,.2f} with {date_data.get('total_orders', 0)} orders."
        
        else:
            # General summary
            orders = date_data.get('total_orders', 0)
            revenue = date_data.get('total_revenue', 0)
            roas = date_data.get('roas', 0)
            aov = date_data.get('avg_order_value', 0)
            
            return f"""Performance for {date_str}:
📦 Orders: {orders}
💰 Revenue: ₹{revenue:,.2f}
📈 ROAS: {roas:.2f}x
💳 AOV: ₹{aov:.2f}"""
    
    def handle_period_question(self, intent: Dict) -> str:
        """Handle questions about periods (week/month)"""
        days = 7 if intent['timeframe'] == 'week' else 30
        period_data = self.get_period_data(days)
        
        if not period_data:
            return f"I don't have enough data for the last {days} days analysis."
        
        period_name = "week" if days == 7 else "month"
        
        if intent['metric'] == 'sales':
            return f"In the last {period_name}, your total sales were ₹{period_data['total_revenue']:,.2f} with an average of ₹{period_data['daily_avg_revenue']:,.2f} per day."
        
        elif intent['metric'] == 'orders':
            return f"In the last {period_name}, you received {period_data['total_orders']:,} orders with an average of {period_data['daily_avg_orders']:.1f} orders per day."
        
        else:
            return f"""Last {period_name} Performance:
📦 Total Orders: {period_data['total_orders']:,}
💰 Total Revenue: ₹{period_data['total_revenue']:,.2f}
📈 Average ROAS: {period_data['avg_roas']:.2f}x
💳 Average AOV: ₹{period_data['avg_aov']:,.2f}
📊 Daily Averages: {period_data['daily_avg_orders']:.1f} orders, ₹{period_data['daily_avg_revenue']:,.2f} revenue"""
    
    def handle_prediction_question(self, intent: Dict) -> str:
        """Handle prediction questions"""
        # Determine prediction period
        days_ahead = 30  # Default
        if intent['timeframe'] == 'week':
            days_ahead = 7
        elif intent['timeframe'] == 'month':
            days_ahead = 30
        
        prediction = self.predict_future_performance(days_ahead)
        
        if 'error' in prediction:
            return f"I couldn't make a prediction due to: {prediction['error']}"
        
        period_name = "week" if days_ahead == 7 else "month"
        
        if intent['metric'] == 'sales':
            return f"""Based on your recent performance, I predict your sales for the next {period_name} will be:
💰 Projected Revenue: ₹{prediction['predictions']['total_revenue']:,.2f}
📈 Daily Average: ₹{prediction['predictions']['daily_revenue']:,.2f}
📊 Growth Rate: {prediction['growth_rates']['revenue_growth']:+.1f}%
🎯 Confidence: {prediction['confidence']}"""
        
        elif intent['metric'] == 'orders':
            return f"""Based on your recent trends, I predict for the next {period_name}:
📦 Projected Orders: {prediction['predictions']['total_orders']:,.0f}
📈 Daily Average: {prediction['predictions']['daily_orders']:.1f}
📊 Growth Rate: {prediction['growth_rates']['order_growth']:+.1f}%
🎯 Confidence: {prediction['confidence']}"""
        
        else:
            return f"""Future Performance Prediction (Next {period_name}):
📦 Projected Orders: {prediction['predictions']['total_orders']:,.0f}
💰 Projected Revenue: ₹{prediction['predictions']['total_revenue']:,.2f}
💸 Required Ad Spend: ₹{prediction['predictions']['required_ad_spend']:,.2f}
📈 Expected ROAS: {prediction['predictions']['projected_roas']:.2f}x
💳 Expected AOV: ₹{prediction['predictions']['projected_aov']:,.2f}
📊 Growth Rates: Orders {prediction['growth_rates']['order_growth']:+.1f}%, Revenue {prediction['growth_rates']['revenue_growth']:+.1f}%
🎯 Confidence Level: {prediction['confidence']}

This prediction is based on your last 30 days of performance data."""
    
    def handle_current_question(self, intent: Dict) -> str:
        """Handle questions about current/today's performance"""
        # Get today's data (if available)
        today_date = datetime.now(self.store_tz).strftime('%Y-%m-%d')
        today_data = self.get_specific_date_data(today_date)
        
        if not today_data or today_data.get('total_orders', 0) == 0:
            return f"Today's data ({today_date}) is not yet available or no orders have been processed today. Check back later in the day for real-time updates."
        
        if intent['metric'] == 'sales':
            revenue = today_data.get('total_revenue', 0)
            return f"Today ({today_date}) so far, your sales are ₹{revenue:,.2f} with {today_data.get('total_orders', 0)} orders."
        
        else:
            orders = today_data.get('total_orders', 0)
            revenue = today_data.get('total_revenue', 0)
            return f"""Today's Performance ({today_date}):
📦 Orders: {orders}
💰 Revenue: ₹{revenue:,.2f}
💳 AOV: ₹{today_data.get('avg_order_value', 0):.2f}"""
    
    def generate_intelligent_insights(self) -> str:
        """Generate intelligent business insights automatically"""
        try:
            # Get comprehensive business data
            yesterday_data = self.get_yesterday_data()
            week_data = self.get_period_data(7)
            month_data = self.get_period_data(30)
            prediction = self.predict_future_performance(30)
            
            # Analyze trends and generate insights
            insights = []
            
            # Performance Analysis
            if yesterday_data:
                yesterday_revenue = yesterday_data.get('total_revenue', 0)
                yesterday_orders = yesterday_data.get('total_orders', 0)
                yesterday_roas = yesterday_data.get('roas', 0)
                
                insights.append(f"📊 **YESTERDAY'S PERFORMANCE**")
                insights.append(f"Revenue: ₹{yesterday_revenue:,.2f} | Orders: {yesterday_orders} | ROAS: {yesterday_roas:.2f}x")
                
                # Compare with weekly average
                if week_data:
                    weekly_avg_revenue = week_data.get('daily_avg_revenue', 0)
                    weekly_avg_orders = week_data.get('daily_avg_orders', 0)
                    
                    revenue_vs_avg = ((yesterday_revenue - weekly_avg_revenue) / weekly_avg_revenue * 100) if weekly_avg_revenue > 0 else 0
                    orders_vs_avg = ((yesterday_orders - weekly_avg_orders) / weekly_avg_orders * 100) if weekly_avg_orders > 0 else 0
                    
                    if revenue_vs_avg > 10:
                        insights.append(f"🚀 **GREAT NEWS!** Yesterday's revenue was {revenue_vs_avg:+.1f}% above your weekly average!")
                    elif revenue_vs_avg < -10:
                        insights.append(f"⚠️ **ATTENTION:** Yesterday's revenue was {revenue_vs_avg:+.1f}% below your weekly average.")
                    
                    if orders_vs_avg > 10:
                        insights.append(f"📈 Order volume was {orders_vs_avg:+.1f}% higher than usual!")
                    elif orders_vs_avg < -10:
                        insights.append(f"📉 Order volume was {orders_vs_avg:+.1f}% lower than usual.")
            
            # Weekly Trends
            if week_data:
                insights.append(f"\n📈 **WEEKLY PERFORMANCE**")
                insights.append(f"Total: ₹{week_data.get('total_revenue', 0):,.2f} revenue | {week_data.get('total_orders', 0)} orders")
                insights.append(f"Daily Average: ₹{week_data.get('daily_avg_revenue', 0):,.2f} | {week_data.get('daily_avg_orders', 0):.1f} orders")
                insights.append(f"ROAS: {week_data.get('avg_roas', 0):.2f}x | AOV: ₹{week_data.get('avg_aov', 0):,.2f}")
            
            # Monthly Comparison
            if month_data and week_data:
                monthly_daily_avg = month_data.get('daily_avg_revenue', 0)
                weekly_daily_avg = week_data.get('daily_avg_revenue', 0)
                
                if monthly_daily_avg > 0:
                    trend = ((weekly_daily_avg - monthly_daily_avg) / monthly_daily_avg * 100)
                    if trend > 5:
                        insights.append(f"🔥 **TRENDING UP:** This week is {trend:+.1f}% better than your monthly average!")
                    elif trend < -5:
                        insights.append(f"📊 **TRENDING DOWN:** This week is {trend:+.1f}% below your monthly average.")
                    else:
                        insights.append(f"📊 **STABLE:** Performance is consistent with monthly trends ({trend:+.1f}%)")
            
            # Predictions and Recommendations
            if prediction and 'error' not in prediction:
                insights.append(f"\n🔮 **30-DAY FORECAST**")
                insights.append(f"Projected Revenue: ₹{prediction['predictions']['total_revenue']:,.2f}")
                insights.append(f"Projected Orders: {prediction['predictions']['total_orders']:,.0f}")
                insights.append(f"Required Ad Spend: ₹{prediction['predictions']['required_ad_spend']:,.2f}")
                
                growth_rate = prediction['growth_rates']['revenue_growth']
                if growth_rate > 20:
                    insights.append(f"🚀 **EXCELLENT GROWTH:** {growth_rate:+.1f}% revenue growth trend!")
                elif growth_rate > 5:
                    insights.append(f"📈 **POSITIVE GROWTH:** {growth_rate:+.1f}% revenue growth trend")
                elif growth_rate < -10:
                    insights.append(f"⚠️ **DECLINING TREND:** {growth_rate:+.1f}% revenue trend - needs attention")
                else:
                    insights.append(f"📊 **STABLE TREND:** {growth_rate:+.1f}% revenue growth")
            
            # Key Recommendations
            insights.append(f"\n💡 **INTELLIGENT RECOMMENDATIONS**")
            
            if yesterday_data and week_data:
                yesterday_roas = yesterday_data.get('roas', 0)
                avg_roas = week_data.get('avg_roas', 0)
                
                if yesterday_roas > avg_roas * 1.2:
                    insights.append(f"✅ Your ROAS is performing excellently ({yesterday_roas:.2f}x). Consider scaling ad spend.")
                elif yesterday_roas < avg_roas * 0.8:
                    insights.append(f"⚠️ ROAS dropped to {yesterday_roas:.2f}x. Review ad targeting and creatives.")
                
                yesterday_aov = yesterday_data.get('avg_order_value', 0)
                avg_aov = week_data.get('avg_aov', 0)
                
                if yesterday_aov < avg_aov * 0.9:
                    insights.append(f"💰 AOV is below average (₹{yesterday_aov:.2f} vs ₹{avg_aov:.2f}). Consider upselling strategies.")
                elif yesterday_aov > avg_aov * 1.1:
                    insights.append(f"🎯 Great AOV performance! (₹{yesterday_aov:.2f} vs ₹{avg_aov:.2f} average)")
            
            # Performance Alerts
            if month_data:
                monthly_roas = month_data.get('avg_roas', 0)
                if monthly_roas < 3:
                    insights.append(f"🚨 **ALERT:** Monthly ROAS is {monthly_roas:.2f}x - below profitable threshold!")
                elif monthly_roas > 8:
                    insights.append(f"🏆 **EXCELLENT:** Monthly ROAS is {monthly_roas:.2f}x - highly profitable!")
            
            return "\n".join(insights)
            
        except Exception as e:
            return f"I'm analyzing your business performance but encountered an issue: {str(e)}"
    
    def handle_general_question(self, question: str) -> str:
        """Handle general questions with intelligent insights"""
        # For any general question, provide comprehensive intelligent insights
        return self.generate_intelligent_insights()

def main():
    """Test the intelligent chatbot"""
    chatbot = IntelligentBusinessChatbot()
    
    print("🤖 INTELLIGENT BUSINESS CHATBOT")
    print("=" * 50)
    print("Ask me questions like:")
    print("• What were my sales yesterday?")
    print("• How many orders did I get last week?")
    print("• Predict my sales for next month")
    print("• What will my ROAS be if I continue like this?")
    print("• Show me data for 2025-10-05")
    print("\nType 'quit' to exit")
    print("-" * 50)
    
    while True:
        question = input("\n👤 You: ").strip()
        
        if question.lower() in ['quit', 'exit', 'bye']:
            print("👋 Goodbye!")
            break
        
        if not question:
            continue
        
        print("\n🤖 Assistant: ", end="")
        response = chatbot.generate_response(question)
        print(response)

if __name__ == "__main__":
    main()