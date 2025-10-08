#!/usr/bin/env python3
"""
Test Specific Date Questions
Test if the chatbot can handle questions like "what were my 2 october total orders?"
"""

from intelligent_chatbot import IntelligentBusinessChatbot

def test_date_specific_questions():
    """Test various date-specific question formats"""
    print("📅 TESTING DATE-SPECIFIC QUESTIONS")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    # Test different date formats and questions
    test_questions = [
        "what were my 2 october total orders?",
        "What were my sales on 2 October?",
        "Show me 2025-10-02 data",
        "How many orders on October 2nd?",
        "What was my revenue on 2nd October?",
        "Tell me about 2025-10-02 performance",
        "2 october orders count",
        "October 2 sales data"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 TEST {i}: '{question}'")
        print("-" * 40)
        
        try:
            # Parse the question to see what intent is detected
            intent = chatbot.parse_user_question(question)
            print(f"🔍 Detected Intent: {intent}")
            
            # Get the response
            response = chatbot.generate_response(question)
            print(f"🤖 Response: {response}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print()

def test_date_parsing_enhancement():
    """Test if we need to enhance date parsing"""
    print("\n🔧 TESTING DATE PARSING CAPABILITIES")
    print("=" * 40)
    
    chatbot = IntelligentBusinessChatbot()
    
    # Test various date formats
    date_formats = [
        "2 october",
        "2nd October", 
        "October 2",
        "Oct 2",
        "2/10",
        "02-10",
        "2025-10-02"
    ]
    
    for date_format in date_formats:
        question = f"What were my sales on {date_format}?"
        print(f"\n📝 Testing: '{question}'")
        
        try:
            intent = chatbot.parse_user_question(question)
            print(f"   Intent Type: {intent['type']}")
            print(f"   Specific Date: {intent.get('specific_date', 'Not detected')}")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")

def main():
    """Main test function"""
    print("📅 DATE-SPECIFIC QUESTION TESTING")
    print("=" * 60)
    
    # Test date-specific questions
    test_date_specific_questions()
    
    # Test date parsing
    test_date_parsing_enhancement()
    
    print(f"\n📋 ANALYSIS:")
    print("The chatbot should be able to handle:")
    print("✅ Standard format: '2025-10-02'")
    print("❓ Natural format: '2 october', 'October 2nd'")
    print("💡 We may need to enhance date parsing for natural language dates")

if __name__ == "__main__":
    main()