import streamlit as st
import pandas as pd
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Retailer Dashboard",
    page_icon="📦",
    layout="wide",
)

# Phase 3: CSS Injection - Navy Blue & Orange UI
st.markdown("""
<style>
    :root {
        --primary-navy: #0A192F;
        --secondary-navy: #112240;
        --accent-orange: #FF6B35;
        --text-light: #E6F1FF;
    }
    
    .stApp {
        background-color: var(--primary-navy) !important;
        color: var(--text-light) !important;
    }
    
    [data-testid="stSidebar"] {
        background-color: var(--secondary-navy) !important;
        border-right: 1px solid var(--accent-orange);
    }
    
    h1, h2, h3, h4, p, label {
        color: var(--text-light) !important;
    }
    
    .metric-card {
        background-color: var(--secondary-navy);
        border-top: 4px solid var(--accent-orange);
        padding: 1.5rem;
        border-radius: 8px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .metric-value {
        color: var(--accent-orange);
        font-size: 2.5rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.title("📦 Retailer Dashboard")
st.markdown("Real-time overview of customer orders, reservations, and inventory stock.")

# Mock Stock Data initialization (if not exists)
if "mock_stock" not in st.session_state:
    st.session_state.mock_stock = {
        "Classic Analog Watch": 45,
        "Silver Chain Necklace": 120,
        "Leather Messenger Bag": 30,
        "Aviator Sunglasses": 85,
        "Gold Hoop Earrings": 200,
        "Smart Fitness Watch": 60
    }

# Sync session state reserved items
reserved_items = st.session_state.get("reserved_items", [])
total_orders = len(reserved_items)
total_stock = sum(st.session_state.mock_stock.values())

# Top Metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <h4>Total Orders</h4>
        <div class="metric-value">{total_orders}</div>
        <p>Awaiting fulfillment</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <h4>Items in Stock</h4>
        <div class="metric-value">{total_stock}</div>
        <p>Across all products</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    revenue_est = total_orders * 1500  # mock ₹1500 per item
    st.markdown(f"""
    <div class="metric-card">
        <h4>Est. Revenue</h4>
        <div class="metric-value">₹{revenue_est:,}</div>
        <p>Based on reservations</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

col_left, col_right = st.columns([1, 1])

with col_left:
    st.header("📋 Recent Reservations Activity")
    if reserved_items:
        # Create a nice dataframe
        df = pd.DataFrame({
            "Order ID": [f"ORD-{1000 + i}" for i in range(len(reserved_items))],
            "Item Name": reserved_items,
            "Status": ["Awaiting Pickup"] * len(reserved_items)
        })
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No active reservations yet. Wait for a customer to interact with the concierge!")

with col_right:
    st.header("📊 Current Inventory Stock")
    # Stock dataframe
    stock_df = pd.DataFrame(
        list(st.session_state.mock_stock.items()),
        columns=["Product Name", "Units Available"]
    )
    st.bar_chart(stock_df.set_index("Product Name"))
    st.dataframe(stock_df, use_container_width=True)
