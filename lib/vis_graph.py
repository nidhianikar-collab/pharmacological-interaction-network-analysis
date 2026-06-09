from streamlit_vis_network import vis_network

def render_vis_graph(G):
    nodes = []
    edges = []

    for node in G.nodes():
        nodes.append({
            "id": node,
            "label": str(node),
            "color": "#1976D2",
            "size": 20,
        })

    for u, v in G.edges():
        edges.append({"from": u, "to": v})

    options = {
        "nodes": {
            "shape": "dot",
            "size": 18,
            "font": {"size": 16}
        },
        "edges": {
            "smooth": True,
            "color": {"color": "#A0A0A0"},
            "width": 1.5
        },
        "physics": {
            "enabled": True,
            "barnesHut": {
                "springLength": 120,
                "avoidOverlap": 1
            }
        },
    }

    vis_network(nodes, edges, options=options, height="600px", key="visgraph")
