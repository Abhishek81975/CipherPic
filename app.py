import streamlit as st
from PIL import Image
import io
from embed import embed_lsb, extract_lsb

# ---------- Enhanced Custom CSS ----------
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #533a71 100%);
        font-family: 'Inter', sans-serif;
    }
    
    .main-container {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 24px;
        padding: 2rem;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        margin-bottom: 2rem;
    }
    
    .header-section {
        text-align: center;
        margin-bottom: 3rem;
        position: relative;
    }
    
    .main-title {
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 1rem;
        text-shadow: 0 0 30px rgba(102, 126, 234, 0.5);
    }
    
    .subtitle-text {
        font-size: 1.3rem;
        color: rgba(255, 255, 255, 0.8);
        font-weight: 300;
        margin-bottom: 0.5rem;
    }
    
    .feature-badge {
        display: inline-block;
        background: linear-gradient(90deg, #ff6b6b, #ffd93d);
        color: #000;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 0 0.2rem;
    }
    
    .glass-panel {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 2rem;
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    
    .glass-panel:hover {
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.2);
    }
    
    /* ... rest unchanged ... */
    
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        border: none;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
    }
    
    .stTextArea>div>div>textarea {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 12px;
        color: white;
    }
    
    .stFileUploader>div {
        background: rgba(255, 255, 255, 0.05);
        border: 2px dashed rgba(255, 255, 255, 0.3);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .stFileUploader>div:hover {
        border-color: rgba(102, 126, 234, 0.8);
        background: rgba(102, 126, 234, 0.1);
    }
    
    /* footer, menu, deploy button hidden */
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    #MainMenu {visibility: hidden;}
    
    </style>
""", unsafe_allow_html=True)

# ---------- Page Title ----------
st.markdown("<div class='main-title'>🔐 StegaGuard</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle-text'>Hide & Reveal Secrets in Images — Secure & Stylish</div>", unsafe_allow_html=True)

# ---------- Tabs ----------
tab1, tab2 = st.tabs(["📥 Embed Secret", "📤 Extract Secret"])

# ---------- Embed Section ----------
with tab1:
    st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
    uploaded_image = st.file_uploader("Upload an image (JPG or PNG)", type=["png", "jpg", "jpeg"])
    secret_text = st.text_area("Enter your secret message", height=120)
    lsb_count = st.slider("LSB Count", 1, 4, 1, help="Higher values hide more data but may distort image")
    
    if uploaded_image:
        image = Image.open(uploaded_image)
        st.image(image, caption="Original Image", use_column_width=True, output_format="PNG", clamp=True)
        capacity = image.size[0] * image.size[1] * 3 * lsb_count // 8
        st.write(f"🖼 Resolution: {image.size[0]}x{image.size[1]} | Capacity: {capacity} bytes")

    if st.button("Embed Secret"):
        if uploaded_image and secret_text.strip():
            try:
                stego_image = embed_lsb(image, secret_text.encode(), lsb_count)
                buf = io.BytesIO()
                stego_image.save(buf, format="PNG")  # PNG ensures lossless save
                buf.seek(0)
                st.success("✅ Secret embedded successfully!")
                st.image(stego_image, caption="Stego Image Preview", use_column_width=True, output_format="PNG", clamp=True)
                st.download_button("⬇️ Download Stego Image", data=buf, file_name="stego_image.png", mime="image/png")
            except Exception as e:
                st.error(f"❌ Error: {e}")
        else:
            st.warning("⚠️ Please upload an image and enter a secret message first.")
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- Extract Section ----------
with tab2:
    st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
    uploaded_stego = st.file_uploader("Upload a stego image (PNG/JPG)", type=["png", "jpg", "jpeg"], key="extract")
    lsb_count_extract = st.slider("LSB Count for Extraction", 1, 4, 1, key="lsb_extract")
    
    if st.button("Extract Secret"):
        if uploaded_stego:
            try:
                image = Image.open(uploaded_stego)
                payload = extract_lsb(image, lsb_count_extract)
                try:
                    decoded_text = payload.decode()
                    st.success("✅ Secret extracted successfully!")
                    st.text_area("Extracted Message", value=decoded_text, height=120)
                except UnicodeDecodeError:
                    st.warning("⚠️ Extracted data is not plain text — saving as file instead.")
                    st.download_button("⬇️ Download Extracted Data", data=payload, file_name="extracted_payload.bin")
            except Exception as e:
                st.error(f"❌ Error extracting payload: {e}")
        else:
            st.warning("⚠️ Please upload a stego image first.")
    st.markdown("</div>", unsafe_allow_html=True)
