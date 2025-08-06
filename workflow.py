import time
from phi.model.ollama import Ollama
from phi.model.google import Gemini
from agents import DirectFirecrawlAgent, create_sequential_agents

def run_sequential_analysis(city, state, user_criteria, selected_websites, firecrawl_api_key, update_callback, use_cloud=False):
    """
    Run the sequential analysis workflow with all three agents
    """
    # Initialize LLM based on deployment choice
    if use_cloud:
        llm = Gemini(id="gemini-2.5-flash-exp")
    else:
        llm = Ollama(id="gemma3:1b")
    
    # Initialize agents
    property_search_agent, market_analysis_agent, property_valuation_agent = create_sequential_agents(llm, user_criteria)
    
    # Step 1: Property Search with Direct Firecrawl Integration
    update_callback(0.2, "Searching properties...", "🔍 Property Search Agent: Finding properties...")
    
    direct_agent = DirectFirecrawlAgent(
        firecrawl_api_key=firecrawl_api_key,
        model_id="gemma3:1b" if not use_cloud else "gemini-2.5-flash-exp",
        use_cloud=use_cloud
    )
    
    properties_data = direct_agent.find_properties_direct(
        city=city,
        state=state,
        user_criteria=user_criteria,
        selected_websites=selected_websites
    )
    
    if not properties_data['properties']:
        return {
            'properties': [],
            'market_analysis': 'No properties found matching your criteria.',
            'property_valuations': 'No properties to evaluate.',
            'total_properties': 0
        }
    
    # Step 2: Market Analysis
    update_callback(0.5, "Analyzing market trends...", "📊 Market Analysis Agent: Evaluating market conditions...")
    
    properties_summary = format_properties_for_analysis(properties_data['properties'])
    market_prompt = f"""
    Based on these property listings in {city}, {state}, provide a market analysis:
    
    Properties found: {len(properties_data['properties'])}
    Price range: {get_price_range(properties_data['properties'])}
    
    Property details:
    {properties_summary}
    
    Provide insights on:
    1. Current market condition (buyer's vs seller's market)
    2. Price trends and competitiveness
    3. Neighborhood characteristics
    4. Investment outlook for this area
    
    Keep it concise and actionable.
    """
    
    market_analysis = market_analysis_agent.run(market_prompt).content
    
    # Step 3: Property Valuation
    update_callback(0.8, "Evaluating properties...", "💰 Property Valuation Agent: Assessing investment potential...")
    
    valuation_prompt = f"""
    Evaluate each of these {len(properties_data['properties'])} properties for investment potential:
    
    {properties_summary}
    
    For each property, provide:
    - Value assessment (fair/over/under priced)
    - Investment potential (High/Medium/Low)
    - Key recommendation
    
    Market context: {market_analysis[:500]}...
    """
    
    property_valuations = property_valuation_agent.run(valuation_prompt).content
    
    update_callback(1.0, "Analysis complete!", "✅ All agents have completed their analysis")
    
    return {
        'properties': properties_data['properties'],
        'market_analysis': market_analysis,
        'property_valuations': property_valuations,
        'total_properties': len(properties_data['properties'])
    }

def format_properties_for_analysis(properties):
    """Format properties for agent analysis"""
    summary = ""
    for i, prop in enumerate(properties, 1):
        summary += f"{i}. {prop.get('address', 'N/A')} - {prop.get('price', 'N/A')}\n"
        summary += f"   {prop.get('bedrooms', 'N/A')} bed, {prop.get('bathrooms', 'N/A')} bath, {prop.get('square_feet', 'N/A')} sqft\n"
        summary += f"   Type: {prop.get('property_type', 'N/A')}\n\n"
    return summary

def get_price_range(properties):
    """Get price range from properties"""
    prices = []
    for prop in properties:
        price_str = prop.get('price', '').replace('$', '').replace(',', '')
        try:
            if price_str:
                price = float(price_str)
                prices.append(price)
        except:
            continue
    
    if prices:
        return f"${min(prices):,.0f} - ${max(prices):,.0f}"
    return "Price range not available"