"""V2 - rastreamento real de um episodio A2 (holdout, gerador v7), frames em torno
do primeiro pedido de refresh seguido de alerta. Uso: python experiments/e11_camera_ready/final_round/trace_a2_episode.py <artifact> <seed> <persona> <trip> <slot>"""
import sys, csv, json
A=sys.argv[1]; sys.path.insert(0,A)
from experiments.e11_camera_ready import posthoc as P
seed,per,trip,slot=int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
sd=P.generate(seed)
_,tr=P.run_a2x(sd,P.A2C,P.MH,trace_key=(per,trip,slot))
ep=[e for p,t,eps in sd.trips() if (p,t)==(per,trip) for e in eps if e.slot==slot][0]
print("recipe",ep.recipe,ep.categoria,"onset",ep.onset)
i=next(k for k,r in enumerate(tr) if r["action"]=="force_compute_before_alert")
j=next(k for k in range(i,len(tr)) if tr[k]["action"]=="alert")
w=csv.DictWriter(sys.stdout,fieldnames=list(tr[0].keys()))
w.writeheader()
for r in tr[max(0,i-3):j+1]: w.writerow(r)
