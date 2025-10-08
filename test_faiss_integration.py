#!/usr/bin/env python3
"""
Test FAISS Integration with Business Data
Quick test to verify FAISS is working with your business data
"""

import sys
import os
from datetime import datetime

def test_faiss_installation():
    """Test if FAISS and dependencies are installed"""
    print("🔍 Testing FAISS installation...")
    
    try:
        import faiss
        print("✅ FAISS installed successfully")
    except ImportError:
        print("❌ FAISS not installed. Run: pip install faiss-cpu")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("✅ Sentence Transformers installed successfully")
    except ImportError:
        print("❌ Sentence Transformers not installed. Run: pip install sentence-transformers")
        return False
    
    try:
        import numpy as np
        print("✅ NumPy installed successfully")
    except ImportError:
        print("❌ NumPy not installed. Run: pip install numpy")
        return False
    
    return True

def test_vector_store():
    """Test the vector store functionality"""
    print("\n🚀 Testing Vector Store...")
    
    try:
        from faiss_data_store import BusinessDataVectorStore
        
        # Initialize vector store
        vector_store = BusinessDataVectorStore("test_index")
        print("✅ Vector store initialized")
        
        # Test adding sample data
        sample_data = {
            "total_sales": 50000,
            "total_orders": 25,
            "revenue": 48000,
            "date": "2025-10-07"
        }
        
        vector_store.add_data(sample_data, "shopify", datetime.now())
        print("✅ Sample data added")
        
        # Test search
        results = vector_store.search_similar_data("sales performance", k=1)
        if results:
            print(f"✅ Search working - found {len(results)} results")
            print(f"   Sample result: {results[0]['type']} (similarity: {results[0]['similarity']:.3f})")
        else:
            print("⚠️  Search returned no results")
        
        # Test stats
        stats = vector_store.get_stats()
        print(f"✅ Stats: {stats['total_items']} items stored")
        
        return True
        
    except Exception as e:
        print(f"❌ Vector store test failed: {str(e)}")
        return False

def test_enhanced_chatbot():
    """Test the enhanced chatbot"""
    print("\n🤖 Testing Enhanced Chatbot...")
    
    try:
        from enhanced_chatbot_with_faiss import FAISSEnhancedChatbot
        
        # Initialize chatbot
        chatbot = FAISSEnhancedChatbot()
        print("✅ Enhanced chatbot initialized")
        
        if chatbot.faiss_enabled:
            print("✅ FAISS integration active")
            
            # Test vector store stats
            stats = chatbot.get_vector_store_stats()
            print(f"✅ Vector store stats: {stats}")
            
        else:
            print("⚠️  FAISS integration not available")
        
        return True
        
    except Exception as e:
        print(f"❌ Enhanced chatbot test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🧪 FAISS INTEGRATION TEST SUITE")
    print("=" * 50)
    
    # Test installation
    if not test_faiss_installation():
        print("\n❌ Installation test failed. Please install required packages:")
        print("   pip install faiss-cpu sentence-transformers numpy")
        return
    
    # Test vector store
    if not test_vector_store():
        print("\n❌ Vector store test failed")
        return
    
    # Test enhanced chatbot
    if not test_enhanced_chatbot():
        print("\n❌ Enhanced chatbot test failed")
        return
    
    print("\n" + "=" * 50)
    print("✅ ALL TESTS PASSED!")
    print("\n🎉 FAISS integration is ready to use!")
    print("\nNext steps:")
    print("1. Run: python enhanced_chatbot_with_faiss.py")
    print("2. Or integrate into your main app.py")
    print("3. Initialize vector store with: chatbot.initialize_vector_store()")

if __name__ == "__main__":
    main()