
#!/usr/bin/env python
# coding: utf-8
# In[1]:
#import timeit
import time
# Raw Package
import numpy as np
import pandas as pd
from datetime import datetime, timedelta,date
from io import BytesIO


import os
import warnings
warnings.filterwarnings('ignore')
# start_time = time.strftime('%X %x %Z')
# print("Start Time", start_time)

from scipy.stats import rankdata
from scipy.signal import convolve2d

import requests
import streamlit as st
import os
from dotenv import load_dotenv 
from token_manager import save_token, load_tokens, delete_token, get_token_list, get_latest_token
# loading variables from .env file
load_dotenv() 

# Set page config
st.set_page_config(page_title="Data Processing Portal", layout="wide", initial_sidebar_state="expanded")

# Initialize dark mode in session state
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Initialize notification flags
if 'show_use_notification' not in st.session_state:
    st.session_state.show_use_notification = False
if 'show_save_notification' not in st.session_state:
    st.session_state.show_save_notification = False
if 'use_token_value' not in st.session_state:
    st.session_state.use_token_value = None

# Government Theme CSS with Light/Dark Mode
def load_css(theme):
    is_dark = (theme == "dark")
    
    # Color variables based on theme
    if is_dark:
        bg_color = "#1A1A1A"
        text_color = "#FFFFFF"
        card_bg = "#2A2A2A"
        input_bg = "#3A3A3A"
        sidebar_bg = "#2A2A2A"
    else:
        bg_color = "#F2F2F2"
        text_color = "#1A1A1A"
        card_bg = "#FFFFFF"
        input_bg = "#FFFFFF"
        sidebar_bg = "#FFFFFF"
    
    primary_blue = "#0B3D91"
    accent_gold = "#E9C46A"
    
    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&family=Noto+Sans:wght@400;500;700&family=Source+Sans+Pro:wght@400;600;700&display=swap');
    
    /* Global Styles - Force Background */
    .stApp {{
        background-color: {bg_color} !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
    }}
    
    /* Main Content Area - More Specific */
    .main .block-container {{
        background-color: {bg_color} !important;
        color: {text_color} !important;
        padding-top: 2rem;
    }}
    
    /* Force background on all Streamlit elements */
    section[data-testid="stAppViewContainer"] {{
        background-color: {bg_color} !important;
    }}
    
    div[data-testid="stAppViewContainer"] {{
        background-color: {bg_color} !important;
    }}
    
    /* Sidebar Styling - More Specific */
    [data-testid="stSidebar"] {{
        background-color: {sidebar_bg} !important;
    }}
    
    [data-testid="stSidebar"] > div:first-child {{
        background-color: {sidebar_bg} !important;
    }}
    
    [data-testid="stSidebar"] [class*="css"] {{
        background-color: {sidebar_bg} !important;
    }}
    
    /* Sidebar text color */
    [data-testid="stSidebar"] * {{
        color: {text_color} !important;
    }}
    
    /* Main content text */
    .main * {{
        color: {text_color} !important;
    }}
    
    /* Override Streamlit default backgrounds */
    .element-container {{
        background-color: transparent !important;
    }}
    
    /* Header Container */
    .header-container {{
        background-color: {primary_blue} !important;
        padding: 18px !important;
        border-radius: 4px !important;
        margin-bottom: 20px !important;
    }}
    
    .main-title {{
        color: #FFFFFF !important;
        font-size: 28px !important;
        margin: 0 !important;
        font-weight: bold !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
    }}
    
    .subtitle {{
        color: #E0E0E0 !important;
        margin: 0 !important;
        font-size: 14px !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
    }}
    
    /* Section Headings */
    .section-heading {{
        color: {text_color} !important;
        font-size: 26px !important;
        font-weight: bold !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
        padding-bottom: 0.5rem !important;
        border-bottom: 3px solid {accent_gold} !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
    }}
    
    /* Text Input Styling */
    .stTextInput > div > div > input {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 4px !important;
        padding: 0.5rem !important;
        font-size: 14px !important;
    }}
    
    .stTextInput label,
    .stTextInput label p,
    .stTextInput [class*="label"] {{
        color: {text_color} !important;
        font-size: 16px !important;
        font-weight: 500 !important;
    }}
    
    /* Password input eye icon button - make smaller and position neatly */
    .stTextInput button,
    .stTextInput [role="button"],
    .stTextInput [data-baseweb="button"],
    input[type="password"] + button,
    input[type="password"] ~ button {{
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        min-height: 32px !important;
        max-width: 32px !important;
        max-height: 32px !important;
        padding: 4px !important;
        margin: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 4px !important;
        flex-shrink: 0 !important;
    }}
    
    /* Eye icon SVG inside button */
    .stTextInput button svg,
    .stTextInput [role="button"] svg,
    input[type="password"] + button svg,
    input[type="password"] ~ button svg {{
        width: 18px !important;
        height: 18px !important;
        min-width: 18px !important;
        min-height: 18px !important;
        max-width: 18px !important;
        max-height: 18px !important;
        margin: 0 !important;
        display: block !important;
    }}
    
    /* Streamlit password toggle button */
    [data-testid="stTextInput"] button,
    [data-testid="stTextInput"] [role="button"] {{
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        min-height: 32px !important;
        max-width: 32px !important;
        max-height: 32px !important;
        padding: 4px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 4px !important;
        flex-shrink: 0 !important;
    }}
    
    [data-testid="stTextInput"] button svg {{
        width: 18px !important;
        height: 18px !important;
        min-width: 18px !important;
        min-height: 18px !important;
        max-width: 18px !important;
        max-height: 18px !important;
        margin: 0 !important;
        display: block !important;
    }}
    
    /* Ensure input container properly contains the button */
    .stTextInput > div > div {{
        display: flex !important;
        align-items: center !important;
        gap: 4px !important;
    }}
    
    /* BaseWeb button styling for password toggle */
    [data-baseweb="button"][aria-label*="password"],
    [data-baseweb="button"][aria-label*="show"],
    [data-baseweb="button"][aria-label*="hide"] {{
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        min-height: 32px !important;
        padding: 4px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    
    /* All Streamlit Labels - Universal Selector */
    label,
    label p,
    [class*="label"],
    [data-testid*="label"],
    .stWidget label,
    .stWidget label p {{
        color: {text_color} !important;
    }}
    
    /* All text elements */
    p, span, div, h1, h2, h3, h4, h5, h6 {{
        color: {text_color} !important;
    }}
    
    /* Streamlit specific text elements */
    .stMarkdown,
    .stMarkdown p,
    .stMarkdown span,
    .stMarkdown div {{
        color: {text_color} !important;
    }}
    
    /* Selectbox Styling */
    .stSelectbox > div > div > select {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 4px !important;
        font-size: 14px !important;
    }}
    
    .stSelectbox label,
    .stSelectbox label p,
    .stSelectbox [class*="label"],
    div[data-baseweb="select"] label {{
        color: {text_color} !important;
        font-size: 16px !important;
        font-weight: 500 !important;
    }}
    
    /* Selectbox dropdown options */
    .stSelectbox select option {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Streamlit Selectbox BaseWeb styling */
    div[data-baseweb="select"] {{
        color: {text_color} !important;
    }}
    
    div[data-baseweb="select"] > div {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Selectbox value text */
    [data-baseweb="select"] [aria-live] {{
        color: {text_color} !important;
    }}
    
    /* All select elements */
    select,
    select option {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Selectbox container text */
    .stSelectbox > div,
    .stSelectbox > div > div,
    .stSelectbox > div > div > div {{
        color: {text_color} !important;
    }}
    
    /* Date Input Styling */
    .stDateInput > div > div > input {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 4px !important;
        font-size: 14px !important;
    }}
    
    .stDateInput label,
    .stDateInput label p,
    .stDateInput [class*="label"] {{
        color: {text_color} !important;
        font-size: 16px !important;
        font-weight: 500 !important;
    }}
    
    /* Date Picker Calendar Popup Styling */
    [data-baseweb="calendar"],
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Calendar header (month/year) */
    [data-baseweb="calendar"] [role="button"],
    [data-baseweb="calendar"] button,
    [data-baseweb="calendar"] button span,
    [data-baseweb="calendar"] button div {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
        border: none !important;
    }}
    
    /* Calendar month/year dropdown text */
    [data-baseweb="calendar"] [role="combobox"],
    [data-baseweb="calendar"] [role="combobox"] span,
    [data-baseweb="calendar"] [role="combobox"] div,
    [data-baseweb="calendar"] [role="combobox"] p {{
        color: {text_color} !important;
        background-color: {card_bg} !important;
    }}
    
    /* Calendar month/year text - all variations */
    [data-baseweb="calendar"] span,
    [data-baseweb="calendar"] div,
    [data-baseweb="calendar"] p,
    [data-baseweb="calendar"] label {{
        color: {text_color} !important;
    }}
    
    /* Calendar day labels (Su Mo Tu We...) */
    [data-baseweb="calendar"] [role="columnheader"],
    [data-baseweb="calendar"] th,
    [data-baseweb="calendar"] th span,
    [data-baseweb="calendar"] th div {{
        color: {text_color} !important;
        background-color: {card_bg} !important;
    }}
    
    /* Calendar date cells - all variations */
    [data-baseweb="calendar"] [role="gridcell"],
    [data-baseweb="calendar"] td,
    [data-baseweb="calendar"] [role="button"],
    [data-baseweb="calendar"] td button,
    [data-baseweb="calendar"] td span,
    [data-baseweb="calendar"] td div {{
        color: {text_color} !important;
        background-color: {card_bg} !important;
    }}
    
    /* Calendar date numbers - all text inside cells */
    [data-baseweb="calendar"] [aria-label],
    [data-baseweb="calendar"] [aria-selected],
    [data-baseweb="calendar"] [role="gridcell"] span,
    [data-baseweb="calendar"] [role="gridcell"] div,
    [data-baseweb="calendar"] [role="gridcell"] button {{
        color: {text_color} !important;
    }}
    
    /* All text in calendar - universal override */
    [data-baseweb="calendar"] *,
    [data-baseweb="calendar"] * span,
    [data-baseweb="calendar"] * div,
    [data-baseweb="calendar"] * p,
    [data-baseweb="calendar"] * button {{
        color: {text_color} !important;
    }}
    
    /* Date picker popover container - all children */
    [data-baseweb="popover"],
    [data-baseweb="popover"] *,
    [data-baseweb="popover"] * span,
    [data-baseweb="popover"] * div,
    [data-baseweb="popover"] * p {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Calendar navigation arrows */
    [data-baseweb="calendar"] svg,
    [data-baseweb="calendar"] svg path,
    [data-baseweb="calendar"] button svg {{
        fill: {text_color} !important;
        color: {text_color} !important;
        stroke: {text_color} !important;
    }}
    
    /* Selected date highlight - keep visible but adjust */
    [data-baseweb="calendar"] [aria-selected="true"],
    [data-baseweb="calendar"] [aria-selected="true"] span,
    [data-baseweb="calendar"] [aria-selected="true"] div {{
        background-color: {accent_gold} !important;
        color: {primary_blue} !important;
    }}
    
    /* Calendar table elements */
    [data-baseweb="calendar"] table,
    [data-baseweb="calendar"] table * {{
        color: {text_color} !important;
        background-color: {card_bg} !important;
    }}
    
    /* Ensure all button text is visible */
    [data-baseweb="calendar"] button * {{
        color: {text_color} !important;
    }}
    
    /* Radio Button Styling */
    .stRadio > div {{
        background-color: {card_bg} !important;
        padding: 1rem !important;
        border-radius: 4px !important;
        border: 1px solid {accent_gold} !important;
    }}
    
    .stRadio label,
    .stRadio label p,
    .stRadio [class*="label"] {{
        color: {text_color} !important;
        font-size: 16px !important;
    }}
    
    /* Input field text - ensure visibility */
    input[type="text"],
    input[type="password"],
    input[type="date"],
    input[type="number"],
    select,
    textarea {{
        color: {text_color} !important;
        background-color: {input_bg} !important;
    }}
    
    /* Select element specific styling */
    select {{
        color: {text_color} !important;
        background-color: {input_bg} !important;
    }}
    
    select option {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    /* BaseWeb Select component (Streamlit uses this) */
    [data-baseweb="select"] {{
        color: {text_color} !important;
    }}
    
    [data-baseweb="select"] > div {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    [data-baseweb="select"] [role="combobox"] {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    [data-baseweb="select"] [role="option"] {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Selectbox value display */
    [data-baseweb="select"] span {{
        color: {text_color} !important;
    }}
    
    /* All spans in selectbox */
    .stSelectbox span,
    .stSelectbox p,
    .stSelectbox div {{
        color: {text_color} !important;
    }}
    
    /* Placeholder text */
    input::placeholder,
    textarea::placeholder {{
        color: {text_color}80 !important;
        opacity: 0.7 !important;
    }}
    
    /* Button Styling - Force visibility in both light and dark mode */
    .stButton > button,
    button,
    [role="button"],
    [data-baseweb="button"],
    button[type="button"],
    .stButton button[type="button"],
    [data-baseweb="button"][type="button"] {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 4px !important;
        padding: 0.5rem 1.5rem !important;
        font-size: 16px !important;
        font-weight: bold !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
        cursor: pointer !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
        -webkit-appearance: none !important;
        appearance: none !important;
    }}
    
    /* Override Streamlit's default button styling in light mode */
    [data-testid="baseButton-secondary"],
    [data-testid="baseButton-primary"],
    [data-testid="baseButton-tertiary"],
    button[data-testid*="baseButton"],
    .stButton > button[data-testid*="baseButton"] {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
    }}
    
    .stButton > button:hover,
    button:hover,
    [role="button"]:hover {{
        background-color: {accent_gold} !important;
        color: {primary_blue} !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
    }}
    
    /* Button text visibility - Force white text on all button content */
    .stButton > button *,
    button *,
    [role="button"] *,
    [data-baseweb="button"] *,
    .stButton > button * *,
    button * *,
    [role="button"] * *,
    [data-baseweb="button"] * * {{
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    .stButton > button:hover *,
    button:hover *,
    [role="button"]:hover *,
    .stButton > button:hover * *,
    button:hover * *,
    [role="button"]:hover * * {{
        color: {primary_blue} !important;
        -webkit-text-fill-color: {primary_blue} !important;
        text-fill-color: {primary_blue} !important;
    }}
    
    /* All button text elements - More specific selectors */
    .stButton > button span,
    .stButton > button div,
    .stButton > button p,
    .stButton > button label,
    button span,
    button div,
    button p,
    button label,
    [role="button"] span,
    [role="button"] div,
    [role="button"] p,
    [role="button"] label,
    [data-baseweb="button"] span,
    [data-baseweb="button"] div,
    [data-baseweb="button"] p,
    [data-baseweb="button"] label {{
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Buttons in columns and containers */
    [class*="column"] button,
    [class*="column"] .stButton > button,
    [data-testid*="column"] button,
    [data-testid*="column"] .stButton > button,
    .stContainer button,
    .stContainer .stButton > button {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
    }}
    
    [class*="column"] button *,
    [class*="column"] .stButton > button *,
    [data-testid*="column"] button *,
    [data-testid*="column"] .stButton > button * {{
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Sidebar buttons - Ensure visibility */
    [data-testid="stSidebar"] button,
    [data-testid="stSidebar"] .stButton > button,
    [data-testid="stSidebar"] [role="button"],
    [data-testid="stSidebar"] [data-baseweb="button"] {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
    }}
    
    [data-testid="stSidebar"] button *,
    [data-testid="stSidebar"] .stButton > button *,
    [data-testid="stSidebar"] [role="button"] *,
    [data-testid="stSidebar"] [data-baseweb="button"] * {{
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Streamlit header buttons (Deploy, etc.) */
    header button,
    [data-testid="stHeader"] button,
    [data-testid="stHeader"] [role="button"] {{
        background-color: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 1px solid {accent_gold} !important;
    }}
    
    /* Ensure all buttons are visible - Override Streamlit defaults */
    button:not([disabled]),
    [role="button"]:not([disabled]),
    .stButton > button:not([disabled]),
    button[class*="css"],
    .stButton > button[class*="css"],
    [data-baseweb="button"][class*="css"] {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
    }}
    
    /* Disabled buttons - Make visible in light mode */
    button[disabled],
    button:disabled,
    [role="button"][disabled],
    [role="button"]:disabled,
    .stButton > button[disabled],
    .stButton > button:disabled,
    [data-baseweb="button"][disabled],
    [data-baseweb="button"]:disabled,
    button[aria-disabled="true"],
    [role="button"][aria-disabled="true"] {{
        background-color: #6C757D !important;
        background: #6C757D !important;
        color: #FFFFFF !important;
        border: 2px solid #495057 !important;
        opacity: 0.7 !important;
        visibility: visible !important;
        display: block !important;
        cursor: not-allowed !important;
    }}
    
    /* Disabled button text visibility */
    button[disabled] *,
    button:disabled *,
    [role="button"][disabled] *,
    [role="button"]:disabled *,
    .stButton > button[disabled] *,
    .stButton > button:disabled *,
    [data-baseweb="button"][disabled] *,
    [data-baseweb="button"]:disabled *,
    button[aria-disabled="true"] *,
    [role="button"][aria-disabled="true"] * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Override any light mode button backgrounds */
    button[style*="background"],
    .stButton > button[style*="background"],
    [data-baseweb="button"][style*="background"] {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
    }}
    
    /* Force button visibility in light mode - Target all Streamlit button variations (enabled only) */
    button[class*="stButton"]:not([disabled]):not(:disabled),
    .stButton button:not([disabled]):not(:disabled),
    button[data-baseweb="button"]:not([disabled]):not(:disabled),
    [data-baseweb="button"]:not([disabled]):not(:disabled),
    button[type="submit"]:not([disabled]):not(:disabled),
    button[type="button"]:not([disabled]):not(:disabled),
    .stButton > button[type="button"]:not([disabled]):not(:disabled),
    .stButton > button[type="submit"]:not([disabled]):not(:disabled),
    /* Streamlit's specific button classes */
    button[class*="css"][data-testid]:not([disabled]):not(:disabled),
    .stButton > button[class*="css"]:not([disabled]):not(:disabled),
    button[class*="element-container"]:not([disabled]):not(:disabled),
    /* All possible button selectors */
    div[data-testid="stButton"] > button:not([disabled]):not(:disabled),
    div[data-testid="stButton"] button:not([disabled]):not(:disabled),
    section button:not([disabled]):not(:disabled),
    main button:not([disabled]):not(:disabled),
    article button:not([disabled]):not(:disabled) {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1) !important;
    }}
    
    /* Force button text visibility in light mode (enabled) */
    button[class*="stButton"]:not([disabled]):not(:disabled) *,
    .stButton button:not([disabled]):not(:disabled) *,
    button[data-baseweb="button"]:not([disabled]):not(:disabled) *,
    [data-baseweb="button"]:not([disabled]):not(:disabled) *,
    button[type="submit"]:not([disabled]):not(:disabled) *,
    button[type="button"]:not([disabled]):not(:disabled) *,
    .stButton > button[type="button"]:not([disabled]):not(:disabled) *,
    .stButton > button[type="submit"]:not([disabled]):not(:disabled) *,
    button[class*="css"][data-testid]:not([disabled]):not(:disabled) *,
    .stButton > button[class*="css"]:not([disabled]):not(:disabled) *,
    div[data-testid="stButton"] > button:not([disabled]):not(:disabled) *,
    div[data-testid="stButton"] button:not([disabled]):not(:disabled) *,
    section button:not([disabled]):not(:disabled) *,
    main button:not([disabled]):not(:disabled) *,
    article button:not([disabled]):not(:disabled) * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Disabled buttons - Force visibility in light mode */
    button[class*="stButton"][disabled],
    button[class*="stButton"]:disabled,
    .stButton button[disabled],
    .stButton button:disabled,
    button[data-baseweb="button"][disabled],
    button[data-baseweb="button"]:disabled,
    [data-baseweb="button"][disabled],
    [data-baseweb="button"]:disabled,
    button[type="submit"][disabled],
    button[type="submit"]:disabled,
    button[type="button"][disabled],
    button[type="button"]:disabled,
    .stButton > button[type="button"][disabled],
    .stButton > button[type="button"]:disabled,
    .stButton > button[type="submit"][disabled],
    .stButton > button[type="submit"]:disabled,
    button[class*="css"][data-testid][disabled],
    button[class*="css"][data-testid]:disabled,
    .stButton > button[class*="css"][disabled],
    .stButton > button[class*="css"]:disabled,
    div[data-testid="stButton"] > button[disabled],
    div[data-testid="stButton"] > button:disabled,
    div[data-testid="stButton"] button[disabled],
    div[data-testid="stButton"] button:disabled,
    section button[disabled],
    section button:disabled,
    main button[disabled],
    main button:disabled,
    article button[disabled],
    article button:disabled {{
        background-color: #6C757D !important;
        background: #6C757D !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid #495057 !important;
        opacity: 0.7 !important;
        visibility: visible !important;
        display: block !important;
        cursor: not-allowed !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1) !important;
    }}
    
    /* Disabled button text visibility */
    button[class*="stButton"][disabled] *,
    button[class*="stButton"]:disabled *,
    .stButton button[disabled] *,
    .stButton button:disabled *,
    button[data-baseweb="button"][disabled] *,
    button[data-baseweb="button"]:disabled *,
    [data-baseweb="button"][disabled] *,
    [data-baseweb="button"]:disabled *,
    button[type="submit"][disabled] *,
    button[type="submit"]:disabled *,
    button[type="button"][disabled] *,
    button[type="button"]:disabled *,
    .stButton > button[type="button"][disabled] *,
    .stButton > button[type="button"]:disabled *,
    .stButton > button[type="submit"][disabled] *,
    .stButton > button[type="submit"]:disabled *,
    button[class*="css"][data-testid][disabled] *,
    button[class*="css"][data-testid]:disabled *,
    .stButton > button[class*="css"][disabled] *,
    .stButton > button[class*="css"]:disabled *,
    div[data-testid="stButton"] > button[disabled] *,
    div[data-testid="stButton"] > button:disabled *,
    div[data-testid="stButton"] button[disabled] *,
    div[data-testid="stButton"] button:disabled *,
    section button[disabled] *,
    section button:disabled *,
    main button[disabled] *,
    main button:disabled *,
    article button[disabled] *,
    article button:disabled * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Override Streamlit's light mode button styling with higher specificity */
    html body .stButton > button:not([disabled]):not(:disabled),
    html body button.stButton:not([disabled]):not(:disabled),
    html body [data-baseweb="button"]:not([disabled]):not(:disabled),
    html body button[type="button"]:not([disabled]):not(:disabled),
    html body button[type="submit"]:not([disabled]):not(:disabled) {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
    }}
    
    html body .stButton > button:not([disabled]):not(:disabled) *,
    html body button.stButton:not([disabled]):not(:disabled) *,
    html body [data-baseweb="button"]:not([disabled]):not(:disabled) *,
    html body button[type="button"]:not([disabled]):not(:disabled) *,
    html body button[type="submit"]:not([disabled]):not(:disabled) * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Disabled buttons with high specificity */
    html body .stButton > button[disabled],
    html body .stButton > button:disabled,
    html body button.stButton[disabled],
    html body button.stButton:disabled,
    html body [data-baseweb="button"][disabled],
    html body [data-baseweb="button"]:disabled,
    html body button[type="button"][disabled],
    html body button[type="button"]:disabled,
    html body button[type="submit"][disabled],
    html body button[type="submit"]:disabled {{
        background-color: #6C757D !important;
        background: #6C757D !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid #495057 !important;
        opacity: 0.7 !important;
        cursor: not-allowed !important;
    }}
    
    html body .stButton > button[disabled] *,
    html body .stButton > button:disabled *,
    html body button.stButton[disabled] *,
    html body button.stButton:disabled *,
    html body [data-baseweb="button"][disabled] *,
    html body [data-baseweb="button"]:disabled *,
    html body button[type="button"][disabled] *,
    html body button[type="button"]:disabled *,
    html body button[type="submit"][disabled] *,
    html body button[type="submit"]:disabled * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Maximum specificity override for light mode - Target all possible button scenarios */
    html body div[data-testid="stAppViewContainer"] .stButton > button:not([disabled]):not(:disabled),
    html body div[data-testid="stAppViewContainer"] button:not([disabled]):not(:disabled),
    html body div[data-testid="stAppViewContainer"] [data-baseweb="button"]:not([disabled]):not(:disabled),
    html body section[data-testid="stAppViewContainer"] .stButton > button:not([disabled]):not(:disabled),
    html body section[data-testid="stAppViewContainer"] button:not([disabled]):not(:disabled),
    html body section[data-testid="stAppViewContainer"] [data-baseweb="button"]:not([disabled]):not(:disabled),
    html body main .stButton > button:not([disabled]):not(:disabled),
    html body main button:not([disabled]):not(:disabled),
    html body main [data-baseweb="button"]:not([disabled]):not(:disabled) {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.15) !important;
    }}
    
    html body div[data-testid="stAppViewContainer"] .stButton > button:not([disabled]):not(:disabled) *,
    html body div[data-testid="stAppViewContainer"] button:not([disabled]):not(:disabled) *,
    html body div[data-testid="stAppViewContainer"] [data-baseweb="button"]:not([disabled]):not(:disabled) *,
    html body section[data-testid="stAppViewContainer"] .stButton > button:not([disabled]):not(:disabled) *,
    html body section[data-testid="stAppViewContainer"] button:not([disabled]):not(:disabled) *,
    html body section[data-testid="stAppViewContainer"] [data-baseweb="button"]:not([disabled]):not(:disabled) *,
    html body main .stButton > button:not([disabled]):not(:disabled) *,
    html body main button:not([disabled]):not(:disabled) *,
    html body main [data-baseweb="button"]:not([disabled]):not(:disabled) * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Disabled buttons with maximum specificity for light mode */
    html body div[data-testid="stAppViewContainer"] .stButton > button[disabled],
    html body div[data-testid="stAppViewContainer"] .stButton > button:disabled,
    html body div[data-testid="stAppViewContainer"] button[disabled],
    html body div[data-testid="stAppViewContainer"] button:disabled,
    html body div[data-testid="stAppViewContainer"] [data-baseweb="button"][disabled],
    html body div[data-testid="stAppViewContainer"] [data-baseweb="button"]:disabled,
    html body section[data-testid="stAppViewContainer"] .stButton > button[disabled],
    html body section[data-testid="stAppViewContainer"] .stButton > button:disabled,
    html body section[data-testid="stAppViewContainer"] button[disabled],
    html body section[data-testid="stAppViewContainer"] button:disabled,
    html body section[data-testid="stAppViewContainer"] [data-baseweb="button"][disabled],
    html body section[data-testid="stAppViewContainer"] [data-baseweb="button"]:disabled,
    html body main .stButton > button[disabled],
    html body main .stButton > button:disabled,
    html body main button[disabled],
    html body main button:disabled,
    html body main [data-baseweb="button"][disabled],
    html body main [data-baseweb="button"]:disabled {{
        background-color: #6C757D !important;
        background: #6C757D !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid #495057 !important;
        opacity: 0.7 !important;
        visibility: visible !important;
        display: block !important;
        cursor: not-allowed !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1) !important;
    }}
    
    html body div[data-testid="stAppViewContainer"] .stButton > button[disabled] *,
    html body div[data-testid="stAppViewContainer"] .stButton > button:disabled *,
    html body div[data-testid="stAppViewContainer"] button[disabled] *,
    html body div[data-testid="stAppViewContainer"] button:disabled *,
    html body div[data-testid="stAppViewContainer"] [data-baseweb="button"][disabled] *,
    html body div[data-testid="stAppViewContainer"] [data-baseweb="button"]:disabled *,
    html body section[data-testid="stAppViewContainer"] .stButton > button[disabled] *,
    html body section[data-testid="stAppViewContainer"] .stButton > button:disabled *,
    html body section[data-testid="stAppViewContainer"] button[disabled] *,
    html body section[data-testid="stAppViewContainer"] button:disabled *,
    html body section[data-testid="stAppViewContainer"] [data-baseweb="button"][disabled] *,
    html body section[data-testid="stAppViewContainer"] [data-baseweb="button"]:disabled *,
    html body main .stButton > button[disabled] *,
    html body main .stButton > button:disabled *,
    html body main button[disabled] *,
    html body main button:disabled *,
    html body main [data-baseweb="button"][disabled] *,
    html body main [data-baseweb="button"]:disabled * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Override any inline styles that Streamlit might apply (enabled buttons) */
    button[style]:not([disabled]):not(:disabled),
    .stButton > button[style]:not([disabled]):not(:disabled),
    [data-baseweb="button"][style]:not([disabled]):not(:disabled) {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
    }}
    
    button[style]:not([disabled]):not(:disabled) *,
    .stButton > button[style]:not([disabled]):not(:disabled) *,
    [data-baseweb="button"][style]:not([disabled]):not(:disabled) * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Override inline styles for disabled buttons */
    button[style][disabled],
    button[style]:disabled,
    .stButton > button[style][disabled],
    .stButton > button[style]:disabled,
    [data-baseweb="button"][style][disabled],
    [data-baseweb="button"][style]:disabled {{
        background-color: #6C757D !important;
        background: #6C757D !important;
        color: #FFFFFF !important;
        border: 2px solid #495057 !important;
        opacity: 0.7 !important;
    }}
    
    button[style][disabled] *,
    button[style]:disabled *,
    .stButton > button[style][disabled] *,
    .stButton > button[style]:disabled *,
    [data-baseweb="button"][style][disabled] *,
    [data-baseweb="button"][style]:disabled * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Delete button specific styling */
    button:has-text("Delete"),
    button:has-text("🗑️"),
    .stButton > button:has-text("Delete"),
    .stButton > button:has-text("🗑️") {{
        background-color: #DC3545 !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Use button specific styling */
    button:has-text("Use"),
    button:has-text("🔑"),
    .stButton > button:has-text("Use"),
    .stButton > button:has-text("🔑") {{
        background-color: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Save button specific styling */
    button:has-text("Save"),
    button:has-text("💾"),
    .stButton > button:has-text("Save"),
    .stButton > button:has-text("💾") {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Download button styling */
    [data-testid="stDownloadButton"] > button,
    [data-testid="stDownloadButton"] button,
    button[data-testid*="download"],
    .stDownloadButton > button,
    .stDownloadButton button {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        background-image: none !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: block !important;
    }}
    
    [data-testid="stDownloadButton"] > button *,
    [data-testid="stDownloadButton"] button *,
    button[data-testid*="download"] *,
    .stDownloadButton > button *,
    .stDownloadButton button * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    
    /* Generate button specific styling */
    button:has-text("Generate"),
    button:has-text("🚀"),
    .stButton > button:has-text("Generate"),
    .stButton > button:has-text("🚀") {{
        background-color: {primary_blue} !important;
        background: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        opacity: 1 !important;
        visibility: visible !important;
        font-weight: bold !important;
    }}
    
    button:has-text("Generate") *,
    button:has-text("🚀") *,
    .stButton > button:has-text("Generate") *,
    .stButton > button:has-text("🚀") * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-fill-color: #FFFFFF !important;
    }}
    
    /* Government Card */
    .govt-card {{
        background-color: {card_bg} !important;
        padding: 1.5rem !important;
        border-radius: 8px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1) !important;
        margin: 1rem 0 !important;
        border: 1px solid {accent_gold} !important;
    }}
    
    /* Table Styling */
    .dataframe {{
        width: 100% !important;
        border-collapse: collapse !important;
        background-color: {card_bg} !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 4px !important;
        overflow: hidden !important;
    }}
    
    .dataframe thead {{
        background-color: {primary_blue} !important;
        color: #FFFFFF !important;
    }}
    
    .dataframe thead th {{
        padding: 12px !important;
        text-align: left !important;
        font-weight: bold !important;
        border: 1px solid {accent_gold} !important;
    }}
    
    .dataframe tbody tr:nth-child(even) {{
        background-color: {bg_color} !important;
    }}
    
    .dataframe tbody tr:nth-child(odd) {{
        background-color: {card_bg} !important;
    }}
    
    .dataframe tbody tr:hover {{
        background-color: {accent_gold}20 !important;
    }}
    
    .dataframe td, .dataframe th {{
        color: {text_color} !important;
        border: 1px solid {accent_gold} !important;
        padding: 0.75rem !important;
        font-size: 14px !important;
    }}
    
    /* Markdown Headings */
    h1, h2, h3 {{
        color: {text_color} !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
        font-weight: bold !important;
    }}
    
    h1 {{
        font-size: 30px !important;
    }}
    
    h2 {{
        font-size: 26px !important;
    }}
    
    h3 {{
        font-size: 18px !important;
    }}
    
    /* Paragraph Text */
    p {{
        color: {text_color} !important;
        font-size: 14px !important;
        line-height: 1.6 !important;
    }}
    
    /* Info/Warning/Success Messages */
    .stAlert {{
        border-radius: 4px !important;
        border-left: 4px solid {accent_gold} !important;
    }}
    
    /* Standard Popup/Modal/Dialog Style - Unified for All Floating Screens */
    [data-testid="stModal"],
    [data-baseweb="modal"],
    [role="dialog"],
    .modal,
    [data-baseweb="modal"] header:has-text("Deploy"),
    [data-baseweb="modal"]:has(header:contains("Deploy")),
    [data-baseweb="modal"]:has([aria-label*="Deploy"]),
    [data-baseweb="modal"]:has([title*="Deploy"]),
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]),
    [data-baseweb="modal"]:has([class*="Snowflake"]),
    [data-baseweb="modal"]:has([class*="Other platforms"]),
    [data-baseweb="modal"][aria-labelledby*="deploy"],
    [data-baseweb="modal"][aria-label*="deploy"],
    [data-baseweb="modal"][aria-label*="Deploy"],
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
        border-radius: 12px !important;
        border: 3px solid {accent_gold} !important;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.25), 0 0 0 1px rgba(233, 196, 106, 0.3), inset 0 0 20px rgba(233, 196, 106, 0.1) !important;
        overflow: hidden !important;
        animation: modalFadeIn 0.3s ease-out !important;
        max-width: 500px !important;
        width: 90% !important;
        max-height: 85vh !important;
        margin: auto !important;
        overflow-y: auto !important;
        overflow-x: visible !important;
        padding: 0 !important;
    }}
    
    /* Standard Modal Content Padding */
    [data-testid="stModal"] > div:not(header),
    [data-baseweb="modal"] > div:not(header),
    [role="dialog"] > div:not(header),
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) > div:not(header),
    [data-baseweb="modal"]:has([class*="Snowflake"]) > div:not(header),
    [data-baseweb="modal"]:has([class*="Other platforms"]) > div:not(header),
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) > div:not(header) {{
        padding: 24px !important;
        border: 2px solid {accent_gold}40 !important;
        border-radius: 8px !important;
        margin: 4px !important;
    }}
    
    /* Standard Modal Header */
    [data-testid="stModal"] header,
    [data-baseweb="modal"] header,
    [role="dialog"] header,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) header,
    [data-baseweb="modal"]:has([class*="Snowflake"]) header,
    [data-baseweb="modal"]:has([class*="Other platforms"]) header,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) header {{
        padding: 16px 20px !important;
        padding-right: 60px !important;
        font-size: 18px !important;
        font-weight: 600 !important;
        border-bottom: 2px solid {accent_gold} !important;
        background-color: {primary_blue} !important;
        color: #FFFFFF !important;
        position: relative !important;
    }}
    
    /* Standard Modal Text Sizes */
    [data-testid="stModal"] h3,
    [data-baseweb="modal"] h3,
    [role="dialog"] h3,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) h3,
    [data-baseweb="modal"]:has([class*="Snowflake"]) h3,
    [data-baseweb="modal"]:has([class*="Other platforms"]) h3,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) h3 {{
        font-size: 16px !important;
        margin-bottom: 8px !important;
        margin-top: 0 !important;
        line-height: 1.4 !important;
        font-weight: 600 !important;
        color: {text_color} !important;
    }}
    
    [data-testid="stModal"] h4,
    [data-baseweb="modal"] h4,
    [role="dialog"] h4,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) h4,
    [data-baseweb="modal"]:has([class*="Snowflake"]) h4,
    [data-baseweb="modal"]:has([class*="Other platforms"]) h4,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) h4 {{
        font-size: 14px !important;
        margin-bottom: 6px !important;
        line-height: 1.4 !important;
        color: {text_color} !important;
    }}
    
    [data-testid="stModal"] p,
    [data-baseweb="modal"] p,
    [role="dialog"] p,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) p,
    [data-baseweb="modal"]:has([class*="Snowflake"]) p,
    [data-baseweb="modal"]:has([class*="Other platforms"]) p,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) p {{
        font-size: 14px !important;
        line-height: 1.5 !important;
        margin-bottom: 8px !important;
        margin-top: 4px !important;
        color: {text_color} !important;
    }}
    
    [data-testid="stModal"] ul,
    [data-testid="stModal"] li,
    [data-baseweb="modal"] ul,
    [data-baseweb="modal"] li,
    [role="dialog"] ul,
    [role="dialog"] li,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) ul,
    [data-baseweb="modal"]:has([class*="Snowflake"]) ul,
    [data-baseweb="modal"]:has([class*="Other platforms"]) ul,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) li,
    [data-baseweb="modal"]:has([class*="Snowflake"]) li,
    [data-baseweb="modal"]:has([class*="Other platforms"]) li,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) ul,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) li {{
        font-size: 14px !important;
        line-height: 1.5 !important;
        margin-bottom: 4px !important;
        padding-left: 20px !important;
        color: {text_color} !important;
    }}
    
    /* Standard Modal Columns */
    [data-baseweb="modal"] [class*="column"],
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) [class*="column"],
    [data-baseweb="modal"]:has([class*="Snowflake"]) [class*="column"],
    [data-baseweb="modal"]:has([class*="Other platforms"]) [class*="column"],
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) [class*="column"] {{
        padding: 10px !important;
        margin: 0 !important;
    }}
    
    /* Standard Modal Icons */
    [data-baseweb="modal"] [class*="icon"],
    [data-baseweb="modal"] svg,
    [data-baseweb="modal"] img,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) [class*="icon"],
    [data-baseweb="modal"]:has([class*="Snowflake"]) [class*="icon"],
    [data-baseweb="modal"]:has([class*="Other platforms"]) [class*="icon"],
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) svg,
    [data-baseweb="modal"]:has([class*="Snowflake"]) svg,
    [data-baseweb="modal"]:has([class*="Other platforms"]) svg,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) img,
    [data-baseweb="modal"]:has([class*="Snowflake"]) img,
    [data-baseweb="modal"]:has([class*="Other platforms"]) img,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) [class*="icon"],
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) svg,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) img {{
        width: 32px !important;
        height: 32px !important;
        max-width: 32px !important;
        max-height: 32px !important;
    }}
    
    /* Ensure all modal content is visible */
    [data-baseweb="modal"] *,
    [data-baseweb="modal"]:has([class*="Streamlit Community Cloud"]) *,
    [data-baseweb="modal"]:has([class*="Snowflake"]) *,
    [data-baseweb="modal"]:has([class*="Other platforms"]) *,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) * {{
        visibility: visible !important;
        opacity: 1 !important;
    }}
    
    /* Standard spacing between sections */
    [data-baseweb="modal"] > div > div,
    [data-baseweb="modal"]:has([class*="column"]:nth-of-type(3)) > div > div {{
        margin-bottom: 12px !important;
    }}
    
    @keyframes modalFadeIn {{
        from {{
            opacity: 0;
            transform: scale(0.95) translateY(-20px);
        }}
        to {{
            opacity: 1;
            transform: scale(1) translateY(0);
        }}
    }}
    
    /* Modal backdrop/overlay */
    [data-baseweb="modal"]::before,
    [data-baseweb="modal"] + div,
    [data-testid="stModal"]::before {{
        background-color: rgba(0, 0, 0, 0.5) !important;
        backdrop-filter: blur(4px) !important;
    }}
    
    /* Modal header - Professional styling */
    [data-testid="stModal"] header,
    [data-baseweb="modal"] header,
    [role="dialog"] header,
    [data-testid="stModal"] [class*="header"],
    [data-baseweb="modal"] [class*="header"] {{
        background: linear-gradient(135deg, {primary_blue} 0%, #0a2d6b 100%) !important;
        color: #FFFFFF !important;
        padding: 20px 24px !important;
        border-bottom: 2px solid {accent_gold} !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
        font-weight: 600 !important;
        font-size: 18px !important;
    }}
    
    /* Modal content area */
    [data-testid="stModal"] > div:not(header),
    [data-baseweb="modal"] > div:not(header),
    [role="dialog"] > div:not(header) {{
        padding: 24px !important;
        background-color: {card_bg} !important;
    }}
    
    /* Section headings in modal */
    [data-testid="stModal"] h3,
    [data-baseweb="modal"] h3,
    [data-testid="stModal"] h4,
    [data-baseweb="modal"] h4,
    [data-testid="stModal"] strong,
    [data-baseweb="modal"] strong {{
        color: {text_color} !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        margin-bottom: 12px !important;
        margin-top: 16px !important;
    }}
    
    /* First section heading */
    [data-testid="stModal"] h3:first-of-type,
    [data-baseweb="modal"] h3:first-of-type {{
        margin-top: 0 !important;
    }}
    
    /* Modal content */
    [data-testid="stModal"] *,
    [data-baseweb="modal"] *,
    [role="dialog"] *,
    .modal * {{
        color: {text_color} !important;
    }}
    
    /* Modal Buttons - Theme-Aware Styling */
    [data-testid="stModal"] button,
    [data-baseweb="modal"] button,
    [role="dialog"] button,
    [data-testid="stModal"] .stButton > button,
    [data-baseweb="modal"] .stButton > button,
    [role="dialog"] .stButton > button {{
        background-color: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        padding: 10px 20px !important;
        border-radius: 6px !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
        min-width: 100px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15) !important;
    }}
    
    /* Close button (X) in top-right corner - positioned absolutely */
    [data-testid="stModal"] header button,
    [data-baseweb="modal"] header button,
    [role="dialog"] header button,
    [data-testid="stModal"] header [role="button"],
    [data-baseweb="modal"] header [role="button"],
    [role="dialog"] header [role="button"] {{
        position: absolute !important;
        top: 12px !important;
        right: 12px !important;
        background-color: rgba(255, 255, 255, 0.15) !important;
        color: #FFFFFF !important;
        border: 2px solid rgba(255, 255, 255, 0.4) !important;
        padding: 8px !important;
        border-radius: 50% !important;
        width: 36px !important;
        height: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2) !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        z-index: 1000 !important;
        margin: 0 !important;
    }}
    
    /* Close button hover effect */
    [data-testid="stModal"] header button:hover,
    [data-baseweb="modal"] header button:hover,
    [role="dialog"] header button:hover,
    [data-testid="stModal"] header [role="button"]:hover,
    [data-baseweb="modal"] header [role="button"]:hover,
    [role="dialog"] header [role="button"]:hover {{
        background-color: rgba(255, 255, 255, 0.3) !important;
        border-color: rgba(255, 255, 255, 0.8) !important;
        transform: scale(1.1) rotate(90deg) !important;
        box-shadow: 0 4px 12px rgba(255, 255, 255, 0.3) !important;
    }}
    
    /* Close button icon/X styling */
    [data-testid="stModal"] header button svg,
    [data-baseweb="modal"] header button svg,
    [role="dialog"] header button svg,
    [data-testid="stModal"] header button::before,
    [data-baseweb="modal"] header button::before,
    [role="dialog"] header button::before {{
        color: #FFFFFF !important;
        font-size: 20px !important;
        font-weight: bold !important;
    }}
    
    /* Regular modal buttons (not close button) */
    [data-testid="stModal"] button:not(header button),
    [data-baseweb="modal"] button:not(header button),
    [role="dialog"] button:not(header button),
    [data-testid="stModal"] .stButton > button,
    [data-baseweb="modal"] .stButton > button,
    [role="dialog"] .stButton > button {{
        background-color: {primary_blue} !important;
        color: #FFFFFF !important;
        border: 2px solid {accent_gold} !important;
        padding: 10px 20px !important;
        border-radius: 6px !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        font-family: 'Roboto', 'Noto Sans', 'Source Sans Pro', sans-serif !important;
        min-width: 100px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15) !important;
        position: static !important;
    }}
    
    [data-testid="stModal"] button:not(header button):hover,
    [data-baseweb="modal"] button:not(header button):hover,
    [role="dialog"] button:not(header button):hover,
    [data-testid="stModal"] .stButton > button:hover,
    [data-baseweb="modal"] .stButton > button:hover,
    [role="dialog"] .stButton > button:hover {{
        background-color: {accent_gold} !important;
        color: {primary_blue} !important;
        border-color: {accent_gold} !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(233, 196, 106, 0.4) !important;
    }}
    
    /* Button text in modals */
    [data-testid="stModal"] button *,
    [data-baseweb="modal"] button *,
    [role="dialog"] button *,
    [data-testid="stModal"] .stButton > button *,
    [data-baseweb="modal"] .stButton > button *,
    [role="dialog"] .stButton > button * {{
        color: #FFFFFF !important;
    }}
    
    [data-testid="stModal"] button:hover *,
    [data-baseweb="modal"] button:hover *,
    [role="dialog"] button:hover *,
    [data-testid="stModal"] .stButton > button:hover *,
    [data-baseweb="modal"] .stButton > button:hover *,
    [role="dialog"] .stButton > button:hover * {{
        color: {primary_blue} !important;
    }}
    
    /* Footer text */
    [data-testid="stModal"] footer,
    [data-baseweb="modal"] footer,
    [data-testid="stModal"] [class*="footer"],
    [data-baseweb="modal"] [class*="footer"] {{
        padding: 16px 24px !important;
        border-top: 1px solid {accent_gold}30 !important;
        background-color: {bg_color} !important;
        color: {text_color}80 !important;
        font-size: 12px !important;
        text-align: center !important;
    }}
    
    /* Checkboxes in modal - Professional styling */
    [data-testid="stModal"] input[type="checkbox"],
    [data-baseweb="modal"] input[type="checkbox"],
    [role="dialog"] input[type="checkbox"] {{
        width: 20px !important;
        height: 20px !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 4px !important;
        background-color: {input_bg} !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
    }}
    
    [data-testid="stModal"] input[type="checkbox"]:checked,
    [data-baseweb="modal"] input[type="checkbox"]:checked,
    [role="dialog"] input[type="checkbox"]:checked {{
        background-color: {accent_gold} !important;
        border-color: {accent_gold} !important;
    }}
    
    /* Checkbox labels - Professional styling */
    [data-testid="stModal"] label,
    [data-baseweb="modal"] label,
    [role="dialog"] label {{
        color: {text_color} !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        margin-left: 8px !important;
        cursor: pointer !important;
        display: flex !important;
        align-items: center !important;
        gap: 8px !important;
    }}
    
    /* Checkbox container */
    [data-testid="stModal"] label > div,
    [data-baseweb="modal"] label > div {{
        margin-bottom: 8px !important;
    }}
    
    /* Description text under checkboxes */
    [data-testid="stModal"] p,
    [data-baseweb="modal"] p,
    [role="dialog"] p {{
        color: {text_color}80 !important;
        font-size: 13px !important;
        margin-top: 4px !important;
        margin-bottom: 16px !important;
        line-height: 1.5 !important;
        margin-left: 28px !important;
    }}
    
    /* Dropdown in modal - Professional styling */
    [data-testid="stModal"] select,
    [data-baseweb="modal"] select,
    [role="dialog"] select,
    [data-testid="stModal"] [data-baseweb="select"],
    [data-baseweb="modal"] [data-baseweb="select"] {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        border: 2px solid {accent_gold} !important;
        border-radius: 6px !important;
        padding: 10px 12px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        min-width: 200px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}
    
    [data-testid="stModal"] [data-baseweb="select"]:hover,
    [data-baseweb="modal"] [data-baseweb="select"]:hover {{
        border-color: {primary_blue} !important;
        box-shadow: 0 2px 8px rgba(11, 61, 145, 0.2) !important;
    }}
    
    /* Dropdown label */
    [data-testid="stModal"] label:has(+ [data-baseweb="select"]),
    [data-baseweb="modal"] label:has(+ [data-baseweb="select"]) {{
        display: block !important;
        margin-bottom: 8px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        color: {text_color} !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}
    
    /* Dropdown options - ensure visibility */
    [data-baseweb="modal"] [data-baseweb="select"] [role="listbox"],
    [data-baseweb="modal"] [data-baseweb="select"] [role="option"],
    [data-baseweb="modal"] [data-baseweb="select"] option {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}
    
    /* Ensure all dropdown text is visible */
    [data-baseweb="modal"] [data-baseweb="select"] span,
    [data-baseweb="modal"] [data-baseweb="select"] div,
    [data-baseweb="modal"] [data-baseweb="select"] p {{
        color: {text_color} !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}
    
    /* All text in modal */
    [data-testid="stModal"] p,
    [data-testid="stModal"] span,
    [data-testid="stModal"] div,
    [data-baseweb="modal"] p,
    [data-baseweb="modal"] span,
    [data-baseweb="modal"] div,
    [role="dialog"] p,
    [role="dialog"] span,
    [role="dialog"] div {{
        color: {text_color} !important;
    }}
    
    /* Streamlit menu/settings */
    [data-testid="stHeader"] [data-baseweb="popover"],
    [data-testid="stHeader"] [role="menu"] {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
    }}
    
    [data-testid="stHeader"] [role="menu"] * {{
        color: {text_color} !important;
    }}
    
    /* Menu items */
    [data-testid="stHeader"] [role="menuitem"],
    [data-testid="stHeader"] [role="menuitem"] * {{
        color: {text_color} !important;
    }}
    
    /* Streamlit Dialog/Alert Boxes */
    [data-baseweb="toast"],
    [data-baseweb="toast"] *,
    [role="alert"],
    [role="alert"] *,
    .stAlert,
    .stAlert *,
    [data-testid="stDialog"],
    [data-testid="stDialog"] * {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Confirmation dialogs */
    [data-baseweb="modal"] [role="alertdialog"],
    [data-baseweb="modal"] [role="alertdialog"] *,
    [role="alertdialog"],
    [role="alertdialog"] * {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
    }}
    
    /* Dialog text content */
    [data-baseweb="modal"] p,
    [data-baseweb="modal"] span,
    [data-baseweb="modal"] div,
    [data-baseweb="modal"] label,
    [role="alertdialog"] p,
    [role="alertdialog"] span,
    [role="alertdialog"] div,
    [role="alertdialog"] label {{
        color: {text_color} !important;
    }}
    
    /* Code blocks in dialogs (for @st.cache_data, etc.) */
    [data-baseweb="modal"] code,
    [role="alertdialog"] code,
    [data-baseweb="modal"] pre,
    [role="alertdialog"] pre {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        border: 1px solid {accent_gold} !important;
        padding: 4px 8px !important;
        border-radius: 4px !important;
    }}
    
    /* All text in dialogs - comprehensive */
    [data-baseweb="modal"] *:not(button):not(svg):not(path),
    [role="alertdialog"] *:not(button):not(svg):not(path),
    [role="dialog"] *:not(button):not(svg):not(path) {{
        color: {text_color} !important;
    }}
    
    /* Streamlit system messages */
    [class*="stException"],
    [class*="stException"] *,
    [class*="stError"],
    [class*="stError"] * {{
        color: {text_color} !important;
        background-color: {card_bg} !important;
    }}
    
    /* Toast notifications */
    [data-baseweb="toast"],
    [data-baseweb="toast"] > div {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
        border: 1px solid {accent_gold} !important;
    }}
    
    [data-baseweb="toast"] * {{
        color: {text_color} !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# Light/Dark Mode Toggle - Preserve processing state during theme change
with st.sidebar:
    st.markdown("## Theme")
    
    # Initialize processing flag if not exists
    if 'is_processing' not in st.session_state:
        st.session_state.is_processing = False
    
    dark_mode = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode, key="dark_mode_toggle")
    
    # Track theme change - use minimal rerun that preserves state
    if dark_mode != st.session_state.dark_mode:
        # Store current processing state and other important states
        processing_state = st.session_state.get('is_processing', False)
        current_token = st.session_state.get("ENC_TOKEN", "")
        selected_ticker = st.session_state.get("selected_ticker", "")
        date_selected = st.session_state.get("date_selected", None)
        
        # Update theme
        st.session_state.dark_mode = dark_mode
        
        # Restore important states
        if current_token:
            st.session_state["ENC_TOKEN"] = current_token
        if selected_ticker:
            st.session_state["selected_ticker"] = selected_ticker
        if date_selected:
            st.session_state["date_selected"] = date_selected
        st.session_state.is_processing = processing_state
        
        # Only rerun if not currently processing
        if not processing_state:
            st.rerun()
        else:
            # If processing, just update CSS via JavaScript without rerun
            theme_js = f"""
            <script>
            (function() {{
                const isDark = {str(dark_mode).lower()};
                const bgColor = isDark ? '#1A1A1A' : '#F2F2F2';
                const textColor = isDark ? '#FFFFFF' : '#1A1A1A';
                const cardBg = isDark ? '#2A2A2A' : '#FFFFFF';
                const inputBg = isDark ? '#3A3A3A' : '#FFFFFF';
                const sidebarBg = isDark ? '#2A2A2A' : '#FFFFFF';
                
                // Inject dynamic theme CSS
                let themeStyle = document.getElementById('dynamic-theme-style');
                if (!themeStyle) {{
                    themeStyle = document.createElement('style');
                    themeStyle.id = 'dynamic-theme-style';
                    document.head.appendChild(themeStyle);
                }}
                themeStyle.textContent = `
                    .stApp {{ background-color: ${{bgColor}} !important; }}
                    .main .block-container {{ background-color: ${{bgColor}} !important; color: ${{textColor}} !important; }}
                    section[data-testid="stAppViewContainer"] {{ background-color: ${{bgColor}} !important; }}
                    div[data-testid="stAppViewContainer"] {{ background-color: ${{bgColor}} !important; }}
                    [data-testid="stSidebar"] {{ background-color: ${{sidebarBg}} !important; }}
                    [data-testid="stSidebar"] * {{ color: ${{textColor}} !important; }}
                    .main * {{ color: ${{textColor}} !important; }}
                `;
            }})();
            </script>
            """
            st.markdown(theme_js, unsafe_allow_html=True)
    
    theme = "dark" if dark_mode else "light"
    load_css(theme)

# Government-style header
st.markdown(f"""
    <div class="header-container">
        <h1 class="main-title">Data Processing Portal</h1>
        <p class="subtitle">NSE Stock Analysis – Government Standard Interface</p>
  </div>
""", unsafe_allow_html=True)

# ENC_TOKEN input from frontend (with .env fallback for backward compatibility)
st.markdown('<div class="section-heading">Authentication</div>', unsafe_allow_html=True)

# Create two columns for token input and save button
col1, col2 = st.columns([4, 1])

with col1:
    # Get current token value, prioritizing the one from Use button
    current_token = st.session_state.get("ENC_TOKEN", "")
    if st.session_state.get("use_token_value"):
        current_token = st.session_state.use_token_value
        # Clear after using
        st.session_state.use_token_value = None
    
    token_input = st.text_input("Enter ENC_TOKEN", type="password", help="Enter your Zerodha ENC_TOKEN to access market data", key="token_input", value=current_token)
    
    # Show use notification if needed (notification already shown in button click handler)
    if st.session_state.show_use_notification:
        st.session_state.show_use_notification = False

with col2:
    st.markdown("<br>", unsafe_allow_html=True)  # Spacing
    save_button = st.button("💾 Save", use_container_width=True, key="save_token_btn")

# Handle token input and saving
if save_button and token_input:
    if save_token(token_input):
        st.session_state["ENC_TOKEN"] = token_input
        os.environ["ENC_TOKEN"] = token_input
        st.session_state.show_save_notification = True
        # Show notification via JavaScript (no rerun needed)
        save_notification_js = """
        <script>
        setTimeout(function() {
            const notification = document.createElement('div');
            notification.style.cssText = 'position:fixed;top:20px;right:20px;background:#4CAF50;color:white;padding:15px 20px;border-radius:8px;z-index:9999;box-shadow:0 4px 6px rgba(0,0,0,0.3);font-weight:bold;';
            notification.innerHTML = '✓ Token saved successfully to history!';
            document.body.appendChild(notification);
            setTimeout(function() { notification.style.opacity = '0'; notification.style.transition = 'opacity 0.5s'; }, 2500);
            setTimeout(function() { notification.remove(); }, 3000);
        }, 100);
        </script>
        """
        st.markdown(save_notification_js, unsafe_allow_html=True)
    else:
        st.error("❌ Failed to save token")

# Clear save notification flag if needed
if st.session_state.show_save_notification:
    st.session_state.show_save_notification = False

if token_input and not save_button:
    # Auto-use token if entered but not saved yet
    st.session_state["ENC_TOKEN"] = token_input
    os.environ["ENC_TOKEN"] = token_input

# Try to load from saved tokens or environment
if "ENC_TOKEN" not in st.session_state or not st.session_state.get("ENC_TOKEN"):
    # Try latest saved token first
    latest_token = get_latest_token()
    if latest_token:
        st.session_state["ENC_TOKEN"] = latest_token
        os.environ["ENC_TOKEN"] = latest_token
        st.info("ℹ Using most recently saved token")
    else:
        # Try environment variable
        env_token = os.getenv("ENC_TOKEN")
        if env_token:
            st.session_state["ENC_TOKEN"] = env_token
            st.info("ℹ Using token from environment variables")
        else:
            st.warning("⚠ Please enter your ENC_TOKEN to continue.")

# Token History Section
st.markdown("---")
with st.expander("📜 Token History & Management", expanded=False):
    tokens = get_token_list()
    
    if tokens:
        st.markdown('<div class="section-heading" style="font-size: 20px; margin-top: 0;">Saved Tokens</div>', unsafe_allow_html=True)
        
        for idx, token_data in enumerate(tokens):
            token_val = token_data.get('token', '')
            label = token_data.get('label', f'Token {idx + 1}')
            created = token_data.get('created', 'Unknown')
            last_used = token_data.get('last_used', 'Unknown')
            use_count = token_data.get('use_count', 0)
            
            # Format dates
            try:
                from datetime import datetime
                created_dt = datetime.fromisoformat(created)
                created_str = created_dt.strftime("%Y-%m-%d %H:%M")
                last_used_dt = datetime.fromisoformat(last_used)
                last_used_str = last_used_dt.strftime("%Y-%m-%d %H:%M")
            except:
                created_str = created
                last_used_str = last_used
            
            # Create card for each token
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
                
                with col1:
                    st.markdown(f"**{label}**")
                    st.markdown(f"<small>Created: {created_str}</small>", unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"<small>Last Used: {last_used_str}</small>", unsafe_allow_html=True)
                    st.markdown(f"<small>Used: {use_count} times</small>", unsafe_allow_html=True)
                
                with col3:
                    if st.button("🔑 Use", key=f"use_{idx}", use_container_width=True):
                        st.session_state["ENC_TOKEN"] = token_val
                        os.environ["ENC_TOKEN"] = token_val
                        save_token(token_val)  # Update last used
                        st.session_state.use_token_value = token_val
                        st.session_state.show_use_notification = True
                        # Show notification via JavaScript (no rerun needed)
                        notification_js = """
                        <script>
                        setTimeout(function() {
                            const notification = document.createElement('div');
                            notification.style.cssText = 'position:fixed;top:20px;right:20px;background:#4CAF50;color:white;padding:15px 20px;border-radius:8px;z-index:9999;box-shadow:0 4px 6px rgba(0,0,0,0.3);font-weight:bold;';
                            notification.innerHTML = '✓ Token activated! Loading into input field...';
                            document.body.appendChild(notification);
                            setTimeout(function() { notification.style.opacity = '0'; notification.style.transition = 'opacity 0.5s'; }, 2000);
                            setTimeout(function() { notification.remove(); }, 2500);
                        }, 100);
                        </script>
                        """
                        st.markdown(notification_js, unsafe_allow_html=True)
                        # Minimal rerun to update input field - preserve processing state
                        processing_flag = st.session_state.get('is_processing', False)
                        st.session_state.is_processing = processing_flag
                        st.rerun()
                
                with col4:
                    if st.button("🗑️ Delete", key=f"delete_{idx}", use_container_width=True):
                        if delete_token(token_val):
                            st.success("✓ Token deleted!")
                            st.rerun()
                        else:
                            st.error("❌ Failed to delete token")
                
                st.markdown("---")
        else:
            st.info("📝 No saved tokens yet. Enter a token and click 'Save' to add it to history.")

st.markdown("---")

#st.sidebar.slider('x',0,10)

#Define key-value pairs
ticker_options = {
    "256265": "NIFTY 50",
    "779521": "SBIN",
    "424961": "ITC",
    "2815745":"MARUTI",
    "260105":"NIFTY BANK",
    "492033":"KOTAKBANK",
    "897537":"TITAN",
    "177665":"CIPLA",
    "633601":"ONGC",
    "969473":"WIPRO",
    "3001089":"JSWSTEEL",
    "2977281":"NTPC",
    "408065":"INFY",
    "136296196":"MOSCHIP",
    "3536897":"LTFOODS",
    "2763265":"CNBK",
    "3861249":"ADANIPORTS",
    "2865921":"INDIGO",
    "3039233": "GRANULES",
    "5215745":"COALINDIA",
    "3834113":"POWERGRID",
    "134657":"BPCL",
    "519937":"M&M",
    "884737":"TATAMOTORS",
    "2714625":"BHARTIARTL",
    "1510401":"AXISBANK",
    "265":"SENSEX",
}

# Create a dropdown (show values but internally use keys)
selected_ticker_value = st.sidebar.selectbox(
    "Select an option",
    ticker_options.values(),  # Display values
    key="ticker_select"
)

# Get the corresponding key
selected_ticker_key = next(key for key, value in ticker_options.items() if value == selected_ticker_value)

# Display the key and value
#st.write("Selected Value:", selected_ticker_value)
#st.write("Associated Key:", selected_ticker_key)

#Define key-value pairs
timeframe_options = {
    "60minute": "60m",
    "day": "1D",
    "day": "1W",
    "day":"1M",
    "5minute":"5m",
    "15minute":"15m",
    "30minute":"30m"
}

# Create a dropdown (show values but internally use keys)
# selected_tf_value = st.sidebar.selectbox(
#     "Select an option",
#     timeframe_options.values()  # Display values
# )

# Get the corresponding key
#selected_tf_key = next(key for key, value in timeframe_options.items() if value == selected_tf_value)

# Display the key and value
#st.write("Selected TF Value:", selected_tf_value)
#st.write("Associated TF Key:", selected_tf_key)

# Current date and time as default
current_datetime = datetime.now().replace(hour=9, minute=15, second=0, microsecond=0)

date_selected = st.sidebar.date_input("Enter Stock date", current_datetime, key="date_input")

st.markdown(f'<p style="color: var(--text-color); font-size: 16px;">Your date is: <strong>{date_selected}</strong></p>', unsafe_allow_html=True)

# Toggle for showing normal table rows or only previous 3 rows
st.sidebar.markdown("---")
st.sidebar.markdown("### Table Display")
show_normal_rows = st.sidebar.toggle(
    "Show Normal Table Rows",
    value=st.session_state.get("show_normal_rows", True),
    key="show_normal_rows_toggle",
    help="Enable: Show all rows. Disable: Show only previous 3 rows + average (faster processing)"
)
st.session_state.show_normal_rows = show_normal_rows

# Global toggle for showing normal rows or only average
st.sidebar.markdown("### Display Mode")
show_table_rows = st.sidebar.toggle(
    "Show Table Rows",
    value=st.session_state.get("show_table_rows", True),
    key="show_table_rows_toggle",
    help="Enable: Show all rows + average. Disable: Show only average row"
)
st.session_state.show_table_rows = show_table_rows

# Toggle to include/exclude the Average row when showing table rows
show_average_row = st.sidebar.toggle(
    "Show Average Row",
    value=st.session_state.get("show_average_row", True),
    key="show_average_row_toggle",
    help="Enable: Append 'Average' row at the bottom of the Hourly table. Disable: Do not append the average row."
)
st.session_state.show_average_row = show_average_row

# Checkboxes for Analysis Sections
st.sidebar.markdown("### Analysis Sections")
show_hourly = st.sidebar.checkbox(
    "Hourly Analysis",
    value=st.session_state.get("show_hourly", True),
    key="show_hourly_checkbox",
    help="Enable/disable Hourly Analysis table display and calculation"
)
st.session_state.show_hourly = show_hourly

show_daily = st.sidebar.checkbox(
    "Daily Analysis",
    value=st.session_state.get("show_daily", True),
    key="show_daily_checkbox",
    help="Enable/disable Daily Analysis table display and calculation"
)
st.session_state.show_daily = show_daily

show_weekly = st.sidebar.checkbox(
    "Weekly Analysis",
    value=st.session_state.get("show_weekly", True),
    key="show_weekly_checkbox",
    help="Enable/disable Weekly Analysis table display and calculation"
)
st.session_state.show_weekly = show_weekly

show_monthly = st.sidebar.checkbox(
    "Monthly Analysis",
    value=st.session_state.get("show_monthly", True),
    key="show_monthly_checkbox",
    help="Enable/disable Monthly Analysis table display and calculation"
)
st.session_state.show_monthly = show_monthly

show_summary = st.sidebar.checkbox(
    "Summary",
    value=st.session_state.get("show_summary", False),
    key="show_summary_checkbox",
    help="Enable/disable Summary Averages table display"
)
st.session_state.show_summary = show_summary

# Column Visibility Section
st.sidebar.markdown("### Column Visibility")
show_all_columns = st.sidebar.toggle(
    "Show All Columns",
    value=st.session_state.get("show_all_columns", True),
    key="show_all_columns_toggle",
    help="Enable: Show all columns. Disable: Show only date_stamp, error_value, Uptrend, Downtrend"
)
st.session_state.show_all_columns = show_all_columns

show_high_low_columns = st.sidebar.toggle(
    "Show High 1-3 & Low 1-3 Columns",
    value=st.session_state.get("show_high_low_columns", True),
    key="show_high_low_columns_toggle",
    help="Enable/disable High 1, High 2, High 3, Low 1, Low 2, Low 3 columns in all analysis tables"
)
st.session_state.show_high_low_columns = show_high_low_columns

# Toggle for new time slot feature
use_new_time_slot = st.sidebar.toggle(
    "Use New Time Slot Feature",
    value=st.session_state.get("use_new_time_slot", False),
    key="use_new_time_slot_toggle",
    help="Enable new time slot feature with 09:15, 12:15, 15:15 options"
)
st.session_state.use_new_time_slot = use_new_time_slot

# Define options for the radio buttons
options = ["09:15", "10:15", "11:15", "12:15", "13:15", "14:15","15:15"]

# Add a radio button group - show old or new based on toggle
if use_new_time_slot:
    # New time slot options
    new_options = ["09:15", "12:15", "15:15"]
    selected_time_slot = st.sidebar.radio("Choose hourly time slot (New):", new_options, key="time_slot_radio_new")
else:
    # Original time slot options
    selected_time_slot = st.sidebar.radio("Choose hourly time slot:", options, key="time_slot_radio")

#st.write(date_selected.strftime("%Y-%m-%d") + " " +time_slot)

# This is to get actual numbers (Eg: 123.456789 instead of -1.2345678e+02)
np.set_printoptions(suppress=True)
# In[2]:
def get_zerodha_data(sdt,edt,token,timeframe):
    #sdt = datetime(2016,2,2)
    #edt = datetime(2016,6,30)
    
    #timeframe = "60minute"
    #timeframe = "day"
    
    # Get token from session state (frontend) or environment (backward compatibility)
    enctoken = st.session_state.get("ENC_TOKEN") or os.getenv("ENC_TOKEN")
    if not enctoken:
        st.error("ENC_TOKEN is required. Please enter it in the authentication section.")
        st.stop()
    
    header={
        "Authorization" : f"enctoken {enctoken}"
    }
    
    url = f"https://kite.zerodha.com/oms/instruments/historical/{token}/{timeframe}"
    
    param = {
        "oi" : 1,
        "from" : sdt,
        "to" : edt
    }
    session = requests.session()
    #print(param,"param")
    try:
        response = session.get(url, params=param, headers=header)
        
        # Check HTTP status code
        if response.status_code == 401 or response.status_code == 403:
            # These are authentication errors
            st.error("⚠️ **Token has been expired or is invalid. Please update your ENC_TOKEN in the Authentication section.**")
            st.stop()
        elif response.status_code != 200:
            # Other HTTP errors
            st.error(f"⚠️ **API returned status code {response.status_code}. Please try again later.**")
            st.stop()
        
        response_json = response.json()
        
        # Check if response contains error message - only treat as token error if it's auth-related
        if "error" in response_json:
            error_msg = response_json.get("error", "")
            error_lower = error_msg.lower()
            # Only treat as token error if the error message indicates authentication issues
            if any(keyword in error_lower for keyword in ["token", "unauthorized", "forbidden", "authentication", "expired", "invalid"]):
                st.error("⚠️ **Token has been expired or is invalid. Please update your ENC_TOKEN in the Authentication section.**")
                st.stop()
            else:
                # Other API errors (rate limit, invalid request, etc.)
                st.warning(f"⚠️ **API Error: {error_msg}**")
                # Return empty DataFrame instead of stopping
                return pd.DataFrame(columns=['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 'OI'])
        
        # Check if response has data structure
        if response_json.get("data") is None:
            # No data might mean no data available for date range, not necessarily token issue
            st.warning("⚠️ **No data available for the selected date range. This might be normal for weekends/holidays.**")
            return pd.DataFrame(columns=['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 'OI'])
        
        # Check if candles data exists
        if "candles" not in response_json.get("data", {}):
            # Missing candles might mean no data, not necessarily token issue
            st.warning("⚠️ **No candle data available for the selected date range.**")
            return pd.DataFrame(columns=['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 'OI'])
        
        data = response_json["data"]["candles"]
        
        if not data or len(data) == 0:
            # Empty data is normal for weekends/holidays/future dates, not a token issue
            return pd.DataFrame(columns=['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 'OI'])
        
        df = pd.DataFrame(data)
        #print(df)
        df.columns = ['Datetime', 'Open', 'High','Low', 'Close', 'Volume', 'OI']

        # Convert to datetime
        df['Datetime'] = pd.to_datetime(df['Datetime'])
        
        return df
    except requests.exceptions.RequestException as e:
        # Network or request errors
        st.error(f"⚠️ **Network error: {str(e)}. Please check your internet connection.**")
        st.stop()
    except (KeyError, TypeError) as e:
        # Response structure issues - might be API change, not necessarily token
        st.warning(f"⚠️ **Unexpected API response format. Error: {str(e)}. Please try again or check if the API structure has changed.**")
        return pd.DataFrame(columns=['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 'OI'])
    except Exception as e:
        # Any other unexpected errors - log but don't assume token issue
        st.warning(f"⚠️ **Unexpected error: {str(e)}. Please try again.**")
        return pd.DataFrame(columns=['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 'OI'])

# In[3]:
start_time = time.strftime('%X %x %Z')
print("START Time ", start_time)

# In[4]:
def construct_df_fold_price(df, fold_num):
  # Input data df has 91 rows & fold_num in the range of 1 to 9
  df_fold = df.copy()
  # Dropping the 1st row 
  df_fold_shape_0 = df_fold.shape[0]
  data_price_np_arr = df_fold.drop([0],axis=0).values.flatten()
  df_fold['data_price'] = np.append(data_price_np_arr, [np.nan])
  if fold_num == 1:
    df_fold['price'] = df_fold['data_price'].shift(-8)
    df_fold['diff'] = df_fold['price'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan) 
  elif fold_num == 2:
    df_fold['price'] = df_fold['data_price'].shift(-7)
    df_fold['price'].iloc[df_fold_shape_0 - 8] = np.nan
    df_fold['diff'] = df_fold['price'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan)
    # Making the last difference element at index 82 as np.nan as it is not necessary
    df_fold['diff'][82] = np.nan
  elif fold_num in range(3,10):
    num_shifts = 9 - fold_num
    df_fold['price'] = df_fold['data_price'].shift(-num_shifts)
    nan_count = 8 - num_shifts 
    nan_list = [np.nan for i in range(nan_count)]
    nan_index = [82+i for i in range(nan_count)]
    df_fold['price'].iloc[nan_index] = nan_list
    df_fold['diff'] = df_fold['price'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan)
  else:
    print("Enter valid fold number within the range of 1 to 9")
  return df_fold

# In[5]:
def construct_df_fold_diff(df, fold_num):
  # Input data df has 90 rows & fold_num in the range of 1 to 9
  df_fold = df.copy()
  df_fold_shape_0 = df_fold.shape[0]
  df_fold['data_diff'] = df_fold['data'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan)
  data_diff_np_arr = df_fold['data_diff'].drop([0],axis=0).values.flatten()
  df_fold['data_diff'] = np.append(data_diff_np_arr, [np.nan])
  if fold_num == 1:
    df_fold['price_diff'] = df_fold['data_diff'].shift(-8)
    df_fold['diff'] = df_fold['price_diff'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan) 
  elif fold_num == 2:
    df_fold['price_diff'] = df_fold['data_diff'].shift(-7)
    df_fold['price_diff'].iloc[df_fold_shape_0 - 8] = np.nan
    df_fold['diff'] = df_fold['price_diff'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan)
    # Making the last difference element at index 82 as np.nan as it is not necessary
    df_fold['diff'][82] = np.nan
  elif fold_num in range(3,10):
    num_shifts = 9 - fold_num
    df_fold['price_diff'] = df_fold['data_diff'].shift(-num_shifts)
    nan_count = 8 - num_shifts 
    nan_list = [np.nan for i in range(nan_count)]
    nan_index = [82+i for i in range(nan_count)]
    df_fold['price_diff'].iloc[nan_index] = nan_list
    df_fold['diff'] = df_fold['price_diff'].rolling(window=2).apply(lambda x: float(np.diff(x)[0]) if len(x) == 2 and not pd.isna(x).any() else np.nan)
  else:
    print("Enter valid fold number within the range of 1 to 9")
  return df_fold

# In[6]:
# Step 1 - Converting 81 values into np array
def step_1_func(df):
  step_1_op = np.array(df['diff'][~df['diff'].isna()])
  return step_1_op

# In[7]:
def step_2_func(step_1_op):
  step_2_op = step_1_op.reshape(9, 3, 3) 
  return step_2_op

# In[8]:
def step_2_cal_1(step_2_op):
  # Step 2 - Calculation 1 
  calculation_1_op = np.array([np.mean(mat) for mat in step_2_op]).reshape(3,3)
  return calculation_1_op

# In[9]:
def step_2_cal_2(step_2_op):
  # Step 2 - Calculation 2 
  # Calculation 2 
  calculation_2_op = np.mean(step_2_op, axis=0)
  return calculation_2_op 

# In[10]:
def step_3_func_cal(step_2_op, calculation_1_op):
  step_3_op_lst = []
  calculation_1_op_flatten = calculation_1_op.flatten()
  for i in range(step_2_op.shape[0]):
    for j in range(len(calculation_1_op_flatten)):
      if i == j:
        step_3_op = ((calculation_1_op_flatten[j] - step_2_op[i])/step_2_op[i]) * 100
        step_3_op_lst.append(step_3_op)
  step_3_op_lst = np.array(step_3_op_lst)
  return step_3_op_lst

# In[11]:
def step_4_func_cal(step_2_op, calculation_1_op):
  step_4_op_lst = []
  calculation_1_op_flatten = calculation_1_op.flatten()
  for i in range(step_2_op.shape[0]):
    for j in range(len(calculation_1_op_flatten)):
      if i == j:
        step_4_op = (calculation_1_op_flatten[j] - step_2_op[i])
        step_4_op_lst.append(step_4_op)
  step_4_op_lst = np.array(step_4_op_lst)
  return step_4_op_lst

# In[12]:
###Step 6(1)
def step_6_calculation(step_4_calc_op):
  step_6_calc_matrix = []
  for i in range(step_4_calc_op.shape[0]):
    emp_mat = []
    zero_mat = np.zeros([3,3])
    for j in range(0, step_4_calc_op.shape[0]):
      calc = step_4_calc_op[i] * step_4_calc_op[j]    
      emp_mat.append(calc)
    emp_mat = np.array(emp_mat)
    emp_mat[i] = zero_mat
    step_6_calc_matrix.append(emp_mat)
  step_6_calc_matrix = np.array(step_6_calc_matrix)
  step_6_calculatns_swap = step_6_calc_matrix.copy()
  step_6_calculatns_swap[6] = step_6_calc_matrix[8]
  step_6_calculatns_swap[8] = step_6_calc_matrix[6]
  return step_6_calculatns_swap

# In[13]:
###Step 6 (Sum)
def step_6_calc_sum(step_6_calc_op, calculation_5_op):
  calculation_5_op_flat = calculation_5_op.flatten()
  sum_list_outer = []
  for i in range(step_6_calc_op.shape[0]):
    sum_list_1 = []
    for j in range(step_6_calc_op[i].shape[0]):
      sum_list_1.append(np.sum(step_6_calc_op[i][j]))
      if sum_list_1[j] == 0:
        sum_list_1[j] = calculation_5_op_flat[j]
    sum_list_1 = np.array(sum_list_1).reshape(3,3)
    sum_list_outer.append(sum_list_1)
  sum_list_outer_array = np.array(sum_list_outer)
  return sum_list_outer_array

# In[14]:
# Function to swap the 7th & 9th matrices
def step_7_swapping(step_6_calc_sum_op):
  step_6_calculatns_sum_new = step_6_calc_sum_op.copy()
  step_6_calculatns_sum_new[6] = step_6_calc_sum_op[8]
  step_6_calculatns_sum_new[8] = step_6_calc_sum_op[6]
  return step_6_calculatns_sum_new

# In[15]:
# Step 8 (1) (a)
def step_8_1_a(calculation_5_op, step_6_calc_sum_swap):
  calculation_5_op_flat = calculation_5_op.flatten()
  lst_1 = []
  for i in range(calculation_5_op_flat.size):
    lst_0 = []
    step_6_calc_sum_swap_flat = step_6_calc_sum_swap[i].flatten()
    for j in range(step_6_calc_sum_swap_flat.size):
      lst_0.append(step_6_calc_sum_swap_flat[j]/np.sqrt(calculation_5_op_flat[i] * calculation_5_op_flat[j]))
    lst_0 = np.array(lst_0).reshape(3,3)
    lst_1.append(lst_0)
  step_8_1_a_op = np.array(lst_1)
  return step_8_1_a_op

# In[16]:
# Step 8 (b)
def step_8_b(step_8_1_a_op):
  step_8_1_a_op_h_1 = np.hstack((step_8_1_a_op[0], step_8_1_a_op[1], step_8_1_a_op[2]))
  step_8_1_a_op_h_2 = np.hstack((step_8_1_a_op[3], step_8_1_a_op[4], step_8_1_a_op[5])) 
  step_8_1_a_op_h_3 = np.hstack((step_8_1_a_op[6], step_8_1_a_op[7], step_8_1_a_op[8])) 
  step_8_1_b_op_v = np.vstack((step_8_1_a_op_h_1, step_8_1_a_op_h_2, step_8_1_a_op_h_3))
  return step_8_1_b_op_v

# In[17]:
# Step 8 (1)
def calculation_8_1(step_8_1_b_op_v):
  kernel = np.ones((3,3)) / 9.
  calc_8_1_op = convolve2d(step_8_1_b_op_v, kernel, mode='valid')
  calc_8_1_op_final = calc_8_1_op[:3,:3]
  return calc_8_1_op_final

# In[18]:
###Step 8(2)
def step_8_2_a(step_8_1_a_op):
  step_8_2_a_op = step_8_1_a_op.copy()
  step_8_2_a_op[0] = step_8_1_a_op[1]
  step_8_2_a_op[1] = step_8_1_a_op[2]
  step_8_2_a_op[2] = step_8_1_a_op[3]
  step_8_2_a_op[3] = step_8_1_a_op[4]
  step_8_2_a_op[4] = step_8_1_a_op[5]
  step_8_2_a_op[6] = step_8_1_a_op[7]
  step_8_2_a_op[7] = step_8_1_a_op[8]
  step_8_2_a_op[8] = step_8_1_a_op[0]
  return step_8_2_a_op

# In[19]:

def calculation_8_2(step_8_2_a_op_v):
  kernel = np.ones((3,3)) / 9.
  calc_8_2_op = convolve2d(step_8_2_a_op_v, kernel, mode='valid')
  calc_8_2_op_final = calc_8_2_op[:3,:3]
  return calc_8_2_op_final

# In[20]:
###Step 8(3)
def step_8_3_a(step_8_1_a_op):
  step_8_3_a_op = step_8_1_a_op.copy()
  step_8_3_a_op[0] = step_8_1_a_op[2]
  step_8_3_a_op[1] = step_8_1_a_op[3]
  step_8_3_a_op[2] = step_8_1_a_op[4]
  step_8_3_a_op[3] = step_8_1_a_op[5]
  step_8_3_a_op[4] = step_8_1_a_op[5]
  step_8_3_a_op[5] = step_8_1_a_op[7]
  step_8_3_a_op[6] = step_8_1_a_op[8]
  step_8_3_a_op[7] = step_8_1_a_op[0]
  step_8_3_a_op[8] = step_8_1_a_op[1]
  return step_8_3_a_op


# In[21]:
###Step 8(4)
def step_8_4_a(step_8_1_a_op):
  step_8_4_a_op = step_8_1_a_op.copy()
  step_8_4_a_op[0] = step_8_1_a_op[3]
  step_8_4_a_op[1] = step_8_1_a_op[4]
  step_8_4_a_op[2] = step_8_1_a_op[5]
  step_8_4_a_op[3] = step_8_1_a_op[5]
  step_8_4_a_op[4] = step_8_1_a_op[7]
  step_8_4_a_op[5] = step_8_1_a_op[8]
  step_8_4_a_op[6] = step_8_1_a_op[0]
  step_8_4_a_op[7] = step_8_1_a_op[1]
  step_8_4_a_op[8] = step_8_1_a_op[2]
  return step_8_4_a_op


# In[22]:
###Step 8(5)
def step_8_5_a(step_8_1_a_op):
  step_8_5_a_op = step_8_1_a_op.copy()
  step_8_5_a_op[0] = step_8_1_a_op[4]
  step_8_5_a_op[1] = step_8_1_a_op[5]
  step_8_5_a_op[2] = step_8_1_a_op[5]
  step_8_5_a_op[3] = step_8_1_a_op[7]
  step_8_5_a_op[4] = step_8_1_a_op[8]
  step_8_5_a_op[5] = step_8_1_a_op[0]
  step_8_5_a_op[6] = step_8_1_a_op[1]
  step_8_5_a_op[7] = step_8_1_a_op[2]
  step_8_5_a_op[8] = step_8_1_a_op[3]
  return step_8_5_a_op

# In[23]:
###Step 8(6)
def step_8_6_a(step_8_1_a_op):
  step_8_6_a_op = step_8_1_a_op.copy()
  step_8_6_a_op[0] = step_8_1_a_op[5]
  step_8_6_a_op[1] = step_8_1_a_op[4]
  step_8_6_a_op[2] = step_8_1_a_op[3]
  step_8_6_a_op[3] = step_8_1_a_op[2]
  step_8_6_a_op[4] = step_8_1_a_op[1]
  step_8_6_a_op[5] = step_8_1_a_op[0]
  step_8_6_a_op[6] = step_8_1_a_op[2]
  step_8_6_a_op[7] = step_8_1_a_op[3]
  step_8_6_a_op[8] = step_8_1_a_op[4]
  return step_8_6_a_op

# In[24]:
###Step 8(7)
def step_8_7_a(step_8_1_a_op):
  step_8_7_a_op = step_8_1_a_op.copy()
  step_8_7_a_op[0] = step_8_1_a_op[6]
  step_8_7_a_op[1] = step_8_1_a_op[5]
  step_8_7_a_op[2] = step_8_1_a_op[4]
  step_8_7_a_op[3] = step_8_1_a_op[3]
  step_8_7_a_op[4] = step_8_1_a_op[2]
  step_8_7_a_op[5] = step_8_1_a_op[1]
  step_8_7_a_op[6] = step_8_1_a_op[3]
  step_8_7_a_op[7] = step_8_1_a_op[4]
  step_8_7_a_op[8] = step_8_1_a_op[5]
  return step_8_7_a_op

# In[25]:
###Step 8(8)
def step_8_8_a(step_8_1_a_op):
  step_8_8_a_op = step_8_1_a_op.copy()
  step_8_8_a_op[0] = step_8_1_a_op[7]
  step_8_8_a_op[1] = step_8_1_a_op[6]
  step_8_8_a_op[2] = step_8_1_a_op[5]
  step_8_8_a_op[3] = step_8_1_a_op[4]
  step_8_8_a_op[4] = step_8_1_a_op[3]
  step_8_8_a_op[5] = step_8_1_a_op[2]
  step_8_8_a_op[6] = step_8_1_a_op[4]
  step_8_8_a_op[7] = step_8_1_a_op[5]
  step_8_8_a_op[8] = step_8_1_a_op[6]
  return step_8_8_a_op

# In[26]:
###Step 8(9)
def step_8_9_a(step_8_1_a_op):
  step_8_9_a_op = step_8_1_a_op.copy()
  step_8_9_a_op[0] = step_8_1_a_op[8]
  step_8_9_a_op[1] = step_8_1_a_op[7]
  step_8_9_a_op[2] = step_8_1_a_op[6]
  step_8_9_a_op[3] = step_8_1_a_op[5]
  step_8_9_a_op[4] = step_8_1_a_op[4]
  step_8_9_a_op[5] = step_8_1_a_op[3]
  step_8_9_a_op[6] = step_8_1_a_op[5]
  step_8_9_a_op[7] = step_8_1_a_op[6]
  step_8_9_a_op[8] = step_8_1_a_op[7]
  return step_8_9_a_op

# In[27]:
###Step 10(1)
def step_10_1_a(calculation_5_a_op, calc_9_final_op):
  step_10_1_a_op = []
  for i in range(calculation_5_a_op.shape[0]):
    for j in range(calculation_5_a_op.shape[1]):
      step_10_1_a_op.append((calculation_5_a_op[i][j]/calculation_5_a_op)*calc_9_final_op[i][j])
  step_10_1_a_op = np.array(step_10_1_a_op)
  return step_10_1_a_op


# In[28]:


def step_12_1(step_10_all_ops, calculation_1_op):
  step_12_1_op = []
  for step_10_i_op in step_10_all_ops:
    step_10_i_op_reshaped = step_8_b(step_10_i_op)
    calculatn_12_1_a = calculation_8_1(step_10_i_op_reshaped)
    calculation_12_1_a_final = calculatn_12_1_a * calculation_1_op
    step_12_1_op.append(calculation_12_1_a_final)
  step_12_1_op = np.array(step_12_1_op)
  return step_12_1_op


# In[29]:


def step_14_func(step_2_op, calc_9_final_op, calc_13_final_op):
  step_2_op_flat = np.array([matrix.flatten() for matrix in step_2_op])
  step_2_op_flat_reshape = []
  for i in range(step_2_op_flat.shape[0]):
    step_2_op_flat_reshape.append(step_2_op_flat[i][i])
  step_2_op_flat_reshape = np.array(step_2_op_flat_reshape).reshape(3,3)
  step_14_op = ((-1 * calc_9_final_op) * step_2_op_flat_reshape) + calc_13_final_op
  return step_14_op


# In[30]:


# 20 - first function
# i stands for the index of flattened calculation_2_op - calculation_2_op_flat
def step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, i):
  calculation_2_op_flat = calculation_2_op.flatten()
  calculation_2_op_i = calculation_2_op_flat[i]
  step_20_first_op = ((-1 * calc_9_final_op) * calculation_2_op_i) + calc_13_final_op 
  return step_20_first_op


# In[31]:

# 20 - second function
def step_20_second(step_20_first_op, y_factor, x_factor):
  step_20_second_op = (y_factor - step_20_first_op)/x_factor
  return step_20_second_op

# In[32]:

###STEP 20 - Calculation
def step_20_calculation(step_20_second_op_i):
  avg = np.mean(step_20_second_op_i)
  return avg

# In[33]:

def step_21(step_20_calc_op_lst, step_18_op_lst, int_open):
  step_21_op = (int_open - step_20_calc_op_lst) + step_18_op_lst
  return step_21_op

# In[34]:

def calc_30_map_ranks(step_9_op, rank_calculation_5):
  rank_calculation_5_flat = rank_calculation_5.flatten()
  step_13_op_flat = step_9_op.flatten()
  calc_13_op_sorted = np.sort(step_13_op_flat)[::-1][:9]
  calc_13_final_op = calc_13_op_sorted[rank_calculation_5_flat - 1].reshape(3,3)



  return calc_13_final_op

# In[35]:

def step_in_funct(step_14ans,step_4ans,calculation_5_op_step_in):
    li=[]
    temp_val_1=step_14ans[1][0]
    temp_val_2=step_4ans[1][1]

    temp_val=temp_val_1*temp_val_2
    step_14ans=step_14ans.flatten()
    for i in step_14ans:
        li.append(i*step_4ans)
    np_li=np.array(li)
    np_li[0][1][1]=temp_val
    np_sq=np.square(np_li)
    sum_val=np.sum(np_sq)


    return sum_val/calculation_5_op_step_in

# In[36]:

def function_first_22_steps(df):
  # Step 1 - Converting 81 values into np array
  step_1_op = step_1_func(df)

  # Step 2 - Reshaping the 81 values into multidimensional matrix of shape (9, 3, 3)
  # Function : step_2_func, IP : step_1_op (9, 3, 3), OP : step_2_op
  step_2_op = step_2_func(step_1_op) 

  # Step 2 : Calculation 1 
  calculation_1_op = step_2_cal_1(step_2_op)

  # Step 2 : Calculation 2 
  calculation_2_op = step_2_cal_2(step_2_op)

  # Step 3 
  step_3_op_lst = step_3_func_cal(step_2_op, calculation_1_op)

  # Step 4 Calculation
  step_4_calc_op = step_4_func_cal(step_2_op, calculation_1_op)


  step_4_in_inter_1=step_4_calc_op[1]
  
  

  # Step 5 
  step_5_op = step_4_calc_op ** 2

  ## Calculation 5 - sum of elements of each matrix of step_5_op
  calculation_5_op = np.array([np.sum(step_5_op[i]) for i in range(step_5_op.shape[0])]).reshape(3,3)
  calculation_5_op_step_in=calculation_5_op[0][1]

  ## Calculation 5(a)
  calculation_5_a_op = np.sqrt(calculation_5_op/9)

  ## ranking - linked to calculation 5
  rank_calculation_5 = np.array(len(list(calculation_5_op.flatten())) + 1 - rankdata(calculation_5_op).astype(int)).reshape(3,3)
  
  ## x_factor
  x_factor = np.mean(calculation_5_op)

  # Step 6 
  ## Step 6(1)
  step_6_calc_op = step_6_calculation(step_4_calc_op)

  ## Step 6 (Sum)
  step_6_calc_sum_op = step_6_calc_sum(step_6_calc_op, calculation_5_op)

  # Step 7 
  step_6_calc_sum_swap = step_7_swapping(step_6_calc_sum_op)

  # Step 8
  ## Step 8(1)
  step_8_1_a_op = step_8_1_a(calculation_5_op, step_6_calc_sum_swap)
  step_8_1_b_op_v = step_8_b(step_8_1_a_op)
  calc_8_1_op_final = calculation_8_1(step_8_1_b_op_v)

  ## Step 8(2)
  step_8_2_a_op = step_8_2_a(step_8_1_a_op)
  step_8_2_a_op_v = step_8_b(step_8_2_a_op)
  calc_8_2_op_final = calculation_8_2(step_8_2_a_op_v)

  ## Step 8(3)
  step_8_3_a_op = step_8_3_a(step_8_1_a_op)
  step_8_3_a_op_v = step_8_b(step_8_3_a_op)
  calc_8_3_op_final = calculation_8_2(step_8_3_a_op_v)

  ## Step 8(4)
  step_8_4_a_op = step_8_4_a(step_8_1_a_op)
  step_8_4_a_op_v = step_8_b(step_8_4_a_op)
  calc_8_4_op_final = calculation_8_2(step_8_4_a_op_v)

  ## Step 8(5)
  step_8_5_a_op = step_8_5_a(step_8_1_a_op)
  step_8_5_a_op_v = step_8_b(step_8_5_a_op)
  calc_8_5_op_final = calculation_8_2(step_8_5_a_op_v)

  ## Step 8(6)
  step_8_6_a_op = step_8_6_a(step_8_1_a_op)
  step_8_6_a_op_v = step_8_b(step_8_6_a_op)
  calc_8_6_op_final = calculation_8_2(step_8_6_a_op_v)
  
  ## Step 8(7)
  step_8_7_a_op = step_8_7_a(step_8_1_a_op)
  step_8_7_a_op_v = step_8_b(step_8_7_a_op)
  calc_8_7_op_final = calculation_8_2(step_8_7_a_op_v)
  
  ## Step 8(8)
  step_8_8_a_op = step_8_8_a(step_8_1_a_op)
  step_8_8_a_op_v = step_8_b(step_8_8_a_op)
  calc_8_8_op_final = calculation_8_2(step_8_8_a_op_v)

  ## Step 8(9)
  step_8_9_a_op = step_8_9_a(step_8_1_a_op)
  step_8_9_a_op_v = step_8_b(step_8_9_a_op)
  calc_8_9_op_final = calculation_8_2(step_8_9_a_op_v)

  # Step 9 
  step_9_op = np.array([calc_8_1_op_final, calc_8_2_op_final, calc_8_3_op_final,
                        calc_8_4_op_final, calc_8_5_op_final, calc_8_6_op_final,
                        calc_8_7_op_final, calc_8_8_op_final, calc_8_9_op_final])
  
  step_9_op_flat = step_9_op.flatten()
  calc_9_op_sorted = np.sort(step_9_op_flat)[::-1][:9]

  rank_calculation_5_flat = rank_calculation_5.flatten()
  calc_9_final_op = calc_9_op_sorted[rank_calculation_5_flat - 1].reshape(3,3)

  # Step 10 
  ###Step 10(1)
  step_10_1_a_op = step_10_1_a(calculation_5_a_op, calc_9_final_op)

  ####Special Calculations (Marked in RED) - 1
  step_10_1_a_op[2][1][0] = ((calculation_5_a_op[0][2]/calculation_5_a_op) * calc_9_final_op[1][0])[1][0]
  # Special Calculation (Marked in RED) - 2
  step_10_1_a_op[3][1][0] = ((calculation_5_a_op[1][0]/calculation_5_a_op) * calc_9_final_op[2][0])[1][0]
  # Special Calculation (Marked in RED) - 3
  step_10_1_a_op[4][1][2] = ((calculation_5_a_op[1][1]/calculation_5_a_op) * calc_9_final_op[2][1])[1][2]

  ###Step 10(2)
  step_10_2_op = step_10_1_a_op[[1,2,3,4,5,6,7,8,0]]

  ###Step 10(3)
  step_10_3_op = step_10_1_a_op[[2,3,4,5,6,7,8,0,1]]

  ###Step 10(4)
  step_10_4_op = step_10_1_a_op[[3,4,5,6,7,8,0,1,2]]

  ###Step 10(5)
  step_10_5_op = step_10_1_a_op[[4,5,6,7,8,0,1,2,3]]

  ###Step 10(6)
  step_10_6_op = step_10_1_a_op[[5,4,7,2,1,1,2,3,4]]

  ###Step 10(7)
  step_10_7_op = step_10_1_a_op[[6,5,2,3,2,2,3,4,5]]

  ###Step 10(8)
  step_10_8_op = step_10_1_a_op[[7,6,3,4,3,3,4,5,6]]

  ###Step 10(9)
  step_10_9_op = step_10_1_a_op[[8,7,4,5,4,4,5,6,7]]
  
  # Step 11
  step_11_op = step_10_1_a_op * step_2_op

  # Step 12
  ## Step 12(1)
  step_10_1_a_op_reshaped = step_8_b(step_10_1_a_op)
  calculatn_12_1_a = calculation_8_1(step_10_1_a_op_reshaped)

  step_10_2_op_reshaped = step_8_b(step_10_2_op)
  calculatn_12_1_b = calculation_8_1(step_10_2_op_reshaped)

  ## Storing all step 10 outputs in a list
  step_10_all_ops = [step_10_1_a_op, step_10_2_op, step_10_3_op, 
                   step_10_4_op, step_10_5_op, step_10_6_op, 
                   step_10_7_op, step_10_8_op, step_10_9_op]

  ####Step 12(1) Calculations
  step_12_1_op = step_12_1(step_10_all_ops, calculation_1_op)
  step_12_1_op_reshaped = step_8_b(step_12_1_op)
  calculatn_12_1_op = calculation_8_1(step_12_1_op_reshaped)

	###Step 12(2) 
  step_12_2_op = step_12_1_op[[1,2,3,4,5,6,7,8,0]]
  step_12_2_op_reshaped = step_8_b(step_12_2_op)
	####Step 12(2) Calculation
  calculatn_12_2_op = calculation_8_1(step_12_2_op_reshaped)

	###Step 12(3)
  step_12_3_op = step_12_1_op[[2,3,4,5,6,7,8,0,1]]
  step_12_3_op_reshaped = step_8_b(step_12_3_op)
	####Step 12(3) Calculation
  calculatn_12_3_op = calculation_8_1(step_12_3_op_reshaped)

	###Step 12(4)
  step_12_4_op = step_12_1_op[[3,4,5,6,7,8,0,1,2]]
  step_12_4_op_reshaped = step_8_b(step_12_4_op)
	####Step 12(4) Calculation
  calculatn_12_4_op = calculation_8_1(step_12_4_op_reshaped)

	###Step 12(5)
  step_12_5_op = step_12_1_op[[4,5,6,7,8,0,1,2,3]]
  step_12_5_op_reshaped = step_8_b(step_12_5_op)
	####Step 12(5) Calculation
  calculatn_12_5_op = calculation_8_1(step_12_5_op_reshaped)

	###Step 12(6)
  step_12_6_op = step_12_1_op[[5,4,3,2,1,0,8,7,6]]
  step_12_6_op_reshaped = step_8_b(step_12_6_op)
	###Step 12(6) Calculation
  calculatn_12_6_op = calculation_8_1(step_12_6_op_reshaped)

	###Step 12(7)
  step_12_7_op = step_12_1_op[[6,5,4,3,2,1,0,8,7]]
  step_12_7_op_reshaped = step_8_b(step_12_7_op)
	####Step 12(7) Calculation
  calculatn_12_7_op = calculation_8_1(step_12_7_op_reshaped) 

	###Step 12(8)
  step_12_8_op = step_12_1_op[[7,6,5,4,3,2,1,0,8]]
  step_12_8_op_reshaped = step_8_b(step_12_8_op)
	####Step 12(8) Calculation
  calculatn_12_8_op = calculation_8_1(step_12_8_op_reshaped)

	###Step 12(9)
  step_12_9_op = step_12_1_op[[8,7,6,5,4,3,2,1,0]]
  step_12_9_op_reshaped = step_8_b(step_12_9_op)
	####Step 12(9) Calculation
  calculatn_12_9_op = calculation_8_1(step_12_9_op_reshaped)              
  
  # Step 13 
  step_13_op = np.array([calculatn_12_1_op, calculatn_12_2_op, calculatn_12_3_op,
                       calculatn_12_4_op, calculatn_12_5_op, calculatn_12_6_op,
                       calculatn_12_7_op, calculatn_12_8_op, calculatn_12_9_op])
					   
  step_13_op_flat = step_13_op.flatten()
  calc_13_op_sorted = np.sort(step_13_op_flat)[::-1][:9]
  calc_13_final_op = calc_13_op_sorted[rank_calculation_5_flat - 1].reshape(3,3)	

  # Step 14 
  step_14_op = step_14_func(step_2_op, calc_9_final_op, calc_13_final_op)
  sum_val_from_stepin=step_in_funct(step_14_op,step_4_in_inter_1,calculation_5_op_step_in)

  # Step 15 
  step_15_op = step_14_op**2
  a1 = np.sum(step_15_op)
  a2 = np.sqrt(a1/9)

  # Step 16 
  step_16_op = step_4_calc_op * step_14_op
  calculatn_16_op = np.array([np.sum(matrix) for matrix in step_16_op]).reshape(3,3)

  # Step 17 
  step_17_op = a1 / np.sqrt(a1 * calculation_5_op)
  demom_v1=a1*calculation_5_op[0][1]
  denom_v1_sq=np.sqrt(demom_v1)

  step_17_op[0][1]=sum_val_from_stepin/denom_v1_sq
  # Step 18 
  step_18_op = calculation_2_op / step_17_op
  y_factor = np.mean(step_18_op)
  
  # Step 19
  step_19_op = (y_factor - step_14_op)/x_factor
  int_open = np.mean(step_19_op) - y_factor

  # Step 20 
  ###STEP 20(1)
  # For the 1st calculation, 0 is the index value to be passed
  step_20_first_op_1 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 0)
  step_20_second_op_1 = step_20_second(step_20_first_op_1, y_factor, x_factor)

  ###STEP 20(2)
  step_20_first_op_2 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 1)
  step_20_second_op_2 = step_20_second(step_20_first_op_2, y_factor, x_factor)

  ###STEP 20(3)
  step_20_first_op_3 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 2)
  step_20_second_op_3 = step_20_second(step_20_first_op_3, y_factor, x_factor)

  ###STEP 20(4)
  step_20_first_op_4 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 3)
  step_20_second_op_4 = step_20_second(step_20_first_op_4, y_factor, x_factor)

  ###STEP 20(5)
  step_20_first_op_5 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 4)
  step_20_second_op_5 = step_20_second(step_20_first_op_5, y_factor, x_factor) 

  ###STEP 20(6)
  step_20_first_op_6 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 5)
  step_20_second_op_6 = step_20_second(step_20_first_op_6, y_factor, x_factor)

  ###STEP 20(7)
  step_20_first_op_7 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 6)
  step_20_second_op_7 = step_20_second(step_20_first_op_7, y_factor, x_factor)

  ###STEP 20(8)
  step_20_first_op_8 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 7)
  step_20_second_op_8 = step_20_second(step_20_first_op_8, y_factor, x_factor)

  ###STEP 20(9)
  step_20_first_op_9 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 8)
  step_20_second_op_9 = step_20_second(step_20_first_op_9, y_factor, x_factor)
 
  ### Average calculation for each output from step 20
  avg_1 = step_20_calculation(step_20_second_op_1)
  avg_2 = step_20_calculation(step_20_second_op_2)
  avg_3 = step_20_calculation(step_20_second_op_3)
  avg_4 = step_20_calculation(step_20_second_op_4)
  avg_5 = step_20_calculation(step_20_second_op_5)
  avg_6 = step_20_calculation(step_20_second_op_6)
  avg_7 = step_20_calculation(step_20_second_op_7)
  avg_8 = step_20_calculation(step_20_second_op_8)
  avg_9 = step_20_calculation(step_20_second_op_9)

  ### Storing all the avg values in np array (3,3)
  step_20_calc_op = np.array([avg_1, avg_2, avg_3, avg_5, avg_5, avg_6, avg_7, avg_8, avg_9]).reshape(3,3)

  # Flattening the arrays for step 21
  step_20_calc_op_lst = step_20_calc_op.reshape(-1)
  step_18_op_lst = step_18_op.reshape(-1)

  # Step 21
  step_21_op = step_21(step_20_calc_op_lst, step_18_op_lst, int_open)
  return step_21_op

# In[37]:

def function_next_22_steps(step_1_op):
  # Step 1 - Converting 81 values into np array
  # step_1_op = step_1_func(df)

  # Step 2 - Reshaping the 81 values into multidimensional matrix of shape (9, 3, 3)
  # Function : step_2_func, IP : step_1_op (9, 3, 3), OP : step_2_op
  step_2_op = step_2_func(step_1_op) 

  # Step 2 : Calculation 1 
  calculation_1_op = step_2_cal_1(step_2_op)

  # Step 2 : Calculation 2 
  calculation_2_op = step_2_cal_2(step_2_op)

  # Step 3 
  step_3_op_lst = step_3_func_cal(step_2_op, calculation_1_op)

  # Step 4 Calculation
  step_4_calc_op = step_4_func_cal(step_2_op, calculation_1_op)
  step_4_in_inter_1=step_4_calc_op[1]
  # Step 5 
  step_5_op = step_4_calc_op ** 2

  ## Calculation 5 - sum of elements of each matrix of step_5_op
  calculation_5_op = np.array([np.sum(step_5_op[i]) for i in range(step_5_op.shape[0])]).reshape(3,3)
  calculation_5_op_step_in=calculation_5_op[0][1]

  ## Calculation 5(a)
  calculation_5_a_op = np.sqrt(calculation_5_op/9)

  ## ranking - linked to calculation 5
  rank_calculation_5 = np.array(len(list(calculation_5_op.flatten())) + 1 - rankdata(calculation_5_op).astype(int)).reshape(3,3)
  rank_calculation_5_flat = rank_calculation_5.flatten() 
  
  ## x_factor
  x_factor = np.mean(calculation_5_op)

  # Step 6 
  ## Step 6(1)
  step_6_calc_op = step_6_calculation(step_4_calc_op)

  ## Step 6 (Sum)
  step_6_calc_sum_op = step_6_calc_sum(step_6_calc_op, calculation_5_op)

  # Step 7 
  step_6_calc_sum_swap = step_7_swapping(step_6_calc_sum_op)

  # Step 8
  ## Step 8(1)
  step_8_1_a_op = step_8_1_a(calculation_5_op, step_6_calc_sum_swap)
  step_8_1_b_op_v = step_8_b(step_8_1_a_op)
  calc_8_1_op_final = calculation_8_1(step_8_1_b_op_v)

  ## Step 8(2)
  step_8_2_a_op = step_8_2_a(step_8_1_a_op)
  step_8_2_a_op_v = step_8_b(step_8_2_a_op)
  calc_8_2_op_final = calculation_8_2(step_8_2_a_op_v)

  ## Step 8(3)
  step_8_3_a_op = step_8_3_a(step_8_1_a_op)
  step_8_3_a_op_v = step_8_b(step_8_3_a_op)
  calc_8_3_op_final = calculation_8_2(step_8_3_a_op_v)

  ## Step 8(4)
  step_8_4_a_op = step_8_4_a(step_8_1_a_op)
  step_8_4_a_op_v = step_8_b(step_8_4_a_op)
  calc_8_4_op_final = calculation_8_2(step_8_4_a_op_v)

  ## Step 8(5)
  step_8_5_a_op = step_8_5_a(step_8_1_a_op)
  step_8_5_a_op_v = step_8_b(step_8_5_a_op)
  calc_8_5_op_final = calculation_8_2(step_8_5_a_op_v)

  ## Step 8(6)
  step_8_6_a_op = step_8_6_a(step_8_1_a_op)
  step_8_6_a_op_v = step_8_b(step_8_6_a_op)
  calc_8_6_op_final = calculation_8_2(step_8_6_a_op_v)
  
  ## Step 8(7)
  step_8_7_a_op = step_8_7_a(step_8_1_a_op)
  step_8_7_a_op_v = step_8_b(step_8_7_a_op)
  calc_8_7_op_final = calculation_8_2(step_8_7_a_op_v)
  
  ## Step 8(8)
  step_8_8_a_op = step_8_8_a(step_8_1_a_op)
  step_8_8_a_op_v = step_8_b(step_8_8_a_op)
  calc_8_8_op_final = calculation_8_2(step_8_8_a_op_v)

  ## Step 8(9)
  step_8_9_a_op = step_8_9_a(step_8_1_a_op)
  step_8_9_a_op_v = step_8_b(step_8_9_a_op)
  calc_8_9_op_final = calculation_8_2(step_8_9_a_op_v)

  # Step 9 (NEW Calculation - Fixed)
  step_9_op = np.array([calc_8_1_op_final, calc_8_2_op_final, calc_8_3_op_final,
                        calc_8_4_op_final, calc_8_5_op_final, calc_8_6_op_final,
                        calc_8_7_op_final, calc_8_8_op_final, calc_8_9_op_final])
  
  #step_9_op_flat = step_9_op.flatten()
  #calc_9_op_sorted = np.sort(step_9_op_flat)[::-1][:9]

  #rank_calculation_5_flat = rank_calculation_5.flatten()
  #calc_9_final_op = calc_9_op_sorted[rank_calculation_5_flat - 1].reshape(3,3)
  
  calc_9_final_op = calc_30_map_ranks(step_9_op, rank_calculation_5)
  
  # Step 10 
  ###Step 10(1)
  step_10_1_a_op = step_10_1_a(calculation_5_a_op, calc_9_final_op)

  ####Special Calculations (Marked in RED) - 1
  step_10_1_a_op[2][1][0] = ((calculation_5_a_op[0][2]/calculation_5_a_op) * calc_9_final_op[1][0])[1][0]
  # Special Calculation (Marked in RED) - 2
  step_10_1_a_op[3][1][0] = ((calculation_5_a_op[1][0]/calculation_5_a_op) * calc_9_final_op[2][0])[1][0]
  # Special Calculation (Marked in RED) - 3
  step_10_1_a_op[4][1][2] = ((calculation_5_a_op[1][1]/calculation_5_a_op) * calc_9_final_op[2][1])[1][2]

  ###Step 10(2)
  step_10_2_op = step_10_1_a_op[[1,2,3,4,5,6,7,8,0]]

  ###Step 10(3)
  step_10_3_op = step_10_1_a_op[[2,3,4,5,6,7,8,0,1]]

  ###Step 10(4)
  step_10_4_op = step_10_1_a_op[[3,4,5,6,7,8,0,1,2]]

  ###Step 10(5)
  step_10_5_op = step_10_1_a_op[[4,5,6,7,8,0,1,2,3]]

  ###Step 10(6)
  step_10_6_op = step_10_1_a_op[[5,4,7,2,1,1,2,3,4]]

  ###Step 10(7)
  step_10_7_op = step_10_1_a_op[[6,5,2,3,2,2,3,4,5]]

  ###Step 10(8)
  step_10_8_op = step_10_1_a_op[[7,6,3,4,3,3,4,5,6]]

  ###Step 10(9)
  step_10_9_op = step_10_1_a_op[[8,7,4,5,4,4,5,6,7]]
  
  # Step 11
  step_11_op = step_10_1_a_op * step_2_op

  # Step 12
  ## Step 12(1)
  step_10_1_a_op_reshaped = step_8_b(step_10_1_a_op)
  calculatn_12_1_a = calculation_8_1(step_10_1_a_op_reshaped)

  step_10_2_op_reshaped = step_8_b(step_10_2_op)
  calculatn_12_1_b = calculation_8_1(step_10_2_op_reshaped)

  ## Storing all step 10 outputs in a list
  step_10_all_ops = [step_10_1_a_op, step_10_2_op, step_10_3_op, 
                   step_10_4_op, step_10_5_op, step_10_6_op, 
                   step_10_7_op, step_10_8_op, step_10_9_op]

  ####Step 12(1) Calculations
  step_12_1_op = step_12_1(step_10_all_ops, calculation_1_op)
  step_12_1_op_reshaped = step_8_b(step_12_1_op)
  calculatn_12_1_op = calculation_8_1(step_12_1_op_reshaped)

	###Step 12(2) 
  step_12_2_op = step_12_1_op[[1,2,3,4,5,6,7,8,0]]
  step_12_2_op_reshaped = step_8_b(step_12_2_op)
	####Step 12(2) Calculation
  calculatn_12_2_op = calculation_8_1(step_12_2_op_reshaped)

	###Step 12(3)
  step_12_3_op = step_12_1_op[[2,3,4,5,6,7,8,0,1]]
  step_12_3_op_reshaped = step_8_b(step_12_3_op)
	####Step 12(3) Calculation
  calculatn_12_3_op = calculation_8_1(step_12_3_op_reshaped)

	###Step 12(4)
  step_12_4_op = step_12_1_op[[3,4,5,6,7,8,0,1,2]]
  step_12_4_op_reshaped = step_8_b(step_12_4_op)
	####Step 12(4) Calculation
  calculatn_12_4_op = calculation_8_1(step_12_4_op_reshaped)

	###Step 12(5)
  step_12_5_op = step_12_1_op[[4,5,6,7,8,0,1,2,3]]
  step_12_5_op_reshaped = step_8_b(step_12_5_op)
	####Step 12(5) Calculation
  calculatn_12_5_op = calculation_8_1(step_12_5_op_reshaped)

	###Step 12(6)
  step_12_6_op = step_12_1_op[[5,4,3,2,1,0,8,7,6]]
  step_12_6_op_reshaped = step_8_b(step_12_6_op)
	###Step 12(6) Calculation
  calculatn_12_6_op = calculation_8_1(step_12_6_op_reshaped)

	###Step 12(7)
  step_12_7_op = step_12_1_op[[6,5,4,3,2,1,0,8,7]]
  step_12_7_op_reshaped = step_8_b(step_12_7_op)
	####Step 12(7) Calculation
  calculatn_12_7_op = calculation_8_1(step_12_7_op_reshaped) 

	###Step 12(8)
  step_12_8_op = step_12_1_op[[7,6,5,4,3,2,1,0,8]]
  step_12_8_op_reshaped = step_8_b(step_12_8_op)
	####Step 12(8) Calculation
  calculatn_12_8_op = calculation_8_1(step_12_8_op_reshaped)

	###Step 12(9)
  step_12_9_op = step_12_1_op[[8,7,6,5,4,3,2,1,0]]
  step_12_9_op_reshaped = step_8_b(step_12_9_op)
	####Step 12(9) Calculation
  calculatn_12_9_op = calculation_8_1(step_12_9_op_reshaped)              
  
  # Step 13 
  step_13_op = np.array([calculatn_12_1_op, calculatn_12_2_op, calculatn_12_3_op,
                       calculatn_12_4_op, calculatn_12_5_op, calculatn_12_6_op,
                       calculatn_12_7_op, calculatn_12_8_op, calculatn_12_9_op])
					   
  step_13_op_flat = step_13_op.flatten()
  calc_13_op_sorted = np.sort(step_13_op_flat)[::-1][:9]
  calc_13_final_op = calc_13_op_sorted[rank_calculation_5_flat - 1].reshape(3,3)	

  # Step 14 
  step_14_op = step_14_func(step_2_op, calc_9_final_op, calc_13_final_op)
  sum_val_from_stepin=step_in_funct(step_14_op,step_4_in_inter_1,calculation_5_op_step_in)
  # Step 15 
  step_15_op = step_14_op**2
  a1 = np.sum(step_15_op)
  a2 = np.sqrt(a1/9)

  # Step 16 
  step_16_op = step_4_calc_op * step_14_op
  calculatn_16_op = np.array([np.sum(matrix) for matrix in step_16_op]).reshape(3,3)

  # Step 17 
  step_17_op = a1 / np.sqrt(a1 * calculation_5_op)
  demom_v1=a1*calculation_5_op[0][1]
  denom_v1_sq=np.sqrt(demom_v1)

  step_17_op[0][1]=sum_val_from_stepin/denom_v1_sq


  # Step 18 
  step_18_op = calculation_2_op / step_17_op
  y_factor = np.mean(step_18_op)
  
  # Step 19
  step_19_op = (y_factor - step_14_op)/x_factor
  int_open = np.mean(step_19_op) - y_factor

  # Step 20 
  ###STEP 20(1)
  # For the 1st calculation, 0 is the index value to be passed
  step_20_first_op_1 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 0)
  step_20_second_op_1 = step_20_second(step_20_first_op_1, y_factor, x_factor)

  ###STEP 20(2)
  step_20_first_op_2 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 1)
  step_20_second_op_2 = step_20_second(step_20_first_op_2, y_factor, x_factor)

  ###STEP 20(3)
  step_20_first_op_3 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 2)
  step_20_second_op_3 = step_20_second(step_20_first_op_3, y_factor, x_factor)

  ###STEP 20(4)
  step_20_first_op_4 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 3)
  step_20_second_op_4 = step_20_second(step_20_first_op_4, y_factor, x_factor)

  ###STEP 20(5)
  step_20_first_op_5 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 4)
  step_20_second_op_5 = step_20_second(step_20_first_op_5, y_factor, x_factor) 

  ###STEP 20(6)
  step_20_first_op_6 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 5)
  step_20_second_op_6 = step_20_second(step_20_first_op_6, y_factor, x_factor)

  ###STEP 20(7)
  step_20_first_op_7 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 6)
  step_20_second_op_7 = step_20_second(step_20_first_op_7, y_factor, x_factor)

  ###STEP 20(8)
  step_20_first_op_8 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 7)
  step_20_second_op_8 = step_20_second(step_20_first_op_8, y_factor, x_factor)

  ###STEP 20(9)
  step_20_first_op_9 = step_20_first(calc_13_final_op, calc_9_final_op, calculation_2_op, 8)
  step_20_second_op_9 = step_20_second(step_20_first_op_9, y_factor, x_factor)
 
  ### Average calculation for each output from step 20
  avg_1 = step_20_calculation(step_20_second_op_1)
  avg_2 = step_20_calculation(step_20_second_op_2)
  avg_3 = step_20_calculation(step_20_second_op_3)
  avg_4 = step_20_calculation(step_20_second_op_4)
  avg_5 = step_20_calculation(step_20_second_op_5)
  avg_6 = step_20_calculation(step_20_second_op_6)
  avg_7 = step_20_calculation(step_20_second_op_7)
  avg_8 = step_20_calculation(step_20_second_op_8)
  avg_9 = step_20_calculation(step_20_second_op_9)

  ### Storing all the avg values in np array (3,3)
  step_20_calc_op = np.array([avg_1, avg_2, avg_3, avg_5, avg_5, avg_6, avg_7, avg_8, avg_9]).reshape(3,3)

  # Flattening the arrays for step 21
  step_20_calc_op_lst = step_20_calc_op.reshape(-1)
  step_18_op_lst = step_18_op.reshape(-1)

  # Step 21
  step_21_op = step_21(step_20_calc_op_lst, step_18_op_lst, int_open)
  step_21_op_sorted = np.sort(step_21_op)[::-1][:9]

  return step_21_op_sorted

# In[38]:

def first_fold(df):
  # We will get 9 values after running 21 steps 
  step_21_op = function_first_22_steps(df)
  # First 81 values
  step_1_op = step_1_func(df)
  step_1_op_first_8_out = step_1_op[8:]
  # Concatenating the first 8 values of step_21_op to the step_1_op 
  step_1_op_2nd_time = np.concatenate((step_1_op_first_8_out, step_21_op[:8]))
  # Passing step_1_op_2nd_time to function_next_22_folds
  first_fold_9_vals_op = function_next_22_steps(step_1_op_2nd_time)
  return first_fold_9_vals_op

# In[39]:

def second_to_nine_fold(df):
  # We will get 9 values after running 21 steps 
  step_21_op = function_first_22_steps(df)
  # First 81 values 
  step_1_op = step_1_func(df)
  step_1_op_first_8_and_last_1_out = step_1_op[9:]
  # Concatenating the 9 values of step_21_op to the step_1_op_first_8_and_last_1_out 
  step_1_op_2nd_time = np.concatenate((step_1_op_first_8_and_last_1_out, step_21_op))
  # Passing step_1_op_2nd_time to function_next_22_folds
  first_fold_9_vals_op = function_next_22_steps(step_1_op_2nd_time)
  return first_fold_9_vals_op 

# In[40]:


def calc_nine_folds_diff(list_of_values_diffs):
  nine_folds_diff = np.array(list_of_values_diffs)
  return nine_folds_diff


# In[41]:
def calc_nine_avgs_diff(nine_folds_diff):
  nine_folds_diff_transposed = nine_folds_diff.T
  nine_avgs_diff = np.array([np.mean(li) for li in nine_folds_diff_transposed])
  return nine_avgs_diff

# In[42]:

def calc_inter_1(nine_avgs_diff,nine_folds_diff,df_fold_diff_1):
  # Storing the first & last means from the nine_avgs 
#   n_3 = nine_avgs_diff[0]
#   n_11 = nine_avgs_diff[-1]

#   # Taking average of nine_avgs excluding the first (n_3) & the last avgs (n_11)
#   p_7 = np.mean(nine_avgs_diff[list(range(1,len(nine_avgs_diff)-1))])

#   nine_folds_diff_doubled = nine_folds_diff * 2

#   # Multiply nine_avgs by 2
#   nine_avgs_diff_doubled = nine_avgs_diff * 2

#   # Storing the first & last means from the nine_avgs_doubled
#   n_14 = nine_avgs_diff_doubled[0]
#   n_22 = nine_avgs_diff_doubled[-1]

#   # Multiply the average by 2
#   p_18 = (p_7 * 2).round(5)

#   # Open - Need more clarity , for now storing manually -> Is this right?
  s_3_open = df_fold_diff_1['data_diff'][89]

  return s_3_open


# In[43]:
def step_2(s_3_open, nine_avgs_diff_doubled, nine_avgs_diff):
  r_12 = s_3_open + nine_avgs_diff_doubled[-2]
  r_13 = s_3_open + nine_avgs_diff[1]
  s_13 = ((r_12 + r_13)/2)
  return s_13 

# In[44]:
def calc_nine_folds_price(list_of_values_price):
  nine_folds_price = np.array(list_of_values_price)
  return nine_folds_price

# In[45]:
def step_4_add_x(nine_folds_price, x_sign_changed):
  nine_folds_price_transposed = nine_folds_price.T
  nine_avgs_price = np.array([np.mean(li) for li in nine_folds_price_transposed])
  nine_avgs_price_avg = (nine_avgs_price + x_sign_changed)
  return nine_avgs_price_avg


# In[46]:

def getting_9_fold_values_price_diff(df1):
    list_of_9_fold_price=[]
    list_of_9_fold_diff=[]
    for i in range(1,10):
        df_fold_price_1 = construct_df_fold_price(df1, i)
        df_fold_diff_1 = construct_df_fold_diff(df1, i)
        if(i==1):
            list_of_9_fold_diff.append(first_fold(df_fold_diff_1))
            list_of_9_fold_price.append(first_fold(df_fold_price_1))
        else:
            list_of_9_fold_diff.append(second_to_nine_fold(df_fold_diff_1))
            list_of_9_fold_price.append(second_to_nine_fold(df_fold_price_1))
    return list_of_9_fold_price,list_of_9_fold_diff

# In[47]:

def getting_final_dict_8vals(list_of_9_fold_price,list_of_9_fold_diff,df_fold_diff_12,df_temp):
    nine_folds_diff = calc_nine_folds_diff(list_of_9_fold_diff)
    nine_avgs_diff=calc_nine_avgs_diff(nine_folds_diff)
    
    nine_folds_diff_doubled = nine_folds_diff * 2
    nine_avgs_diff_doubled = nine_avgs_diff * 2
    s_3_open = calc_inter_1(nine_avgs_diff,nine_folds_diff,df_fold_diff_12)
    s_13 = step_2(s_3_open, nine_avgs_diff_doubled, nine_avgs_diff)
    x_sign_changed = -1 * s_13
    nine_folds_price=calc_nine_folds_price(list_of_9_fold_price)
    nine_avgs_price_avg = step_4_add_x(nine_folds_price, x_sign_changed)
     # Taking average of nine_avgs excluding the first (n_30) & the last avgs (n_38)
    p_34 = np.mean(nine_avgs_price_avg[list(range(1,len(nine_avgs_price_avg)-1))])
    # Multiply the nine_folds_z by 2
    nine_folds_price_doubled = nine_folds_price * 2
    avg_step_4_double = step_4_add_x(nine_folds_price_doubled, x_sign_changed)
    # Taking average of nine_avgs excluding the first (n_42) & the last avgs (n_48)
    p_45 = np.mean(avg_step_4_double[list(range(1,len(avg_step_4_double)-1))])
    # Open at R3
    open_R_3 = df_fold_diff_12['data_diff'].iloc[-2]
    # Open - S26 
    open_S_26 = df_temp['data'].iloc[-1]
    # Actual Last Price - S28
    last_price_S_28 = df_temp['data'].iloc[-2]
    ### Calculations after Step 4
    # R32 = N41 + S26
    R_32 = (open_S_26 + avg_step_4_double[0])

    # R33 = N30 + S26
    R_33 = (open_S_26 + nine_avgs_price_avg[0])

    # Last Price - S27
    last_price_S_27 = (R_33 - (R_32 - R_33))

    # R_40 
    R_40 = (open_S_26 + avg_step_4_double[-2] + x_sign_changed)

    # R_41 
    R_41 = (nine_avgs_price_avg[1] + open_S_26)

    # S_41 
    S_41 = ((R_40 + R_41)/2)
    ###Calculation - Step 4 (Below V31)
    # z (U32)
    z_U_32 = last_price_S_28 - last_price_S_27

    # y (U33)
    y_U_33 = nine_avgs_price_avg[0]

    # A1 (U34)
    A1_U_34 = (open_S_26 + avg_step_4_double[0])

    # A2 (U35)
    A2_U_35 = (open_S_26 + nine_avgs_price_avg[0])

    # A3 (U36)
    A3_U_36 = A1_U_34 - (2 * y_U_33) - z_U_32

    # A4 (U37)
    A4_U_37 = (A1_U_34 + A3_U_36)/2

    # ERROR1 (U38)
    Error1 = A1_U_34 - A2_U_35

    # A5 (U39)
    A5_U_39 = A4_U_37 + Error1 

    # A6 (U40)
    A6_U_40 = A4_U_37 - Error1

    # Error2 (U41)
    Error2 = A6_U_40 - open_S_26

    # Error3 (U42)
    Error3 = ((A6_U_40 + A4_U_37) / 2) - S_41 

    # H1 
    H1_U_43 = A5_U_39 - Error2 

    # H3 
    H3_U_44 = A4_U_37 - Error2

    # H2 
    H2_U_45 = ((A6_U_40 + A4_U_37) / 2) - Error2

    # L1 
    L1_U_46 = A6_U_40 - Error1 - Error2

    # L2 
    L2_U_47 = A6_U_40 - Error1 - Error3
    # H1 at G_54 
    H1_G_54 = H1_U_43

    # H2 at H_54 
    H2_H_54 = H2_U_45

    # H3 at I_54 
    H3_I_54 = H3_U_44

    # L1 at J_54 
    L1_J_54 = L1_U_46

    # L2 at K_54 
    L2_K_54 = L2_U_47

    # Support at L_54 
    Support_L_54 = S_41

    # Open at M_54 
    Open_M_54 = (H3_I_54 + L1_J_54)/2

    # Error4 at N54 
    Error4 = Support_L_54 - Open_M_54

    # H1 at G55 
    H1_G_55 = H1_G_54 - Error4

    # H2 at H55 
    H2_H_55 = H2_H_54 - Error4

    # H3 at I55 
    H3_I_55 = H3_I_54 - Error4

    # L1 at J55 
    L1_J_55 = (L1_J_54 - Error4)

    # L2 at K55 
    L2_K_55 = (L2_K_54 - Error4)

    # Support at L55 
    Support_L_55 = (Support_L_54 - Error4)
#     dict_data = {
#     "H1" : [H1_G_54, H1_G_55],
#     "H2" : [H2_H_54, H2_H_55],
#     "H3" : [H3_I_54, H3_I_55],
#     "L1" : [L1_J_54, L1_J_55],
#     "L2" : [L2_K_54, L2_K_55],
#     "Support" : [Support_L_54, Support_L_55],
#     "Open" : [Open_M_54.round(2), " "],
#     "Error 4" : [Error4.round(2), " "]}
#     dict_data = {
#     "H1" : [H1_G_54, H1_G_55],
#     "H2" : [H2_H_54, H2_H_55],
#     "H3" : [H3_I_54, H3_I_55],
#     "L1" : [L1_J_54, L1_J_55],
#     "L2" : [L2_K_54, L2_K_55],
#     "Support" : [Support_L_54, Support_L_55],
#     "Open" : [Open_M_54, " "],
#     "Error 4" : [Error4, " "]  
#     }
#     return dict_data
    dict_data = {
    "H1" : H1_G_54,
    "H2" : H2_H_54,
    "H3" : H3_I_54,
    "L1" : L1_J_54,
    "L2" : L2_K_54,
    "Support" : Support_L_54,
    "Open" : Open_M_54,
    "Error 4" : Error4}
    dict_data1 = {
    "H1" : H1_G_55,
    "H2" : H2_H_55,
    "H3" : H3_I_55,
    "L1" : L1_J_55,
    "L2" : L2_K_55,
    "Support" : Support_L_55,
    "Open" : Open_M_54,
    "Error 4" : ""}
    return dict_data,dict_data1

# In[48]:


def func_2_up(a):
    a['H1']=a['H1']+a['Error 4']
    a['H2']=a['H2']+a['Error 4']
    a['H3']=a['H3']+a['Error 4']
    a['L1']=a['L1']+a['Error 4']
    a['L2']=a['L2']+a['Error 4']
    a['Open']=a['Open']+a['Error 4']
    a['Support']=a['Support']+a['Error 4']
    return a
def change_of_first_3_values(df_source,df_dest):
    DF_final_v1_temp_first3=df_source.iloc[0:3].apply(func_2_up,axis=1)
    df_dest.iloc[0:3][['H1','H2','H3','L1','L2','Support','Open']]=DF_final_v1_temp_first3[['H1','H2','H3','L1','L2','Support','Open']]
    return df_dest
def change_of_first_all_values(df_source,df_dest):
    DF_final_v1_temp_first3=df_source.apply(func_2_up,axis=1)
    df_dest[['H1','H2','H3','L1','L2','Support','Open']]=DF_final_v1_temp_first3[['H1','H2','H3','L1','L2','Support','Open']]
    return df_dest


# In[49]:


def getting_list_of_dict(df_temp):
    list_of_9_fold_price,list_of_9_fold_diff=getting_9_fold_values_price_diff(df_temp)
    df_fold_diff_1_maual_table=construct_df_fold_diff(df_temp, 1)
    dict_val=getting_final_dict_8vals(list_of_9_fold_price,list_of_9_fold_diff,df_fold_diff_1_maual_table,df_temp)
    return dict_val


# In[50]:


def get_100_val_dict(df_2):
    li_list_of_dict=[]
    li_list_of_dict2=[]
    for i in range(0,9):
        df_temp1=df_2.iloc[9-i:100-i]
        if(df_temp1.shape[0]==91):
            df_temp1.reset_index(inplace=True,drop=True)

            dict_val_temp,dict_val_temp1=getting_list_of_dict(df_temp1[['data']])
            dict_val_temp['date_time']=df_temp1['date'].iloc[-1]
            dict_val_temp1['date_time']=df_temp1['date'].iloc[-1]
            li_list_of_dict.append(dict_val_temp)
            li_list_of_dict2.append(dict_val_temp1)
    return li_list_of_dict,li_list_of_dict2


# In[53]:


def create_data_frame(list_of_dict):
    df_table1 = pd.DataFrame.from_dict(list_of_dict)
    return df_table1


# In[54]:
def calculate_pressure_error(df_Fin_v1,df_Fin_v1a,df_Fin_v2,df_Fin_v2a):
    A_val_H1=(df_Fin_v1a['H1'].mean()+df_Fin_v2a['H1'].mean())/2
    B_val_H3=(df_Fin_v1a['H3'].mean()+df_Fin_v2a['H3'].mean())/2
    ERROR_FINAL=A_val_H1-B_val_H3
    C_val_L1=(df_Fin_v2a['L1'].mean()+df_Fin_v1a['L1'].mean())/2
    D_val_L2=(df_Fin_v2a['L2'].mean()+df_Fin_v1a['L2'].mean())/2
    E_val=(B_val_H3+C_val_L1)/2
    F_val=E_val-df_Fin_v1.iloc[-1]['Open']
    pressure=(C_val_L1-F_val)-(D_val_L2-F_val)
    return pressure,ERROR_FINAL
    

### Execution  ###
def inputs_final(time_slot,dt_selected,zd_timeframe,logic_timeframe):
    #start_time1 = time.strftime('%X %x %Z')
    #date_enter=input("Enter the date")
    # Current date and time as default

    if logic_timeframe == '1wk':
      date_enter = dt_selected.strftime("%Y-%m-%d") + " 09:15" 
    else:
      date_enter = dt_selected.strftime("%Y-%m-%d") + " " +time_slot
      
    if logic_timeframe == '1wk':  
      Begindate = datetime.strptime(date_enter, "%Y-%m-%d %H:%M") + timedelta(days=1)
    else:
      Begindate = datetime.strptime(date_enter, "%Y-%m-%d %H:%M")
    
    list_of_interval={'1m':5,'2m':5,'5m':5,'15m':15,'30m':18,'60m':30,'90m':40,'1h':70,'2h':70,'3h':70,'1d':250,'5d':1100,'1wk':1200,'1mo':6000,'3mo':10000}
    
    if logic_timeframe == '1wk':
      print(Begindate-timedelta(days=list_of_interval[logic_timeframe]),"From date")
      print(Begindate+timedelta(days=1),"To Date")

    #ticker_value=input("enter the ticker name of the stock")
    ticker_value = selected_ticker_key
    #print("Please select the intervel from the list  1m,2m,5m,15m,30m,60m,90m,1h,2h,3h,1d,5d,1wk,1mo,3mo")
    #interval_val=input("enter the interval value")
    interval_val=logic_timeframe
    if(interval_val in ['2h','3h']):
        #data = yf.download(tickers=ticker_value, start=Begindate-timedelta(days=list_of_interval[interval_val]),end=Begindate+timedelta(days=1), interval='1h').reset_index()
        data = get_zerodha_data(Begindate-timedelta(days=list_of_interval[interval_val]),Begindate+timedelta(days=1),ticker_value, zd_timeframe)
        if(interval_val=='3h'):
            data['index']=data['index'].dt.strftime("%Y-%m-%d %H:%M")
            data['index']=pd.to_datetime(data['index'],format='%Y-%m-%d %H:%M')
            data=data[(data['index'].dt.strftime("%H:%M:%S") =='09:15:00') | (data['index'].dt.strftime("%H:%M:%S") =='12:15:00') | (data['index'].dt.strftime("%H:%M:%S") =='15:15:00')]
            df_data_filter=data[data['index']<=Begindate]
            df_data_filter1=df_data_filter.tail(100)
            df_final_filter=df_data_filter1[['index','Open']]
            df_final_filter.rename(columns={'index':'date','Open':'data'},inplace=True)
        else:
    
            data['index']=data['index'].dt.strftime("%Y-%m-%d %H:%M")
            data['index']=pd.to_datetime(data['index'],format='%Y-%m-%d %H:%M')
            data=data[(data['index'].dt.strftime("%H:%M:%S") =='09:15:00') | (data['index'].dt.strftime("%H:%M:%S") =='11:15:00') | (data['index'].dt.strftime("%H:%M:%S") =='13:15:00')| (data['index'].dt.strftime("%H:%M:%S") =='15:15:00')]
            df_data_filter=data[data['index']<=Begindate]
            df_data_filter1=df_data_filter.tail(100)
            df_final_filter=df_data_filter1[['index','Open']]
            df_final_filter.rename(columns={'index':'date','Open':'data'},inplace=True)

    else:
        #data = yf.download(tickers=ticker_value, start=Begindate-timedelta(days=list_of_interval[interval_val]),end=Begindate+timedelta(days=1), interval=interval_val).reset_index()
        if interval_val == '1wk':
          data = get_zerodha_data(Begindate-timedelta(days=list_of_interval[logic_timeframe]),Begindate+timedelta(days=1),ticker_value, zd_timeframe)
          # Fetch the first available day of each week in the data
          data['week'] = data['Datetime'].dt.isocalendar().week  # Add week number
          data['year'] = data['Datetime'].dt.year               # Add year
          data = data.groupby(['year', 'week']).agg({
                    'Datetime': 'first',  # Get the first date in the week
                    'High': 'max',        # Get the maximum value of 'High' column
                    'Low': 'min',         # Get the minimum value of 'Low' column
                    'Open' : 'first'
                }).reset_index()
          #data = yf.download(tickers="^nsei", start=Begindate-timedelta(days=list_of_interval['1wk']),end=Begindate+timedelta(days=1), interval='1wk').reset_index()
          #data = data.rename(columns={'Date': 'Datetime'})

          #st.write(data)
          # Filter only Mondays
          #take working day of the week as open not monday
          #data = data[data['Datetime'].dt.weekday == 0]
          #data = data.sort_values('Datetime')
          #st.write(data)

        elif interval_val == '1mo':

          st_date = Begindate-timedelta(days=list_of_interval['1mo'])
          ed_date = Begindate+timedelta(days=1)
          current_start_date = st_date
          all_data = []
          while current_start_date < ed_date:
              # Calculate the end date for the current slice (up to slice_days)
              current_end_date = current_start_date + timedelta(days=100)
                        
              # Ensure the current slice does not go beyond the original end date
              if current_end_date > ed_date:
                  current_end_date = ed_date
                        
              # Process the current slice of data
              mid_data = get_zerodha_data(current_start_date,current_end_date,ticker_value, zd_timeframe)
              all_data.append(mid_data)
                        
              # Move to the next slice
              current_start_date = current_end_date + timedelta(days=1)

              data = pd.concat(all_data, ignore_index=True)

          #data = get_zerodha_data(Begindate-timedelta(days=list_of_interval['1mo']),Begindate+timedelta(days=1), "256265", "day")

          # Add 'Year' and 'Month' columns for grouping
          data['Year'] = data['Datetime'].dt.year
          data['Month'] = data['Datetime'].dt.month
          data['Weekday'] = data['Datetime'].dt.weekday  # Monday=0, Sunday=6

          # Filter for weekdays (Monday to Friday)
          data = data[data['Weekday'] < 5]

          # Group by year and month, and get the first available weekday
          data = data.groupby(['Year', 'Month']).first().reset_index()

          # Keep only the relevant columns
          data = data[['Datetime', 'Open']]
        else:
          data = get_zerodha_data(Begindate-timedelta(days=list_of_interval[logic_timeframe]),Begindate+timedelta(days=1),ticker_value, zd_timeframe)
        #sdt = datetime(2016,2,2)
        #edt = datetime(2016,6,30)
        #print(data.columns)
        #print(Begindate-timedelta(days=list_of_interval[interval_val]))
        #print(Begindate+timedelta(days=1))
        if(interval_val in ['1d','5d','1wk','1mo','3mo']):
            data['Datetime']=data['Datetime'].dt.strftime("%Y-%m-%d")
            data['Datetime']=pd.to_datetime(data['Datetime'],format='%Y-%m-%d')
            Begindate=Begindate.date()
            Begindate=pd.to_datetime(Begindate,format='%Y-%m-%d')
            df_data_filter=data[data['Datetime']<=Begindate]
            df_data_filter1=df_data_filter.tail(100)
            df_final_filter=df_data_filter1[['Datetime','Open']]
            df_final_filter.rename(columns={'Datetime':'date','Open':'data'},inplace=True)
        else:
    
            data['Datetime']=data['Datetime'].dt.strftime("%Y-%m-%d %H:%M")
            data['Datetime']=pd.to_datetime(data['Datetime'],format='%Y-%m-%d %H:%M')

            df_data_filter=data[data['Datetime']<=Begindate]
            df_data_filter1=df_data_filter.tail(100)
            df_final_filter=df_data_filter1[['Datetime','Open']]
            df_final_filter.rename(columns={'Datetime':'date','Open':'data'},inplace=True)

    df1_tt = df_final_filter.reset_index(drop=True).copy()
    # if logic_timeframe == '1wk':
    #    st.write(df1_tt)
    df_copy=df1_tt.copy()
    df_copy1=df1_tt.copy()
    data_frame_f1_dict,data_frame_f1_dict2=get_100_val_dict(df_copy)
    DF_final_v1=create_data_frame(data_frame_f1_dict).iloc[::-1]
    DF_final_v1_1=create_data_frame(data_frame_f1_dict2).iloc[::-1]
    df_copy1['data'].iloc[91:]=DF_final_v1['Support']
    data_frame_f2_dict,data_frame_f2_dict1=get_100_val_dict(df_copy1)
    DF_final_v2=create_data_frame(data_frame_f2_dict).iloc[::-1]
    DF_final_v2_1=create_data_frame(data_frame_f2_dict1).iloc[::-1]
    DF_final_v1_1a=change_of_first_3_values(DF_final_v1.copy(),DF_final_v1_1.copy())
    DF_final_v2_1a=change_of_first_all_values(DF_final_v2.copy(),DF_final_v2_1.copy())
    pressure_value,error_value=calculate_pressure_error(DF_final_v1_1,DF_final_v1_1a,DF_final_v2_1,DF_final_v2_1a)
    
    return {
       'pressure_value':pressure_value,
       'error_value':error_value,
       'Open': DF_final_v1['Open'].iloc[-1],
       'date_stamp' : DF_final_v2['date_time'].iloc[-1]
    }
# In[ ]:

# while(True):
#     inputs_final()
#  

    
# Function to go back 7 weekdays and its previous weekday
def get_last_weekdays_with_previous(n,curr_date):
    weekdays = []  # List to store weekdays
    previous_weekdays = []  # List to store their immediate previous weekdays

    while len(weekdays) < n:
        # Check if the current day is a weekday (Monday to Friday)
        if curr_date.weekday() < 5:  # Monday = 0, Sunday = 6
            weekdays.append(curr_date)
            # Find the immediate previous weekday
            prev_date = curr_date - timedelta(days=1)
            while prev_date.weekday() >= 5:  # Skip weekends
                prev_date -= timedelta(days=1)
            previous_weekdays.append(prev_date)

        # Move to the previous day
        curr_date -= timedelta(days=1)

    # Combine the results
    result = list(zip(weekdays, previous_weekdays))
    return result

def get_previous_7_weekdays_excluding_selected(selected_date):
    """
    Get the previous 7 weekdays excluding the selected date and skipping the immediate 2 days before it.
    Example: If selected date is Jan 15 (Monday):
    - Skip: Jan 15 (selected), Jan 14, Jan 13 (immediate 2 days)
    - Then get: Jan 12, Jan 11, Jan 10, Jan 9, Jan 8, Jan 5, Jan 4 (7 weekdays, skipping weekends)
    """
    weekdays = []  # List to store weekdays
    previous_weekdays = []  # List to store their immediate previous weekdays
    
    # Start from the day before the selected date
    curr_date = selected_date - timedelta(days=1)
    
    # Skip the immediate 2 days (regardless of weekday/weekend)
    for _ in range(2):
        curr_date -= timedelta(days=1)
    
    # Now collect 7 weekdays
    while len(weekdays) < 7:
        # Check if the current day is a weekday (Monday to Friday)
        if curr_date.weekday() < 5:  # Monday = 0, Sunday = 6
            weekdays.append(curr_date)
            # Find the immediate previous weekday
            prev_date = curr_date - timedelta(days=1)
            while prev_date.weekday() >= 5:  # Skip weekends
                prev_date -= timedelta(days=1)
            previous_weekdays.append(prev_date)

        # Move to the previous day
        curr_date -= timedelta(days=1)

    # Combine the results
    result = list(zip(weekdays, previous_weekdays))
    return result

#for monthly logic  
def get_first_weekday_of_past_months(n_months,curr_datetime):
    first_weekdays = []

    for i in range(1, n_months + 1):
        # Get the first day of the month for the previous months
        first_day_of_month = (curr_datetime.replace(day=1) - timedelta(days=1)).replace(day=1)
        curr_datetime = first_day_of_month  # Update curr_datetime to move backward

        # Adjust for weekends
        if first_day_of_month.weekday() == 5:  # Saturday
            first_day_of_month += timedelta(days=2)
        elif first_day_of_month.weekday() == 6:  # Sunday
            first_day_of_month += timedelta(days=1)

        first_weekdays.append(first_day_of_month)

    return first_weekdays


def get_previous_weekday(given_date):
    # Subtract 1 day to get the previous day
    previous_date = given_date - timedelta(days=1)
    
    # If the previous day is Saturday or Sunday, adjust to Friday
    while previous_date.weekday() >= 5:  # Saturday = 5, Sunday = 6
        previous_date -= timedelta(days=1)
    
    return previous_date


#get get_current_and_past_month_dates 
#get get_current_and_past_month_dates 
def get_current_and_past_month_dates(input_date,n):
    month_dates = []
    
    for i in range(n + 1):  # Current month + n past months
        year = input_date.year
        month = input_date.month - i
        if month <= 0:  # Adjust year and month for negative or zero months
            year -= 1
            month += 12
        
        # First day of the month
        start_date = datetime(year, month, 1)
        
        # Last day of the month (using the next month's first day minus one day)
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(days=1)
        
        month_dates.append((start_date, end_date))

    return month_dates
# Function to generate time slots for new feature with day type (c1, p1, p2)
def get_new_time_slot_datetimes(date_str, selected_time):
    """
    Generate datetime slots for new time slot feature with day type labels:
    - 09:15: p1 (Yesterday): 12:15, 11:15, 10:15, 9:15 | p2 (Day before): 15:15, 14:15, 13:15
    - 12:15: p1 (Yesterday): 15:15, 14:15, 13:15, 12:15, 11:15, 10:15, 9:15
    - 15:15: c1 (Current day): 9:15 | p1 (Yesterday): 15:15, 14:15, 13:15, 12:15, 11:15, 10:15
    
    Returns: List of tuples (datetime_string, day_type) where day_type is 'c1', 'p1', or 'p2'
    """
    date = datetime.strptime(date_str, '%Y-%m-%d')
    result = []
    
    # Helper function to get previous weekday
    def get_previous_weekday(d):
        prev = d - timedelta(days=1)
        if prev.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
            prev = prev - timedelta(days=(prev.weekday() - 4))  # 4 = Friday
        return prev
    
    # Get p1 (Yesterday) and p2 (Day before yesterday)
    p1 = get_previous_weekday(date)
    p2 = get_previous_weekday(p1)
    
    if selected_time == "09:15":
        # p1 (Yesterday): 12:15, 11:15, 10:15, 9:15
        for time_str in ["12:15", "11:15", "10:15", "09:15"]:
            current_time = datetime.strptime(time_str, '%H:%M').time()
            current_datetime = datetime.combine(p1, current_time)
            result.append((current_datetime.strftime('%Y-%m-%d %H:%M'), 'p1'))
        
        # p2 (Day before yesterday): 15:15, 14:15, 13:15
        for time_str in ["15:15", "14:15", "13:15"]:
            current_time = datetime.strptime(time_str, '%H:%M').time()
            current_datetime = datetime.combine(p2, current_time)
            result.append((current_datetime.strftime('%Y-%m-%d %H:%M'), 'p2'))
            
    elif selected_time == "12:15":
        # p1 (Yesterday): 15:15, 14:15, 13:15, 12:15, 11:15, 10:15, 9:15
        for time_str in ["15:15", "14:15", "13:15", "12:15", "11:15", "10:15", "09:15"]:
            current_time = datetime.strptime(time_str, '%H:%M').time()
            current_datetime = datetime.combine(p1, current_time)
            result.append((current_datetime.strftime('%Y-%m-%d %H:%M'), 'p1'))
        
        # p2 (Day before yesterday): 15:15
        for time_str in ["15:15"]:
            current_time = datetime.strptime(time_str, '%H:%M').time()
            current_datetime = datetime.combine(p2, current_time)
            result.append((current_datetime.strftime('%Y-%m-%d %H:%M'), 'p2'))

    elif selected_time == "15:15":
        # c1 (Current day): 9:15
        present_time = datetime.strptime("09:15", '%H:%M').time()
        present_datetime = datetime.combine(date, present_time)
        result.append((present_datetime.strftime('%Y-%m-%d %H:%M'), 'c1'))
        
        # p1 (Yesterday): 15:15, 14:15, 13:15, 12:15, 11:15, 10:15
        for time_str in ["15:15", "14:15", "13:15", "12:15", "11:15", "10:15"]:
            current_time = datetime.strptime(time_str, '%H:%M').time()
            current_datetime = datetime.combine(p1, current_time)
            result.append((current_datetime.strftime('%Y-%m-%d %H:%M'), 'p1'))
    else:
        # Default to all slots (previous day)
        for time_str in ["09:15", "10:15", "11:15", "12:15", "13:15", "14:15", "15:15"]:
            current_time = datetime.strptime(time_str, '%H:%M').time()
            current_datetime = datetime.combine(p1, current_time)
            result.append((current_datetime.strftime('%Y-%m-%d %H:%M'), 'p1'))
    
    return result

# Function to generate the new time with date
def get_datetime_with_time(date_str, selected_time, time_slots):
    # Convert the input date_str into a datetime object
    date = datetime.strptime(date_str, '%Y-%m-%d')
    
    # Find the index of the selected time
    index = time_slots.index(selected_time)
    
    # Initialize the result list
    result = []
    
    # First, add the times from the selected time to the left, within the same date
    for i in range(index, -1, -1):
        current_time_str = time_slots[i]
        current_time = datetime.strptime(current_time_str, '%H:%M').time()
        current_datetime = datetime.combine(date, current_time)
        result.append(current_datetime.strftime('%Y-%m-%d %H:%M'))
    
    # After reaching '09:15', continue with the previous day's times, ensuring it's a weekday
    day_before = date - timedelta(days=1)
    
    # Check if the day_before is a weekend (Saturday or Sunday)
    if day_before.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
        # Move back to the previous Friday
        day_before = day_before - timedelta(days=(day_before.weekday() - 4))  # 4 = Friday
    
    # Continue with the previous day's time slots
    for i in range(len(time_slots) - 1, index - 1, -1):
        current_time_str = time_slots[i]
        current_time = datetime.strptime(current_time_str, '%H:%M').time()
        current_datetime = datetime.combine(day_before, current_time)
        result.append(current_datetime.strftime('%Y-%m-%d %H:%M'))
    
    return result

def generate_all_predictions(curr_datetime):
  # Initialize all DataFrames to prevent UnboundLocalError
  hourly_df = pd.DataFrame()
  daily_df = pd.DataFrame()
  weekly_df = pd.DataFrame()
  monthly_df = pd.DataFrame()
  
  # Helper function to filter columns based on show_all_columns toggle
  def filter_columns(df):
      """Filter DataFrame columns based on show_all_columns toggle.
      When disabled, show only: date_stamp, error_value, Uptrend, Downtrend"""
      if df.empty:
          return df
      show_all_columns = st.session_state.get("show_all_columns", True)
      if not show_all_columns:
          # Basic columns only
          basic_columns = ['date_stamp', 'error_value', 'Uptrend', 'Downtrend']
          # Only keep columns that exist in the DataFrame
          available_basic_columns = [col for col in basic_columns if col in df.columns]
          if available_basic_columns:
              return df[available_basic_columns]
      return df
  
  time_slots = ['09:15', '10:15', '11:15', '12:15', '13:15', '14:15' , '15:15']
  #****main date******
  weekday_int = curr_datetime.weekday() 
  if weekday_int >= 0 and weekday_int <= 4:
      
      ###########HOURLY##############
      if st.session_state.get("show_hourly", True):
          st.info("📊 Processing Hourly data...")
          
          #to achieve circular loop in hourly we should change time_slot loop according to the selection
          start_datetime = curr_datetime.strftime("%Y-%m-%d")
          selected_main_date = datetime.strptime(start_datetime, "%Y-%m-%d").date()
          #print(start_datetime)
          
          # Check if new time slot feature is enabled
          use_new_time_slot = st.session_state.get("use_new_time_slot", False)
          # Get selected time slot from session state
          if use_new_time_slot:
              selected_time_slot = st.session_state.get("time_slot_radio_new", "09:15")
          else:
              selected_time_slot = st.session_state.get("time_slot_radio", time_slots[0])
          
          if use_new_time_slot:
              # Use new time slot feature
              revised_datetime_slot_array = get_new_time_slot_datetimes(start_datetime, selected_time_slot)
          else:
              # Use original time slot feature
              revised_datetime_slot_array = get_datetime_with_time(start_datetime, selected_time_slot, time_slots)
          #print(revised_datetime_slot_array)
          
          # Check if we should show only previous 3 rows (performance optimization)
          show_normal = st.session_state.get("show_normal_rows", True)
          
          # Target count for New Time Slot feature (to handle missing data like holidays)
          target_valid_rows_new_feature = 3 if (not show_normal and use_new_time_slot) else None
          
          if not show_normal:
              if use_new_time_slot:
                  # For new time slot: DO NOT slice here. We need to iterate until we find enough VALID rows.
                  # This fixes the issue where holidays/missing data caused empty tables.
                  pass 
              else:
                  # Original feature: DO NOT slice here. We want selected row + previous 3 rows,
                  # even if they fall on the previous day. We'll pick them dynamically in the loop.
                  pass
          
          data_frames=[]
          selected_row_data = None
          selected_row_date = None
          previous_rows_data = []
          progress_bar = st.progress(0)
          total_slots = len(revised_datetime_slot_array)
          for idx, dt_ts_item in enumerate(revised_datetime_slot_array):
              # Handle tuple format (datetime_string, day_type) for new feature, or string for original
              if use_new_time_slot and isinstance(dt_ts_item, tuple):
                  dt_ts, day_type = dt_ts_item
              else:
                  dt_ts = dt_ts_item
                  day_type = None
              
              rolling_date = datetime.strptime(dt_ts,"%Y-%m-%d %H:%M")
              ts =  datetime.strftime(rolling_date,"%H:%M")
              #print(curr_datetime,"curr_datetime")
              #print(rolling_date,"rolling_date")
              #print(ts,"ts")
              if ts=="09:15":
                  result = inputs_final(ts,rolling_date,'60minute','60m')
                  high_low_result = get_zerodha_data(rolling_date, rolling_date + timedelta(minutes=5), selected_ticker_key, "5minute")
                  if high_low_result.empty:
                      high_low_result = get_zerodha_data(rolling_date, rolling_date + timedelta(minutes=60), selected_ticker_key, "60minute")
                  if high_low_result.empty:
                      continue
                  high = high_low_result.iloc[0,2] #get high from df
                  low = high_low_result.iloc[0,3] #get low from df
              else:
                  result = inputs_final(ts,rolling_date,'60minute','60m')
              if ts != "09:15":
                  past_hour_datetime = rolling_date - timedelta(minutes=60)
                  high_low_result = get_zerodha_data(past_hour_datetime, rolling_date, selected_ticker_key, "60minute")
                  if high_low_result.empty:
                      continue
                  high = high_low_result.iloc[0,2]
                  low = high_low_result.iloc[0,3]
              # Check if High/Low columns should be calculated (performance optimization)
              show_high_low = st.session_state.get("show_high_low_columns", True)
              
              # Pre-calculate common values only if needed
              error_val = float(result['error_value'])
              high_val = float(high)
              low_val = float(low)
              
              # Calculate base values (always needed for Uptrend/Downtrend)
              uptrend_base = high_val + (error_val * 0.33801)
              downtrend_base = low_val - (error_val * 0.36002)
              
              # Check if new time slot feature is enabled
              use_new_time_slot = st.session_state.get("use_new_time_slot", False)
              
              # Base data dictionary - Format: error_value = 2 decimals, other numeric columns = 6 decimals
              if use_new_time_slot:
                  # New time slot feature: include all columns like original feature
                  # Format date_stamp with day type label (c1, p1, p2)
                  day_type_label = f" ({day_type})" if day_type else ""
                  date_stamp_display = f"{rolling_date.strftime('%Y-%m-%d %H:%M')}{day_type_label}"
                  row_data = {
                      'date_stamp' : date_stamp_display,
                      'error_value'  : round(float(result['error_value']), 2),
                      'high' : round(high_val, 6),
                      'low' : round(low_val, 6),
                      'Uptrend'  : round(uptrend_base, 6),
                      'Downtrend'  : round(downtrend_base, 6)
                  }
                  
                  # Only calculate High 1-3 and Low 1-3 when enabled (saves processing time)
                  if show_high_low:
                      # Pre-calculate multipliers for efficiency
                      error_618 = error_val * 0.618
                      error_786 = error_val * 0.786
                      error_full = error_val
                      
                      row_data.update({
                          'High 1': round(uptrend_base + error_618, 6),
                          'High 2': round(uptrend_base + error_786, 6),
                          'High 3': round(uptrend_base + error_full, 6),
                          'Low 1': round(downtrend_base - error_618, 6),
                          'Low 2': round(downtrend_base - error_786, 6),
                          'Low 3': round(downtrend_base - error_full, 6)
                      })
              else:
                  # Original feature: include all columns
                  row_data = {
              'date_stamp' : rolling_date,#result['date_stamp'],
              #'pressure_value' : result['pressure_value'],
                      'error_value'  : round(float(result['error_value']), 2),
                      'high' : round(high_val, 6),
                      'low' : round(low_val, 6),
                      'Uptrend'  : round(uptrend_base, 6),
                      'Downtrend'  : round(downtrend_base, 6),
              #'Open' : result['Open']
                  }
                  
                  # Only calculate High 1-3 and Low 1-3 when enabled (saves processing time)
                  if show_high_low:
                      # Pre-calculate multipliers for efficiency
                      error_618 = error_val * 0.618
                      error_786 = error_val * 0.786
                      error_full = error_val
                      
                      row_data.update({
                          'High 1': round(uptrend_base + error_618, 6),
                          'High 2': round(uptrend_base + error_786, 6),
                          'High 3': round(uptrend_base + error_full, 6),
                          'Low 1': round(downtrend_base - error_618, 6),
                          'Low 2': round(downtrend_base - error_786, 6),
                          'Low 3': round(downtrend_base - error_full, 6)
                      })
              
              # Handle row data based on mode
              if use_new_time_slot:
                  # New time slot feature: add all rows directly
                  data_frames.append(row_data)
                  
                  # Break if we have enough valid rows (only when optimization is on)
                  if target_valid_rows_new_feature and len(data_frames) >= target_valid_rows_new_feature:
                      break
                      
              elif not show_normal:
                  # Separate selected row from previous rows when not showing normal
                  if idx == 0:
                      # First row is the selected row
                      selected_row_data = row_data.copy()
                      selected_row_data['date_stamp'] = f"Selected: {rolling_date}"
                      selected_row_date = rolling_date.date()
                  else:
                      # Collect only previous-day rows for the structured table (3 rows max)
                      if len(previous_rows_data) < 3:
                          if rolling_date.date() != selected_row_date:
                              # Skip the previous-day row if it matches the selected time slot (e.g., 12:15)
                              if ts != selected_time_slot:
                                  previous_rows_data.append(row_data)
                                  # Once we have selected + 3 previous-day rows, we can stop iterating
                                  if len(previous_rows_data) >= 3:
                                      break
              else:
                  # Normal mode: add all rows
                  data_frames.append(row_data)
              
              progress_bar.progress(int((idx + 1) / total_slots * 100))
          progress_bar.empty()
          
          # Build final DataFrame based on mode
          use_new_time_slot = st.session_state.get("use_new_time_slot", False)
          
          if use_new_time_slot:
              # New time slot feature: show all rows and their average, or only average
              # All rows are already in data_frames from the loop
              hourly_df = pd.DataFrame(data_frames)
              # In New mode, enforce rows per selected slot specification and cap to 7
              if not hourly_df.empty and 'date_stamp' in hourly_df.columns:
                  try:
                      df_seq = hourly_df.copy()
                      df_seq['day_type'] = df_seq['date_stamp'].astype(str).str.extract(r'\((c1|p1|p2)\)')[0]
                      selected_time_slot = st.session_state.get("time_slot_radio_new", "09:15")
                      if selected_time_slot == "09:15":
                          filtered = df_seq[df_seq['day_type'].isin(['p1','p2'])]
                      elif selected_time_slot == "15:15":
                          filtered = df_seq[df_seq['day_type'].isin(['c1','p1'])]
                      elif selected_time_slot == "12:15":
                          filtered = df_seq[df_seq['day_type'] == 'p1']
                      else:
                          filtered = df_seq
                      hourly_df = filtered.drop(columns=['day_type'], errors='ignore').head(7)
                  except Exception:
                      pass
              # Calculate average of all displayed rows only
              if not hourly_df.empty:
                  # Calculate average only from the displayed rows (excluding date_stamp)
                  averages = hourly_df.mean(numeric_only=True)
                  # Format average row showing it's calculated from displayed rows
                  averages['date_stamp'] = f'Average (from {len(hourly_df)} displayed rows)'
                  
                  # Check global toggle for showing rows or only average
                  show_table_rows = st.session_state.get("show_table_rows", True)
                  show_average_row = st.session_state.get("show_average_row", True)
                  if show_table_rows:
                      # Show all rows, optionally append average
                      if show_average_row:
                          hourly_df = pd.concat([hourly_df, averages.to_frame().T], ignore_index=True)
                  else:
                      # Show only average row
                      hourly_df = averages.to_frame().T
              else:
                  st.warning("No valid data found for the selected time slots. This usually happens if the selected dates are market holidays or weekends.")
          elif not show_normal:
              # Build structured table: Selected row, 3 previous rows, Average of previous 3
              if selected_row_data:
                  data_frames.append(selected_row_data)
              if previous_rows_data:
                  data_frames.extend(previous_rows_data)
                  # Calculate average only from previous 3 rows
                  previous_df = pd.DataFrame(previous_rows_data)
                  averages = previous_df.mean(numeric_only=True)
                  averages_dict = averages.to_dict()
                  averages_dict['date_stamp'] = 'Average (Previous 3 Rows)'
                  # Append average only if enabled
                  show_average_row = st.session_state.get("show_average_row", True)
                  if show_average_row:
                      data_frames.append(averages_dict)
              
              # Concatenate all DataFrames
              hourly_df = pd.DataFrame(data_frames)

              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              if not show_table_rows and not hourly_df.empty:
                  # Show only average row (calculate from all rows in hourly_df)
                  averages = hourly_df.mean(numeric_only=True)
                  averages['date_stamp'] = 'Average'
                  hourly_df = averages.to_frame().T
          else:
              # Normal mode: add all rows
              # Concatenate all DataFrames
              hourly_df = pd.DataFrame(data_frames)
              
              # For normal mode, calculate averages for all rows
              if not hourly_df.empty:
                  # Enforce exactly 7 rows:
                  # Keep same-day rows first, then add previous-day rows (excluding the previous-day row matching selected time)
                  if 'date_stamp' in hourly_df.columns:
                      try:
                          hourly_df['date_stamp'] = pd.to_datetime(hourly_df['date_stamp'])
                          same_day_mask = (hourly_df['date_stamp'].dt.date == selected_main_date)
                          same_day_rows = hourly_df[same_day_mask]
                          prev_day_rows = hourly_df[~same_day_mask]
                          prev_day_rows = prev_day_rows[prev_day_rows['date_stamp'].dt.strftime('%H:%M') != selected_time_slot]
                          target_count = 7
                          need_prev = max(0, target_count - len(same_day_rows))
                          hourly_df = pd.concat([same_day_rows, prev_day_rows.head(need_prev)], ignore_index=True)
                      except Exception:
                          pass
                  averages = hourly_df.mean(numeric_only=True)
                  averages['date_stamp'] = 'Average'
                  
                  # Check global toggle for showing rows or only average
                  show_table_rows = st.session_state.get("show_table_rows", True)
                  show_average_row = st.session_state.get("show_average_row", True)
                  if show_table_rows:
                      # Show all rows, optionally append average
                      if show_average_row:
                          hourly_df = pd.concat([hourly_df, averages.to_frame().T], ignore_index=True)
                  else:
                      # Show only average row
                      hourly_df = averages.to_frame().T

          # Display section heading with time slot info for new feature
          use_new_time_slot = st.session_state.get("use_new_time_slot", False)
          if use_new_time_slot:
              # Get selected time slot from session state
              selected_time_slot = st.session_state.get("time_slot_radio_new", "09:15")
              # Display header with selected time slot information
              day_type_info = {
                  "09:15": "p1 (Yesterday): 12:15, 11:15, 10:15, 9:15 | p2 (Day before): 15:15, 14:15, 13:15",
                  "12:15": "p1 (Yesterday): 15:15, 14:15, 13:15, 12:15, 11:15, 10:15, 9:15",
                  "15:15": "c1 (Current day): 9:15 | p1 (Yesterday): 15:15, 14:15, 13:15, 12:15, 11:15, 10:15"
              }
              selected_time_info = day_type_info.get(selected_time_slot, "")
              st.markdown(f'<div class="section-heading">Hourly Analysis - Selected: {selected_time_slot}</div>', unsafe_allow_html=True)
              if selected_time_info:
                  st.markdown(f'<p style="color: #E9C46A; font-size: 14px; margin-bottom: 10px;"><strong>Rows used for calculation:</strong> {selected_time_info}</p>', unsafe_allow_html=True)
          else:
              st.markdown('<div class="section-heading">Hourly Analysis</div>', unsafe_allow_html=True)
          # Filter columns based on show_all_columns toggle
          hourly_df_display = filter_columns(hourly_df)
          st.markdown(f'<div class="govt-card">{hourly_df_display.to_html(classes="dataframe", escape=False, index=False)}</div>', unsafe_allow_html=True)
      #########################
      ###########DAILY##############
      if st.session_state.get("show_daily", True):
          st.info("📊 Processing Daily data...")
          data_frames=[]
          
          # Check if new time slot feature is enabled
          use_new_time_slot = st.session_state.get("use_new_time_slot", False)
          
          if use_new_time_slot:
              st.markdown('<div class="section-heading">Daily Analysis - Previous 7 Days (Excluding Selected Date + 2 Days)</div>', unsafe_allow_html=True)
              # Get previous 7 weekdays excluding selected date and skipping immediate 2 days
              last_weekdays_with_previous = get_previous_7_weekdays_excluding_selected(curr_datetime)
          else:
              st.markdown('<div class="section-heading">Daily Analysis</div>', unsafe_allow_html=True)
              # Get the last 7 weekdays and its previous weekday (includes selected date)
              last_weekdays_with_previous = get_last_weekdays_with_previous(7,curr_datetime)
      
          # Check if we should show only previous 3 rows (performance optimization)
          show_normal = st.session_state.get("show_normal_rows", True)
          if not show_normal:
              if use_new_time_slot:
                  # For new time slot: limit to first 3 days for performance
                  last_weekdays_with_previous = last_weekdays_with_previous[:3]
              else:
                  # Original logic: Process first 4 days: selected day (index 0) + 3 previous days (index 1,2,3)
                  last_weekdays_with_previous = last_weekdays_with_previous[:4]
          
          selected_row_data = None
          previous_rows_data = []
          daily_progress = st.progress(0)
          total_days = len(last_weekdays_with_previous)
          
          # Get the time slot for daily analysis from session state (radio button keys)
          if use_new_time_slot:
              ts = st.session_state.get("time_slot_radio_new", "09:15")
          else:
              ts = st.session_state.get("time_slot_radio", time_slots[0])
          
          for day_idx, (current, previous) in enumerate(last_weekdays_with_previous):
              result = inputs_final(ts,current,'day',"1d")
              high_low_result = get_zerodha_data(previous ,current, selected_ticker_key, "day")
              
              if high_low_result.empty:
                  continue

              #print(high_low_result)
              high = high_low_result.iloc[0,2] #get high from df
              low = high_low_result.iloc[0,3] #get low from df
              
              # Check if High/Low columns should be calculated (performance optimization)
              show_high_low = st.session_state.get("show_high_low_columns", True)
              
              # Pre-calculate common values only if needed
              error_val = float(result['error_value'])
              high_val = float(high)
              low_val = float(low)
              
              # Calculate base values (always needed for Uptrend/Downtrend)
              uptrend_base = high_val + (error_val * 0.33801)
              downtrend_base = low_val - (error_val * 0.36002)
              
              # Base data dictionary - Format: error_value = 2 decimals, other numeric columns = 6 decimals
              row_data = {
              'date_stamp' : result['date_stamp'],
              #'pressure_value' : result['pressure_value'],
                  'error_value'  : round(float(result['error_value']), 2),
                  'high' : round(high_val, 6),
                  'low' : round(low_val, 6),
                  'Uptrend'  : round(uptrend_base, 6),
                  'Downtrend'  : round(downtrend_base, 6),
              #'Open' : result['Open']
              }
              
              # Only calculate High 1-3 and Low 1-3 when enabled (saves processing time)
              if show_high_low:
                  # Pre-calculate multipliers for efficiency
                  error_618 = error_val * 0.618
                  error_786 = error_val * 0.786
                  error_full = error_val
                  
                  row_data.update({
                      'High 1': round(uptrend_base + error_618, 6),
                      'High 2': round(uptrend_base + error_786, 6),
                      'High 3': round(uptrend_base + error_full, 6),
                      'Low 1': round(downtrend_base - error_618, 6),
                      'Low 2': round(downtrend_base - error_786, 6),
                      'Low 3': round(downtrend_base - error_full, 6)
                  })
              
              # Handle row processing based on mode
              if use_new_time_slot:
                  # New time slot feature: add all rows (all are previous days, selected date + 3 days excluded)
                  data_frames.append(row_data)
              elif not show_normal:
                  # Original limited mode: separate selected row from previous rows
                  if day_idx == 0:
                      # First row is the selected row
                      selected_row_data = row_data.copy()
                      selected_row_data['date_stamp'] = f"Selected: {result['date_stamp']}"
                  elif day_idx <= 3:
                      # Next 3 rows are previous rows
                      previous_rows_data.append(row_data)
              else:
                  # Normal mode: add all rows
                  data_frames.append(row_data)
              
              daily_progress.progress(int((day_idx + 1) / total_days * 100))
          daily_progress.empty()
          
          # Build final DataFrame based on mode
          if use_new_time_slot:
              # New time slot feature: all rows are previous days, calculate average from all
              daily_df = pd.DataFrame(data_frames)

              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              
              if not daily_df.empty:
                  averages = daily_df.mean(numeric_only=True)
                  averages['date_stamp'] = f'Average (from {len(daily_df)} previous days)'
                  
                  if show_table_rows:
                      # Show all rows + average
                      daily_df = pd.concat([daily_df, averages.to_frame().T], ignore_index=True)
                  else:
                      # Show only average row
                      daily_df = averages.to_frame().T
          elif not show_normal:
              # Build structured table: Selected row, 3 previous rows, Average of previous 3
              if selected_row_data:
                  data_frames.append(selected_row_data)
              if previous_rows_data:
                  data_frames.extend(previous_rows_data)
                  # Calculate average only from previous 3 rows
                  previous_df = pd.DataFrame(previous_rows_data)
                  averages = previous_df.mean(numeric_only=True)
                  averages_dict = averages.to_dict()
                  averages_dict['date_stamp'] = 'Average (Previous 3 Rows)'
                  data_frames.append(averages_dict)
          
          if not use_new_time_slot:
              daily_df = pd.DataFrame(data_frames)
              
              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              
              if not show_normal:
                  # For not show_normal mode, check if we should show only average
                  if not show_table_rows and not daily_df.empty:
                      # Show only average row (calculate from all rows in daily_df)
                      averages = daily_df.mean(numeric_only=True)
                      averages['date_stamp'] = 'Average'
                      daily_df = averages.to_frame().T
              else:
                  # For normal mode, calculate averages for all rows
                  if not daily_df.empty:
                      averages = daily_df.mean(numeric_only=True)
                      averages['date_stamp'] = 'Average'
                      
                      if show_table_rows:
                          # Show all rows + average
                          daily_df = pd.concat([daily_df, averages.to_frame().T], ignore_index=True)
                      else:
                          # Show only average row
                          daily_df = averages.to_frame().T

          # Filter columns based on show_all_columns toggle
          daily_df_display = filter_columns(daily_df)
          st.markdown(f'<div class="govt-card">{daily_df_display.to_html(classes="dataframe", escape=False, index=False)}</div>', unsafe_allow_html=True)
      ######################################
      ########### WEEKLY ##############
      if st.session_state.get("show_weekly", True):
          st.info("📊 Processing Weekly data...")
          data_frames=[]
          
          # Check if new time slot feature is enabled
          use_new_time_slot = st.session_state.get("use_new_time_slot", False)
          
          if use_new_time_slot:
              st.markdown('<div class="section-heading">Weekly Analysis - Previous 7 Weeks (Excluding Selected Week + 2 Weeks)</div>', unsafe_allow_html=True)
          else:
              st.markdown('<div class="section-heading">Weekly Analysis</div>', unsafe_allow_html=True)

          with st.spinner("Fetching weekly historical data..."):
              last_100_days_data = get_zerodha_data(curr_datetime - timedelta(days=100) ,curr_datetime, selected_ticker_key, "week")

          # Sort by datetime to ensure order
          last_100_days_data = last_100_days_data.sort_values('Datetime')

          # Fetch the first available day of each week in the data
          last_100_days_data['week'] = last_100_days_data['Datetime'].dt.isocalendar().week  # Add week number
          last_100_days_data['year'] = last_100_days_data['Datetime'].dt.year               # Add year
          first_working_days_of_week = last_100_days_data.groupby(['year', 'week']).agg({
              'Datetime': 'first',  # Get the first date in the week
              'High': 'max',        # Get the maximum value of 'High' column
              'Low': 'min',         # Get the minimum value of 'Low' column
              'Open' : 'first'
          }).reset_index()

          if use_new_time_slot:
              # Exclude selected week (last week) + skip immediate 2 weeks = exclude last 3 weeks
              # Then get previous 7 weeks for analysis
              last_7_working_days = first_working_days_of_week.iloc[:-3].tail(7).iloc[::-1]
              # For high/low, use previous week's high/low (shift one more week back)
              # Exclude last 4 weeks (one more than working_days), then get 8 weeks, reverse, take first 7
              last_7_high_low_days = first_working_days_of_week.iloc[:-4].tail(8).iloc[::-1].head(7)
          else:
              # Original logic: get last 7 weeks
              last_7_working_days = first_working_days_of_week.tail(7).iloc[::-1]
              last_7_high_low_days = first_working_days_of_week.iloc[:-1].tail(8).iloc[::-1]
          
          last_7_working_days = last_7_working_days.reset_index(drop=True)
          last_7_high_low_days = last_7_high_low_days.reset_index(drop=True)

          # Check if we should show only previous 3 rows (performance optimization)
          show_normal = st.session_state.get("show_normal_rows", True)
          if not show_normal:
              if use_new_time_slot:
                  # For new time slot: limit to first 3 weeks for performance
                  last_7_working_days = last_7_working_days.head(3)
                  last_7_high_low_days = last_7_high_low_days.head(3)
              else:
                  # Original logic: Process first 4 weeks: selected week (index 0) + 3 previous weeks (index 1,2,3)
                  last_7_working_days = last_7_working_days.head(4)
                  last_7_high_low_days = last_7_high_low_days.head(4)

          selected_row_data = None
          previous_rows_data = []
          weekly_progress = st.progress(0)
          total_weeks = len(last_7_working_days)
          
          # Get the time slot for weekly analysis from session state (radio button keys)
          if use_new_time_slot:
              ts = st.session_state.get("time_slot_radio_new", "09:15")
          else:
              ts = st.session_state.get("time_slot_radio", time_slots[0])
          
          for index, work_day in enumerate(last_7_working_days.iterrows()):
              work_day = work_day[1]  # Get the Series from tuple
              result = inputs_final(ts,work_day['Datetime'],'day',"1wk")
              
              # Ensure proper index alignment - use iloc for safe access
              # Both last_7_working_days and last_7_high_low_days are reversed, so indices align
              # For original logic, last_7_high_low_days has 8 items (shifted one back), but we use same index
              # since both are reversed, the alignment is correct
              high_idx = min(index, len(last_7_high_low_days) - 1)
              
              high = float(last_7_high_low_days.iloc[high_idx]['High'])  # Get high from df with proper conversion
              low = float(last_7_high_low_days.iloc[high_idx]['Low'])  # Get low from df with proper conversion
                
              # Check if High/Low columns should be calculated (performance optimization)
              show_high_low = st.session_state.get("show_high_low_columns", True)
              
              # Pre-calculate common values only if needed
              error_val = float(result['error_value'])
              high_val = float(high)
              low_val = float(low)
              
              # Calculate base values (always needed for Uptrend/Downtrend)
              uptrend_base = high_val + (error_val * 0.33801)
              downtrend_base = low_val - (error_val * 0.36002)
              
              # Base data dictionary - Format: error_value = 2 decimals, other numeric columns = 6 decimals
              row_data = {
                  'date_stamp' : result['date_stamp'],
                  #'pressure_value' : result['pressure_value'],
                  'error_value'  : round(float(result['error_value']), 2),
                  'high' : round(high_val, 6),
                  'low' : round(low_val, 6),
                  'Uptrend'  : round(uptrend_base, 6),
                  'Downtrend'  : round(downtrend_base, 6),
                  #'Open' : result['Open']
              }
              
              # Only calculate High 1-3 and Low 1-3 when enabled (saves processing time)
              if show_high_low:
                  # Pre-calculate multipliers for efficiency
                  error_618 = error_val * 0.618
                  error_786 = error_val * 0.786
                  error_full = error_val
                  
                  row_data.update({
                      'High 1': round(uptrend_base + error_618, 6),
                      'High 2': round(uptrend_base + error_786, 6),
                      'High 3': round(uptrend_base + error_full, 6),
                      'Low 1': round(downtrend_base - error_618, 6),
                      'Low 2': round(downtrend_base - error_786, 6),
                      'Low 3': round(downtrend_base - error_full, 6)
                  })
              
              # Handle row processing based on mode
              if use_new_time_slot:
                  # New time slot feature: add all rows (all are previous weeks, selected week + 3 weeks excluded)
                  data_frames.append(row_data)
              elif not show_normal:
                  # Original limited mode: separate selected row from previous rows
                  if index == 0:
                      # First row is the selected row
                      selected_row_data = row_data.copy()
                      selected_row_data['date_stamp'] = f"Selected: {result['date_stamp']}"
                  elif index <= 3:
                      # Next 3 rows are previous rows
                      previous_rows_data.append(row_data)
              else:
                  # Normal mode: add all rows
                  data_frames.append(row_data)
              
              weekly_progress.progress(int((index + 1) / total_weeks * 100))
          weekly_progress.empty()
          
          # Build final DataFrame based on mode
          if use_new_time_slot:
              # New time slot feature: all rows are previous weeks, calculate average from all
              weekly_df = pd.DataFrame(data_frames)

              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              
              if not weekly_df.empty:
                  averages = weekly_df.mean(numeric_only=True)
                  averages['date_stamp'] = f'Average (from {len(weekly_df)} previous weeks)'
                  
                  if show_table_rows:
                      # Show all rows + average
                      weekly_df = pd.concat([weekly_df, averages.to_frame().T], ignore_index=True)
                  else:
                      # Show only average row
                      weekly_df = averages.to_frame().T
          elif not show_normal:
              # Build structured table: Selected row, 3 previous rows, Average of previous 3
              if selected_row_data:
                  data_frames.append(selected_row_data)
              if previous_rows_data:
                  data_frames.extend(previous_rows_data)
                  # Calculate average only from previous 3 rows
                  previous_df = pd.DataFrame(previous_rows_data)
                  averages = previous_df.mean(numeric_only=True)
                  averages_dict = averages.to_dict()
                  averages_dict['date_stamp'] = 'Average (Previous 3 Rows)'
                  data_frames.append(averages_dict)
          
          if not use_new_time_slot:
              weekly_df = pd.DataFrame(data_frames)
              
              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              
              if not show_normal:
                  # For not show_normal mode, check if we should show only average
                  if not show_table_rows and not weekly_df.empty:
                      # Show only average row (calculate from all rows in weekly_df)
                      averages = weekly_df.mean(numeric_only=True)
                      averages['date_stamp'] = 'Average'
                      weekly_df = averages.to_frame().T
              else:
                  # For normal mode, calculate averages for all rows
                  if not weekly_df.empty:
                      averages = weekly_df.mean(numeric_only=True)
                      averages['date_stamp'] = 'Average'
                      
                      if show_table_rows:
                          # Show all rows + average
                          weekly_df = pd.concat([weekly_df, averages.to_frame().T], ignore_index=True)
                      else:
                          # Show only average row
                          weekly_df = averages.to_frame().T

          # Filter columns based on show_all_columns toggle
          weekly_df_display = filter_columns(weekly_df)
          st.markdown(f'<div class="govt-card">{weekly_df_display.to_html(classes="dataframe", escape=False, index=False)}</div>', unsafe_allow_html=True)
      # ######################################
      ########### MONTHLY ##############
      if st.session_state.get("show_monthly", True):
          st.info("📊 Processing Monthly data...")
          data_frames=[]
          
          # Check if new time slot feature is enabled
          use_new_time_slot = st.session_state.get("use_new_time_slot", False)
          
          if use_new_time_slot:
              st.markdown('<div class="section-heading">Monthly Analysis - Previous 7 Months (Excluding Selected Month + 2 Months)</div>', unsafe_allow_html=True)
          else:
              st.markdown('<div class="section-heading">Monthly Analysis</div>', unsafe_allow_html=True)

          ##repeat logic in inputs_final also
          st_date = curr_datetime-timedelta(days=6000) #1mo =6000
          ed_date = curr_datetime+timedelta(days=1)
          current_start_date = st_date
          all_data = []
          monthly_fetch_progress = st.progress(0)
          estimated_iterations = 60  # Rough estimate
          iteration_count = 0
          while current_start_date < ed_date:
              # Calculate the end date for the current slice (up to slice_days)
              current_end_date = current_start_date + timedelta(days=100)
                        
              # Ensure the current slice does not go beyond the original end date
              if current_end_date > ed_date:
                  current_end_date = ed_date
              
              # Process the current slice of data
              mid_data = get_zerodha_data(current_start_date,current_end_date,selected_ticker_key, "day")
              all_data.append(mid_data)
              iteration_count += 1
              if iteration_count <= estimated_iterations:
                  monthly_fetch_progress.progress(min(int(iteration_count / estimated_iterations * 50), 50))
              
              # Move to the next slice
              current_start_date = current_end_date + timedelta(days=1)

          monthly_fetch_progress.progress(50)
          data = pd.concat(all_data, ignore_index=True)

          # Add 'Year' and 'Month' columns for grouping
          data['Year'] = data['Datetime'].dt.year
          data['Month'] = data['Datetime'].dt.month
          data['Weekday'] = data['Datetime'].dt.weekday  # Monday=0, Sunday=6

          # Filter for weekdays (Monday to Friday)
          data = data[data['Weekday'] < 5]

          # Group by year and month, and get the first available weekday
          data = data.groupby(['Year', 'Month']).agg({
                    'Datetime': 'first',  # Get the first date in the week
                    'High': 'max',        # Get the maximum value of 'High' column
                    'Low': 'min',         # Get the minimum value of 'Low' column
                }).reset_index()

          # Keep only the relevant columns
          data = data[['Datetime' ,'High', 'Low']]
          ##repeat logic in inputs_final also

          if use_new_time_slot:
              # Exclude selected month (last month) + skip immediate 2 months = exclude last 3 months
              # Then get previous 7 months
              last_7_working_months = data.iloc[:-3].tail(7).iloc[::-1]
              # For high/low, use previous month's high/low (shift one more month back)
              # Exclude last 4 months (one more than working_months), then get 8 months, reverse, take first 7
              last_7_high_low_month_days = data.iloc[:-4].tail(8).iloc[::-1].head(7)
              # Reset indices to ensure proper indexing
              last_7_working_months = last_7_working_months.reset_index(drop=True)
              last_7_high_low_month_days = last_7_high_low_month_days.reset_index(drop=True)
          else:
              # Original logic: get last 7 months
              last_7_working_months = data.tail(7).iloc[::-1]
              last_7_high_low_month_days = data.iloc[:-1].tail(8).iloc[::-1]
              last_7_working_months = last_7_working_months.reset_index(drop=True)
              last_7_high_low_month_days = last_7_high_low_month_days.reset_index(drop=True)

          # Check if we should show only previous 3 rows (performance optimization)
          show_normal = st.session_state.get("show_normal_rows", True)
          if not show_normal:
              if use_new_time_slot:
                  # For new time slot: limit to first 3 months for performance
                  last_7_working_months = last_7_working_months.head(3)
                  last_7_high_low_month_days = last_7_high_low_month_days.head(3)
              else:
                  # Original logic: Process first 4 months: selected month (index 0) + 3 previous months (index 1,2,3)
                  last_7_working_months = last_7_working_months.head(4)
                  last_7_high_low_month_days = last_7_high_low_month_days.head(4)


          selected_row_data = None
          previous_rows_data = []
          # Print the results
          monthly_progress = st.progress(50)
          total_months = len(last_7_working_months)
          
          # Get the time slot for monthly analysis from session state (radio button keys)
          if use_new_time_slot:
              ts = st.session_state.get("time_slot_radio_new", "09:15")
          else:
              ts = st.session_state.get("time_slot_radio", time_slots[0])
          
          for index, work_day in enumerate(last_7_working_months.iterrows()):
              work_day = work_day[1]  # Get the Series from tuple
              
              # Use '1mo' timeframe for both cases (processing months)
              result = inputs_final(ts,work_day['Datetime'],'day',"1mo")
          
              # Ensure proper index alignment - use iloc for safe access
              # Both last_7_working_months and last_7_high_low_month_days are reversed, so indices align
              # For original logic, last_7_high_low_month_days has 8 items (shifted one back), but we use same index
              # since both are reversed, the alignment is correct
              high_idx = min(index, len(last_7_high_low_month_days) - 1)
              
              high = float(last_7_high_low_month_days.iloc[high_idx]['High'])  # Get high from df with proper conversion
              low = float(last_7_high_low_month_days.iloc[high_idx]['Low'])  # Get low from df with proper conversion

              # Check if High/Low columns should be calculated (performance optimization)
              show_high_low = st.session_state.get("show_high_low_columns", True)
              
              # Pre-calculate common values only if needed
              error_val = float(result['error_value'])
              high_val = float(high)
              low_val = float(low)
              
              # Calculate base values (always needed for Uptrend/Downtrend)
              uptrend_base = high_val + (error_val * 0.33801)
              downtrend_base = low_val - (error_val * 0.36002)
              
              # Base data dictionary - Format: error_value = 2 decimals, other numeric columns = 6 decimals
              row_data = {
              'date_stamp' : result['date_stamp'],
              #'pressure_value' : result['pressure_value'],
                  'error_value'  : round(float(result['error_value']), 2),
                  'high' : round(high_val, 6),
                  'low' : round(low_val, 6),
                  'Uptrend'  : round(uptrend_base, 6),
                  'Downtrend'  : round(downtrend_base, 6),
              #'Open' : result['Open']
              }
              
              # Only calculate High 1-3 and Low 1-3 when enabled (saves processing time)
              if show_high_low:
                  # Pre-calculate multipliers for efficiency
                  error_618 = error_val * 0.618
                  error_786 = error_val * 0.786
                  error_full = error_val
                  
                  row_data.update({
                      'High 1': round(uptrend_base + error_618, 6),
                      'High 2': round(uptrend_base + error_786, 6),
                      'High 3': round(uptrend_base + error_full, 6),
                      'Low 1': round(downtrend_base - error_618, 6),
                      'Low 2': round(downtrend_base - error_786, 6),
                      'Low 3': round(downtrend_base - error_full, 6)
                  })
              
              # Handle row processing based on mode
              if use_new_time_slot:
                  # New time slot feature: add all rows (all are previous months, selected month + 2 months excluded)
                  data_frames.append(row_data)
              elif not show_normal:
                  # Original limited mode: separate selected row from previous rows
                  if index == 0:
                      # First row is the selected row
                      selected_row_data = row_data.copy()
                      selected_row_data['date_stamp'] = f"Selected: {result['date_stamp']}"
                  elif index <= 3:
                      # Next 3 rows are previous rows
                      previous_rows_data.append(row_data)
              else:
                  # Normal mode: add all rows
                  data_frames.append(row_data)
              
          monthly_progress.progress(50 + int((index + 1) / total_months * 50))
          monthly_progress.empty()
          
          # Build final DataFrame based on mode
          if use_new_time_slot:
              # New time slot feature: all rows are previous months, calculate average from all
              monthly_df = pd.DataFrame(data_frames)

              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              
              if not monthly_df.empty:
                  averages = monthly_df.mean(numeric_only=True)
                  averages['date_stamp'] = f'Average (from {len(monthly_df)} previous months)'
                  
                  if show_table_rows:
                      # Show all rows + average
                      monthly_df = pd.concat([monthly_df, averages.to_frame().T], ignore_index=True)
                  else:
                      # Show only average row
                      monthly_df = averages.to_frame().T
          elif not show_normal:
              # Build structured table: Selected row, 3 previous rows, Average of previous 3
              if selected_row_data:
                  data_frames.append(selected_row_data)
              if previous_rows_data:
                  data_frames.extend(previous_rows_data)
                  # Calculate average only from previous 3 rows
                  previous_df = pd.DataFrame(previous_rows_data)
                  averages = previous_df.mean(numeric_only=True)
                  averages_dict = averages.to_dict()
                  averages_dict['date_stamp'] = 'Average (Previous 3 Rows)'
                  data_frames.append(averages_dict)
          
          if not use_new_time_slot:
              monthly_df = pd.DataFrame(data_frames)
              
              # Check global toggle for showing rows or only average
              show_table_rows = st.session_state.get("show_table_rows", True)
              
              if not show_normal:
                  # For not show_normal mode, check if we should show only average
                  if not show_table_rows and not monthly_df.empty:
                      # Show only average row (calculate from all rows in monthly_df)
                      averages = monthly_df.mean(numeric_only=True)
                      averages['date_stamp'] = 'Average'
                      monthly_df = averages.to_frame().T
              else:
                  # For normal mode, calculate averages for all rows
                  if not monthly_df.empty:
                      averages = monthly_df.mean(numeric_only=True)
                      averages['date_stamp'] = 'Average'
                      
                      if show_table_rows:
                          # Show all rows + average
                          monthly_df = pd.concat([monthly_df, averages.to_frame().T], ignore_index=True)
                      else:
                          # Show only average row
                          monthly_df = averages.to_frame().T

          # Filter columns based on show_all_columns toggle
          monthly_df_display = filter_columns(monthly_df)
          st.markdown(f'<div class="govt-card">{monthly_df_display.to_html(classes="dataframe", escape=False, index=False)}</div>', unsafe_allow_html=True)
      ######################################
  else:
      st.markdown('<div class="govt-card"><h3 style="color:#E9C46A; text-align:center;">⚠️ Stock Market Closed</h3><p style="text-align:center; font-size:16px;">Stock market is closed on weekends. Please refer to the history page for previous data.</p></div>', unsafe_allow_html=True)     


  # Summary Averages Section
  show_summary = st.session_state.get("show_summary", False)
  if show_summary:
      # Get the last row of each DataFrame (only include non-empty DataFrames)
      last_rows = [df.tail(1) for df in [hourly_df,daily_df,weekly_df,monthly_df] if not df.empty]
      # Combine them into a new DataFrame
      if last_rows:
          averages_df = pd.concat(last_rows, ignore_index=True)
          # Rename specific columns
          averages_df = averages_df.rename(columns={'high': 'resistence', 'low': 'support'})
          st.markdown('<div class="section-heading">Summary Averages</div>', unsafe_allow_html=True)
          # Filter columns based on show_all_columns toggle
          averages_df_display = filter_columns(averages_df)
          st.markdown(f'<div class="govt-card">{averages_df_display.to_html(classes="dataframe", escape=False, index=False)}</div>', unsafe_allow_html=True)
      else:
          averages_df = pd.DataFrame()
  else:
      averages_df = pd.DataFrame()

  # Concatenate all DataFrames into one (only include non-empty DataFrames)
  dataframes_to_concat = [df for df in [hourly_df,daily_df,weekly_df,monthly_df, averages_df] if not df.empty]
  if dataframes_to_concat:
      combined_df = pd.concat(dataframes_to_concat, ignore_index=True)
  else:
      combined_df = pd.DataFrame()
  return combined_df
  
#Add a button
st.sidebar.markdown("---")
if st.sidebar.button("🚀 Generate Predictions", use_container_width=True):
  # Check token before proceeding
  if "ENC_TOKEN" not in st.session_state and not os.getenv("ENC_TOKEN"):
    st.warning("Please enter your ENC_TOKEN to continue.")
    st.stop()
  
  with st.spinner("Processing data... Please wait"):
    combined_df = generate_all_predictions(date_selected)

  csv = combined_df.to_csv().encode("utf-8")

  st.download_button(
    label="Download CSV File",
    data=csv,
    file_name="data.csv",
    mime="text/csv"
  )


# # Create tabs
# tab1, tab2, tab3 = st.tabs(["Detailed Analysis", "Tab 2", "Tab 3"])

# # Add content to Tab 1
# with tab1:
#     st.header("Welcome to Tab 1")
#     st.write("This is some content in Tab 1.")

# # Add content to Tab 2
# with tab2:
#     st.header("Welcome to Tab 2")
#     st.write("This is some content in Tab 2.")

# # Add content to Tab 3
# with tab3:
#     st.header("Welcome to Tab 3")
#     st.write("This is some content in Tab 3.")


