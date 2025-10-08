# Redis Setup Guide for TRP Analytics

## What is Redis?
Redis is an in-memory data store that we use for caching API responses to improve performance and reduce API calls.

## Benefits of Using Redis:
- **Faster Response Times**: Cached data loads instantly
- **Reduced API Costs**: Fewer calls to Shopify, Meta, and Shiprocket APIs
- **Better User Experience**: No waiting for API responses on repeated requests
- **Rate Limit Protection**: Avoid hitting API rate limits

## Installation Options:

### Option 1: Windows (Recommended)
1. **Download Redis for Windows**:
   - Go to: https://github.com/microsoftarchive/redis/releases
   - Download `Redis-x64-3.0.504.msi`
   - Install with default settings

2. **Start Redis**:
   ```cmd
   redis-server
   ```

3. **Test Redis** (in another terminal):
   ```cmd
   redis-cli ping
   ```
   Should return: `PONG`

### Option 2: Docker (Alternative)
```bash
docker run -d -p 6379:6379 --name redis redis:alpine
```

### Option 3: Cloud Redis (Production)
- **Redis Cloud**: https://redis.com/redis-enterprise-cloud/
- **AWS ElastiCache**: For production deployments
- **Azure Cache for Redis**: Microsoft Azure option

## Configuration

Your `.env` file already includes Redis settings:
```env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
CACHE_TTL=300
```

## Cache Settings:
- **Shopify Data**: Cached for 5 minutes (300 seconds)
- **Shiprocket Data**: Cached for 10 minutes (600 seconds)
- **Meta Data**: Cached for 5 minutes (300 seconds)
- **Monthly Data**: Cached for 30 minutes (1800 seconds)

## Using the Application:

### With Redis (Recommended):
1. Start Redis server
2. Run `python app.py`
3. First data fetch will be slow (API calls)
4. Subsequent requests will be instant (cached)

### Without Redis (Fallback):
- Application works normally
- All data fetched from APIs every time
- Slower but still functional

## Cache Management:
The application includes built-in cache management:
- **View Cache Stats**: See memory usage and cached keys
- **Clear Cache**: Remove all cached data
- **Refresh Cache**: Force fresh API calls and update cache

## Troubleshooting:

### Redis Not Starting:
```bash
# Check if Redis is running
redis-cli ping

# If not running, start Redis
redis-server
```

### Connection Issues:
- Check `REDIS_HOST` and `REDIS_PORT` in `.env`
- Ensure Redis server is running
- Check firewall settings

### Memory Issues:
```bash
# Check Redis memory usage
redis-cli info memory
```

## Production Recommendations:
1. Use Redis Cloud or managed Redis service
2. Set up Redis persistence
3. Configure Redis password authentication
4. Monitor Redis memory usage
5. Set up Redis clustering for high availability

## Cache Keys Used:
- `trp_analytics:shopify:current` - Current Shopify data
- `trp_analytics:shiprocket:current` - Current Shiprocket data
- `trp_analytics:meta:current` - Current Meta ads data
- `trp_analytics:shopify:monthly:august` - Monthly Shopify data
- `trp_analytics:ai:insights` - AI-generated insights

The application will work perfectly fine without Redis, but with Redis, you'll get much better performance!