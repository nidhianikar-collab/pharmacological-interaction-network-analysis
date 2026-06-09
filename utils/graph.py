from pyvis.network import Network
import networkx as nx

# Create NetworkX graph
G = nx.Graph()

# Add nodes
G.add_node("Crocin", color="#4DA6FF", shape="ellipse", size=30)

genes = ["PTGS1", "PTGS2", "FAAH", "TRPA1"]
symptoms = ["Fever", "Headache", "Mild Pain"]
organ = ["Liver"]

for g in genes:
    G.add_node(g, color="#FF8C00", shape="dot", size=20)
    G.add_edge("Crocin", g, color="#FF8C00")

for s in symptoms:
    G.add_node(s, color="#A64DFF", shape="box", size=18)
    G.add_edge("Crocin", s, color="#A64DFF")

for o in organ:
    G.add_node(o, color="#FF4D4D", shape="diamond", size=22)
    G.add_edge("Crocin", o, color="#FF4D4D")

# Generate PyVis graph
net = Network(height="700px", width="100%", bgcolor="#000000", font_color="white")

net.from_nx(G)

# Better physics layout for aesthetic spacing
net.toggle_physics(True)
net.show("crocin_graph.html")
