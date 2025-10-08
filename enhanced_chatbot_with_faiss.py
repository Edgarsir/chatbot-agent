#!/usr/bin/env python3
"""
Enhanced Intelligent Chatbot with FAISS Integration
Combines your existing chatbot with vector-based data retrieval
"""

import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import google.generativeai as genai
from dotenv import load_dotenv

from intelligent_chatbot import IntelligentBusinessChatbot
from faiss_data_store import BusinessDataVectorStore

load_dotenv()

class FAISSEnhancedChatbot(IntelligentBusinessChatbot):
    """Enhanced chatbot with FAISS vector storage and retrieval"""
    
    def __init__(self):
        """Initialize enhanced chatbot with FAISS"""
        super().__init__()
        
        # Initialize FAISS vector store
        try:
            self.vector_store = BusinessDataVectorStore()
            self.faiss_enabled = True
            print("✅ FAISS vector store initialized")
        except ImportError as e:
            print(f"⚠️  FAISS not available: {e}")
            self.vector_store = None
            self.faiss_enabled = False
    
    def generate_response(self, user_input: str) -> str:
        """Enhanced response generation with FAISS context"""
        try:
            # Parse the user question
            intent = self.parse_user_question(user_input)
            
            # Get relevant context from FAISS if available
            context = ""
            if self.faiss_enabled and self.vector_store:
                context = self.vector_store.get_relevant_context(user_input, k=3)
                
                # Store this conversation
                response = self._generate_ai_response(user_input, intent, context)
                self.vector_store.store_conversation(user_input, response, intent.get('type', 'unknown'))
                
                return response
            else:
                # Fallback to original method
                return self._generate_ai_response(user_input, intent, "")
                
        except Exception as e:
            return f"❌ Error generating response: {str(e)}"
    
    def _generate_ai_response(self, user_input: str, intent: Dict, context: str) -> str:
        """Generate AI response with FAISS context"""
        
        # Enhanced prompt with vector context
        enhanced_prompt = f"""
You are an intelligent business assistant with access to comprehensive business data.

USER QUESTION: {user_input}

PARSED INTENT: {intent}

RELEVANT HISTORICAL CONTEXT:
{context}

CURRENT BUSINESS DATA:
{self._get_current_context_data(intent)}

Please provide a comprehensive, data-driven response that:
1. Directly answers the user's question
2. Uses the historical context to provide insights
3. Includes specific numbers and metrics
4. Offers actionable business recommendations
5. Maintains a professional but friendly tone

Focus on being helpful, accurate, and insightful.
"""
        
        try:
            response = self.model.generate_content(enhanced_prompt)
            return response.text
        except Exception as e:
            return f"❌ AI response error: {str(e)}"
    
    def _get_current_context_data(self, intent: Dict) -> str:
        """Get current business data based on intent"""
        try:
            if intent.get('type') == 'specific_date':
                date_str = intent.get('specific_date')
                if date_str:
                    data = self.get_specific_date_data(date_str)
                    return self._format_data_for_context(data)
            
            elif intent.get('type') == 'yesterday':
                data = self.get_yesterday_data()
                return self._format_data_for_context(data)
            
            elif intent.get('type') == 'period':
                days = intent.get('days', 7)
                data = self.get_period_data(days)
                return self._format_data_for_context(data)
            
            # Default: get recent data
            data = self.get_yesterday_data()
            return self._format_data_for_context(data)
            
        except Exception as e:
            return f"Error getting context data: {str(e)}"
    
    def _format_data_for_context(self, data: Dict) -> str:
        """Format business data for AI context"""
        if not data:
            return "No current data available."
        
        context_parts = []
        
        for platform, platform_data in data.items():
            if isinstance(platform_data, dict) and platform_data:
                context_parts.append(f"{platform.upper()}:")
                
                # Format key metrics
                if platform == 'shopify':
                    context_parts.append(f"  - Sales: ₹{platform_data.get('total_sales', 0):,.2f}")
                    context_parts.append(f"  - Orders: {platform_data.get('total_orders', 0)}")
                    context_parts.append(f"  - AOV: ₹{platform_data.get('average_order_value', 0):,.2f}")
                
                elif platform == 'shiprocket':
                    context_parts.append(f"  - Shipments: {platform_data.get('total_shipments', 0)}")
                    context_parts.append(f"  - Delivered: {platform_data.get('delivered', 0)}")
                    context_parts.append(f"  - Delivery Rate: {platform_data.get('delivery_rate', 0):.1f}%")
                
                elif platform == 'meta':
                    context_parts.append(f"  - Ad Spend: ₹{platform_data.get('spend', 0):,.2f}")
                    context_parts.append(f"  - ROAS: {platform_data.get('roas', 0):.2f}")
                    context_parts.append(f"  - Clicks: {platform_data.get('clicks', 0):,}")
        
        return "\n".join(context_parts) if context_parts else "No detailed data available."
    
    def initialize_vector_store(self):
        """Initialize and populate the vector store with all data"""
        if not self.faiss_enabled:
            print("❌ FAISS not available")
            return False
        
        print("🚀 Initializing vector store with all business data...")
        
        try:
            # Store all current data
            self.vector_store.store_all_current_data()
            
            # Store historical data
            self.vector_store.store_historical_data(['august', 'september', 'october'])
            
            # Save the index
            self.vector_store.save_index()
            
            # Show stats
            stats = self.vector_store.get_stats()
            print(f"✅ Vector store initialized!")
            print(f"   📊 Total items: {stats['total_items']}")
            print(f"   📈 Data types: {list(stats['data_types'].keys())}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error initializing vector store: {str(e)}")
            return False
    
    def search_business_data(self, query: str, k: int = 5) -> List[Dict]:
        """Search business data using FAISS"""
        if not self.faiss_enabled:
            return []
        
        return self.vector_store.search_similar_data(query, k)
    
    def get_smart_insights_with_context(self) -> str:
        """Get smart insights enhanced with historical context"""
        try:
            # Get current insights
            current_insights = self.get_smart_business_summary()
            
            if not self.faiss_enabled:
                return current_insights
            
            # Get historical context for insights
            context = self.vector_store.get_relevant_context(
                "business performance trends analysis", k=5
            )
            
            # Enhanced insights prompt
            enhanced_prompt = f"""
Based on current business performance and historical data, provide enhanced insights:

CURRENT INSIGHTS:
{current_insights}

HISTORICAL CONTEXT:
{context}

Please provide:
1. Trend analysis comparing current vs historical performance
2. Seasonal patterns identified from historical data
3. Specific recommendations based on historical success patterns
4. Risk areas identified from historical data
5. Growth opportunities based on past performance

Make it actionable and data-driven.
"""
            
            try:
                response = self.model.generate_content(enhanced_prompt)
                return response.text
            except Exception as e:
                return f"{current_insights}\n\n❌ Enhanced insights error: {str(e)}"
                
        except Exception as e:
            return f"❌ Error generating insights: {str(e)}"
    
    def get_vector_store_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        if not self.faiss_enabled:
            return {"error": "FAISS not available"}
        
        return self.vector_store.get_stats()

# Test the enhanced chatbot
if __name__ == "__main__":
    print("🚀 ENHANCED CHATBOT WITH FAISS TEST")
    print("=" * 50)
    
    # Initialize enhanced chatbot
    chatbot = FAISSEnhancedChatbot()
    
    # Initialize vector store
    if chatbot.initialize_vector_store():
        print("\n🔍 Testing enhanced responses...")
        
        test_questions = [
            "What were my sales yesterday?",
            "How is my business performing this month?",
            "Show me trends in my ad performance",
            "What are my best performing products?",
            "Give me insights about my delivery performance"
        ]
        
        for question in test_questions:
            print(f"\n❓ {question}")
            response = chatbot.generate_response(question)
            print(f"🤖 {response[:200]}...")
        
        # Show vector store stats
        stats = chatbot.get_vector_store_stats()
        print(f"\n📊 Vector Store Stats: {stats}")
        
    print(f"\n✅ Enhanced chatbot test complete!")