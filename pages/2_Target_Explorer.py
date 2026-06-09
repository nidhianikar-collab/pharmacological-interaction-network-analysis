import streamlit as st
import pandas as pd

st.set_page_config(page_title="Target Explorer", page_icon="🎯")

# Load datasets
df_drugs = pd.read_csv("data/clean_drug_network.csv")
df_proteins = pd.read_csv("data/proteins.csv")

st.markdown("<h2 style='color:#1565c0;'>🎯 Target Explorer</h2>", unsafe_allow_html=True)
st.write("Explore protein targets and discover which drugs interact with each target.")

st.write("---")

# ============================
# SEARCH BAR
# ============================
query = st.text_input("Search target by symbol, ID or name:", placeholder="e.g., PTGS2, COX-2, T002")

if query:
    mask = (
        df_proteins["target_symbol"].str.contains(query, case=False, na=False) |
        df_proteins["target_id"].str.contains(query, case=False, na=False) |
        df_proteins["protein_name"].str.contains(query, case=False, na=False)
    )
    results = df_proteins[mask]
else:
    results = pd.DataFrame()

# ============================
# SHOW RESULTS
# ============================
if not results.empty:

    for _, row in results.iterrows():
        st.write("---")

        # -------------------------
        # TARGET HEADER CARD
        # -------------------------
        st.markdown(f"""
            <div style="
                background-color:#e3f2fd;
                padding:20px;
                border-radius:12px;
                border-left:6px solid #1565c0;
            ">
                <h3 style='color:#0d47a1;'>🔹 {row['target_symbol']} ({row['target_id']})</h3>
                <p style='color:#444; font-size:16px;'><b>{row['protein_name']}</b></p>
            </div>
        """, unsafe_allow_html=True)

        # -------------------------
        # DRUGS LINKED TO THIS TARGET
        # -------------------------
        st.markdown("""
            <h4 style='color:#0d47a1;'>💊 Drugs Acting on This Target</h4>
        """, unsafe_allow_html=True)

        # Filter drugs whose target list includes this protein
        mask_drugs = df_drugs["targets"].str.contains(row["target_symbol"], case=False, na=False)
        drugs_df = df_drugs[mask_drugs]

        st.dataframe(
            drugs_df[["drug_id", "drug_name", "generic_name", "drug_class"]],
            use_container_width=True
        )

else:
    if query:
        st.error("No matching protein target found.")
    else:
        st.info("Type in a target symbol or protein name to begin searching.")
