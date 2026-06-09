import streamlit as st
import pandas as pd
from groq import Groq
from pyvis.network import Network
import streamlit.components.v1 as components
from streamlit_js_eval import streamlit_js_eval

# -------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------
st.set_page_config(page_title="Drug Intelligence Dashboard", layout="wide")

# -------------------------------------------------------
# VANTA BACKGROUND
# -------------------------------------------------------
# -------------------------------------------------------
# VANTA BACKGROUND (CDN LOADER)
# -------------------------------------------------------
import requests

# -------------------------------------------------------
# VANTA BACKGROUND (INLINE FETCH)
# -------------------------------------------------------
# Fetch JS from CDN and inject inline to ensure execution
@st.cache_resource
def get_vanta_js():
    try:
        three = requests.get("https://cdnjs.cloudflare.com/ajax/libs/three.js/r121/three.min.js").text
        vanta = requests.get("https://cdnjs.cloudflare.com/ajax/libs/vanta/0.5.24/vanta.waves.min.js").text
        return three, vanta
    except Exception as e:
        print(f"Error fetching Vanta: {e}")
        return "", ""

three_js, vanta_js = get_vanta_js()

vanta_code = f"""
<style>
#vanta-canvas {{
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: -1;
}}
#vanta-debug {{
    position: fixed;
    top: 10px;
    left: 10px;
    background: rgba(0,0,0,0.8);
    color: #fff;
    padding: 10px;
    border-radius: 5px;
    z-index: 999999;
    font-family: monospace;
    font-size: 12px;
    pointer-events: none;
}}
/* Make Streamlit UI Transparent */
.stApp, [data-testid="stAppViewContainer"], .main, header {{
    background: transparent !important;
    background-color: transparent !important;
}}
[data-testid="stSidebar"] {{
    background: rgba(255, 255, 255, 0.1) !important;
    backdrop-filter: blur(10px);
}}
.block-container {{
    padding-top: 2rem;
}}
</style>

<div id="vanta-canvas"></div>
<div id="vanta-debug">Injecting Scripts...</div>

<script>
{three_js}
</script>

<script>
{vanta_js}
</script>

<script>
window.addEventListener('DOMContentLoaded', () => {{
    const dbg = document.getElementById("vanta-debug");
    setTimeout(() => {{
        if (window.VANTA) {{
            try {{
                VANTA.WAVES({{
                    el: "#vanta-canvas",
                    mouseControls: true,
                    touchControls: true,
                    gyroControls: false,
                    minHeight: 200.00,
                    minWidth: 200.00,
                    scale: 1.00,
                    scaleMobile: 1.00,
                    color: 0x8985a7,
                    waveSpeed: 0.8
                }});
                if(dbg) {{
                    dbg.innerText = "VANTA SUCCESS!";
                    dbg.style.background = "green";
                    setTimeout(() => dbg.style.opacity = 0, 2000);
                }}
            }} catch (e) {{
                if(dbg) dbg.innerText = "VANTA ERROR: " + e.message;
            }}
        }} else {{
             if(dbg) dbg.innerText = "VANTA ERROR: Globals missing";
        }}
    }}, 1000);
}});
</script>
"""

# Only inject if we have code
if three_js and vanta_js:
    st.markdown(vanta_code, unsafe_allow_html=True)
else:
    st.error("Could not fetch Vanta scripts. Please check internet connection.")




# -------------------------------------------------------
# GLASS UI STYLING
# -------------------------------------------------------
st.markdown("""
<style>
/* Glass cards */
.glass-card {
    background: rgba(255,255,255,0.45);
    padding: 25px;
    border-radius: 16px;
    margin-bottom: 20px;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

/* Chat button */
.chatbot-button {
    position: fixed;
    bottom: 28px;
    right: 28px;
    width: 65px;
    height: 65px;
    background: linear-gradient(135deg, #8C4ADE, #B57EDC);
    border-radius: 50%;
    color: white;
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 30px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.25);
    cursor: pointer;
    z-index: 9999;
}

/* Chat window */
.chat-window {
    position: fixed;
    bottom: 110px;
    right: 35px;
    width: 350px;
    height: 480px;
    background: rgba(255,255,255,0.92);
    border-radius: 18px;
    padding: 15px;
    display: none;
    flex-direction: column;
    z-index: 9998;
}

.chat-window.show { display: flex; }

.message-user {
    background: #8C4ADE;
    color: white;
    padding: 9px 14px;
    border-radius: 14px;
    margin: 6px 0;
    align-self: flex-end;
}

.message-bot {
    background: #F0E5FF;
    color: #6D41A1;
    padding: 9px 14px;
    border-radius: 14px;
    margin: 6px 0;
    align-self: flex-start;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------
df_drugs = pd.read_csv("data/clean_drug_network.csv")
df_disease = pd.read_csv("data/drug_disease.csv")
df_organ = pd.read_csv("data/drug_organ_effects.csv")

# -------------------------------------------------------
# SEARCH
# -------------------------------------------------------
st.write("## 🔍 Search for a Drug")

query = st.text_input("Enter drug name...")

results = (
    df_drugs[df_drugs["all_names"].astype(str).str.contains(query.lower(), case=False, na=False)]
    if query else pd.DataFrame()
)

if results.empty and query:
    st.warning("No matching drug found.")

# -------------------------------------------------------
# SUMMARY + NETWORK GRAPH
# -------------------------------------------------------
if not results.empty:
    row = results.iloc[0]

    st.write("## 📌 Drug Summary")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            f"<div class='glass-card'><h4>💊 Drug</h4><b>{row['drug_name']}</b><br>"
            f"Generic: {row['generic_name']}<br>Class: {row['drug_class']}</div>",
            unsafe_allow_html=True
        )

    with c2:
        mech = str(row["mechanism"])
        mech_display = f"{mech[:200]}..." if len(mech) > 200 else mech
        st.markdown(
            f"<div class='glass-card'><h4>🧬 Mechanism</h4>{mech_display}</div>",
            unsafe_allow_html=True
        )

    with c3:
        targets_count = len([t for t in str(row["targets"]).split(",") if t.strip()])
        diseases_count = len(df_disease[df_disease["drug_id"] == row["drug_id"]])
        organs_count = len(df_organ[df_organ["drug_id"] == row["drug_id"]])

        st.markdown(
            f"<div class='glass-card'><h4>📊 Quick Stats</h4>"
            f"Targets: {targets_count}<br>"
            f"Diseases: {diseases_count}<br>"
            f"Organs: {organs_count}</div>",
            unsafe_allow_html=True
        )

    # Network graph
    st.write("## 🌐 Network Graph")
    net = Network(height="500px", width="100%", bgcolor="white", directed=False)

    drug_name = row["drug_name"]
    net.add_node(drug_name, color="#8C4ADE", size=30, label=drug_name)

    for t in str(row["targets"]).split(","):
        t = t.strip()
        if t:
            net.add_node(t, color="#C69CFF", size=15, label=t)
            net.add_edge(drug_name, t)

    for o in df_organ[df_organ["drug_id"] == row["drug_id"]]["organ"].unique():
        o = o.strip()
        if o:
            net.add_node(o, color="#FF91A4", size=15, label=o)
            net.add_edge(drug_name, o)

    net.save_graph("graph.html")
    components.html(open("graph.html").read(), height=550)

# -------------------------------------------------------
# CHATBOT SYSTEM
# -------------------------------------------------------
try:
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
except Exception:
    st.warning("Groq API Key not found in st.secrets. Chatbot will be disabled.")
    client = None

def get_context(message):
    ctx = ""
    for name in df_drugs["drug_name"].unique():
        if name.lower() in message.lower():
            r = df_drugs[df_drugs["drug_name"] == name].iloc[0]
            ctx += f"""
Drug: {r['drug_name']}
Mechanism: {r['mechanism']}
Targets: {r['targets']}
Side Effects: {r['side_effects']}
Contraindications: {r['contraindications']}
"""
    return ctx

def reply(msg):
    if not client:
        return "I am currently offline (API Key Missing)."
    ctx = get_context(msg)
    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a helpful medical assistant."},
            {"role": "user", "content": msg + "\n\n" + ctx}
        ]
    )
    return res.choices[0].message.content

# Chat state
if "chat" not in st.session_state:
    st.session_state.chat = []

# Receive JS message
js_result = streamlit_js_eval(
    js_expressions={"message": "window.sentMessage"},
    key="msg_key"
)

msg = ""
if js_result and isinstance(js_result, dict):
    msg = js_result.get("message", "")

if msg:
    st.session_state.chat.append(("user", msg))
    st.session_state.chat.append(("bot", reply(msg)))

chat_html = "".join(
    f"<div class='message-{role}'>{text}</div>"
    for role, text in st.session_state.chat
)

# Chat UI
chat_template = """
<div class="chat-window" id="chat-window">
    <div class="chat-body" id="chat-body" style="flex-grow:1; overflow-y:auto; margin-bottom:10px;">
        <!-- CHAT_HTML -->
    </div>
    <div style="display:flex; gap:5px;">
        <input id="chat-text" placeholder="Ask something..." 
            style="width:100%; padding:10px; border-radius:8px; border:1px solid #ccc;">
        <button onclick="sendChat()" 
            style="padding:10px 15px; border-radius:8px; background:#8C4ADE; color:white; border:none;">
            Send
        </button>
    </div>
</div>

<div class="chatbot-button" 
     onclick="document.getElementById('chat-window').classList.toggle('show')">💬</div>

<script>
function sendChat() {
    let txt = document.getElementById("chat-text");
    let msg = txt.value.trim();
    if (!msg) return;

    window.sentMessage = msg;
    txt.value = "";

    window.parent.postMessage(
        {isStreamlitMessage: true, type: "streamlit:rerun"},
        "*"
    );
}

const chatBody = document.getElementById("chat-body");
if (chatBody) {
    chatBody.scrollTop = chatBody.scrollHeight;
}
</script>
"""

st.markdown(chat_template.replace("<!-- CHAT_HTML -->", chat_html), unsafe_allow_html=True)

























# build_embeddings.py

from sentence_transformers import SentenceTransformer
import faiss

# 1. Load Model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# 2. Create Combined Text for Richer Context
df["combined"] = (
    df["tool_description"].astype(str) + " " +
    df["reason"].astype(str) + " " +
    df["category"].astype(str) + " " +
    df["keywords"].astype(str) + " " +
    df["cost"].astype(str)
)

# 3. Generate Embeddings & Build Index
embeddings = model.encode(df["combined"].tolist(), convert_to_numpy=True)

dimension = 384
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)

















# utils/recommendation_engine.py

def recommend(user_query, cost_filter=None, min_user_score=0, min_efficiency=0):
    # 1. Retrieve Candidates
    retrieved = rag_search(user_query, top_k=30)
    
    # 2. Infer Category (Majority Vote)
    top_5 = retrieved.head(5)
    predicted_category = top_5["category"].mode()[0]

    # ... Filtering Logic ...

    # 3. Scoring & Boosting
    for entry in filtered:
        score = 0.0
        
        # Trusted Tool Boost
        if entry["best_tool"] in CATEGORY_BOOST.get(predicted_category, []):
            score += 1.0

        # Keyword Match Boost
        if any(word.lower() in entry["tool_description"].lower() 
               for word in user_query.split()):
            score += 0.5

        # Quality/User Score Boost
        score += (entry.get("user_score", 0) / 20.0)









# train_classifier.py

from transformers import TrainingArguments

training_args = TrainingArguments(
    output_dir="models/classifier_model/",
    learning_rate=3e-5,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    num_train_epochs=3,
    weight_decay=0.01,
    eval_strategy="epoch"
)
