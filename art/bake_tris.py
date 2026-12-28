import sprites as sp,re
bad=re.compile('flame|fire|flash|flare|blast',re.I);_t=sp.tris
def tris(n,team):
    keep=sp.serve.model
    def m(d):
        q=keep(d)
        for p in q:p['f']=[f for f in p['f'] if not bad.search(p['name']+' '+f['t'])]
        return q
    sp.serve.model=m
    try:l=list(_t(n,team))
    finally:sp.serve.model=keep
    return l
