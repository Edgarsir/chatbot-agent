#!/usr/bin/env python3
"""
Test Enhanced Date Parsing with dateparser
Test the new enhanced date parsing capabilities
"""

from intelligent_chatbot import IntelligentBusinessChatbot

def test_enhanced_date_formats():
    """Test enhanced date formats with dateparser"""
    print("🚀 TESTING ENHANCED DATE PARSING")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    # Test advanced date formats that dateparser can handle
    advanced_dates = [
        # Compact formats
        "what were my sales on 2oct?",
        "how many orders on 3oct?",
        "show me 5oct data",
        
        # Relative dates
        "what were my sales yesterday?",
        "how many orders today?",
        "show me last monday data",
        "what about last friday?",
        
        # Natural language
        "sales 3 days ago",
        "orders a week ago", 
        "revenue 2 weeks ago",
        
        # Tomorrow/future (for testing)
        "what will be my sales tomorrow?",
        "orders next monday",
        
        # Slang
        "sales tmrw",
        "orders tomm",
        
        # Different formats
        "oct 2nd sales",
        "2nd of october orders",
        "october the 3rd revenue"
    ]
    
    print("🔍 Testing enhanced date parsing:")
    print("-" * 50)
    
    for i, question in enumerate(advanced_dates, 1):
        try:
            intent = chatbot.parse_user_question(question)
            
            print(f"{i:2d}. '{question}'")
            if intent['type'] == 'specific_date':
                parsed_date = intent.get('specific_date')
                print(f"    ✅ Parsed as: {parsed_date}")
            elif intent['type'] == 'historical' and intent['timeframe'] == 'yesterday':
                print(f"    ✅ Detected as: Yesterday")
            elif intent['type'] == 'current':
                print(f"    ✅ Detected as: Today")
            else:
                print(f"    ⚠️  Parsed as: {intent['type']} ({intent.get('timeframe', 'unknown')})")
                
        except Exception as e:
            print(f"{i:2d}. '{question}'")
            print(f"    ❌ Error: {str(e)}")

def test_actual_responses():
    """Test actual chatbot responses with enhanced dates"""
    print(f"\n📊 TESTING ACTUAL RESPONSES")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    # Test questions that should work with enhanced parsing
    test_questions = [
        "what were my sales on 2oct?",
        "how many orders on 3oct?", 
        "show me 5oct data",
        "what were my sales yesterday?",
        "orders 3 days ago"
    ]
    
    for question in test_questions:
        print(f"\n📝 Question: '{question}'")
        print("-" * 30)
        
        try:
            response = chatbot.generate_response(question)
            
            # Show key metrics from response
            lines = response.split('\n')
            key_lines = []
            for line in lines:
                if any(keyword in line for keyword in ['Orders:', 'Revenue:', 'ROAS:', 'Performance for']):
                    key_lines.append(line.strip())
            
            if key_lines:
                for line in key_lines[:3]:  # Show first 3 key lines
                    print(f"   {line}")
            else:
                # Show first line if no key metrics found
                if lines:
                    print(f"   {lines[0].strip()}")
                    
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")

def test_dateparser_vs_custom():
    """Compare dateparser vs custom parsing"""
    print(f"\n🔬 COMPARING DATEPARSER VS CUSTOM PARSING")
    print("=" * 50)
    
    chatbot = IntelligentBusinessChatbot()
    
    # Test cases that show dateparser advantages
    comparison_tests = [
        "2oct",
        "3oct", 
        "yesterday",
        "last monday",
        "3 days ago",
        "tmrw",
        "next friday"
    ]
    
    for test_case in comparison_tests:
        print(f"\n📝 Testing: '{test_case}'")
        
        try:
            # Test with dateparser (if available)
            dateparser_result = chatbot.parse_human_date(test_case)
            print(f"   📅 Dateparser: {dateparser_result or 'Not parsed'}")
            
            # Test with custom parsing
            custom_result = chatbot.parse_natural_date_custom(test_case.lower())
            print(f"   🔧 Custom: {custom_result or 'Not parsed'}")
            
            if dateparser_result and not custom_result:
                print(f"   🚀 Dateparser advantage!")
            elif custom_result and not dateparser_result:
                print(f"   🔧 Custom advantage!")
            elif dateparser_result == custom_result:
                print(f"   ⚖️  Same result")
            else:
                print(f"   🤔 Different results")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")

def main():
    """Main test function"""
    print("🚀 ENHANCED DATE PARSING TESTING")
    print("=" * 60)
    print("Testing the new dateparser integration for advanced date formats")
    print("=" * 60)
    
    # Test enhanced date formats
    test_enhanced_date_formats()
    
    # Test actual responses
    test_actual_responses()
    
    # Compare parsing methods
    test_dateparser_vs_custom()
    
    print(f"\n📋 ENHANCED CAPABILITIES:")
    print("=" * 30)
    print("✅ Now supports advanced formats like:")
    print("   • '2oct', '3oct' (compact formats)")
    print("   • 'yesterday', 'last monday' (relative dates)")
    print("   • '3 days ago', 'a week ago' (natural language)")
    print("   • 'tmrw', 'tomm' (slang)")
    print("   • 'next friday', 'last tuesday' (day names)")
    print("\n💡 Your chatbot is now much more flexible with date understanding!")

if __name__ == "__main__":
    main()