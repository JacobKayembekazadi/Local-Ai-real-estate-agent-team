# AI Real Estate Agent Team 🏠

A comprehensive multi-agent AI system for real estate search and analysis, featuring specialized agents for property search, market analysis, and investment valuation.

## Features

- **Multi-Agent Analysis System**: Property Search Agent, Market Analysis Agent, and Property Valuation Agent working in sequence
- **Multi-Platform Search**: Search across Zillow, Realtor.com, Trulia, and Homes.com simultaneously
- **Advanced Property Analysis**: Detailed property information extraction and analysis
- **Comprehensive Market Insights**: Current market conditions, price trends, and investment potential
- **Two Deployment Options**: Cloud version with Gemini 2.0 Flash or local version with GPT-OSS 20B

## Prerequisites

- Python 3.10 or higher
- Firecrawl API key (get from https://firecrawl.dev)
- For cloud version: Google AI API key (get from https://aistudio.google.com/app/apikey)
- For local version: Ollama with gpt-oss:20b model

## Installation

1. Clone or download this project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your API keys in `.env` file:
```bash
cp .env.example .env
# Edit .env with your API keys
```

## Usage

### For Local Version (Ollama)

1. Install and start Ollama with GPT-OSS 20B:
```bash
ollama pull gpt-oss:20b
ollama run gpt-oss:20b
```

2. Run the local application:
```bash
streamlit run local_ai_real_estate_agent_team.py
```

### For Cloud Version (Google Gemini)

```bash
streamlit run cloud_ai_real_estate_agent_team.py
```

## How It Works

1. **Property Search Agent**: Uses Firecrawl integration to scrape property listings from major real estate websites
2. **Market Analysis Agent**: Processes discovered properties to provide market insights and neighborhood analysis
3. **Property Valuation Agent**: Evaluates each property for investment potential and provides specific recommendations

The sequential execution ensures each agent builds upon previous work for comprehensive analysis.

## Project Structure

```
property agent team/
├── agents.py                              # Agent implementations
├── schemas.py                             # Pydantic data models
├── workflow.py                            # Sequential analysis workflow
├── local_ai_real_estate_agent_team.py     # Local Ollama version
├── cloud_ai_real_estate_agent_team.py     # Cloud Gemini version
├── requirements.txt                       # Dependencies
├── .env.example                          # Environment variables template
└── README.md                             # This file
```

## Configuration

The application supports various configuration options:

- **Location & Budget**: Set city, state, and price range
- **Property Details**: Filter by type, bedrooms, bathrooms, square footage
- **Website Selection**: Choose which real estate sites to search
- **API Keys**: Configure Firecrawl and Google AI keys

## API Requirements

- **Firecrawl API**: Required for web scraping capabilities
- **Google AI API**: Required only for cloud version
- **Ollama**: Required only for local version

## License

This project is for educational and personal use.