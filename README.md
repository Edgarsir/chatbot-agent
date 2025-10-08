# TRP Watch Analytics - Terminal Edition

A terminal-based business intelligence system that provides real-time analytics and AI-powered insights for your e-commerce business.

## Features

- **Terminal Interface**: Clean, simple command-line interface
- **Multi-Platform Analytics**: Shopify, Shiprocket, and Meta (Facebook/Instagram) data
- **AI Business Consultant**: Interactive chat with Google Gemini AI
- **Real-time Data**: Current and historical business metrics
- **Smart Insights**: AI-powered business recommendations
- **Redis Caching**: Optional high-performance caching for faster responses

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

1. Open the `.env` file
2. Add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
SHOPIFY_ACCESS_TOKEN=your_shopify_token_here
SHOPIFY_SHOP_URL=your_shop_url_here
META_ACCESS_TOKEN=your_meta_token_here
SHIPROCKET_TOKEN=your_shiprocket_token_here
```

### 3. Optional: Setup Redis (Recommended)

For better performance, install Redis:
- See `REDIS_SETUP.md` for detailed instructions
- Application works without Redis, but caching improves speed significantly

### 4. Run the Application

```bash
python app.py
```

## Usage

The terminal interface provides these options:

1. **📊 Show Current Business Data** - View real-time metrics from all platforms
2. **📈 Show Monthly Data** - Historical data for August, September, October
3. **📅 Show Daily Analytics** - Per-day breakdown of orders, revenue, and ROAS
4. **🤖 Chat with AI Consultant** - Interactive business consultation
5. **💡 Get AI Business Insights** - Automated analysis and recommendations
6. **📋 Show Business Summary** - Quick overview of key metrics
7. **🗄️ Cache Management** - View stats, clear cache, refresh data
8. **❌ Exit** - Close the application

## Sample Queries for AI Chat

- "How can I improve my ROAS?"
- "What's my best performing month?"
- "Analyze my delivery performance"
- "Suggest strategies to increase AOV"
- "Compare my metrics with industry standards"
- "What should I focus on next month?"

## Data Sources

- **Shopify**: Sales, orders, AOV, customer data
- **Meta Ads**: Ad spend, ROAS, CTR, impressions, clicks
- **Shiprocket**: Shipments, delivery rates, logistics performance

## Project Structure

```
├── app.py                      # Main terminal application
├── business_chatbot_real.py    # AI chatbot and API connectors
├── .env                        # Environment variables (API keys)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Security Note

Never commit your `.env` file to version control. All API keys should be kept secure and private.