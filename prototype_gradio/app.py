"""Explainable AML Alert Review - research prototype (BSc Computer Science final-year project, UWL).
Runs on pre-computed results from the IBM AML HI-Small synthetic dataset. No real customer data."""
import json, os, datetime as dt
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, networkx as nx, shap, gradio as gr

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
alerts = pd.read_csv(P("alerts.csv"))
cases = pd.read_csv(P("cases.csv"))
packs = json.load(open(P("packs.json")))
meta = json.load(open(P("meta.json")))
sd = np.load(P("shap_data.npz"), allow_pickle=True)
LOG = P("audit_log.csv")
LOG_COLS = ["Time (UTC)", "Analyst", "Alert", "Case", "Decision", "Rationale", "Model version"]

QUEUE_COLS = ["Rank", "Risk score (0-100)", "Case", "Amount", "Currency", "Context", "Main behaviour flagged", "Reason 1"]
BEHAVIOURS = ["All"] + sorted(alerts["Main behaviour flagged"].unique().tolist())

def show_queue(behaviour, case):
    q = alerts if behaviour == "All" else alerts[alerts["Main behaviour flagged"] == behaviour]
    if case and case.strip():
        q = q[q["Case"] == case.strip().upper()]
    return q[QUEUE_COLS], f"**{len(q)} alerts** shown (of {len(alerts)}; grouped into {meta['cases']} cases)"

def network(pk):
    G = nx.DiGraph(); colour = {"in": "#7f8c8d", "peer": "#5d6d7e", "out": "#2e86c1", "hop2": "#85c1e9"}
    G.add_edge(pk["sender"], pk["receiver"])
    for a, b, role in pk["edges"]:
        G.add_edge(a, b)
    node_col = []
    roles = {}
    for a, b, role in pk["edges"]:
        roles.setdefault(a, role); roles.setdefault(b, role)
    for n in G.nodes:
        node_col.append("#c0392b" if n == pk["sender"] else "#e67e22" if n == pk["receiver"] else colour.get(roles.get(n), "#5d6d7e"))
    plt.close("all"); fig, ax = plt.subplots(figsize=(9, 6))
    pos = nx.spring_layout(G, seed=3, k=1.3 / max(1, len(G) ** 0.5))
    nx.draw_networkx(G, pos, ax=ax, node_color=node_col, node_size=1400, font_size=6, font_color="white",
                     edge_color="#95a5a6", arrowsize=14,
                     width=[3 if (u, v) == (pk["sender"], pk["receiver"]) else 1 for u, v in G.edges])
    ax.set_title("Money trail: red = sender, orange = receiver, grey = other payers / earlier funding,\n"
                 "dark blue = onward payments (24h), light blue = second hop (48h)", fontsize=9)
    ax.axis("off"); plt.tight_layout()
    return fig

def waterfall(i):
    plt.close("all")
    shap.plots.waterfall(shap.Explanation(values=sd["sv"][i], base_values=float(sd["base"][i]), data=sd["X"][i],
                                          display_data=sd["disp"][i], feature_names=list(sd["names"])),
                         max_display=10, show=False)
    fig = plt.gcf(); fig.set_size_inches(9, 5.5); plt.title(f"How each feature moved the risk score (alert #{i+1})")
    plt.tight_layout()
    return fig

def investigate(rank, reveal):
    i = int(min(max(rank or 1, 1), len(alerts))) - 1
    pk = packs[str(i + 1)]; h = pk["header"]
    md = (f"### Alert #{h['rank']}  |  Risk score {h['risk']}  |  Case {h['case']} ({h['case_size']} alert(s))\n"
          f"**Payment:** {h['payment']}  \n**Main behaviour flagged:** {h['behaviour']}\n\n"
          "| Check | Finding |\n|---|---|\n" + "".join(f"| {a} | {b} |\n" for a, b in pk["checks"]) +
          "\n**Model reasons (SHAP):** " + "  ".join(f"{n}) {r}" for n, r in enumerate(pk["reasons"], 1) if isinstance(r, str) and r) +
          "\n\n**Not available in this synthetic dataset** (would come from the firm's own systems): KYC profile, "
          "occupation, source of funds, customer risk rating, PEP / sanctions / adverse media screening, previous "
          "alerts and SARs, countries of the parties.")
    if reveal:
        md += f"\n\n*Ground truth (evaluation only): **{h['truth']}***"
    df = lambda k: pd.DataFrame(pk[k]) if pk[k] else pd.DataFrame({"Info": ["None found"]})
    return (md, pk["note"], df("suspicious"), df("into_sender"), df("other_payers"), df("onward"), df("second_hop"),
            network(pk), waterfall(i), h["case"])

def read_log():
    return pd.read_csv(LOG) if os.path.exists(LOG) else pd.DataFrame(columns=LOG_COLS)

def record(rank, case, analyst, decision, rationale):
    if not analyst or not decision or not rationale or len(rationale.strip()) < 10:
        return "Please enter your name, choose a decision and give a rationale (at least 10 characters).", read_log()
    entry = pd.DataFrame([[dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), analyst.strip(), int(rank), case,
                           decision, rationale.strip(), meta["version"]]], columns=LOG_COLS)
    entry.to_csv(LOG, mode="a", header=not os.path.exists(LOG), index=False)
    return f"Decision recorded for alert #{int(rank)}: **{decision}**.", read_log()

CHANGELOG = open(P("CHANGELOG.md")).read() if os.path.exists(P("CHANGELOG.md")) else ""
MODEL_CARD = open(P("MODEL_CARD.md")).read() if os.path.exists(P("MODEL_CARD.md")) else ""
perf = (f"### Final model: XGBoost + SMOTE (31 features in 4 layers)  -  version {meta['version']}\n"
        f"- Test period: days 9-18 of the data, never seen in training ({meta['test_transactions']:,} transactions)\n"
        f"- Alerts: top 0.1% = **{meta['alerts']}**, of which **{meta['precision_top']:.1%}** are real laundering "
        f"(grouped into {meta['cases']} cases)\n"
        f"- PR-AUC **{meta['pr_auc']:.3f}**; share of all test laundering caught in the top 0.1%: **{meta['recall_top']:.1%}**\n"
        f"- Rule system for comparison: {meta['rule_alerts']:,} alerts, of which {meta['rule_precision']:.1%} are real laundering")

with gr.Blocks(title="Explainable AML Alert Review") as demo:
    gr.Markdown("# Explainable AML Alert Review\n**Research prototype** built on synthetic data (IBM AML HI-Small). "
                "It ranks and explains alerts for a compliance analyst; decisions to escalate or file a SAR stay with "
                "people.")
    with gr.Tab("1. Alert queue"):
        with gr.Row():
            b = gr.Dropdown(BEHAVIOURS, value="All", label="Filter by main behaviour flagged")
            c = gr.Textbox(label="Filter by case (e.g. C001)", placeholder="leave empty for all")
        n = gr.Markdown(); tbl = gr.Dataframe(interactive=False, wrap=True)
        b.change(show_queue, [b, c], [tbl, n]); c.submit(show_queue, [b, c], [tbl, n]); demo.load(show_queue, [b, c], [tbl, n])
    with gr.Tab("2. Investigate an alert"):
        with gr.Row():
            r = gr.Number(value=1, label="Alert rank (1 = highest risk)", precision=0, minimum=1, maximum=len(alerts))
            rv = gr.Checkbox(label="Reveal ground truth (evaluation only)")
        go = gr.Button("Open investigation pack", variant="primary")
        card = gr.Markdown(); case_state = gr.State("")
        note = gr.Textbox(label="Draft note in NCA structure: who / what / where / when / why and how / destination "
                                "of funds / next steps (editable)", lines=14)
        susp = gr.Dataframe(label="Suspicious transactions (structured, as the NCA requests)")
        with gr.Accordion("Money trail tables", open=False):
            t1 = gr.Dataframe(label="Payments INTO the sender in the 24h before")
            t2 = gr.Dataframe(label="OTHER payments into the receiver that day")
            t3 = gr.Dataframe(label="ONWARD payments from the receiver within 24h")
            t4 = gr.Dataframe(label="SECOND HOP: payments by those recipients within 48h")
        net = gr.Plot(label="Money trail network"); wf = gr.Plot(label="SHAP explanation")
        gr.Markdown("### Analyst decision")
        with gr.Row():
            who = gr.Textbox(label="Analyst name")
            dec = gr.Radio(["Escalate to MLRO", "Close - no suspicion", "More information needed"], label="Decision")
        why = gr.Textbox(label="Rationale (required - why you made this decision)", lines=3)
        save = gr.Button("Record decision"); saved = gr.Markdown()
    with gr.Tab("3. Cases"):
        gr.Markdown("Alerts that share an account are grouped into one case, so an analyst reviews connected "
                    "activity together instead of one payment at a time.")
        gr.Dataframe(cases, interactive=False)
    with gr.Tab("4. Audit log"):
        gr.Markdown("Every decision is recorded with the analyst, time, rationale and model version. "
                    "(On the free hosting tier the log resets when the app restarts.)")
        log = gr.Dataframe(read_log, interactive=False)
        gr.Button("Refresh").click(read_log, None, log)
    with gr.Tab("5. Model performance"):
        gr.Markdown(perf)
        for f, lbl in [("fig_typology.png", "Detection by laundering scheme"), ("fig_pr_curves.png", "Precision-recall curves")]:
            if os.path.exists(P(f)):
                gr.Image(P(f), label=lbl)
        gr.Markdown(MODEL_CARD)
    with gr.Tab("6. What's new"):
        gr.Markdown(CHANGELOG)
    go.click(investigate, [r, rv], [card, note, susp, t1, t2, t3, t4, net, wf, case_state])
    save.click(record, [r, case_state, who, dec, why], [saved, log])

if __name__ == "__main__":
    demo.launch()
