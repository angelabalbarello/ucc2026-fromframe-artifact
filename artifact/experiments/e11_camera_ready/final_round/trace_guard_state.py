"""V6 - mesmo episodio de trace_a2_episode.py (seed 3001, P02, trip 1, slot 9), registrando o estado
da guarda (somente leitura) antes de cada passo. Logica identica a posthoc.run_a2x."""
import sys
A=sys.argv[1]; sys.path.insert(0,A)
from collections import deque
from experiments.e11_camera_ready import posthoc as P
from edge_runtime import EAML, MHEGScheduler
from edge_runtime.ossl import OSSLayer
from experiments.e10_eaml.arms import build_a2_policy, h_bin, CONFIDENCE, _respond
sd=P.generate(3001); pol=build_a2_policy(P.A2C,P.MH)
for persona,trip,eps in sd.trips():
    if (persona,trip)!=("P02",1): continue
    g=P._guard(pol); ta=0
    for ep in eps:
        mheg=MHEGScheduler(pol); ossl=OSSLayer(pol); eaml=EAML(pol,mheg=mheg); eaml.guard=g
        h=1.0
        for t in range(96):
            d=mheg.decide(float(ep.dx[t]),h)
            if d.compute:
                p=float(ep.p_obs[t]); h=h_bin(p); ev=ossl.materialize(t,d,p_t=p,entropy_t=h,confidence_t=CONFIDENCE)
            else: ev=ossl.materialize(t,d)
            st=(g._active,g._since_last,g._alerts,g._last_response,round(g._last_alert_score,3))
            dec=eaml.step(ev)
            if dec.action=="alert":
                eaml.observe_response(_respond(ep,ta)); ta+=1
            if ep.slot==9 and 84<=t<=92 or (dec.action=="alert"):
                print(ep.slot,t,ep.recipe,d.trigger_reason,round(dec.reused_ratio,3),dec.last_compute_age,round(dec.episode_risk,3),dec.action,dec.guard_blocks,"guard(before)=active,since,alerts,lastresp,lastscore",st)
