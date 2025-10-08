#!/usr/bin/env python3
"""
Debug dateparser integration
"""

from intelligent_chatbot import IntelligentBusinessChatbot

def debug_parsing():
    chatbot = IntelligentBusinessChatbot()
    
    test_text = "2oct"
    print(f"Testing: '{test_text}'")
    
    # Test direct dateparser call
    result1 = chatbot.parse_human_date(test_text)
    print(f"parse_human_date result: {result1}")
    
    # Test with dateparser method
    result2 = chatbot.parse_with_dateparser(test_text)
    print(f"parse_with_dateparser result: {result2}")
    
    # Test the question parsing
    question = "what were my sales on 2oct?"
    intent = chatbot.parse_user_question(question)
    print(f"Question intent: {intent}")

if __name__ == "__main__":
    debug_parsing()