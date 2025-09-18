# Simple CSS styles for ChatGPT-like interface

def get_simple_css():
    """Return simple, clean CSS styles similar to ChatGPT"""
    return """
    <style>
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Main container - centered like ChatGPT */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 800px;
        margin: 0 auto;
    }
    
    /* Chat messages */
    .user-message {
        background-color: #f7f7f8;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border-left: 3px solid #19c37d;
    }
    
    .assistant-message {
        background-color: white;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border: 1px solid #e5e5e5;
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 1px solid #d1d5db;
        padding: 0.75rem 1rem;
        font-size: 16px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #19c37d;
        box-shadow: 0 0 0 1px #19c37d;
    }
    
    /* Send button */
    .stButton > button {
        background-color: #19c37d;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        height: 48px;
    }
    
    .stButton > button:hover {
        background-color: #16a069;
    }
    
    /* Example buttons */
    button[data-testid="baseButton-secondary"] {
        background-color: white;
        color: #374151;
        border: 1px solid #d1d5db;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin: 0.25rem 0;
        width: 100%;
        text-align: left;
    }
    
    button[data-testid="baseButton-secondary"]:hover {
        background-color: #f9f9f9;
        border-color: #19c37d;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] > div {
        background-color: #f9f9f9;
        padding-top: 2rem;
    }
    
    .css-1d391kg {
        background-color: #f9f9f9;
    }
    
    /* Sidebar form elements */
    section[data-testid="stSidebar"] .stSelectbox > div > div {
        background-color: white;
        border: 1px solid #d1d5db;
        border-radius: 8px;
    }
    
    section[data-testid="stSidebar"] .stButton > button {
        background-color: #19c37d;
        color: white;
        width: 100%;
        margin: 0.5rem 0;
    }
    
    /* Headers */
    h1 {
        text-align: center;
        color: #374151;
        font-weight: 600;
        margin-bottom: 2rem;
        font-size: 2rem;
    }
    
    h2, h3 {
        color: #374151;
        font-weight: 500;
    }
    
    /* Remove extra spacing */
    .element-container {
        margin-bottom: 0.5rem;
    }
    
    /* Success message */
    .stSuccess {
        background-color: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #065f46;
        border-radius: 8px;
        padding: 0.75rem;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #19c37d !important;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background-color: #e5e7eb;
        margin: 1.5rem 0;
    }
    
    /* Text styling */
    p, li {
        color: #374151;
        line-height: 1.6;
    }
    
    strong {
        color: #1f2937;
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .main .block-container {
            max-width: 100%;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        
        .user-message, .assistant-message {
            padding: 0.75rem 1rem;
        }
        
        h1 {
            font-size: 1.5rem;
        }
    }
    </style>
    """