"""V1 - gradiente latente por categoria/receita (p_true = y_clean*risk_mod), v7 vs v7.1.
Uso: python experiments/e11_camera_ready/final_round/latent_peaks_by_recipe.py <artifact_dir> <seed>"""
import sys, json, numpy as np
A=sys.argv[1]; seed=int(sys.argv[2]); sys.path.insert(0,A)
from experiments.e10_eaml import scenarios as S
from experiments.k1_generator_correction import genswitch as G
out={}
for v in ("v7","v7_1"):
    G.use(v)
    # recompute p_true by replaying the same generation as generate_seed
    root=np.random.SeedSequence(seed); ss_recipe,ss_gen,ss_obs,ss_resp=root.spawn(4)
    rng_recipe=np.random.default_rng(ss_recipe)
    gen_seeds=np.random.default_rng(ss_gen).integers(0,2**31-1,size=10_000_000)
    import random as R
    idx=0; per={}
    for persona in S.ALL_PERSONAS:
        rm=S._personas.PERSONAS[persona].risk_mod
        for trip in range(20):
            order=list(S.TRIP_SLOTS); rng_recipe.shuffle(order)
            for slot,cat in enumerate(order):
                rec=S.SLOT_POOLS[cat][int(rng_recipe.integers(0,len(S.SLOT_POOLS[cat])))]
                c=int(gen_seeds[idx]); idx+=1; np.random.seed(c); R.seed(c)
                X,_,y,_,meta=S._gen.generate_episode(rec,S.RECIPES_ALL,window=S.WINDOW_T,SENSOR_LEVEL=S.SENSOR_LEVEL)
                pt=np.clip(np.asarray(y,float)*rm,0,1)
                key=f"{meta['categoria']}:{rec}"
                per.setdefault(key,[]).append(float(pt.max()))
    out[v]={k:{"n":len(x),"p10":round(float(np.percentile(x,10)),3),"p50":round(float(np.median(x)),3),"p90":round(float(np.percentile(x,90)),3),"frac>=0.55":round(float(np.mean(np.array(x)>=0.55)),3)} for k,x in sorted(per.items())}
    G.use("v7")
print(json.dumps(out,indent=1))
