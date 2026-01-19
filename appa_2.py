import os
import streamlit as st
import PyPDF2
import requests
import pdfplumber
# ----------------- Streamlit Config -----------------
st.set_page_config(
    page_title="AI Personal Finance Assistant",
    page_icon="💰",
    layout="wide"
)

# ----------------- Custom CSS -----------------
st.markdown("""
<style>
.main-title {
    text-align: center;
    font-size: 34px;
    font-weight: bold;
    color: #4CAF50;
}
.sub-title {
    text-align: center;
    font-size: 18px;
    color: #ddd;
}
.result-card {
    background: rgba(0, 150, 136, 0.1);
    padding: 15px;
    border-radius: 8px;
}
.success-banner {
    background: linear-gradient(to right, #2E7D32, #1B5E20);
    color: white;
    padding: 15px;
    font-size: 18px;
    border-radius: 8px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ----------------- Sidebar -----------------
st.sidebar.title("ℹ️ How to Use")
st.sidebar.write("1️⃣ Upload Paytm PDF")
st.sidebar.write("2️⃣ AI analyzes locally")
st.sidebar.write("3️⃣ Get financial insights")

# ----------------- UI -----------------
st.markdown('<h1 class="main-title">💰 AI-Powered Personal Finance Assistant</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Offline AI using LLaMA 3 (No API, No Cost)</p>', unsafe_allow_html=True)

uploaded_file = st.file_uploader("📂 Upload Paytm Transaction History PDF", type=["pdf"])

# ----------------- PDF Extraction -----------------
def extract_text_from_pdf(uploaded_file):
    """Fast PDF extraction using pdfplumber"""
    text = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()

# ----------------- Ollama AI Call -----------------
def analyze_financial_data(text):
    prompt = f"""
Analyze the following Paytm transaction history and generate financial insights.

{text}

Provide:
1. Monthly income & expenses
2. Unnecessary spending
3. Savings percentage
4. Expense trends
5. Cost control recommendations
6. Category-wise spending breakdown
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )

    if response.status_code == 200:
        return response.json()["response"]
    else:
        return "❌ AI analysis failed. Is Ollama running?"

# ----------------- App Logic -----------------
if uploaded_file:
    temp_path = f"temp_{uploaded_file.name}"

    with open(temp_path, "wb") as f:
        f.write(uploaded_file.read())

    st.success("✅ File uploaded successfully!")

    with st.spinner("📄 Extracting text..."):
        extracted_text = extract_text_from_pdf(temp_path)

    if not extracted_text:
        st.error("⚠️ Could not extract text (scanned PDFs not supported).")
    else:
        with st.spinner("🧠 Analyzing financial data locally..."):
            insights = analyze_financial_data(extracted_text)

        st.subheader("📊 Financial Insights Report")
        st.markdown('<div class="result-card">AI Generated Financial Summary</div>', unsafe_allow_html=True)
        st.write(insights)

        st.markdown('<div class="success-banner">🎉 Analysis Completed!</div>', unsafe_allow_html=True)
        st.balloons()

    os.remove(temp_path)
