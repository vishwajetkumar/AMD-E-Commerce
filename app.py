import streamlit as st
import time
import os
from PIL import Image
import google.generativeai as genai

# Page configuration
st.set_page_config(
    page_title="AI Style Concierge",
    page_icon="👔",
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
    
    h1, h2, h3, p, label {
        color: var(--text-light) !important;
    }
    
    .stButton>button {
        background-color: var(--accent-orange) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
        font-weight: bold !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton>button:hover {
        background-color: #e55a2b !important;
        box-shadow: 0 4px 8px rgba(255, 107, 53, 0.3) !important;
        border-color: transparent !important;
    }
    
    .smart-card {
        background-color: var(--secondary-navy);
        border-left: 4px solid var(--accent-orange);
        padding: 1.5rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: var(--text-light);
    }
    
    .quality-score {
        color: var(--accent-orange);
        font-weight: bold;
        font-size: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)

# Application state
if "quiz_completed" not in st.session_state:
    st.session_state.quiz_completed = False
if "hero_feature_first" not in st.session_state:
    st.session_state.hero_feature_first = False
if "reserved_items" not in st.session_state:
    st.session_state.reserved_items = []

# Layout and Hero Section
st.title("👔 AI Style Concierge")
st.markdown("Your personal stylist powered by AI. Let's find your perfect look.")

# Phase 1: Personalization Engine (Sidebar)
with st.sidebar:
    st.header("📋 Style Literacy Quiz")
    
    with st.form("quiz_form"):
        style_identity = st.selectbox(
            "Style Identity", 
            ["Casual", "Formal", "Streetwear", "Ethnic", "Mix"]
        )
        occasion = st.selectbox(
            "Occasion", 
            ["WFH", "Office/College", "Parties", "Travel", "All"]
        )
        budget = st.selectbox(
            "Budget", 
            ["Affordable <₹500", "Quality ₹500-₹2000", "Premium ₹2000+"]
        )
        buying_signal = st.selectbox(
            "Buying Signal", 
            ["Looks", "Reviews", "Compare", "Quick Add"]
        )
        self_awareness = st.selectbox(
            "Self-Awareness", 
            ["Clear sense", "Sometimes", "Needs help"]
        )
        scenario = st.selectbox(
            "Scenario", 
            ["Watch", "Chains", "Bag", "Surprise me"]
        )
        
        submitted = st.form_submit_button("Analyze My Style")
        
        if submitted:
            st.session_state.quiz_completed = True
            st.session_state.profile = {
                "Style Identity": style_identity,
                "Occasion": occasion,
                "Budget": budget,
                "Buying Signal": buying_signal,
                "Self-Awareness": self_awareness,
                "Scenario": scenario
            }
            # Logic: If 'Needs help' or 'Surprise me', prioritize AI Photo Analysis
            if self_awareness == "Needs help" or scenario == "Surprise me":
                st.session_state.hero_feature_first = True
            else:
                st.session_state.hero_feature_first = False

def configure_gemini():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY")
        except FileNotFoundError:
            pass
            
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def show_hero_feature():
    st.header("✨ AI Photo Analysis")
    st.markdown("Upload a photo of your outfit, and let our AI suggest the perfect accessories.")
    uploaded_file = st.file_uploader("Upload an outfit photo...", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Your Outfit", width=400)
        
        if st.button("Analyze Photo", key="btn_analyze"):
            if not configure_gemini():
                st.error("⚠️ Gemini API Key missing! Please set the GEMINI_API_KEY environment variable.")
                return
            
            # Phase 3: The "Pause" Effect
            with st.spinner("Got it. Analyzing your style profile... ✨"):
                time.sleep(1.5)
                
                try:
                    model = genai.GenerativeModel('gemini-1.5-flash')
                    profile_str = ", ".join([f"{k}: {v}" for k, v in st.session_state.profile.items()])
                    prompt = f"""
                    You are a Professional Fashion Stylist. Context: The user has a {st.session_state.profile['Style Identity']} vibe, shops for {st.session_state.profile['Occasion']}, and has a profile: {profile_str}.
                    Task: Analyze the uploaded photo's color palette and formality. Recommend 3 specific accessories from a mock catalog (Watch, Sunglasses, Jewelry).
                    Output Format strictly as follows:
                    1. Accessory Name
                    Stylist Reason: Your reason here
                    Quality: 9.2
                    Verified: 145
                    
                    2. Accessory Name
                    Stylist Reason: Your reason here
                    Quality: 8.9
                    Verified: 89
                    
                    3. Accessory Name
                    Stylist Reason: Your reason here
                    Quality: 9.5
                    Verified: 320
                    """
                    response = model.generate_content([prompt, image])
                    st.session_state.analysis_result = response.text
                except Exception as e:
                    st.error(f"An error occurred during analysis: {e}")

def display_smart_quality_card(title, reason, quality, verified, idx):
    st.markdown(f"""
    <div class="smart-card">
        <h3>{title}</h3>
        <p><i>{reason}</i></p>
        <p class="quality-score">⭐ Quality Score: {quality}/10</p>
        <p>✅ 90%+ say durable</p>
        <p>✅ Verified by {verified} buyers</p>
        <p>✅ Low return rate</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Phase 4: No Payment Gateway form -> Reserve in Store / Wishlist
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button(f"Reserve in Store", key=f"res_{idx}"):
            st.session_state.reserved_items.append(title)
            st.balloons()
            st.toast(f"🎉 Reserved {title} at your nearest store!")
    with col2:
        if st.button(f"Add to Wishlist", key=f"wish_{idx}"):
            st.toast(f"❤️ Added {title} to your wishlist!")
    st.markdown("<br>", unsafe_allow_html=True)

def main():
    if not st.session_state.quiz_completed:
        st.info("👈 Please complete your Style Literacy Quiz in the sidebar to begin.")
    else:
        st.success("Quiz completed! We've generated your custom profile.")
        
        if st.session_state.hero_feature_first:
            show_hero_feature()
            st.markdown("---")
            st.info("Additional general recommendations would appear here.")
        else:
            st.info("Here are your personalized catalog recommendations based on your profile...")
            st.markdown("---")
            show_hero_feature()
            
        if "analysis_result" in st.session_state and st.session_state.analysis_result:
            st.header("🎯 Your Personalized Recommendations")
            
            # Simple parsing of the expected output format
            lines = st.session_state.analysis_result.strip().split('\n')
            current_item = {}
            items = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    if current_item and 'title' in current_item:
                        items.append(current_item)
                        current_item = {}
                    continue
                    
                if line[0].isdigit() and '. ' in line:
                    current_item['title'] = line.split('. ', 1)[1]
                elif 'Stylist Reason:' in line:
                    current_item['reason'] = line.split('Stylist Reason:', 1)[1].strip()
                elif 'Quality:' in line:
                    current_item['quality'] = line.split('Quality:', 1)[1].strip()
                elif 'Verified:' in line:
                    current_item['verified'] = line.split('Verified:', 1)[1].strip()
            
            if current_item and 'title' in current_item:
                 items.append(current_item)
                 
            for idx, item in enumerate(items):
                title = item.get('title', f"Accessory Recommendation {idx+1}")
                reason = item.get('reason', "This accessory perfectly complements your style and the tones in your photo.")
                quality = item.get('quality', f"{8.0 + (idx * 0.5):.1f}")
                verified = item.get('verified', str(100 + idx * 50))
                
                display_smart_quality_card(title, reason, quality, verified, idx)

if __name__ == "__main__":
    main()
