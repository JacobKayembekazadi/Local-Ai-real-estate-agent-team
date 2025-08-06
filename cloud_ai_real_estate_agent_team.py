import os
import streamlit as st
import json
import time
import re
from dotenv import load_dotenv
from workflow import run_sequential_analysis

load_dotenv()

def calculate_average_price(properties):
    """Calculate average price from properties"""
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
        avg = sum(prices) / len(prices)
        return f"${avg:,.0f}"
    return "N/A"

def get_most_common_type(properties):
    """Get most common property type"""
    types = [prop.get('property_type', 'Unknown') for prop in properties]
    if types:
        return max(set(types), key=types.count)
    return "N/A"

def extract_property_valuation(valuations_text, property_index, address):
    """Extract valuation for specific property"""
    lines = valuations_text.split('\n')
    result = []
    capturing = False
    
    for line in lines:
        if str(property_index) in line or address[:20] in line:
            capturing = True
            result.append(line)
        elif capturing and (line.strip() == '' or any(str(i) in line for i in range(1, 20))):
            if line.strip() == '':
                result.append(line)
            else:
                break
        elif capturing:
            result.append(line)
    
    if result:
        return '\n'.join(result)
    
    # Fallback: return a portion of the full valuation text
    return valuations_text[:300] + "..." if len(valuations_text) > 300 else valuations_text

def display_properties_professionally(properties, market_analysis, property_valuations, total_properties):
    """Display results in a professional format"""
    # Header with key metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Properties Found", total_properties)
    with col2:
        avg_price = calculate_average_price(properties)
        st.metric("Average Price", avg_price)
    with col3:
        most_common_type = get_most_common_type(properties)
        st.metric("Most Common Type", most_common_type)
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["🏠 Properties", "📊 Market Analysis", "💰 Valuations"])
    
    with tab1:
        st.subheader("Property Listings")
        for i, prop in enumerate(properties, 1):
            with st.container():
                st.markdown(f"### #{i} 🏠 {prop.get('address', 'N/A')}")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Price", prop.get('price', 'N/A'))
                with col2:
                    st.metric("Bedrooms", prop.get('bedrooms', 'N/A'))
                with col3:
                    st.metric("Bathrooms", prop.get('bathrooms', 'N/A'))
                with col4:
                    st.metric("Square Feet", prop.get('square_feet', 'N/A'))
                
                if prop.get('description'):
                    st.write("**Description:**", prop['description'])
                
                if prop.get('listing_url'):
                    st.link_button("View Listing", prop['listing_url'])
                
                with st.expander("💰 Investment Analysis"):
                    property_valuation = extract_property_valuation(property_valuations, i, prop.get('address', ''))
                    st.markdown(property_valuation)
                
                st.divider()
    
    with tab2:
        st.subheader("Market Analysis")
        st.markdown(market_analysis)
    
    with tab3:
        st.subheader("Property Valuations")
        st.markdown(property_valuations)

def main():
    st.set_page_config(
        page_title="Cloud AI Real Estate Agent Team", 
        page_icon="🏠", 
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🏠 Cloud AI Real Estate Agent Team")
    st.caption("Find Your Dream Home with Google Gemini 2.5 Flash AI Agents")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        with st.expander("🔑 API Keys", expanded=True):
            firecrawl_key = st.text_input(
                "Firecrawl API Key", 
                type="password",
                help="Get your API key from https://firecrawl.dev",
                value=os.getenv('FIRECRAWL_API_KEY', '')
            )
            
            google_api_key = st.text_input(
                "Google AI API Key",
                type="password", 
                help="Get your API key from https://aistudio.google.com/app/apikey",
                value=os.getenv('GOOGLE_API_KEY', '')
            )
            
            if google_api_key:
                os.environ['GOOGLE_API_KEY'] = google_api_key
                
            st.info("🚀 Using Google Gemini 2.5 Flash (cloud)")
            st.markdown("Ultra-fast, intelligent AI analysis powered by Google's latest and most capable model")
            
            if not firecrawl_key:
                st.warning("⚠️ Firecrawl API key required for live property search. Get yours at https://firecrawl.dev")
                st.info("💡 The app will show demo properties if no valid Firecrawl key is provided")
            
            if not google_api_key:
                st.warning("⚠️ Google AI API key required for analysis. Get yours at https://aistudio.google.com/app/apikey")
        
        with st.expander("🌐 Website Selection", expanded=True):
            st.write("Select real estate websites to search:")
            zillow = st.checkbox("Zillow", value=True)
            realtor = st.checkbox("Realtor.com", value=True) 
            trulia = st.checkbox("Trulia", value=True)
            homes = st.checkbox("Homes.com", value=False)
            
            selected_websites = []
            if zillow: selected_websites.append("Zillow")
            if realtor: selected_websites.append("Realtor.com")  
            if trulia: selected_websites.append("Trulia")
            if homes: selected_websites.append("Homes.com")
    
    # Main form
    with st.form("property_preferences"):
        st.markdown("### 📍 Location & Budget")
        col1, col2 = st.columns(2)
        
        with col1:
            city = st.text_input("🏙️ City", placeholder="e.g., San Francisco")
            state = st.text_input("🗺️ State/Province (optional)", placeholder="e.g., CA")
        
        with col2:
            min_price = st.number_input("💰 Minimum Price ($)", min_value=0, value=500000, step=50000)
            max_price = st.number_input("💰 Maximum Price ($)", min_value=0, value=1500000, step=50000)
        
        st.markdown("### 🏡 Property Details")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            property_type = st.selectbox("🏠 Property Type", ["Any", "House", "Condo", "Townhouse", "Apartment"])
            bedrooms = st.selectbox("🛏️ Bedrooms", ["Any", "1", "2", "3", "4", "5+"])
        
        with col2:
            bathrooms = st.selectbox("🛛 Bathrooms", ["Any", "1", "1.5", "2", "2.5", "3", "3.5", "4+"])
            min_sqft = st.number_input("📐 Min Square Feet", min_value=0, value=0, step=100)
        
        with col3:
            max_sqft = st.number_input("📐 Max Square Feet", min_value=0, value=5000, step=100)
            
        submitted = st.form_submit_button("🚀 Start Property Analysis", type="primary")
    
    # Process form submission
    if submitted:
        if not google_api_key:
            st.error("⚠️ Please provide your Google AI API key")
            return
            
        if not firecrawl_key:
            st.warning("⚠️ No Firecrawl API key provided - using demo properties for testing")
            # We'll continue with demo data instead of returning
        
        if not city:
            st.error("⚠️ Please enter a city name")
            return
        
        if not selected_websites:
            st.error("⚠️ Please select at least one website to search")
            return
        
        user_criteria = {
            'min_price': min_price,
            'max_price': max_price,
            'property_type': property_type,
            'bedrooms': bedrooms,
            'bathrooms': bathrooms,
            'min_sqft': min_sqft,
            'max_sqft': max_sqft
        }
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        agent_text = st.empty()
        
        def update_progress(progress, status, agent_status):
            progress_bar.progress(progress)
            status_text.text(status)
            agent_text.info(agent_status)
        
        try:
            with st.spinner("🤖 AI Agents are working..."):
                results = run_sequential_analysis(
                    city=city,
                    state=state,
                    user_criteria=user_criteria,
                    selected_websites=selected_websites,
                    firecrawl_api_key=firecrawl_key,
                    update_callback=update_progress,
                    use_cloud=True
                )
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            agent_text.empty()
            
            # Display results
            if results['total_properties'] > 0:
                st.success(f"✅ Analysis complete! Found {results['total_properties']} properties")
                display_properties_professionally(
                    results['properties'],
                    results['market_analysis'], 
                    results['property_valuations'],
                    results['total_properties']
                )
            else:
                st.warning("⚠️ No properties found matching your criteria. Try adjusting your search parameters.")
                
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            st.write("Please check your API keys and internet connection.")

if __name__ == "__main__":
    main()