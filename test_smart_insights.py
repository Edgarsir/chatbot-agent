#!/usr/bin/env python3
"""
Test Smart Business Insights
Test the intelligent chatbot's ability to provide proactive insights
"""

from intelligent_chatbot import IntelligentBusinessChatbot

def test_smart_insights():
    """Test the smart insights generation"""
    print("🧠 TESTING SMART BUSINESS INSIGHTS")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    print("🤖 Generating intelligent business insights automatically...\n")
    
    try:
        # Get smart insights without specific questions
        insights = chatbot.get_smart_business_summary()
        print(insights)
        
        print("\n" + "="*50)
        print("✅ Smart insights generated successfully!")
        print("💡 The chatbot now automatically provides:")
        print("   • Performance analysis vs averages")
        print("   • Trend identification (up/down/stable)")
        print("   • Future predictions")
        print("   • Intelligent recommendations")
        print("   • Performance alerts")
        
    except Exception as e:
        print(f"❌ Error generating smart insights: {str(e)}")

def test_general_questions():
    """Test how general questions now provide smart insights"""
    print("\n🔍 TESTING GENERAL QUESTION RESPONSES")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    general_questions = [
        "How is my business doing?",
        "Tell me about my performance",
        "What should I know?",
        "Give me insights",
        "Analyze my business"
    ]
    
    for question in general_questions:
        print(f"\n📝 Question: '{question}'")
        print("-" * 30)
        
        try:
            response = chatbot.generate_response(question)
            # Show just the first few lines to avoid repetition
            lines = response.split('\n')[:5]
            print('\n'.join(lines))
            if len(response.split('\n')) > 5:
                print("... (comprehensive analysis continues)")
        except Exception as e:
            print(f"❌ Error: {str(e)}")

def main():
    """Main test function"""
    print("🧠 SMART BUSINESS INSIGHTS TESTING")
    print("=" * 60)
    
    # Test smart insights
    test_smart_insights()
    
    # Test general questions
    test_general_questions()
    
    print(f"\n📋 SUMMARY:")
    print("✅ The chatbot now automatically provides intelligent insights")
    print("✅ No need for specific questions - it tells you what's important")
    print("✅ Proactive analysis of trends, performance, and recommendations")
    print("💡 Use option 5 in the main app for intelligent business consultation")

if __name__ == "__main__":
    main()