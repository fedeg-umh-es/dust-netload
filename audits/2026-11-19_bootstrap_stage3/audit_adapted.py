"""Stage-3 bootstrap month inventory + exploratory eligible-month bootstrap (ADAPTED copy: repo root auto-located, outputs to --scratch). Logic identical to original/audit.py."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import pandas as pd
import argparse
ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--scratch',required=True); args=ap.parse_args()
repo=next(p for p in Path(__file__).resolve().parents if (p/'PROTOCOLO_v1.0.md').exists())
out=Path(args.scratch); out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(repo))
import analysis_modeled as am
import analysis_real as ar
import modeled_tables27 as t27
models=('emep','chimere','silam','lotos')
with (repo/'results/stage3/results.json').open() as f: saved=json.load(f)
blocks=am.BLOCKS
rng=np.random.default_rng(ar.SEED)
draws=rng.integers(0,84,size=(ar.N_BOOT,84))
weights=np.stack([np.bincount(x,minlength=84) for x in draws])
rows=[]
full=[]
def inspect(support,model,name,d,y):
    usable=d[d.stratum.isin(['high','low'])].dropna(subset=[y])
    n=usable.groupby(['block','stratum']).size().unstack(fill_value=0).reindex(index=blocks,columns=['high','low'],fill_value=0)
    present=set(d.block)
    absent=[b for b in blocks if b not in present]
    empty=n.index[(n.high+n.low)==0].tolist()
    nohigh=n.index[n.high==0].tolist(); nolow=n.index[n.low==0].tolist()
    emptyselect=weights[:,[blocks.index(b) for b in empty]].sum(axis=1)
    base={'soporte':support,'modelo':model,'contraste':name,'meses_sin_filas_tras_prefiltro':len(absent),'meses_sin_observaciones_utiles':len(empty),'meses_sin_high':len(nohigh),'meses_sin_low':len(nolow),'media_selecciones_sin_aporte':float(emptyselect.mean()),'replicas_alguna_sin_aporte':int((emptyselect>0).sum()),'n_high':int(n.high.sum()),'n_low':int(n.low.sum())}
    rows.append(base)
    full.append({**base,'meses_ausentes':absent,'meses_sin_aporte':empty,'meses_sin_high_lista':nohigh,'meses_sin_low_lista':nolow})
    print(support,model,name,'ausentes=',len(absent),'sin_aporte=',len(empty),'sin_high=',len(nohigh),'sin_low=',len(nolow),'selecciones_media=',round(emptyselect.mean(),4),flush=True)
    # Primary and warm: station fixed effects expressed by monthly sufficient statistics.
    if name in ('primary','warm_season'):
        stations=sorted(usable.station.unique()); arrays=[]
        for st in stations:
            g=usable[usable.station==st]
            a=np.zeros((84,4))
            for j,b in enumerate(blocks):
                z=g[g.block==b]; hi=z[z.stratum=='high'][y]; lo=z[z.stratum=='low'][y]
                a[j]=[len(hi),len(lo),hi.sum(),lo.sum()]
            arrays.append(a)
        A=np.stack(arrays,axis=1)
        def calc(W):
            x=np.einsum('rb,bsq->rsq',W,A); nh,nl,sh,sl=[x[:,:,i] for i in range(4)]; nt=nh+nl
            den=np.sum(np.divide(nh*nl,nt,out=np.zeros_like(nt),where=nt!=0),axis=1)
            num=np.sum(np.divide(nl*sh-nh*sl,nt,out=np.zeros_like(nt),where=nt!=0),axis=1)
            valid=(den>0)&(nt>0).all(axis=1)
            return np.divide(num,den,out=np.full(len(W),np.nan),where=valid)
        v=calc(weights); v=v[np.isfinite(v)]
        r=saved['models'][model][name] if support=='7' else saved['sensitivity_27']['models'][model][name]
        eligible=np.array([i for i,b in enumerate(blocks) if b not in empty]); rg=np.random.default_rng(ar.SEED)
        dd=rg.choice(eligible,size=(ar.N_BOOT,len(eligible)),replace=True)
        ww=np.stack([np.bincount(z,minlength=84) for z in dd]); vv=calc(ww); vv=vv[np.isfinite(vv)]
        def ci(x): return {'valid':len(x),'ci90':np.percentile(x,[5,95]).tolist(),'ci95':np.percentile(x,[2.5,97.5]).tolist()}
        base['original_reproducido']=ci(v); base['original_json']={k:r[k] for k in ('ci90','ci95','valid_boot','delta','decision')}; base['solo_meses_utiles_exploratorio']=ci(vv)
        print('  bootstrap',json.dumps({k:base[k] for k in ('original_reproducido','original_json','solo_meses_utiles_exploratorio')}),flush=True)

print('MODELOS 7 ESTACIONES',flush=True)
for m in models:
    d=am.with_errors(pd.read_parquet(repo/f'data/derived/cams_points/day_table_{m}.parquet'))
    for name,df,y in [('primary',d,am.Y),('warm_season',d[d.month.isin(ar.WARM_MONTHS)],am.Y),('month_adjusted',d,am.Y),('excl_dust_gt_pm10',d[~d.dust_gt_pm10],am.Y),('q40',d,'e_q40_w31'),('q30',d,'e_q30_w31'),('window7',d,'e_q50_w7')]: inspect('7',m,name,df,y)
print('CONSTRUYENDO TABLAS 27 EN MEMORIA',flush=True)
tabs=t27.build_tables27()
for m in models:
    d=am.with_errors(tabs[m])
    inspect('27',m,'primary',d,am.Y)
    inspect('27',m,'warm_season',d[d.month.isin(ar.WARM_MONTHS)],am.Y)
pd.DataFrame(rows).to_csv(out/'inventario.csv',index=False)
(out/'detalle_meses.json').write_text(json.dumps(full,indent=2,ensure_ascii=False)+'\n')
print('SHA256 results.json',hashlib.sha256((repo/'results/stage3/results.json').read_bytes()).hexdigest())
