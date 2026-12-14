import os,ast,networkx as nx
from pyvis.network import Network

def extract_imports(fp):
    im=[]
    try:
        tree=ast.parse(open(fp,"r",encoding="utf-8").read())
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):
                im+=[x.name for x in n.names]
            elif isinstance(n,ast.ImportFrom) and n.module:
                im.append(n.module)
    except: pass
    return im

def render_graph(p):
    G=nx.DiGraph()
    found=False

    for r,_,fs in os.walk(p):
        for f in fs:
            if f.endswith(".py"):
                found=True
                full=os.path.join(r,f)
                rel=os.path.relpath(full,p)
                G.add_node(rel)
                for i in extract_imports(full):
                    G.add_edge(rel,i)

    if not found: return None

    net=Network(height="600px",width="100%",directed=True)
    for n in G.nodes: net.add_node(n,label=n)
    for e in G.edges: net.add_edge(e[0],e[1])

    out=os.path.join(p,"graph.html")
    net.save_graph(out)
    return out