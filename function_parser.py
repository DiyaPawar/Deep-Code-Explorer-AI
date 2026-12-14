import os,ast

_cache=None

def extract_functions(p):
    global _cache
    if _cache: return _cache

    res=[]
    for r,_,fs in os.walk(p):
        for f in fs:
            if f.endswith(".py"):
                try:
                    full=os.path.join(r,f)
                    tree=ast.parse(open(full,"r",encoding="utf-8").read())
                    for n in ast.walk(tree):
                        if isinstance(n,ast.FunctionDef):
                            res.append({
                                "name":n.name,
                                "args":[a.arg for a in n.args.args],
                                "file":os.path.relpath(full,p),
                                "lineno":n.lineno,
                                "doc":ast.get_docstring(n)
                            })
                except: pass
    _cache=res
    return res

def find_function(p,q):
    return [f for f in extract_functions(p) if q.lower() in f["name"].lower()]