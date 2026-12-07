import json, sys, numpy as np, pandas as pd
src, out = sys.argv[1], sys.argv[2]
d = np.load(f"{src}/shap_data.npz", allow_pickle=True)
a = pd.read_csv(f"{src}/alerts.csv"); c = pd.read_csv(f"{src}/cases.csv")
packs = json.load(open(f"{src}/packs.json")); meta = json.load(open(f"{src}/meta.json"))
import re
for v in packs.values():   # v1.2 fix: 1-2 earlier payments is too little history to call an account "regularly active"
    for ck in v["checks"]:
        m = re.match(r"\*\*Regularly active\*\*: (made or received (\d+) payment.*)", ck[1])
        if m and int(m.group(2)) < 3:
            ck[1] = "**Little history**: " + m.group(1)
A = {"cols": a.columns.tolist(), "rows": a.where(a.notna(), None).values.tolist()}
C = {"cols": c.columns.tolist(), "rows": c.values.tolist()}
S = {"names": d["names"].tolist(), "sv": np.round(d["sv"], 4).tolist(), "base": np.round(d["base"], 4).tolist(),
     "disp": d["disp"].tolist()}
data = {"meta": meta, "alerts": A, "cases": C, "shap": S, "packs": packs}
open(out, "w").write("window.AML=" + json.dumps(data, separators=(",", ":"), default=str) + ";")
print("ok", round(len(open(out).read())/1e6, 2), "MB")
