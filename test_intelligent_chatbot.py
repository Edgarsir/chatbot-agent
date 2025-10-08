#!/usr/bin/env python3
"""
Test Intelligent Chatbot Capabilities
Test the new intelligent chatbot with various questions
"""

from intelligent_chatbot import IntelligentBusinessChatbot

def test_chatbot_questions():
    """Test various types of questions"""
    print("🚀 TESTING INTELLIGENT CHATBOT")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    # Test questions
    test_questions = [
        "What were my sales yesterday?",
        "How many orders did I get last week?",
        "Predict my sales for next month",
        "What will my ROAS be if I continue like this?",
        "Show me data for 2025-10-05",
        "What's my average order value this month?",
        "How much revenue did I make in the last 7 days?",
        "Predict my orders for next week"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 TEST {i}: {question}")
        print("-" * 40)
        
        try:
            response = chatbot.generate_response(question)
            print(f"🤖 Response: {response}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print()

def test_prediction_system():
    """Test the prediction system specifically"""
    print("\n🔮 TESTING PREDICTION SYSTEM")
    print("=" * 40)
    
    chatbot = IntelligentBusinessChatbot()
    
    try:
        # Test 30-day prediction
        prediction = chatbot.predict_future_performance(30)
        
        if 'error' in prediction:
            print(f"❌ Prediction Error: {prediction['error']}")
        else:
            print("📊 30-Day Business Prediction:")
            print(f"   📦 Projected Orders: {prediction['predictions']['total_orders']:,.0f}")
            print(f"   💰 Projected Revenue: ₹{prediction['predictions']['total_revenue']:,.2f}")
            print(f"   💸 Required Ad Spend: ₹{prediction['predictions']['required_ad_spend']:,.2f}")
            print(f"   📈 Expected ROAS: {prediction['predictions']['projected_roas']:.2f}x")
            print(f"   📊 Order Growth Rate: {prediction['growth_rates']['order_growth']:+.1f}%")
            print(f"   📊 Revenue Growth Rate: {prediction['growth_rates']['revenue_growth']:+.1f}%")
            print(f"   🎯 Confidence: {prediction['confidence']}")
    
    except Exception as e:
        print(f"❌ Prediction Test Error: {str(e)}")

def main():
    """Main test function"""
    print("🤖 INTELLIGENT CHATBOT TESTING SUITE")
    print("=" * 60)
    
    # Test various questions
    test_chatbot_questions()
    
    # Test prediction system
    test_prediction_system()
    
    print("\n✅ Chatbot testing completed!")
    print("💡 You can now use the intelligent chatbot in the main app (option 5)")

if __name__ == "__main__":
    main()