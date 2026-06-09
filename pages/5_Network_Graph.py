import streamlit as st
import pandas as pd
from pyvis.network import Network
import streamlit.components.v1 as components

st.set_page_config(page_title="Network Graph Explorer", page_icon="🔗")

# ============================
# LOAD DATA
# ============================
df_drugs = pd.read_csv("data/clean_drug_network.csv")
df_targets = pd.read_csv("data/proteins.csv")
df_disease = pd.read_csv("data/drug_disease.csv")
df_organ = pd.read_csv("data/drug_organ_effects.csv")

# ============================
# HEADER
# ============================
st.markdown("<h2 style='color:#1565c0;'>🔗 Network Graph Explorer</h2>", unsafe_allow_html=True)
st.write("Visualize connections between Drugs, Protein Targets, Diseases, and Organ Impact.")
st.write("---")

# ============================
# SELECT DRUG
# ============================
drug_list = df_drugs["drug_name"].tolist()
selected_drug = st.selectbox("Select a drug to generate its network:", drug_list)

if selected_drug:

    # Drug row
    drug_row = df_drugs[df_drugs["drug_name"] == selected_drug].iloc[0]
    drug_id = drug_row["drug_id"]

    # ---------------------------
    # CREATE NETWORK (Upgraded PyVis)
    # ---------------------------
    net = Network(
        height="700px",
        width="100%",
        bgcolor="#ffffff",
        font_color="black"
    )

    # Smooth physics engine
    net.set_options("""
    var options = {
      "nodes": {
        "shape": "dot",
        "size": 20,
        "font": {"size": 20, "face": "Tahoma"},
        "borderWidth": 2
      },
      "edges": {
        "width": 2,
        "arrowStrikethrough": false,
        "smooth": {
          "enabled": true,
          "type": "dynamic"
        }
      },
      "physics": {
        "enabled": true,
        "stabilization": {"iterations": 500},
        "barnesHut": {
          "gravitationalConstant": -35000,
          "centralGravity": 0.2,
          "springLength": 140,
          "springConstant": 0.03,
          "avoidOverlap": 1
        }
      }
    }
    """)

    # Add Drug Node
    net.add_node(
        drug_id,
        label=selected_drug,
        color="#0d47a1",
        shape="ellipse",
        size=35,
        title=f"<b>Drug:</b> {selected_drug}"
    )

    # ============================
    # ADD TARGET NODES
    # ============================
    targets = [t.strip() for t in drug_row["targets"].split(",")]
    target_ids = [t.strip() for t in drug_row["target_ids"].split(",")]
    target_full_names = [t.strip() for t in drug_row["target_full_names"].split(",")]

    for tid, symbol, fullname in zip(target_ids, targets, target_full_names):
        net.add_node(
            tid,
            label=symbol,
            title=f"<b>{symbol}</b><br>{fullname}",
            color="#ef6c00",
            shape="dot",
            size=22
        )
        net.add_edge(drug_id, tid, color="#fb8c00")

    # ============================
    # ADD DISEASE NODES
    # ============================
    diseases = df_disease[df_disease["drug_id"] == drug_id]

    for _, drow in diseases.iterrows():
        dname = drow["disease"]
        nid = f"DZ_{dname}"

        net.add_node(
            nid,
            label=dname,
            color="#7b1fa2",
            shape="box",
            size=22,
            title=f"<b>Disease:</b> {dname}"
        )
        net.add_edge(drug_id, nid, color="#9c27b0")

    # ============================
    # ADD ORGAN NODES
    # ============================
    organs = df_organ[df_organ["drug_id"] == drug_id]

    for _, orow in organs.iterrows():
        organ = orow["organ"]
        oid = f"ORG_{organ}"

        net.add_node(
            oid,
            label=organ,
            color="#c62828",
            shape="diamond",
            size=22,
            title=f"<b>Organ:</b> {organ}"
        )
        net.add_edge(drug_id, oid, color="#e53935")

    # ============================
    # SAVE & DISPLAY GRAPH
    # ============================
    out_path = "graph_output.html"
    net.save_graph(out_path)

    HtmlFile = open(out_path, "r", encoding="utf-8").read()
    components.html(HtmlFile, height=720, scrolling=False)
