import streamlit as st
import pandas as pd

st.set_page_config(page_title="Disease Explorer", page_icon="🩺")

# Load datasets
df_disease = pd.read_csv("data/drug_disease.csv")
df_drugs = pd.read_csv("data/clean_drug_network.csv")

# ==============================
# HEADER
# ==============================
st.markdown("<h2 style='color:#1565c0;'>🩺 Disease Explorer</h2>", unsafe_allow_html=True)
st.write("Explore diseases and discover which drugs treat each condition.")

st.write("---")

# ==============================
# SEARCH BAR
# ==============================
query = st.text_input("Search disease:", placeholder="e.g., Fever, Type 2 Diabetes, Asthma")

if query:
    mask = df_disease["disease"].str.contains(query, case=False, na=False)
    results = df_disease[mask]
else:
    results = pd.DataFrame()

# ==============================
# RESULTS
# ==============================
if not results.empty:

    for disease in results["disease"].unique():
        st.write("---")

        # Subset for this disease
        sub = results[results["disease"] == disease]
        category = sub["category"].iloc[0]

        # -----------------------------
        # DISEASE HEADER CARD
        # -----------------------------
        st.markdown(f"""
            <div style="
                background-color:#e3f2fd;
                padding:20px;
                border-radius:12px;
                border-left: 6px solid #1565c0;
                margin-bottom:10px;
            ">
                <h3 style='color:#0d47a1;'>🦠 {disease}</h3>
                <p style='color:#444; font-size:16px;'>Category: <b>{category}</b></p>
            </div>
        """, unsafe_allow_html=True)

        # -----------------------------
        # DRUGS FOR THIS DISEASE
        # -----------------------------
        st.markdown("<h4 style='color:#0d47a1;'>💊 Drugs Used</h4>", unsafe_allow_html=True)

        drug_ids = sub["drug_id"].unique()
        drug_list = df_drugs[df_drugs["drug_id"].isin(drug_ids)]

        st.dataframe(
            drug_list[["drug_id", "drug_name", "generic_name", "drug_class"]],
            use_container_width=True
        )

else:
    if query:
        st.error("No matching disease found.")
    else:
        st.info("Type a disease name to begin exploring.")
