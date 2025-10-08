#!/usr/bin/env python3
"""
Quick test for enhanced date parsing
"""

from intelligent_chatbot import IntelligentBusinessChatbot

def quick_test():
    chatbot = IntelligentBusinessChatbot()
    
    test_cases = [
        "what were my sales on 2oct?",
        "how many orders on 3oct?",
        "sales yesterday",
        "orders 3 days ago"
    ]
    
    for question in test_cases:
        intent = chatbot.parse_user_question(question)
        print(f"'{question}' → Type: {intent['type']}, Date: {intent.get('specific_date', 'None')}")

if __name__ == "__main__":
    quick_test()