# AI Real Estate Agent Team

This is a multi-agent AI system for comprehensive real estate search and analysis. The system uses specialized agents for property search, market analysis, and investment valuation.

## Project Structure

- `local_ai_real_estate_agent_team.py` - Main local version using Ollama
- `cloud_ai_real_estate_agent_team.py` - Cloud version using Google Gemini
- `agents.py` - Agent implementations and DirectFirecrawlAgent class
- `workflow.py` - Sequential analysis workflow orchestration
- `schemas.py` - Pydantic data models for structured data
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template

## Key Features

- Multi-platform property search (Zillow, Realtor.com, Trulia, Homes.com)
- Three specialized AI agents working sequentially
- Real-time web scraping with Firecrawl integration
- Professional Streamlit interface with tabs and metrics
- Both local (Ollama) and cloud (Gemini) deployment options

## Running the Application

### Local Version
```bash
# Make sure Ollama is running with gpt-oss:20b
ollama run gpt-oss:20b

# Run the app
streamlit run local_ai_real_estate_agent_team.py
```

### Cloud Version
```bash
streamlit run cloud_ai_real_estate_agent_team.py
```

## API Keys Required

- Firecrawl API key (for web scraping)
- Google AI API key (for cloud version only)