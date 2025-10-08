#!/usr/bin/env python3
"""
FAISS Data Store for Business Chatbot
Stores and retrieves all business data using vector embeddings
"""

import os
import json
import pickle
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import logging

# FAISS and embeddings
try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("💡 Install FAISS: pip install faiss-cpu")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("💡 Install sentence-transformers: pip install sentence-transformers")

from business_chatbot_real import APIConnector
from intelligent_chatbot import IntelligentBusinessChatbot

class BusinessDataVectorStore:
    """FAISS-based vector store for all business data"""
    
    def __init__(self, index_path: str = "business_data_index"):
        """Initialize the vector store"""
        self.index_path = index_path
        self.dimension = 384  # all-MiniLM-L6-v2 dimension
        
        # Initialize components if available
        if not FAISS_AVAILABLE or not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("Please install: pip install faiss-cpu sentence-transformers")
        
        # Initialize encoder
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize FAISS index
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        
        # Data storage
        self.data_store = []
        self.metadata_store = []
        
        # Business connectors
        self.api_connector = APIConnector()
        self.chatbot = IntelligentBusinessChatbot()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Load existing index if available
        self.load_index()
    
    def create_embedding(self, text: str) -> np.ndarray:
        """Create embedding for text"""
        return self.encoder.encode([text])[0]
    
    def add_data(self, data: Dict[str, Any], data_type: str, timestamp: datetime = None):
        """Add business data to vector store"""
        if timestamp is None:
            timestamp = datetime.now()
        
        # Convert data to searchable text
        text_representation = self._data_to_text(data, data_type)
        
        # Create embedding
        embedding = self.create_embedding(text_representation)
        
        # Add to FAISS index
        self.index.add(embedding.reshape(1, -1).astype('float32'))
        
        # Store data and metadata
        self.data_store.append(data)
        self.metadata_store.append({
            'type': data_type,
            'timestamp': timestamp,
            'text': text_representation,
            'id': len(self.data_store)
        })
        
        self.logger.info(f"Added {data_type} data to vector store")
    
    def add_data_batch(self, data_list: List[Tuple[Dict[str, Any], str, datetime]], batch_size: int = 50):
        """Add multiple data items in batches for better performance"""
        total_items = len(data_list)
        self.logger.info(f"Adding {total_items} items in batches of {batch_size}")
        
        for i in range(0, total_items, batch_size):
            batch = data_list[i:i + batch_size]
            
            # Prepare batch data
            embeddings = []
            batch_metadata = []
            
            for data, data_type, timestamp in batch:
                if timestamp is None:
                    timestamp = datetime.now()
                
                # Convert data to searchable text
                text_representation = self._data_to_text(data, data_type)
                
                # Create embedding
                embedding = self.create_embedding(text_representation)
                embeddings.append(embedding)
                
                # Prepare metadata
                batch_metadata.append({
                    'type': data_type,
                    'timestamp': timestamp,
                    'text': text_representation,
                    'id': len(self.data_store) + len(batch_metadata),
                    'data': data
                })
            
            # Add batch to FAISS index
            if embeddings:
                embeddings_array = np.vstack(embeddings).astype('float32')
                self.index.add(embeddings_array)
                
                # Store batch data and metadata
                for metadata in batch_metadata:
                    self.data_store.append(metadata['data'])
                    del metadata['data']  # Remove data to avoid duplication
                    self.metadata_store.append(metadata)
            
            self.logger.info(f"Processed batch {i//batch_size + 1}/{(total_items-1)//batch_size + 1}")
        
        self.logger.info(f"✅ Added {total_items} items to vector store")
    
    def _data_to_text(self, data: Dict[str, Any], data_type: str) -> str:
        """Convert structured data to searchable text"""
        text_parts = [f"Data type: {data_type}"]
        
        if data_type == "shopify":
            text_parts.extend([
                f"Total sales: {data.get('total_sales', 0)}",
                f"Orders: {data.get('total_orders', 0)}",
                f"Revenue: {data.get('revenue', 0)}",
                f"Products sold: {data.get('products_sold', 0)}",
                f"Average order value: {data.get('average_order_value', 0)}"
            ])
        
        elif data_type == "shiprocket":
            text_parts.extend([
                f"Total shipments: {data.get('total_shipments', 0)}",
                f"Delivered: {data.get('delivered', 0)}",
                f"In transit: {data.get('in_transit', 0)}",
                f"Pending: {data.get('pending', 0)}",
                f"Delivery rate: {data.get('delivery_rate', 0)}"
            ])
        
        elif data_type == "meta":
            text_parts.extend([
                f"Ad spend: {data.get('spend', 0)}",
                f"Impressions: {data.get('impressions', 0)}",
                f"Clicks: {data.get('clicks', 0)}",
                f"ROAS: {data.get('roas', 0)}",
                f"CTR: {data.get('ctr', 0)}"
            ])
        
        elif data_type == "daily_analytics":
            text_parts.extend([
                f"Date: {data.get('date', '')}",
                f"Total revenue: {data.get('total_revenue', 0)}",
                f"Orders: {data.get('orders', 0)}",
                f"Ad performance: {data.get('ad_performance', {})}"
            ])
        
        elif data_type == "conversation":
            text_parts.extend([
                f"User query: {data.get('query', '')}",
                f"Response: {data.get('response', '')}",
                f"Intent: {data.get('intent', '')}"
            ])
        
        # Add timestamp info
        if 'date' in data:
            text_parts.append(f"Date: {data['date']}")
        
        return " | ".join(text_parts)
    
    def search_similar_data(self, query: str, k: int = 5, data_type: str = None) -> List[Dict]:
        """Search for similar data"""
        if self.index.ntotal == 0:
            return []
        
        # Create query embedding
        query_embedding = self.create_embedding(query)
        
        # Search
        scores, indices = self.index.search(
            query_embedding.reshape(1, -1).astype('float32'), 
            min(k, self.index.ntotal)
        )
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.data_store):
                metadata = self.metadata_store[idx]
                
                # Filter by data type if specified
                if data_type and metadata['type'] != data_type:
                    continue
                
                results.append({
                    'data': self.data_store[idx],
                    'metadata': metadata,
                    'similarity': float(score),
                    'type': metadata['type']
                })
        
        return sorted(results, key=lambda x: x['similarity'], reverse=True)[:k]
    
    def store_all_current_data(self):
        """Store all current business data"""
        self.logger.info("🚀 Storing all current business data...")
        
        try:
            # Get current data from all platforms
            shopify_data = self.api_connector.get_shopify_data()
            if shopify_data:
                self.add_data(shopify_data, "shopify")
            
            shiprocket_data = self.api_connector.get_shiprocket_data()
            if shiprocket_data:
                self.add_data(shiprocket_data, "shiprocket")
            
            meta_data = self.api_connector.get_meta_data()
            if meta_data:
                self.add_data(meta_data, "meta")
            
            # Get yesterday's data
            yesterday_data = self.chatbot.get_yesterday_data()
            if yesterday_data:
                self.add_data(yesterday_data, "daily_analytics")
            
            self.logger.info("✅ All current data stored successfully")
            
        except Exception as e:
            self.logger.error(f"❌ Error storing data: {str(e)}")
    
    def store_historical_data(self, months: List[str] = None):
        """Store historical data for specified months"""
        if months is None:
            months = ['august', 'september', 'october']
        
        self.logger.info(f"📊 Storing historical data for: {', '.join(months)}")
        
        for month in months:
            try:
                monthly_data = self.api_connector.get_monthly_data(month)
                
                for platform, data in monthly_data.items():
                    if data:
                        self.add_data(data, f"{platform}_monthly", 
                                    datetime.now().replace(month=self._month_to_number(month)))
                
                self.logger.info(f"✅ Stored {month} data")
                
            except Exception as e:
                self.logger.error(f"❌ Error storing {month} data: {str(e)}")
    
    def _month_to_number(self, month_name: str) -> int:
        """Convert month name to number"""
        months = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        return months.get(month_name.lower(), 1)
    
    def store_conversation(self, query: str, response: str, intent: str = None):
        """Store conversation data"""
        conversation_data = {
            'query': query,
            'response': response,
            'intent': intent or 'unknown'
        }
        self.add_data(conversation_data, "conversation")
    
    def get_relevant_context(self, query: str, k: int = 3) -> str:
        """Get relevant context for a query"""
        similar_data = self.search_similar_data(query, k)
        
        if not similar_data:
            return "No relevant historical data found."
        
        context_parts = []
        for item in similar_data:
            data_type = item['type']
            similarity = item['similarity']
            
            context_parts.append(f"[{data_type.upper()}] (similarity: {similarity:.2f})")
            context_parts.append(item['metadata']['text'])
            context_parts.append("")
        
        return "\n".join(context_parts)
    
    def save_index(self):
        """Save FAISS index and metadata to disk"""
        try:
            # Save FAISS index
            faiss.write_index(self.index, f"{self.index_path}.faiss")
            
            # Save metadata and data
            with open(f"{self.index_path}_data.pkl", 'wb') as f:
                pickle.dump({
                    'data_store': self.data_store,
                    'metadata_store': self.metadata_store
                }, f)
            
            self.logger.info(f"✅ Index saved to {self.index_path}")
            
        except Exception as e:
            self.logger.error(f"❌ Error saving index: {str(e)}")
    
    def load_index(self):
        """Load FAISS index and metadata from disk"""
        try:
            if os.path.exists(f"{self.index_path}.faiss"):
                # Load FAISS index
                self.index = faiss.read_index(f"{self.index_path}.faiss")
                
                # Load metadata and data
                with open(f"{self.index_path}_data.pkl", 'rb') as f:
                    saved_data = pickle.load(f)
                    self.data_store = saved_data['data_store']
                    self.metadata_store = saved_data['metadata_store']
                
                self.logger.info(f"✅ Index loaded from {self.index_path}")
                self.logger.info(f"📊 Loaded {len(self.data_store)} data points")
            
        except Exception as e:
            self.logger.error(f"❌ Error loading index: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about stored data"""
        if not self.metadata_store:
            return {"total_items": 0}
        
        type_counts = {}
        for metadata in self.metadata_store:
            data_type = metadata['type']
            type_counts[data_type] = type_counts.get(data_type, 0) + 1
        
        return {
            "total_items": len(self.data_store),
            "index_size": self.index.ntotal,
            "data_types": type_counts,
            "latest_update": max(m['timestamp'] for m in self.metadata_store) if self.metadata_store else None
        }

# Example usage and testing
if __name__ == "__main__":
    print("🚀 FAISS Business Data Store Test")
    print("=" * 50)
    
    # Initialize vector store
    vector_store = BusinessDataVectorStore()
    
    # Store current data
    vector_store.store_all_current_data()
    
    # Store historical data
    vector_store.store_historical_data(['september', 'october'])
    
    # Save index
    vector_store.save_index()
    
    # Show stats
    stats = vector_store.get_stats()
    print(f"\n📊 Vector Store Stats:")
    print(f"   Total items: {stats['total_items']}")
    print(f"   Data types: {stats['data_types']}")
    
    # Test search
    print(f"\n🔍 Testing search...")
    results = vector_store.search_similar_data("sales performance last month", k=3)
    for i, result in enumerate(results, 1):
        print(f"   {i}. {result['type']} (similarity: {result['similarity']:.3f})")
    
    print(f"\n✅ FAISS integration complete!")