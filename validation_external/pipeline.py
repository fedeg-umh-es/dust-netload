import pandas as pd, numpy as np
def perc40(sinnaf, wb=14, wa=15):
    a=sinnaf.values; n=len(a); o=np.full(n,np.nan)
    for i in range(n):
        w=a[max(0,i-wb):min(n,i+wa+1)]; w=w[~np.isnan(w)]
        if len(w): o[i]=np.round(np.percentile(w,40))
    return pd.Series(o,index=sinnaf.index)
def netload(pm10, dust, clip=True):
    """pm10: Serie diaria (NaN si no hay dato); dust: Serie bool (día africano). Devuelve perc40 y polvo neto."""
    pm10=pm10.asfreq('D'); dust=dust.reindex(pm10.index).fillna(False).astype(bool)
    sin=pm10.where(~dust)
    p=perc40(sin)
    nd=(pm10-p).where(dust&pm10.notna())
    if clip: nd=nd.clip(lower=0)
    return p,nd
