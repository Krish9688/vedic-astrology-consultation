# Build the knowledge graph from knowledge/extraction.json (made by extract.py). Standard library only: no LLM, no
# network. Nothing is merged: rules that sound alike stay apart (possible duplicates are in validation/duplicates.md).
# usage: python3 tools/kg/build_graph.py
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graph_view, project_graph  # noqa: E402,E401   the single-file viewer (no CDN) and the map of the code

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(WS, "graphify-out")   # the folder keeps its old name: config, kg.py, the exporters and tests read it
NODE = ("id", "label", "node_type", "attributes")
LINK = ("source", "target", "relation", "role", "weight")


def graph(ext):
    """The extraction as {"nodes", "links"} with the fields its readers use. Raises ValueError if it is not sound."""
    nodes, links = ext["nodes"], ext["edges"]
    bad = [f"node without {f}: {n.get('id')}" for n in nodes for f in NODE[:3] if not n.get(f)]
    bad += [f"link without {f}: {e.get('source')} > {e.get('target')}" for e in links for f in LINK[:3] if not e.get(f)]
    ids = Counter(n.get("id") for n in nodes)
    bad += [f"node id used {c} times: {i}" for i, c in ids.items() if c > 1]
    bad += [f"link to a missing node: {e.get(end)}" for e in links for end in LINK[:2] if e.get(end) not in ids]
    seen = Counter(tuple(e.get(f) for f in LINK[:4]) for e in links)
    bad += [f"link given {c} times: {k[:3]}" for k, c in seen.items() if c > 1]
    if bad:
        raise ValueError(f"{len(bad)} problems in the extraction:\n" + "\n".join(bad[:30]))
    return {"nodes": [{f: n[f] for f in NODE if f in n} for n in nodes],
            "links": [{f: e[f] for f in LINK if f in e} for e in links]}


def main():
    with open(os.path.join(WS, "knowledge", "extraction.json"), encoding="utf-8") as f:
        ext = json.load(f)
    try:
        g = graph(ext)
    except ValueError as e:
        sys.exit(str(e))
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "graph.json")
    with open(dst + ".new", "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(dst + ".new", dst)  # atomic: readers never see a half-written graph
    graph_view.write_knowledge(dst, os.path.join(OUT, "graph.html"), WS)
    project_graph.generate(WS, OUT, "workspace", graph_view.SWITCH_PROJECT)
    print(f"graph: {len(g['nodes'])} nodes, {len(g['links'])} edges → {OUT}")


if __name__ == "__main__":
    main()
