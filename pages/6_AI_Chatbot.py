import streamlit as st
import pandas as pd
from groq import Groq

# Load Groq API key
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# Load datasets
df_drugs = pd.read_csv("data/clean_drug_network.csv")
df_disease = pd.read_csv("data/drug_disease.csv")
df_organ = pd.read_csv("data/drug_organ_effects.csv")

st.set_page_config(page_title="AI Drug Assistant", page_icon="🤖")

st.markdown("<h2 style='color:#1565c0;'>🤖 AI Drug Assistant (Powered by Groq Llama-3)</h2>", unsafe_allow_html=True)
st.write("Ask anything about drugs, protein targets, diseases, toxicity, organ impact, and more.")

# ----------------------------------------
# Chat history memory
# ----------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ----------------------------------------
# Fetch relevant drug data
# ----------------------------------------
def get_drug_info(drug_name):
    drug_name = drug_name.lower().strip()
    match = df_drugs[df_drugs["all_names"].str.contains(drug_name, case=False, na=False)]

    if match.empty:
        return None

    row = match.iloc[0]

    organs = df_organ[df_organ["drug_id"] == row["drug_id"]]
    diseases = df_disease[df_disease["drug_id"] == row["drug_id"]]

    info = f"""
Drug Name: {row['drug_name']}
Generic Name: {row['generic_name']}
Class: {row['drug_class']}
Mechanism: {row['mechanism']}
Targets: {row['targets']}
Side Effects: {row['side_effects']}
Contraindications: {row['contraindications']}

Diseases Treated:
{", ".join(diseases['disease']) if not diseases.empty else "Not listed"}

Organ Effects:
{organs[['organ', 'effect']].to_string(index=False) if not organs.empty else "None"}
"""
    return info

# ----------------------------------------
# Generate AI response using Groq
# ----------------------------------------
def generate_ai_reply(prompt):
    extracted_info = ""

    for name in df_drugs["drug_name"].unique():
        if name.lower() in prompt.lower():
            info = get_drug_info(name)
            if info:
                extracted_info += f"\n\n[Relevant drug data: {name}]\n{info}"

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # FREE model
        messages=[
            {"role": "system", "content": 
             "You are a medical AI assistant. Use the retrieved drug data when answering. "
             "Explain clearly, safely, and avoid giving medical instructions."},
            {"role": "user", "content": prompt + extracted_info}
        ],
    )

    return completion.choices[0].message.content

# ----------------------------------------
# User input
# ----------------------------------------
prompt = st.chat_input("Ask about any drug…")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        reply = generate_ai_reply(prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.write(reply)
