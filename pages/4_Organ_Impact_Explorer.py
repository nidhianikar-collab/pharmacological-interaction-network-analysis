import streamlit as st
import pandas as pd
from streamlit.components.v1 import html as st_html

st.set_page_config(page_title="Organ Impact Explorer", page_icon="🫀")

# Load datasets
df_organ = pd.read_csv("data/drug_organ_effects.csv")
df_drugs = pd.read_csv("data/clean_drug_network.csv")

# ----------------------------------------------------
# RISK DETECTION LOGIC
# ----------------------------------------------------
def get_risk_level(text):
    t = text.lower()

    high = ["toxicity", "damage", "failure", "severe", "danger", "risk", "hepato", "renal", "cardiac arrest"]
    medium = ["irritation", "inflammation", "moderate", "elevated", "increased"]
    low = ["mild", "slight", "safe", "tolerated"]

    if any(w in t for w in high):
        return "High"
    elif any(w in t for w in medium):
        return "Medium"
    elif any(w in t for w in low):
        return "Low"
    else:
        return "Medium"  # default


def risk_color(level):
    return {
        "High": "#b71c1c",
        "Medium": "#ff8f00",
        "Low": "#2e7d32"
    }[level]


# ----------------------------------------------------
# HEADER
# ----------------------------------------------------
st.markdown("<h2 style='color:#1565c0;'>🫀 Organ Impact Explorer</h2>", unsafe_allow_html=True)
st.write("Explore organ-specific drug effects, risks, and toxicity levels.")
st.write("---")

# ----------------------------------------------------
# FILTERS
# ----------------------------------------------------
colA, colB, colC = st.columns(3)

organ_query = colA.text_input("Search organ:", placeholder="Liver, Kidney, Heart, Lungs")
risk_filter = colB.selectbox("Risk Level Filter:", ["All", "High", "Medium", "Low"])
drug_class_filter = colC.selectbox(
    "Filter by Drug Class:",
    ["All"] + sorted(df_drugs["drug_class"].unique())
)

# ----------------------------------------------------
# FILTERING
# ----------------------------------------------------
results = df_organ.copy()

if organ_query:
    results = results[results["organ"].str.contains(organ_query, case=False, na=False)]

if results.empty:
    st.error("No matching organ results found.")
    st.stop()

# Add risk level
results["risk"] = results["effect"].apply(get_risk_level)

# Merge with drug details
merged = pd.merge(results, df_drugs, on="drug_id", how="left")
merged = merged.rename(columns={
    "drug_name_x": "drug_name",
    "drug_name_y": "drug_name_full"
})

# Apply filters
if drug_class_filter != "All":
    merged = merged[merged["drug_class"] == drug_class_filter]

if risk_filter != "All":
    merged = merged[merged["risk"] == risk_filter]

if merged.empty:
    st.warning("No results after applying filters.")
    st.stop()

# ----------------------------------------------------
# DISPLAY RESULTS – ORGAN SECTIONS
# ----------------------------------------------------
for organ in merged["organ"].unique():

    st.write("---")
    org_block = merged[merged["organ"] == organ]

    # Organ Section Header
    organ_header = f"""
    <div style="
        background-color:#e3f2fd;
        padding:20px;
        border-radius:12px;
        border-left:6px solid #1565c0;
        margin-bottom:18px;
    ">
        <h3 style="color:#0d47a1; margin:0;">🫀 {organ}</h3>
        <p style="color:#444; margin:4px 0 0;">Drugs that affect this organ</p>
    </div>
    """

    st_html(organ_header, height=120)

    # -------------------------
    # Drug Cards Using Pure HTML (100% NO CODE BLOCKS)
    # -------------------------
    for idx, row in org_block.iterrows():

        risk = row["risk"]
        color = risk_color(risk)

        drug_card = f"""
        <div style="
            background-color:#f5f5f5;
            border-left: 6px solid {color};
            padding:18px;
            border-radius:12px;
            margin-bottom:18px;
        ">
            <h4 style="margin:0; color:#0d47a1;">💊 {row['drug_name_full']}</h4>

            <p style="margin:6px 0; color:#555;">
                Class: <b>{row['drug_class']}</b>
            </p>

            <p style="margin:10px 0;">
                <b>Effect:</b> {row['effect']}
            </p>

            <span style="
                background:{color};
                padding:6px 14px;
                color:white;
                border-radius:8px;
                font-weight:bold;
                font-size:14px;
            ">
                Risk Level: {risk}
            </span>
        </div>
        """

        st_html(drug_card, height=200)
