import streamlit as st
import subprocess
import json
import datetime
import requests
import pandas as pd
from typing import Dict, List, Tuple, Optional
import hashlib

# --- Configuration ---
class Config:
    MODEL_NAME = "granite3.1-dense:2b"
    MAX_HISTORY = 30
    ALPHA_VANTAGE_API_KEY = "demo"  # Replace with your API key
    CONVERSATIONS_FILE = "conversations.json"

# --- Market Data API Integration ---
class MarketDataAPI:
    def __init__(self):
        self.api_key = Config.ALPHA_VANTAGE_API_KEY
        self.base_url = "https://www.alphavantage.co/query"
        
    def get_current_price(self, symbol: str) -> Dict:
        """Get current stock price"""
        try:
            url = f"{self.base_url}?function=GLOBAL_QUOTE&symbol={symbol}&apikey={self.api_key}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if "Global Quote" in data:
                quote = data["Global Quote"]
                return {
                    "symbol": quote.get("01. symbol", symbol),
                    "price": float(quote.get("05. price", 0)),
                    "change": float(quote.get("09. change", 0)),
                    "change_percent": quote.get("10. change percent", "0%"),
                    "status": "success"
                }
        except Exception:
            pass
        
        # Fallback to mock data
        return self._get_mock_data(symbol)
    
    def get_historical_data(self, symbol: str, period: str = "1year") -> Dict:
        """Get historical stock data"""
        try:
            function = "TIME_SERIES_DAILY" if period in ["1week", "1month"] else "TIME_SERIES_WEEKLY"
            url = f"{self.base_url}?function={function}&symbol={symbol}&apikey={self.api_key}"
            response = requests.get(url, timeout=15)
            data = response.json()
            
            time_series_key = "Time Series (Daily)" if function == "TIME_SERIES_DAILY" else "Weekly Time Series"
            
            if time_series_key in data:
                time_series = data[time_series_key]
                dates = sorted(time_series.keys(), reverse=True)
                
                if period == "1year":
                    dates = dates[:252]  # ~1 year of trading days
                elif period == "1month":
                    dates = dates[:22]   # ~1 month of trading days
                elif period == "1week":
                    dates = dates[:5]    # 1 week of trading days
                
                historical_data = []
                for date in dates:
                    historical_data.append({
                        "date": date,
                        "close": float(time_series[date]["4. close"])
                    })
                
                # Calculate performance
                if len(historical_data) >= 2:
                    current_price = historical_data[0]["close"]
                    old_price = historical_data[-1]["close"]
                    performance = ((current_price - old_price) / old_price) * 100
                    
                    return {
                        "symbol": symbol,
                        "current_price": current_price,
                        "period_start_price": old_price,
                        "performance_percent": round(performance, 2),
                        "period": period,
                        "data_points": len(historical_data),
                        "status": "success"
                    }
        except Exception:
            pass
        
        # Fallback to mock historical data
        return self._get_mock_historical_data(symbol, period)
    
    def _get_mock_data(self, symbol: str) -> Dict:
        """Mock data when API fails"""
        mock_prices = {
            "NSEI": {"price": 24150.50, "change": 125.30, "change_percent": "+0.52%"},
            "SENSEX": {"price": 79468.70, "change": 285.40, "change_percent": "+0.36%"},
            "RELIANCE.NS": {"price": 2850.75, "change": -12.50, "change_percent": "-0.44%"},
            "TCS.NS": {"price": 4125.30, "change": 45.20, "change_percent": "+1.11%"},
            "GOLD": {"price": 73250, "change": 125, "change_percent": "+0.17%"}
        }
        
        data = mock_prices.get(symbol.upper(), {"price": 1000, "change": 0, "change_percent": "0%"})
        return {
            "symbol": symbol,
            "price": data["price"],
            "change": data["change"],
            "change_percent": data["change_percent"],
            "status": "mock"
        }
    
    def _get_mock_historical_data(self, symbol: str, period: str) -> Dict:
        """Mock historical data"""
        performance_data = {
            "1year": {"NSEI": 12.5, "SENSEX": 14.2, "RELIANCE.NS": 8.7, "TCS.NS": 15.3},
            "1month": {"NSEI": 2.1, "SENSEX": 1.8, "RELIANCE.NS": -0.5, "TCS.NS": 3.2},
            "1week": {"NSEI": 0.5, "SENSEX": 0.3, "RELIANCE.NS": -1.2, "TCS.NS": 1.1}
        }
        
        perf = performance_data.get(period, {}).get(symbol.upper(), 5.0)
        current_price = self._get_mock_data(symbol)["price"]
        
        return {
            "symbol": symbol,
            "current_price": current_price,
            "performance_percent": perf,
            "period": period,
            "status": "mock"
        }

# --- Enhanced AI with Market Data ---
class FinanceAI:
    def __init__(self):
        self.market_api = MarketDataAPI()
        self.finance_keywords = [
            "stock", "share", "nifty", "sensex", "market", "price", "investment",
            "mutual fund", "sip", "portfolio", "tax", "savings", "loan", "insurance",
            "gold", "silver", "crypto", "trading", "yesterday", "today", "performance",
            "1 year", "1 month", "1 week", "historical", "past", "trend"
        ]
    
    def process_query(self, query: str, history: List[Tuple]) -> str:
        """Main query processing pipeline"""
        # Step 1: Check if market data is needed
        market_context = self._extract_market_data(query)
        
        # Step 2: Create enhanced prompt with market data
        enhanced_prompt = self._create_enhanced_prompt(query, market_context, history)
        
        # Step 3: Get AI response
        ai_response = self._query_model(enhanced_prompt)
        
        # Step 4: Format final response
        return self._format_response(ai_response, market_context)
    
    def _extract_market_data(self, query: str) -> Dict:
        """Extract relevant market data based on query"""
        query_lower = query.lower()
        context = {"type": "none", "data": {}}
        
        # Identify symbols mentioned
        symbol_map = {
            "nifty": "NSEI", "nifty 50": "NSEI", "sensex": "SENSEX",
            "reliance": "RELIANCE.NS", "tcs": "TCS.NS", "gold": "GOLD"
        }
        
        symbol = None
        for key, val in symbol_map.items():
            if key in query_lower:
                symbol = val
                break
        
        if not symbol:
            return context
        
        # Determine what data to fetch
        if any(word in query_lower for word in ["yesterday", "today", "current", "now", "price"]):
            context["type"] = "current"
            context["data"] = self.market_api.get_current_price(symbol)
        
        elif any(word in query_lower for word in ["1 year", "one year", "yearly", "annual"]):
            context["type"] = "historical"
            context["data"] = self.market_api.get_historical_data(symbol, "1year")
        
        elif any(word in query_lower for word in ["1 month", "one month", "monthly"]):
            context["type"] = "historical" 
            context["data"] = self.market_api.get_historical_data(symbol, "1month")
        
        elif any(word in query_lower for word in ["1 week", "one week", "weekly"]):
            context["type"] = "historical"
            context["data"] = self.market_api.get_historical_data(symbol, "1week")
        
        elif any(word in query_lower for word in ["performance", "return", "growth"]):
            context["type"] = "historical"
            context["data"] = self.market_api.get_historical_data(symbol, "1year")
        
        return context
    
    def _create_enhanced_prompt(self, query: str, market_context: Dict, history: List[Tuple]) -> str:
        """Create AI prompt with market data context"""
        base_prompt = """You are a Personal Finance Expert for Indian markets. Answer questions with specific data and practical advice.

Current Market Context:"""
        
        if market_context["type"] != "none" and market_context["data"]:
            data = market_context["data"]
            if market_context["type"] == "current":
                base_prompt += f"""
- Symbol: {data['symbol']}
- Current Price: ₹{data['price']:,.2f}
- Change: {data['change']:+.2f} ({data['change_percent']})"""
            
            elif market_context["type"] == "historical":
                base_prompt += f"""
- Symbol: {data['symbol']}  
- Current Price: ₹{data['current_price']:,.2f}
- {data['period'].title()} Performance: {data['performance_percent']:+.2f}%"""
        
        # Add recent conversation
        if history:
            recent = history[-2:]
            base_prompt += f"\n\nRecent conversation:\n"
            for q, a in recent:
                base_prompt += f"Q: {q[:100]}...\nA: {a[:100]}...\n"
        
        base_prompt += f"\n\nUser Question: {query}\n\nProvide a helpful response with specific advice:"
        
        return base_prompt
    
    def _query_model(self, prompt: str) -> str:
        """Query the AI model"""
        try:
            result = subprocess.run(
                ["ollama", "run", Config.MODEL_NAME],
                input=prompt.encode("utf-8"),
                capture_output=True,
                timeout=30
            )
            return result.stdout.decode("utf-8").strip()
        except Exception:
            return "I encountered an error processing your request."
    
    def _format_response(self, ai_response: str, market_context: Dict) -> str:
        """Format the final response"""
        if market_context["type"] == "none":
            return ai_response
        
        # Add market data summary at the beginning
        data = market_context["data"]
        if market_context["type"] == "current":
            market_summary = f"📊 **{data['symbol']}**: ₹{data['price']:,.2f} ({data['change_percent']})\n\n"
        elif market_context["type"] == "historical":
            market_summary = f"📈 **{data['symbol']}** - {data['period'].title()} Performance: {data['performance_percent']:+.2f}%\n\n"
        else:
            market_summary = ""
        
        return market_summary + ai_response
    
    def is_finance_related(self, query: str) -> bool:
        return any(keyword in query.lower() for keyword in self.finance_keywords)

# --- Simple Data Storage ---
def load_conversations():
    try:
        with open(Config.CONVERSATIONS_FILE, 'r') as f:
            data = json.load(f)
            # Ensure all items are tuples with 2 elements
            return [item for item in data if isinstance(item, list) and len(item) == 2]
    except:
        return []

def save_conversations(conversations):
    try:
        # Ensure we only save valid tuples
        valid_conversations = [conv for conv in conversations if len(conv) == 2]
        with open(Config.CONVERSATIONS_FILE, 'w') as f:
            json.dump(valid_conversations[-Config.MAX_HISTORY:], f)
    except:
        pass

# --- Main App ---
def main():
    st.set_page_config(page_title="Finance Chat", layout="centered")
    
    # Super simple CSS
    st.markdown("""
    <style>
    .main {max-width: 700px; margin: 0 auto; padding: 1rem;}
    .chat-input {margin-top: 2rem;}
    .user-msg {background: #f0f0f0; padding: 1rem; margin: 1rem 0; border-radius: 10px;}
    .bot-msg {background: white; padding: 1rem; margin: 1rem 0; border: 1px solid #ddd; border-radius: 10px;}
    .stButton button {background: #007bff; color: white; border: none; padding: 0.5rem 1rem; border-radius: 5px;}
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize
    if "messages" not in st.session_state:
        st.session_state.messages = load_conversations()
    
    if "ai" not in st.session_state:
        st.session_state.ai = FinanceAI()
    
    # Header
    st.title("💰 Finance Assistant")
    st.write("Ask me about stocks, investments, market data, or any finance question.")
    
    # Chat messages
    for message in st.session_state.messages:
        if len(message) == 2:  # Ensure it's a tuple with 2 elements
            user_msg, bot_msg = message
            st.markdown(f'<div class="user-msg"><strong>You:</strong> {user_msg}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="bot-msg"><strong>Assistant:</strong> {bot_msg}</div>', unsafe_allow_html=True)
    
    # Input
    with st.container():
        col1, col2 = st.columns([5, 1])
        with col1:
            # Use a different key each time to reset input
            input_key = f"input_{len(st.session_state.messages)}"
            user_input = st.text_input("Your question:", key=input_key, label_visibility="collapsed")
        with col2:
            send = st.button("Send")
    
    # Process input
    if send and user_input.strip():
        # Show thinking
        with st.spinner("Getting data and thinking..."):
            # Process through AI pipeline
            if st.session_state.ai.is_finance_related(user_input):
                response = st.session_state.ai.process_query(user_input, st.session_state.messages)
            else:
                response = "I help with finance questions. Ask about stocks, investments, market data, savings, taxes, etc."
        
        # Add to messages as a list with 2 elements
        st.session_state.messages.append([user_input, response])
        save_conversations(st.session_state.messages)
        
        # Refresh to clear input
        st.rerun()
    
    # Handle example button clicks
    if "example_clicked" in st.session_state:
        example_query = st.session_state.example_clicked
        del st.session_state.example_clicked
        
        # Show thinking
        with st.spinner("Getting data and thinking..."):
            if st.session_state.ai.is_finance_related(example_query):
                response = st.session_state.ai.process_query(example_query, st.session_state.messages)
            else:
                response = "I help with finance questions. Ask about stocks, investments, market data, savings, taxes, etc."
        
        # Add to messages
        st.session_state.messages.append([example_query, response])
        save_conversations(st.session_state.messages)
        
        # Refresh
        st.rerun()
    
    # Examples for first time users
    if not st.session_state.messages:
        st.markdown("### Try asking:")
        examples = [
            "What's Nifty 50 price today?",
            "Show me TCS 1 year performance", 
            "How should I invest 50k?",
            "Best tax saving options?",
            "Reliance stock yesterday price"
        ]
        
        for ex in examples:
            if st.button(ex, key=f"ex_{ex}"):
                # Store the clicked example in session state
                st.session_state.example_clicked = ex
                st.rerun()

if __name__ == "__main__":
    main()