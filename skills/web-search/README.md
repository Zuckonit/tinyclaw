# Web Search Skill - SearXNG

Privacy-friendly web search using SearXNG meta-search engine.

## Features

- ✅ **Privacy-focused** - No tracking, no profiling
- ✅ **Meta-search** - Aggregates results from multiple engines
- ✅ **Configurable** - Use public instances or self-host
- ✅ **Categories** - General, news, social, images, videos, etc.
- ✅ **Fast** - Direct JSON API

## Configuration

### Environment Variables

```bash
# Set your preferred SearXNG instance
export SEARXNG_URL=https://searx.be
```

### Available Instances

- `https://searx.be` (Belgium) - Default
- `https://searx.tiekoetter.com` (Germany)
- `https://search.ononoki.org` (Japan)
- `https://searx.si` (Slovenia)

### Self-hosted

```bash
docker run -d -p 8080:8080 searxng/searxng
export SEARXNG_URL=http://localhost:8080
```

Find more instances: https://searx.space

## Usage

### In TinyClaw

```
👤 You: search for python tutorials
```

### Parameters

- `query` (required): Search query
- `num_results` (optional, default: 5): Number of results
- `categories` (optional, default: "general"): Search category

### Categories

- `general` - General web search
- `news` - News articles
- `social` - Social media
- `images` - Image search
- `videos` - Video search
- `music` - Music search
- `it` - IT/Software
- `science` - Scientific papers

## Comparison with DuckDuckGo

| Feature | DuckDuckGo | SearXNG |
|---------|-----------|---------|
| Privacy | ✅ Good | ✅ Excellent |
| Sources | Single | Multiple engines |
| Customizable | ❌ No | ✅ Yes |
| Self-host | ❌ No | ✅ Yes |
| Rate limits | Strict | Configurable |

## Troubleshooting

### "Access forbidden"

The JSON format may not be enabled on the public instance.
Try a different instance or self-host.

### "Timeout"

The instance may be slow or overloaded.
Try a different instance.

### "No results"

Try different categories or check if the instance is working.

## License

MIT License
