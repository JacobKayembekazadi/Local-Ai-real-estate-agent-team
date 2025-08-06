import re
import json
import time
from typing import Dict, List
from phi.agent import Agent
from phi.model.ollama import Ollama
from phi.model.google import Gemini
from firecrawl import FirecrawlApp
from schemas import PropertyDetails, PropertyListing

class DirectFirecrawlAgent:
    def __init__(self, firecrawl_api_key: str, model_id: str = "gemma3:1b", use_cloud: bool = False):
        if use_cloud:
            self.agent = Agent(
                model=Gemini(id="gemini-2.5-flash-exp"),
                markdown=True,
                description="I am a real estate expert who helps find and analyze properties based on user preferences."
            )
        else:
            self.agent = Agent(
                model=Ollama(id=model_id),
                markdown=True,
                description="I am a real estate expert who helps find and analyze properties based on user preferences."
            )
        self.firecrawl = FirecrawlApp(api_key=firecrawl_api_key)

    def format_city_for_url(self, city: str, site: str) -> str:
        if site == "Trulia":
            return city.lower().replace(" ", "-")
        elif site in ["Zillow", "Realtor.com", "Homes.com"]:
            return city.replace(" ", "-")
        return city

    def find_properties_direct(self, city: str, state: str, user_criteria: dict, selected_websites: list) -> dict:
        city_formatted = self.format_city_for_url(city, "general")
        city_trulia = self.format_city_for_url(city, "Trulia")
        state_upper = state.upper() if state else ""
        state_lower = state.lower() if state else ""
        
        search_urls = {
            "Zillow": f"https://www.zillow.com/homes/for_sale/{city_formatted}-{state_upper}/",
            "Realtor.com": f"https://www.realtor.com/realestateandhomes-search/{city_formatted}_{state_upper}/pg-1",
            "Trulia": f"https://www.trulia.com/{state_upper}/{city_trulia}/",
            "Homes.com": f"https://www.homes.com/homes-for-sale/{city_formatted}-{state_lower}/"
        }
        
        urls_to_search = [url for site, url in search_urls.items() if site in selected_websites]
        all_properties = []
        
        for url in urls_to_search:
            try:
                print(f"Attempting to scrape: {url}")
                scrape_result = self.firecrawl.scrape_url(
                    url=url,
                    params={'formats': ['markdown']}
                )
                
                if scrape_result and 'markdown' in scrape_result:
                    print(f"Successfully scraped {len(scrape_result['markdown'])} characters from {url}")
                    properties = self.extract_properties_from_content(
                        scrape_result['markdown'], 
                        url, 
                        user_criteria
                    )
                    all_properties.extend(properties)
                else:
                    print(f"No content returned from {url}")
                    
            except Exception as e:
                print(f"Error scraping {url}: {str(e)}")
                # Add demo properties if Firecrawl fails (for testing)
                if "401" in str(e) or "unauthorized" in str(e).lower():
                    print("Adding demo properties due to API key issue...")
                    demo_properties = self.get_demo_properties(city, state, url)
                    all_properties.extend(demo_properties)
                continue
        
        return {
            'properties': all_properties,
            'total_count': len(all_properties),
            'search_criteria': user_criteria
        }

    def extract_properties_from_content(self, content: str, source_url: str, criteria: dict) -> List[Dict]:
        # More flexible extraction approach
        prompt = f"""
        You are a real estate data extraction expert. Extract ALL property listings from this real estate website content, regardless of specific criteria initially.

        Extract property information in this exact JSON format:
        [
            {{
                "address": "full address or property location",
                "price": "asking price with $ symbol or 'Price not listed'",
                "bedrooms": "number of bedrooms or 'Not specified'",
                "bathrooms": "number of bathrooms or 'Not specified'",
                "square_feet": "square footage or 'Not specified'",
                "property_type": "house/condo/townhouse/apartment etc or 'Not specified'",
                "description": "brief property description or key features",
                "listing_url": "{source_url}"
            }}
        ]

        Instructions:
        - Extract AT LEAST 3-5 properties if they exist in the content
        - Don't be too strict about matching criteria - extract what's available
        - If some information is missing, use "Not specified" or reasonable defaults
        - Focus on finding actual property listings, not navigation elements
        - Look for price indicators like $, addresses, bedroom/bathroom counts
        - Include properties even if some details are missing

        Content to analyze (first 6000 characters):
        {content[:6000]}
        
        Return only the JSON array with no other text or explanation.
        """
        
        try:
            response = self.agent.run(prompt)
            
            # Debug: Print response for troubleshooting
            print(f"AI Response for {source_url[:50]}...")
            print(f"Response content (first 500 chars): {response.content[:500]}")
            
            # Try to extract JSON from the response
            json_match = re.search(r'\[.*\]', response.content, re.DOTALL)
            if json_match:
                properties_data = json.loads(json_match.group())
                print(f"Successfully extracted {len(properties_data)} properties")
                return properties_data
            else:
                print("No JSON array found in response")
                # Try alternative extraction
                if "address" in response.content.lower():
                    # Create a fallback property if we detect property-like content
                    fallback_property = {
                        "address": "Property found but extraction failed",
                        "price": "See listing for details",
                        "bedrooms": "Not specified",
                        "bathrooms": "Not specified",
                        "square_feet": "Not specified",
                        "property_type": "Not specified",
                        "description": "Property details available on website",
                        "listing_url": source_url
                    }
                    return [fallback_property]
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error for {source_url}: {str(e)}")
        except Exception as e:
            print(f"General error extracting properties from {source_url}: {str(e)}")
            
        return []

    def get_demo_properties(self, city: str, state: str, source_url: str) -> List[Dict]:
        """Generate demo properties when Firecrawl fails (for testing purposes)"""
        demo_properties = [
            {
                "address": f"123 Main Street, {city}, {state}",
                "price": "$750,000",
                "bedrooms": "3",
                "bathrooms": "2",
                "square_feet": "1,850",
                "property_type": "House",
                "description": "Beautiful family home with updated kitchen and large backyard",
                "listing_url": source_url
            },
            {
                "address": f"456 Oak Avenue, {city}, {state}",
                "price": "$950,000",
                "bedrooms": "4",
                "bathrooms": "3",
                "square_feet": "2,200",
                "property_type": "House",
                "description": "Spacious home with modern amenities and great location",
                "listing_url": source_url
            },
            {
                "address": f"789 Pine Drive, {city}, {state}",
                "price": "$650,000",
                "bedrooms": "2",
                "bathrooms": "2",
                "square_feet": "1,400",
                "property_type": "Condo",
                "description": "Contemporary condo with city views and parking included",
                "listing_url": source_url
            }
        ]
        
        print(f"Generated {len(demo_properties)} demo properties for {city}, {state}")
        return demo_properties

def create_sequential_agents(llm, user_criteria):
    property_search_agent = Agent(
        name="Property Search Agent",
        model=llm,
        instructions=f"""
        You are a property search expert. Your role is to find and extract property listings.
        
        WORKFLOW:
        1. SEARCH FOR PROPERTIES:
           - Use the provided Firecrawl data to extract property listings
           - Focus on properties matching user criteria: {user_criteria}
           - Extract detailed property information
        
        2. EXTRACT PROPERTY DATA:
           - Address, price, bedrooms, bathrooms, square footage
           - Property type, features, listing URLs
           - Agent contact information
           
        3. FORMAT RESULTS:
           - Provide clean, structured property data
           - Include all available details
           - Ensure URLs are clickable and valid
        """
    )
    
    market_analysis_agent = Agent(
        name="Market Analysis Agent",
        model=llm,
        instructions="""
        You are a market analysis expert. Provide CONCISE market insights.
        
        COVER:
        1. Market Condition: Buyer's/seller's market, price trends
        2. Key Neighborhoods: Brief overview of areas where properties are located
        3. Investment Outlook: 2-3 key points about investment potential
        4. Price Analysis: Are properties fairly priced based on market data
        
        FORMAT: Use bullet points and keep each section under 100 words.
        Focus on actionable insights that help buyers make decisions.
        """
    )
    
    property_valuation_agent = Agent(
        name="Property Valuation Agent", 
        model=llm,
        instructions="""
        You are a property valuation expert. Provide CONCISE property assessments.
        
        FOR EACH PROPERTY, PROVIDE:
        1. Value Assessment: Fair price, over/under priced (with brief reasoning)
        2. Investment Potential: High/Medium/Low with specific factors
        3. Key Recommendation: One actionable insight for this property
        4. Red Flags: Any concerns or issues to consider
        
        FORMAT: Keep each property assessment under 75 words, use bullet points.
        Be specific and practical in your recommendations.
        """
    )
    
    return property_search_agent, market_analysis_agent, property_valuation_agent