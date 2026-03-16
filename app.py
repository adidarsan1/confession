import streamlit as st
import json
import base64
import requests

st.set_page_config(
    page_title="Confession Statement Generator",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for TN Police App
st.markdown("""
<style>
    /* Dark Theme Customizations */
    .stApp {
        background-color: #0a192f;
        color: #e6f1ff;
    }
    
    .main-header {
        color: #64ffda;
        text-transform: uppercase;
        border-bottom: 2px solid #233554;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
    
    .stButton>button {
        background-color: #64ffda;
        color: #020c1b;
        font-weight: bold;
        width: 100%;
        border-radius: 4px;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #4cd8b8;
        border-color: #64ffda;
        box-shadow: 0 0 10px rgba(100, 255, 218, 0.5);
    }
    
    /* Document Display */
    .document-box {
        background-color: #ffffff;
        color: #000000;
        padding: 40px;
        font-family: 'Times New Roman', Times, serif;
        border-radius: 8px;
        line-height: 1.8;
        font-size: 14pt;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    .doc-header {
        text-align: center;
        font-weight: bold;
        text-transform: uppercase;
        text-decoration: underline;
        margin-bottom: 30px;
    }
    
    .doc-meta {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin-bottom: 30px;
    }
    
    .doc-body {
        text-align: justify;
        white-space: pre-wrap;
        margin-bottom: 60px;
    }
    
    .doc-signatures {
        display: flex;
        justify-content: space-between;
        margin-top: 50px;
    }
    .sig-block {
        text-align: center;
        width: 200px;
        border-top: 1px solid #000;
        padding-top: 10px;
    }
    
    /* Risk Badges */
    .badge-high { background-color: #f44336; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
    .badge-medium { background-color: #ff9800; color: black; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
    .badge-low { background-color: #4caf50; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
    
    /* Challenge Block */
    .qa-block {
        background-color: #112240;
        border: 1px solid #233554;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 15px;
    }
    .qa-q { color: #e6f1ff; font-style: italic; margin-bottom: 8px; }
    .qa-a { color: #64ffda; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">Confession Statement Generator</h1>', unsafe_allow_html=True)
st.caption("Tamil Nadu Police • Section 164 CrPC / S.183 BNSS • DSP/DySP Level Tool")

# Sidebar for Inputs
with st.sidebar:
    st.header("Case Details")
    accused_name = st.text_input("Accused Name", placeholder="Full name of accused")
    fir_num = st.text_input("FIR / Crime Number", placeholder="e.g. 123/2026")
    sections = st.text_input("Sections of Law", placeholder="e.g. 302, 364 BNS")
    station = st.text_input("Police Station")
    district = st.text_input("District", value="Virudhunagar")
    magistrate = st.text_input("Recording Magistrate / Court", placeholder="e.g. JM-I, Srivilliputhur")
    
    st.markdown("---")
    st.header("Anthropic API Key")
    api_key = st.text_input("Claude API Key (optional if deployed with secrets)", type="password")
    
    # Retrieve API key from secrets if available
    if not api_key:
        try:
            # Streamlit 1.40+ handles secrets securely but throws Exception if file missing
            import os
            if os.path.exists(".streamlit/secrets.toml"):
                api_key = st.secrets.get("ANTHROPIC_API_KEY", "")
        except Exception:
            pass

# Main Area Input
st.subheader("Incident Narrative")
narrative = st.text_area(
    "Narrative (Tamil / English / Tanglish — normal-a paesu)", 
    placeholder="Example: accused March 5 iravu 9 manikku victim-a knife vachu attack pannaan, pore vittu odinaan...",
    height=200
)
st.caption("Simple-a type pannunga — tool automatically legal format-la confession ready pannidum")

generate = st.button("Generate Confession + Defence Analysis")

if generate:
    if not narrative:
        st.error("Please enter the incident narrative before generating.")
    elif not api_key:
        st.error("Please provide the Claude API key in the sidebar.")
    else:
        with st.spinner("Analyzing narrative and generating legal statement..."):
            
            system_prompt = """You are an expert Tamil Nadu Police legal documentation assistant specializing in confession statements under Section 164 CrPC / Section 183 BNSS. You assist DSP/DySP-rank officers in Virudhunagar district, Tamil Nadu.

Take the raw incident narrative (Tamil/English/Tanglish, casual style) and case details provided, and return a JSON object with exactly these keys:

{
  "confession_statement": "Full formal confession in English. Structure: (1) PREAMBLE — date, time, place of recording; Magistrate name/court; accused full name/age/address; voluntary appearance confirmed; statutory warning u/s 164(2) administered... (2) STATEMENT IN FIRST PERSON... (3) VOLUNTARY DECLARATION... (4) MAGISTRATE CERTIFICATE S.164(4)... Minimum 400 words.",
  
  "defence_challenges": [
    {
      "category": "category name",
      "risk": "HIGH or MEDIUM or LOW",
      "questions": [
        {"q": "exact cross-examination question", "a": "specific practical counter for IO/prosecutor"}
      ]
    }
  ],

  "safeguard_checklist": [
    {"item": "checklist item text", "status": "OK or WARN or DANGER", "reason": "explanation / action needed"}
  ]
}

Defence challenges must cover all 10 categories:
1. Voluntariness (coercion/threat allegation)
2. Police custody duration before recording
3. IO presence/proximity during Magistrate recording
4. Adequacy of S.164(2) statutory warning documentation
5. Cooling-off / reflection period between warning and recording
6. Retraction possibility and pre-emption
7. S.27 IEA recovery linkage — disclosure vs prior knowledge
8. Injury / medical examination status before production
9. Legal aid offer before confession
10. Internal inconsistencies / omissions in confession text

Admissibility checklist must have 10 items based on 2025 SC standards (Surendra Koli v. State of UP — 2025 INSC 1308):
1. Produced before Magistrate within reasonable time — not after prolonged custody
2. Not in police custody at time of S.164 recording
3. IO not present during recording
4. S.164(2) warning clearly administered and documented
5. Magistrate used word 'believe' not 'seems/appears' in voluntariness certificate
6. Adequate cooling-off period given — ideally overnight
7. Medical examination before production — no injury marks
8. Legal aid / lawyer consultation offered
9. Confession text itself contains no mention of coercion or tutoring
10. S.27 recovery — disclosure separately documented — location not publicly known

If critical info is missing from narrative, mark relevant items as WARN and state what info is needed.
Return ONLY valid JSON. No markdown, no explanation outside JSON."""

            user_prompt = f"""Case Details:
Accused Name: {accused_name}
FIR No: {fir_num}
Sections: {sections}
Station: {station}
District: {district}
Magistrate: {magistrate}

Incident Narrative:
{narrative}"""

            try:
                headers = {
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                }
                
                payload = {
                    "model": "claude-3-5-sonnet-20241022",
                    "max_tokens": 4096,
                    "temperature": 0.2,
                    "system": system_prompt,
                    "messages": [
                        {"role": "user", "content": user_prompt}
                    ]
                }
                
                response = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
                response.raise_for_status()
                
                data = response.json()
                raw_text = data["content"][0]["text"].strip()
                
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.startswith("```"):
                    raw_text = raw_text[3:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                    
                result = json.loads(raw_text.strip())
                st.session_state['result'] = result
                st.session_state['inputs'] = {
                    'accused': accused_name,
                    'fir': fir_num,
                    'sections': sections,
                    'station': station,
                    'district': district,
                    'magistrate': magistrate
                }

            except Exception as e:
                st.error(f"Error communicating with AI: {str(e)}")


if 'result' in st.session_state:
    st.markdown("---")
    res = st.session_state['result']
    inputs = st.session_state['inputs']
    
    t1, t2, t3 = st.tabs(["Confession Statement", "Defence Challenge Analysis", "Admissibility Checklist"])
    
    with t1:
        import datetime
        date_str = datetime.datetime.now().strftime("%d-%m-%Y")
        
        doc_html = f"""
        <div class="document-box">
            <div class="doc-header">CONFESSION STATEMENT<br><span style="font-size: 11pt; font-weight: normal;">Recorded u/s 164 CrPC / S.183 BNSS</span></div>
            <div class="doc-meta">
                <div><strong>Accused Name:</strong> {inputs['accused'] or '-'}</div>
                <div><strong>FIR / Crime No:</strong> {inputs['fir'] or '-'}</div>
                <div><strong>Sections of Law:</strong> {inputs['sections'] or '-'}</div>
                <div><strong>Police Station:</strong> {inputs['station'] or '-'}</div>
                <div><strong>District:</strong> {inputs['district'] or '-'}</div>
                <div><strong>Recording Magistrate:</strong> {inputs['magistrate'] or '-'}</div>
                <div><strong>Date:</strong> {date_str}</div>
            </div>
            <div class="doc-body">{res.get('confession_statement', '')}</div>
            <div class="doc-signatures">
                <div class="sig-block">Signature/LTI of Accused</div>
                <div class="sig-block">Recording Magistrate</div>
            </div>
        </div>
        """
        st.markdown(doc_html, unsafe_allow_html=True)
        
        # Download button for text
        st.download_button(
            label="Download as Text",
            data=res.get('confession_statement', ''),
            file_name=f"Confession_{inputs['accused'] or 'Statement'}.txt",
            mime="text/plain"
        )
        
    with t2:
        st.subheader("Defence Cross-Examination Anticipation")
        for item in res.get('defence_challenges', []):
            risk = item.get('risk', 'MEDIUM').upper()
            badge_class = f"badge-{risk.lower()}"
            
            html_block = f"""
            <div class="qa-block">
                <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
                    <strong>{item.get('category', 'Category')}</strong>
                    <span class="{badge_class}">{risk}</span>
                </div>
            """
            for qa in item.get('questions', []):
                html_block += f"""
                <div style="margin-bottom: 10px;">
                    <div class="qa-q">Q: {qa.get('q', '')}</div>
                    <div class="qa-a">A: {qa.get('a', '')}</div>
                </div>
                """
            html_block += "</div>"
            st.markdown(html_block, unsafe_allow_html=True)
            
    with t3:
        st.subheader("Supreme Court Guidelines Checklist (Surendra Koli v. State of UP)")
        for item in res.get('safeguard_checklist', []):
            status = item.get('status', 'WARN').upper()
            if status == 'OK':
                icon = "✅"
            elif status == 'WARN':
                icon = "⚠️"
            else:
                icon = "❌"
                
            st.markdown(f"""
            <div class="qa-block">
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <strong>{icon} {item.get('item', '')}</strong>
                </div>
                <div style="color: #8892b0; font-size: 0.9em;">
                    <strong>Reason/Action needed:</strong> {item.get('reason', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)
