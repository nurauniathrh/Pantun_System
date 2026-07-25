# ====================================================
# PANTUN THEME CLASSIFIER - TEAM PROTOTYPE
# XLM-R vs MelayuBERT Comparison
# ====================================================

import streamlit as st
import torch
import os
import tempfile
import zipfile
import requests
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import pandas as pd
import numpy as np

# ====================================================
# CONFIGURATION - YOUR GOOGLE DRIVE LINKS
# ====================================================

# Extract file IDs from your Google Drive links
# malaybert: https://drive.google.com/file/d/1U1yrQ0prBYQNiTaxriNvtYKtc5pXiVr0/
# xlm-r: https://drive.google.com/file/d/1eDtizpgDb-WFimlHp1stgutODqEeJJWx/

MALAYBERT_FILE_ID = "1U1yrQ0prBYQNiTaxriNvtYKtc5pXiVr0"
XLMR_FILE_ID = "1eDtizpgDb-WFimlHp1stgutODqEeJJWx"

# Direct download URLs (using Google Drive's direct download)
MALAYBERT_ZIP_URL = f"https://drive.google.com/uc?export=download&id={MALAYBERT_FILE_ID}"
XLMR_ZIP_URL = f"https://drive.google.com/uc?export=download&id={XLMR_FILE_ID}"

# Class names (must match your training)
CLASS_NAMES = [
    'Agama & Spiritual',
    'Budi & Adab',
    'Cinta & Kasih Sayang',
    'Jenaka',
    'Nasihat & Moral',
    'Peribahasa & Kiasan'
]

# Color mapping for themes
THEME_COLORS = {
    'Agama & Spiritual': '#8B008B',  # Dark Magenta
    'Budi & Adab': '#006400',        # Dark Green
    'Cinta & Kasih Sayang': '#DC143C', # Crimson
    'Jenaka': '#FF8C00',             # Dark Orange
    'Nasihat & Moral': '#1E90FF',    # Dodger Blue
    'Peribahasa & Kiasan': '#8B4513' # Saddle Brown
}

# ====================================================
# HELPER FUNCTIONS FOR DOWNLOADING MODELS
# ====================================================

@st.cache_resource
def download_and_extract_model(zip_url, local_dir, model_name):
    """
    Download and extract a model from a ZIP file from Google Drive.
    """
    # Check if model files already exist
    if os.path.exists(os.path.join(local_dir, "config.json")):
        st.info(f"✅ {model_name} model already exists locally")
        return local_dir
    
    # Create directory
    os.makedirs(local_dir, exist_ok=True)
    
    # Download the ZIP file
    with st.spinner(f"📥 Downloading {model_name} model from Google Drive... This may take a few minutes (model size ~500MB)."):
        try:
            # For large files, we need to handle Google Drive's virus scan warning
            session = requests.Session()
            response = session.get(zip_url, stream=True)
            
            # Check if we need to confirm download (Google Drive's virus scan warning)
            if 'confirm' in response.url:
                # Extract confirm token
                import re
                confirm_token = re.search(r'confirm=([^&]+)', response.url)
                if confirm_token:
                    confirm = confirm_token.group(1)
                    download_url = f"https://drive.google.com/uc?export=download&confirm={confirm}&id={XLMR_FILE_ID if 'xlmr' in model_name.lower() else MALAYBERT_FILE_ID}"
                    response = session.get(download_url, stream=True)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as tmp_file:
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                chunk_size = 8192
                
                progress_bar = st.progress(0)
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        tmp_file.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = min(1.0, downloaded / total_size)
                            progress_bar.progress(progress)
                progress_bar.progress(1.0)
                
                zip_path = tmp_file.name
            
            # Extract ZIP
            st.write(f"📦 Extracting {model_name} model...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Get list of files to extract
                file_list = zip_ref.namelist()
                
                # If the zip contains a top-level folder, extract contents directly
                if len(file_list) > 0 and '/' in file_list[0]:
                    # Find the root folder name
                    root_folder = file_list[0].split('/')[0]
                    # Extract all files to the local directory, stripping the root folder
                    for file in file_list:
                        if file.endswith('/'):
                            continue
                        # Remove root folder from path
                        relative_path = '/'.join(file.split('/')[1:])
                        if relative_path:
                            target_path = os.path.join(local_dir, relative_path)
                            os.makedirs(os.path.dirname(target_path), exist_ok=True)
                            with open(target_path, 'wb') as f:
                                f.write(zip_ref.read(file))
                else:
                    # Extract all files directly
                    zip_ref.extractall(local_dir)
            
            # Clean up
            os.unlink(zip_path)
            
            st.success(f"✅ {model_name} model downloaded and extracted successfully!")
            return local_dir
            
        except Exception as e:
            st.error(f"Error downloading {model_name} model: {e}")
            st.info("💡 Alternative: You can manually download the model from Google Drive and place it in the 'models' folder.")
            return None

# ====================================================
# LOAD MODELS
# ====================================================

@st.cache_resource
def load_models():
    """
    Load both XLM-R and MelayuBERT models.
    """
    # Create directories for models
    base_dir = os.path.join(os.getcwd(), "models")
    xlmr_dir = os.path.join(base_dir, "xlmr")
    malaybert_dir = os.path.join(base_dir, "malaybert")
    
    st.write("### 📥 Loading Models...")
    st.write("First time setup will download ~500MB per model. Please be patient.")
    
    # Download models if not exist
    with st.container():
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**🌍 XLM-R Model**")
            xlmr_dir = download_and_extract_model(XLMR_ZIP_URL, xlmr_dir, "XLM-R")
        
        with col2:
            st.write("**🇲🇾 MelayuBERT Model**")
            malaybert_dir = download_and_extract_model(MALAYBERT_ZIP_URL, malaybert_dir, "MelayuBERT")
    
    # Load models
    st.write("### 🔄 Loading Models into Memory...")
    
    models = {}
    
    # Load XLM-R
    with st.spinner("Loading XLM-R model... (this may take a moment)"):
        try:
            if xlmr_dir and os.path.exists(os.path.join(xlmr_dir, "config.json")):
                xlmr_tokenizer = AutoTokenizer.from_pretrained(xlmr_dir)
                xlmr_model = AutoModelForSequenceClassification.from_pretrained(xlmr_dir)
                xlmr_model.eval()
                models['xlmr'] = {
                    'tokenizer': xlmr_tokenizer,
                    'model': xlmr_model
                }
                st.success("✅ XLM-R loaded!")
            else:
                st.error("❌ XLM-R model files not found")
                models['xlmr'] = None
        except Exception as e:
            st.error(f"Error loading XLM-R: {e}")
            models['xlmr'] = None
    
    # Load MelayuBERT
    with st.spinner("Loading MelayuBERT model... (this may take a moment)"):
        try:
            if malaybert_dir and os.path.exists(os.path.join(malaybert_dir, "config.json")):
                malaybert_tokenizer = AutoTokenizer.from_pretrained(malaybert_dir)
                malaybert_model = AutoModelForSequenceClassification.from_pretrained(malaybert_dir)
                malaybert_model.eval()
                models['malaybert'] = {
                    'tokenizer': malaybert_tokenizer,
                    'model': malaybert_model
                }
                st.success("✅ MelayuBERT loaded!")
            else:
                st.error("❌ MelayuBERT model files not found")
                models['malaybert'] = None
        except Exception as e:
            st.error(f"Error loading MelayuBERT: {e}")
            models['malaybert'] = None
    
    return models

# ====================================================
# PREDICTION FUNCTION
# ====================================================

def predict_pantun(text, model_data):
    """
    Predict theme for a given pantun text.
    """
    if model_data is None:
        return None, None, None
    
    tokenizer = model_data['tokenizer']
    model = model_data['model']
    
    try:
        # Tokenize
        inputs = tokenizer(
            text,
            truncation=True,
            max_length=80,
            padding='max_length',
            return_tensors='pt'
        )
        
        # Predict
        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=1)
            pred_idx = torch.argmax(probs, dim=1).item()
            confidence = probs[0][pred_idx].item()
        
        predicted_class = CLASS_NAMES[pred_idx]
        
        # Get all class probabilities
        all_probs = {CLASS_NAMES[i]: float(probs[0][i].item()) for i in range(len(CLASS_NAMES))}
        
        return predicted_class, confidence, all_probs
    except Exception as e:
        st.error(f"Prediction error: {e}")
        return None, None, None

# ====================================================
# STREAMLIT UI
# ====================================================

def main():
    # Page config
    st.set_page_config(
        page_title="Pantun Theme Classifier",
        page_icon="📜",
        layout="wide"
    )
    
    # Custom CSS for better styling
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 1rem;
        }
        .sub-header {
            font-size: 1.2rem;
            color: #666;
            text-align: center;
            margin-bottom: 2rem;
        }
        .prediction-box {
            padding: 1.5rem;
            border-radius: 10px;
            border: 2px solid #ddd;
            margin: 0.5rem 0;
        }
        .model-title {
            font-size: 1.3rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }
        .theme-tag {
            display: inline-block;
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            font-weight: bold;
            color: white;
        }
        .stButton button {
            width: 100%;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Title
    st.markdown('<p class="main-header">📜 Pantun Theme Classifier</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">🌍 XLM-R vs 🇲🇾 MelayuBERT - A Comparative Analysis</p>', unsafe_allow_html=True)
    
    # Sidebar with info
    with st.sidebar:
        st.header("ℹ️ About This Tool")
        st.markdown("""
        This prototype compares two models for Pantun theme classification:
        
        **🌍 XLM-R** (Multilingual Transformer)
        - 550M parameters
        - Trained on 100+ languages
        
        **🇲🇾 MelayuBERT** (Malay-specific BERT)
        - 110M parameters
        - Pre-trained on Malay text
        
        **6 Theme Classes:**
        - Agama & Spiritual
        - Budi & Adab
        - Cinta & Kasih Sayang
        - Jenaka
        - Nasihat & Moral
        - Peribahasa & Kiasan
        """)
        
        st.divider()
        
        st.header("📊 Model Performance")
        perf_data = {
            'Metric': ['Accuracy', 'F1 Macro', 'Macro AUC'],
            'XLM-R': ['94.16%', '0.8811', '0.9664'],
            'MelayuBERT': ['90.44%', '0.8365', '0.9719']
        }
        perf_df = pd.DataFrame(perf_data)
        st.dataframe(perf_df, hide_index=True)
        
        st.divider()
        
        st.header("📝 How It Works")
        st.markdown("""
        1. Enter a pantun with [SEP] between lines
        2. Click "Predict Theme"
        3. See both models' predictions side by side
        4. Compare confidence scores and agreement
        """)
        
        st.divider()
        st.caption("Built with ❤️ for Team Project")
    
    # Main content
    # Load models (with caching)
    models = load_models()
    
    # Check if models loaded successfully
    xlmr_loaded = models.get('xlmr') is not None
    malaybert_loaded = models.get('malaybert') is not None
    
    if not xlmr_loaded and not malaybert_loaded:
        st.error("❌ Both models failed to load. Please check your internet connection and try again.")
        st.info("You can also manually download the model ZIP files and extract them to the 'models' folder.")
        return
    
    # Input section
    st.subheader("✍️ Enter Your Pantun")
    
    # Example pantuns
    examples = [
        ("Contoh 1 - Nasihat", "Kain pelikat kepala dua [SEP] Jahit dengan benang masturi [SEP] Sudah berpakat kita berdua [SEP] Cakap orang jangan peduli"),
        ("Contoh 2 - Agama", "Anak ayam turun sebelas [SEP] Satu mati disambar helang [SEP] Kalau hidup hendak selamat [SEP] Jangan mengikut resmi puyuh"),
        ("Contoh 3 - Budi", "Pucuk manis pucuk pauh [SEP] Dari hutan ke kota [SEP] Budi bahasa amalan mulia [SEP] Hidup bersama sentiasa sejahtera")
    ]
    
    col1, col2, col3 = st.columns(3)
    example_data = {}
    
    with col1:
        if st.button("📝 Nasihat", use_container_width=True):
            st.session_state.user_input = examples[0][1]
            st.session_state.selected_example = examples[0][0]
    with col2:
        if st.button("📝 Agama", use_container_width=True):
            st.session_state.user_input = examples[1][1]
            st.session_state.selected_example = examples[1][0]
    with col3:
        if st.button("📝 Budi & Adab", use_container_width=True):
            st.session_state.user_input = examples[2][1]
            st.session_state.selected_example = examples[2][0]
    
    # Show which example is selected
    if 'selected_example' in st.session_state:
        st.caption(f"🔄 Selected: {st.session_state.selected_example}")
    
    # Text input
    user_input = st.text_area(
        "Or type your own pantun (use [SEP] between lines):",
        value=st.session_state.get('user_input', ''),
        height=120,
        placeholder="Example: Kain pelikat kepala dua [SEP] Jahit dengan benang masturi [SEP] Sudah berpakat kita berdua [SEP] Cakap orang jangan peduli",
        help="Separate each line of the pantun with [SEP]"
    )
    
    # Predict button
    predict_col1, predict_col2, predict_col3 = st.columns([1, 2, 1])
    with predict_col2:
        predict_button = st.button("🔮 Predict Theme", type="primary", use_container_width=True)
    
    # Results
    if predict_button and user_input:
        st.divider()
        st.subheader("🎯 Prediction Results")
        
        # Get predictions from both models
        with st.spinner("Predicting..."):
            xlmr_result = predict_pantun(user_input, models.get('xlmr'))
            malaybert_result = predict_pantun(user_input, models.get('malaybert'))
        
        # Display results side by side
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🌍 XLM-R")
            if xlmr_result[0] is not None:
                pred_class, confidence, probs = xlmr_result
                color = THEME_COLORS.get(pred_class, '#666')
                
                st.markdown(f"""
                <div class="prediction-box" style="border-color: {color};">
                    <div class="model-title">Predicted Theme</div>
                    <div style="font-size: 2rem; font-weight: bold; color: {color};">
                        {pred_class}
                    </div>
                    <div style="margin-top: 0.5rem;">
                        <span style="font-weight: bold;">Confidence:</span> 
                        <span style="font-size: 1.2rem;">{confidence:.2%}</span>
                    </div>
                    <div style="margin-top: 0.3rem;">
                        <progress value="{confidence}" max="1.0" style="width: 100%; height: 10px;"></progress>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show all class probabilities
                with st.expander("📊 View all class probabilities"):
                    for cls, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
                        st.write(f"- {cls}: {prob:.2%}")
            else:
                st.error("❌ XLM-R model not available")
        
        with col2:
            st.markdown("### 🇲🇾 MelayuBERT")
            if malaybert_result[0] is not None:
                pred_class, confidence, probs = malaybert_result
                color = THEME_COLORS.get(pred_class, '#666')
                
                st.markdown(f"""
                <div class="prediction-box" style="border-color: {color};">
                    <div class="model-title">Predicted Theme</div>
                    <div style="font-size: 2rem; font-weight: bold; color: {color};">
                        {pred_class}
                    </div>
                    <div style="margin-top: 0.5rem;">
                        <span style="font-weight: bold;">Confidence:</span> 
                        <span style="font-size: 1.2rem;">{confidence:.2%}</span>
                    </div>
                    <div style="margin-top: 0.3rem;">
                        <progress value="{confidence}" max="1.0" style="width: 100%; height: 10px;"></progress>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show all class probabilities
                with st.expander("📊 View all class probabilities"):
                    for cls, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
                        st.write(f"- {cls}: {prob:.2%}")
            else:
                st.error("❌ MelayuBERT model not available")
        
        # Agreement indicator
        if xlmr_result[0] is not None and malaybert_result[0] is not None:
            st.divider()
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                xlmr_pred = xlmr_result[0]
                malaybert_pred = malaybert_result[0]
                
                if xlmr_pred == malaybert_pred:
                    st.success(f"✅ **Agreement:** Both models predict **{xlmr_pred}**")
                else:
                    st.warning(f"⚠️ **Disagreement:** XLM-R predicts **{xlmr_pred}** while MelayuBERT predicts **{malaybert_pred}**")
    
    elif predict_button and not user_input:
        st.warning("⚠️ Please enter a pantun text first.")
    
    # Footer
    st.divider()
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.caption("📜 Pantun Theme Classification | XLM-R vs MelayuBERT")
        st.caption("Team Project - Comparative Analysis")

if __name__ == "__main__":
    main()