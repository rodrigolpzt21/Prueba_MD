# Genera data.json desde musicDataOriginal.csv (python prep.py ruta.csv)
import pandas as pd, numpy as np, json, sys
d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "musicDataOriginal.csv")
G = ["clasica","country","edm","folk","gospel","hiphop","jazz","kpop","latin","lofi","metal","pop","ryb","rap","rock","vgm"]
d.columns = ["fecha","edad","plataforma","horas_pd","trabajando","instrumentista","musico","genero_fav","explorador","extranjero","bpm"] + ["f_"+g for g in G] + ["ansiedad","depresion","insomnio","ocd","efectos","permisos"]
d = d.drop(columns=["fecha","permisos","bpm"]).dropna(subset=["efectos"]).reset_index(drop=True)
d["genero_fav"] = d.genero_fav.replace({"Gospel":"Otros géneros","Latin":"Otros géneros","Lofi":"Otros géneros"})
fm = {"Never":0,"Rarely":1,"Sometimes":3,"Very frequently":5}
V = []
for c in d.columns[:-1]:
    if c.startswith("f_"): d[c] = d[c].map(fm); t = "ord"
    elif c in ["trabajando","instrumentista","musico","explorador","extranjero"]: d[c] = d[c].map({"Yes":1,"No":0}); t = "bin"
    elif c in ["plataforma","genero_fav"]:
        d[c] = d[c].fillna(d[c].mode()[0]); lv = sorted(d[c].unique()); d[c] = d[c].map({l:i for i,l in enumerate(lv)}); V.append({"n":c,"t":"cat","lv":lv}); continue
    else: t = "num"
    d[c] = d[c].fillna(d[c].median()); V.append({"n":c,"t":t})
ef = ["Improve","No effect","Worsen"]; d["y"] = d.efectos.map({e:i for i,e in enumerate(ef)})
rng = np.random.RandomState(154684); sp = np.empty(len(d), dtype=object)
for k in range(3):
    ix = rng.permutation(np.where(d.y == k)[0]); a, b = int(len(ix)*.52), int(len(ix)*.80)
    sp[ix[:a]] = "train"; sp[ix[a:b]] = "test"; sp[ix[b:]] = "val"
cols = [v["n"] for v in V] + ["y"]
out = {"vars": V, "ef": ef, **{s: d[sp == s][cols].astype(float).values.tolist() for s in ["train","test","val"]}}
json.dump(out, open("data.json","w"), separators=(",",":"))
print({s: len(out[s]) for s in ["train","test","val"]})
