import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re

st.set_page_config(page_title="Drug Explorer", page_icon="💊")

# Load data
df = pd.read_csv("data/clean_drug_network.csv")
df_disease = pd.read_csv("data/drug_disease.csv")
df_organ = pd.read_csv("data/drug_organ_effects.csv")

# -------------------------------
# HEADER
# -------------------------------
st.markdown("<h2 style='color:#1565c0;'>💊 Drug Explorer</h2>", unsafe_allow_html=True)
st.write("Search and explore drug details, mechanisms, targets, diseases, organ toxicity, and interactive visual analytics.")

# -------------------------------
# AUTOCOMPLETE SEARCH
# -------------------------------
query = st.text_input("Enter drug name:", placeholder="e.g., Crocin, Ibuprofen, Metformin")

if query:
    results = df[df["all_names"].str.contains(query.lower(), case=False, na=False)]
else:
    results = pd.DataFrame()

# -------------------------------
# RESULTS
# -------------------------------
if not results.empty:
    for _, row in results.iterrows():

        st.write("---")

        # ====================
        # DRUG TITLE
        # ====================
        st.markdown(f"""
            <h3 style='color:#0d47a1;'>{row['drug_name']} <span style='color:#444;'>({row['generic_name']})</span></h3>
            <p style='color:#555;'>Class: <b>{row['drug_class']}</b></p>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        # ==========================
        # CARD — Basic Info
        # ==========================
        with col1:
            st.markdown("""
                <div style="background-color:#e3f2fd; padding:18px; 
                border-radius:12px; border-left: 6px solid #1565c0;">
                    <h4 style='color:#0d47a1;'>📌 Basic Information</h4>
                </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
                <ul>
                    <li><b>Brand Names:</b> {row['brand_names']}</li>
                    <li><b>Drug Class:</b> {row['drug_class']}</li>
                </ul>
            """)

        # ==========================
        # CARD — Mechanism
        # ==========================
        with col2:
            st.markdown("""
                <div style="background-color:#e3f2fd; padding:18px; 
                border-radius:12px; border-left: 6px solid #0d47a1;">
                    <h4 style='color:#0d47a1;'>🧬 Mechanism of Action</h4>
                </div>
            """, unsafe_allow_html=True)

            st.write(row["mechanism"])

        st.write("")

        # ==========================
        # CARD — Targets
        # ==========================
        st.markdown("""
            <div style="background-color:#e3f2fd; padding:18px; 
            border-radius:12px; border-left: 6px solid #0d47a1;">
                <h4 style='color:#0d47a1;'>🎯 Protein Targets</h4>
            </div>
        """, unsafe_allow_html=True)

        targets_df = pd.DataFrame({
            "Target ID": row["target_ids"].split(","),
            "Symbol": row["targets"].split(","),
            "Protein Name": row["target_full_names"].split(",")
        })

        st.dataframe(targets_df)

        # ==========================
        # CARD — Diseases Treated
        # ==========================
        st.markdown("""
            <div style="background-color:#e3f2fd; padding:18px; 
            border-radius:12px; border-left: 6px solid #0d47a1;">
                <h4 style='color:#0d47a1;'>🩺 Diseases Treated</h4>
            </div>
        """, unsafe_allow_html=True)

        disease_rows = df_disease[df_disease["drug_id"] == row["drug_id"]]
        st.dataframe(disease_rows[["disease", "category"]])

        # ==========================
        # CARD — Organ Impact
        # ==========================
        st.markdown("""
            <div style="background-color:#e3f2fd; padding:18px; 
            border-radius:12px; border-left: 6px solid #0d47a1;">
                <h4 style='color:#0d47a1;'>🫀 Organ Impact</h4>
            </div>
        """, unsafe_allow_html=True)

        organ_rows = df_organ[df_organ["drug_id"] == row["drug_id"]]
        st.dataframe(organ_rows[["organ", "effect"]])

        # ==========================
        # CARD — Side Effects | Contra
        # ==========================
        col3, col4 = st.columns(2)

        with col3:
            st.markdown("""
                <div style="background-color:#e3f2fd; padding:18px; 
                border-radius:12px; border-left: 6px solid #0d47a1;">
                    <h4 style='color:#0d47a1;'>⚠️ Side Effects</h4>
                </div>
            """, unsafe_allow_html=True)
            st.write(row["side_effects"])

        with col4:
            st.markdown("""
                <div style="background-color:#e3f2fd; padding:18px; 
                border-radius:12px; border-left: 6px solid #0d47a1;">
                    <h4 style='color:#0d47a1;'>⛔ Contraindications</h4>
                </div>
            """, unsafe_allow_html=True)
            st.write(row["contraindications"])

        # ======================================================================
        # 📊 DRUG-SPECIFIC PLOTLY ANALYTICS
        # ======================================================================
        st.write("---")
        st.markdown("<h2 style='color:#1565c0;'>📊 Drug-Specific Insights</h2>", unsafe_allow_html=True)

        # ------------------------------
        # 1️⃣ ORGAN IMPACT SEVERITY (BAR)
        # ------------------------------
        organ_data = df_organ[df_organ["drug_id"] == row["drug_id"]]

        if not organ_data.empty:

            def risk_to_score(effect):
                text = effect.lower()
                if "severe" in text or "toxicity" in text or "damage" in text:
                    return 3
                if "moderate" in text or "elevated" in text:
                    return 2
                return 1

            organ_data["risk_score"] = organ_data["effect"].apply(risk_to_score)

            fig_org = px.bar(
                organ_data,
                x="organ",
                y="risk_score",
                color="risk_score",
                title="Organ Impact Severity Score (1–3)",
                labels={"risk_score": "Severity Score"}
            )
            st.plotly_chart(fig_org, use_container_width=True)

        # ------------------------------
        # 2️⃣ DISEASE COVERAGE (PIE)
        # ------------------------------
        diseases = df_disease[df_disease["drug_id"] == row["drug_id"]]

        if not diseases.empty:
            fig_dis = px.pie(
                diseases,
                names="disease",
                title="Disease Coverage Distribution"
            )
            st.plotly_chart(fig_dis, use_container_width=True)

        # ------------------------------
        # 3️⃣ TARGET NETWORK GRAPH
        # ------------------------------
        targets = row["targets"].split(",")

        nodes = [{"id": row['drug_name'], "label": row['drug_name'], "color": "#1565c0"}]
        edges = []

        for t in targets:
            nodes.append({"id": t, "label": t, "color": "#0d47a1"})
            edges.append({"source": row['drug_name'], "target": t})

        # Build simple Plotly network layout
        fig_net = go.Figure()

        for node in nodes:
            fig_net.add_trace(go.Scatter(
                x=[0], y=[0],
                mode="markers+text",
                marker=dict(size=20, color=node["color"]),
                text=node["label"],
                textposition="bottom center"
            ))

        fig_net.update_layout(
            title="Drug → Target Interaction Network",
            showlegend=False,
            height=350
        )

        st.plotly_chart(fig_net, use_container_width=True)

        # ------------------------------
        # 4️⃣ TARGET CATEGORY PIE
        # ------------------------------
        def classify_target(symbol):
            s = symbol.lower()
            if "r" in s:
                return "Receptor"
            if "ase" in s:
                return "Enzyme"
            if "t" in s:
                return "Transporter"
            return "Other"

        targets_df = pd.DataFrame({"symbol": targets})
        targets_df["type"] = targets_df["symbol"].apply(classify_target)

        fig_cat = px.pie(
            targets_df,
            names="type",
            title="Target Category Distribution"
        )
        st.plotly_chart(fig_cat, use_container_width=True)

        # ------------------------------
        # 5️⃣ MECHANISM KEYWORD BAR
        # ------------------------------
        mech = row["mechanism"].lower()
        words = re.findall(r"[a-zA-Z]+", mech)

        keywords = ["inhibit", "block", "activate", "reduce", "suppress", "modulate"]

        counts = {k: mech.count(k) for k in keywords}

        fig_kw = px.bar(
            x=list(counts.keys()),
            y=list(counts.values()),
            labels={"x": "Keyword", "y": "Frequency"},
            title="Mechanism Keyword Intensity"
        )
        st.plotly_chart(fig_kw, use_container_width=True)

else:
    if query:
        st.error("No matching drug found.")
