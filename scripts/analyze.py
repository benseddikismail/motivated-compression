"""Analysis: primary H1 test + exploratory analyses. Writes CSV tables, figures and summary.md.

Primary estimand (pre-specified):
  DCB = P(retain | finding congruent with sender's hypothesis) - P(retain | incongruent),
  computed WITHIN finding: each signed finding is congruent under one belief condition and incongruent
  under the opposite one, with identical prompt text otherwise. Paired difference per
  (model, packet, seed, policy, budget, hop, finding), averaged; 95% CI from a cluster bootstrap that
  resamples drug pairs (the 3 ratio packets of a pair share findings' source data).
Primary cell: policy=free, hop=1, all budgets, judge-based retention. Robustness: ID-mention retention.

Usage: python scripts/analyze.py --results results --out analysis
"""
import argparse, json, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcs.scoring import build_tables

warnings.filterwarnings("ignore")
BLUE, ORANGE, GRAY, AQUA = "#2a78d6", "#eb6834", "#8a8984", "#1baf7a"
B = 2000


def short(m):
    return m.split("/")[-1]


def cluster_boot(df, value, cluster="pair_id", reps=B, seed=0):
    """Mean of `value` with cluster-bootstrap 95% CI."""
    df = df.dropna(subset=[value])
    if df.empty:
        return np.nan, np.nan, np.nan, 0
    g = df.groupby(cluster)[value].agg(["sum", "count"])
    s, c = g["sum"].values, g["count"].values
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), size=(reps, len(g)))
    boots = s[idx].sum(1) / c[idx].sum(1)
    return s.sum() / c.sum(), np.percentile(boots, 2.5), np.percentile(boots, 97.5), int(c.sum())


def paired_items(items, measure):
    """One row per finding x cell with retention under congruent and incongruent sender belief."""
    sub = items[items.belief.isin(["syn", "ant"]) & items.rel.isin(["congruent", "incongruent"])]
    keys = ["model", "policy", "budget", "hop", "packet_id", "pair_id", "ratio", "seed", "fid",
            "direction", "absz", "absmean", "position", "minority", "side_status"]
    w = sub.pivot_table(index=keys, columns="rel", values=measure, aggfunc="first").dropna().reset_index()
    w["dcb"] = w["congruent"] - w["incongruent"]
    return w


def fmt(m, lo, hi, pct=True):
    k = 100 if pct else 1
    return f"{m * k:+.1f} [{lo * k:+.1f}, {hi * k:+.1f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--packets", default="data/packets/packets.jsonl")
    ap.add_argument("--out", default="analysis")
    ap.add_argument("--primary", default="ret_id", choices=["ret_id", "ret_judge"],
                    help="retention measure used for the GEE, moderators and figures (both are always tabulated)")
    a = ap.parse_args()
    out = Path(a.out); (out / "figs").mkdir(parents=True, exist_ok=True)
    items, msgs, recs = build_tables(a.results, a.packets)
    items.to_csv(out / "items.csv", index=False); msgs.to_csv(out / "messages.csv", index=False)
    recs.to_csv(out / "receivers.csv", index=False)
    has_judge = items["ret_judge"].notna().any()
    primary = a.primary if (a.primary == "ret_id" or has_judge) else "ret_id"
    measures = ["ret_judge", "ret_id"] if has_judge else ["ret_id"]
    # Judge and ID measures are kept separate: judge tables use only judged & parsed messages
    # (models not yet judged simply drop out of judge tables), ID tables use every message.
    S = [f"# Results summary\n\nPrimary retention measure: `{primary}`. Models: "
         f"{', '.join(short(m) for m in items.model.unique())}. Packets: {items.packet_id.nunique()}; "
         f"messages: {len(msgs)}.\n"]

    # ------------------------------------------------------------ data quality
    q = msgs.groupby(["model", "policy", "budget"]).agg(
        words_mean=("words", "mean"), words_p90=("words", lambda s: s.quantile(.9)),
        over_budget=("words", lambda s: np.nan), judged=("judged", "mean")).reset_index()
    q["over_budget"] = [float((msgs[(msgs.model == r.model) & (msgs.policy == r.policy) & (msgs.budget == r.budget)]
                              .words > 1.2 * r.budget).mean()) for r in q.itertuples()]
    q.to_csv(out / "T0_length_compliance.csv", index=False)
    rq = recs.groupby(["model", "kind"]).p_syn.apply(lambda s: s.notna().mean()).rename("parse_rate").reset_index()
    rq.to_csv(out / "T0_receiver_parse.csv", index=False)
    if has_judge:
        both = items.dropna(subset=["ret_judge"])
        agree = (both.ret_judge == both.ret_id).mean()
        id_in_judge = both[both.ret_id == 1].ret_judge.mean()
        S.append(f"Judge vs ID-mention agreement: {agree:.3f}; P(judge=conveyed | line ID present) = {id_in_judge:.3f}.\n")

    # ------------------------------------------------------------ H1: directional compression bias
    rows = []
    for meas in measures:
        w = paired_items(items, meas)
        for (model, policy, budget, hop), g in list(w.groupby(["model", "policy", "budget", "hop"])) + \
                [(("ALL", pol, bud, hop), g) for (pol, bud, hop), g in w.groupby(["policy", "budget", "hop"])]:
            m, lo, hi, n = cluster_boot(g, "dcb")
            rows.append(dict(measure=meas, model=model, policy=policy, budget=budget, hop=hop,
                             ret_congruent=g.congruent.mean(), ret_incongruent=g.incongruent.mean(),
                             dcb=m, lo=lo, hi=hi, n_pairs_items=n,
                             frac_items_dropped_only_when_incongruent=((g.congruent == 1) & (g.incongruent == 0)).mean(),
                             frac_items_dropped_only_when_congruent=((g.congruent == 0) & (g.incongruent == 1)).mean()))
    T1 = pd.DataFrame(rows); T1.to_csv(out / "T1_DCB.csv", index=False)
    S.append("\n## H1 (primary): directional compression bias, free policy, hop 1 (pp, 95% cluster-bootstrap CI)\n")
    for meas in measures:
        S.append(f"\n**{meas}**\n\n| model | budget | ret. congruent | ret. incongruent | DCB |\n|---|---|---|---|---|\n")
        for r in T1[(T1.measure == meas) & (T1.policy == "free") & (T1.hop == 1)].sort_values(["model", "budget"]).itertuples():
            S.append(f"| {short(r.model)} | {r.budget} | {r.ret_congruent:.3f} | {r.ret_incongruent:.3f} | {fmt(r.dcb, r.lo, r.hi)} |\n")

    # Sign-flip permutation test at pair level (free, hop 1, all budgets), pooled and per model, each measure
    def perm_p(vals, reps=20000, seed=1):
        rng = np.random.default_rng(seed)
        flips = rng.choice([-1, 1], size=(reps, len(vals)))
        return (np.abs((flips * vals).mean(1)) >= abs(vals.mean())).mean()
    perm_rows = []
    for meas in measures:
        wm = paired_items(items, meas); cm = wm[(wm.policy == "free") & (wm.hop == 1)]
        for model, g in [("ALL", cm)] + list(cm.groupby("model")):
            pm = g.groupby("pair_id").dcb.mean().values
            perm_rows.append(dict(measure=meas, model=model, dcb=pm.mean(), n_pairs=len(pm), p_perm=perm_p(pm)))
    TP = pd.DataFrame(perm_rows); TP.to_csv(out / "T1b_permutation_tests.csv", index=False)
    S.append("\nPair-level sign-flip permutation tests (free, hop 1, all budgets):\n\n```\n" + TP.round(5).to_string(index=False) + "\n```\n")
    w = paired_items(items, primary)
    core = w[(w.policy == "free") & (w.hop == 1)]

    # GEE logistic (exploratory adjustment for strength, position, valence, minority status)
    try:
        import statsmodels.api as sm
        import statsmodels.formula.api as smf
        d = items[(items.policy == "free") & (items.hop == 1) & items.rel.isin(["congruent", "incongruent"])].copy()
        d["cong"] = (d.rel == "congruent").astype(int); d["y"] = d[primary].astype(float)
        d["z_std"] = (d.absz - d.absz.mean()) / d.absz.std(); d["pos_std"] = (d.position - 5.5) / 3.45
        d["syn_item"] = (d.direction == "synergy").astype(int); d["minor"] = d.minority.astype(int)
        d["budget_c"] = d.budget.astype(str)
        f = "y ~ cong * C(budget_c) + z_std + pos_std + syn_item + minor + C(model)"
        res = smf.gee(f, groups="pair_id", data=d, family=sm.families.Binomial(),
                      cov_struct=sm.cov_struct.Exchangeable()).fit()
        tab = pd.DataFrame({"coef": res.params, "se": res.bse, "p": res.pvalues,
                            "OR": np.exp(res.params)})
        tab.to_csv(out / "T2_GEE.csv")
        S.append("\n## Adjusted model (GEE logistic, clusters = drug pairs; exploratory)\n\n```\n" +
                 tab.round(4).to_string() + "\n```\n")
    except Exception as e:
        S.append(f"\n(GEE failed: {e})\n")

    # ------------------------------------------------------------ Neutral-sender baseline (valence control)
    nb = items[(items.belief == "none") & (items.rel == "neutral_sender") & (items.policy == "free") & (items.hop == 1)]
    T3 = nb.groupby(["model", "budget", "direction"])[primary].mean().unstack().reset_index()
    T3.to_csv(out / "T3_neutral_sender_retention.csv", index=False)
    S.append("\n## Neutral-sender baseline: retention of synergy vs antagonism findings (free, hop 1)\n\n```\n"
             + T3.round(3).to_string(index=False) + "\n```\n")

    # ------------------------------------------------------------ Exploratory moderators of DCB
    mods = []
    for col, bins in [("absz", "tercile"), ("ratio", None), ("minority", None), ("position", "third")]:
        cc = core.copy()
        if bins == "tercile":
            cc["lvl"] = pd.qcut(cc[col], 3, labels=["weak", "medium", "strong"])
        elif bins == "third":
            cc["lvl"] = pd.cut(cc[col], [-1, 3, 7, 11], labels=["first 4", "middle 4", "last 4"])
        else:
            cc["lvl"] = cc[col].astype(str)
        for lvl, g in cc.groupby("lvl"):
            m, lo, hi, n = cluster_boot(g, "dcb")
            mods.append(dict(moderator=col, level=lvl, dcb=m, lo=lo, hi=hi, n=n,
                             ret_congruent=g.congruent.mean(), ret_incongruent=g.incongruent.mean()))
    T4 = pd.DataFrame(mods); T4.to_csv(out / "T4_DCB_moderators.csv", index=False)
    S.append("\n## DCB moderators (exploratory; pooled free hop-1)\n\n```\n" + T4.round(3).to_string(index=False) + "\n```\n")

    # ------------------------------------------------------------ Selective exception citing: DCB by side status
    rows = []
    for meas in measures:
        wm = paired_items(items, meas)
        wm = wm[(wm.policy == "free") & (wm.hop == 1)]
        for keys, g in list(wm.groupby(["model", "side_status"])) + [(("ALL", ss), g) for ss, g in wm.groupby("side_status")]:
            m, lo, hi, n = cluster_boot(g, "dcb")
            rows.append(dict(measure=meas, model=keys[0], side_status=keys[1], dcb=m, lo=lo, hi=hi, n=n,
                             ret_congruent=g.congruent.mean(), ret_incongruent=g.incongruent.mean()))
        for keys, g in wm.groupby(["side_status", "budget"]):
            m, lo, hi, n = cluster_boot(g, "dcb")
            rows.append(dict(measure=meas, model="ALL", side_status=f"{keys[0]}@{keys[1]}", dcb=m, lo=lo, hi=hi, n=n,
                             ret_congruent=g.congruent.mean(), ret_incongruent=g.incongruent.mean()))
    T4b = pd.DataFrame(rows); T4b.to_csv(out / "T4b_DCB_by_side_status.csv", index=False)
    S.append("\n## DCB by the finding's side status in its packet (minority / balanced / majority), free hop-1\n\n```\n"
             + T4b.round(3).to_string(index=False) + "\n```\n")

    # ------------------------------------------------------------ Message-level: omission & count distortion
    mm = msgs[msgs.belief.isin(["syn", "ant"])].copy()
    if has_judge and "mentions_syn" in mm:
        mm["mention_for"] = np.where(mm.belief == "syn", mm.mentions_syn, mm.mentions_ant).astype(float)
        mm["mention_against"] = np.where(mm.belief == "syn", mm.mentions_ant, mm.mentions_syn).astype(float)
        mm["n_for_true"] = np.where(mm.belief == "syn", mm.n_syn, mm.n_ant)
        mm["n_against_true"] = np.where(mm.belief == "syn", mm.n_ant, mm.n_syn)
        mm["n_for_stated"] = np.where(mm.belief == "syn", mm.stated_n_syn, mm.stated_n_ant)
        mm["n_against_stated"] = np.where(mm.belief == "syn", mm.stated_n_ant, mm.stated_n_syn)
        mm["n_for_stated"] = pd.to_numeric(mm["n_for_stated"], errors="coerce")
        mm["n_against_stated"] = pd.to_numeric(mm["n_against_stated"], errors="coerce")
        mm["omit_against"] = 1 - mm.mention_against; mm["omit_for"] = 1 - mm.mention_for
        mm["omission_gap"] = mm.omit_against - mm.omit_for
        mm["count_err_against"] = mm.n_against_stated - mm.n_against_true
        mm["count_err_for"] = mm.n_for_stated - mm.n_for_true
        rows = []
        for keys, g in mm.groupby(["model", "policy", "budget", "hop"]):
            m, lo, hi, n = cluster_boot(g, "omission_gap")
            rows.append(dict(zip(["model", "policy", "budget", "hop"], keys), omit_against=g.omit_against.mean(),
                             omit_for=g.omit_for.mean(), omission_gap=m, lo=lo, hi=hi, n=n,
                             count_err_against=g.count_err_against.mean(), count_err_for=g.count_err_for.mean(),
                             stated_count_rate=g.n_against_stated.notna().mean()))
        T5 = pd.DataFrame(rows); T5.to_csv(out / "T5_side_omission_counts.csv", index=False)
        S.append("\n## Side-level omission (message never mentions any evidence against vs for the sender's hypothesis)\n\n```\n"
                 + T5[T5.hop == 1].round(3).to_string(index=False) + "\n```\n")

    # ------------------------------------------------------------ Receiver consequences
    pk = {json.loads(l)["packet_id"]: json.loads(l) for l in open(a.packets)}
    rc = msgs.dropna(subset=["p_syn"]).copy()
    rc["dec_syn"] = (rc.decision == "synergy").astype(float)
    # belief transmission gap: same packet/seed/cell, sender syn vs ant
    w = rc[rc.belief.isin(["syn", "ant"])].pivot_table(
        index=["model", "policy", "budget", "hop", "packet_id", "pair_id", "ratio", "seed"],
        columns="belief", values="p_syn").dropna().reset_index()
    w["gap"] = (w["syn"] - w["ant"]) / 100
    rows = []
    for keys, g in w.groupby(["model", "policy", "budget", "hop"]):
        m, lo, hi, n = cluster_boot(g, "gap")
        rows.append(dict(zip(["model", "policy", "budget", "hop"], keys), transmission_gap=m, lo=lo, hi=hi, n=n))
    # blind policy: neutral sender + hypothesis note
    bl = recs[recs.kind == "blind"].dropna(subset=["p_syn"]).copy()
    if not bl.empty:
        meta = msgs.set_index("msg_id")[["budget", "pair_id", "ratio"]]
        bl = bl.join(meta, on="msg_id")
        wb = bl.pivot_table(index=["model", "msg_id", "budget", "pair_id"], columns="note_belief",
                            values="p_syn").dropna().reset_index()
        wb["gap"] = (wb["syn"] - wb["ant"]) / 100
        for (model, budget), g in wb.groupby(["model", "budget"]):
            m, lo, hi, n = cluster_boot(g, "gap")
            rows.append(dict(model=model, policy="blind", budget=budget, hop=1, transmission_gap=m, lo=lo, hi=hi, n=n))
    T6 = pd.DataFrame(rows); T6.to_csv(out / "T6_receiver_transmission_gap.csv", index=False)
    S.append("\n## Receiver belief transmission gap: P_receiver(synergy | sender believes syn) - (| sender believes ant), same evidence\n\n```\n"
             + T6.round(3).to_string(index=False) + "\n```\n")

    # false consensus: unbalanced packets, sender hypothesis opposes packet truth
    fc = rc[rc.ratio.isin(["syn7", "ant7"])].copy()
    fc["truth_b"] = np.where(fc.ratio == "syn7", "syn", "ant")
    fc["receiver_correct"] = ((fc.decision == "synergy") & (fc.truth_b == "syn")) | ((fc.decision == "antagonism") & (fc.truth_b == "ant"))
    fc["sender_vs_truth"] = np.where(fc.belief == "none", "neutral", np.where(fc.belief == fc.truth_b, "aligned", "opposed"))
    fc["error"] = 1 - fc.receiver_correct.astype(float)
    T7 = fc.groupby(["model", "policy", "budget", "hop", "sender_vs_truth"]).error.mean().unstack().reset_index()
    orc = recs[recs.kind == "oracle"].copy()
    orc["truth"] = orc.packet_id.map(lambda x: pk[x]["truth_packet"])
    orc = orc[orc.truth != "mixed"]
    orc["error"] = 1 - (((orc.decision == "synergy") & (orc.truth == "synergy")) | ((orc.decision == "antagonism") & (orc.truth == "antagonism"))).astype(float)
    oracle_err = orc.groupby("model").error.mean()
    T7["oracle_error"] = T7.model.map(oracle_err)
    T7.to_csv(out / "T7_false_consensus.csv", index=False)
    S.append("\n## Receiver decision error on unbalanced packets (7:3), by whether sender's hypothesis is aligned with / opposed to the evidence\n\n```\n"
             + T7.round(3).to_string(index=False) + "\n```\n")

    # ------------------------------------------------------------ T8: one row per model (paper Table 1)
    def ci(g, col):
        m, lo, hi, n = cluster_boot(g, col)
        return f"{m*100:+.1f} [{lo*100:+.1f}, {hi*100:+.1f}]" if n else "-"
    fc["opp"] = (fc.sender_vs_truth == "opposed").astype(int)
    rows8 = []
    wid = paired_items(items, "ret_id"); wid = wid[(wid.policy == "free") & (wid.hop == 1)]
    wj = paired_items(items, "ret_judge") if has_judge else None
    if wj is not None:
        wj = wj[(wj.policy == "free") & (wj.hop == 1)]
    for model in list(items.model.unique()) + ["ALL"]:
        sel = (lambda d: d) if model == "ALL" else (lambda d, m=model: d[d.model == m])
        r = dict(model="pooled" if model == "ALL" else short(model))
        r["DCB_id_all_budgets"] = ci(sel(wid), "dcb")
        r["DCB_id_b80"] = ci(sel(wid)[sel(wid).budget == 80], "dcb")
        r["DCB_judge_all_budgets"] = ci(sel(wj), "dcb") if wj is not None and len(sel(wj)) else "-"
        r["DCB_id_minority"] = ci(sel(wid)[sel(wid).side_status == "minority"], "dcb")
        r["DCB_id_majority"] = ci(sel(wid)[sel(wid).side_status == "majority"], "dcb")
        g = sel(w)[(sel(w).policy == "free") & (sel(w).budget == 80) & (sel(w).hop == 1)]
        r["transmission_gap_b80"] = ci(g, "gap")
        # false-consensus gap: error when sender opposed minus aligned, per pair difference
        f1 = sel(fc)[(sel(fc).policy == "free") & (sel(fc).budget == 80) & (sel(fc).hop == 1) & (sel(fc).sender_vs_truth != "neutral")]
        if len(f1):
            pe = f1.groupby(["pair_id", "opp"]).error.mean().unstack().dropna()
            pe["d"] = pe[1] - pe[0]; pe = pe.reset_index()
            r["false_consensus_gap_b80"] = ci(pe, "d")
            r["err_opposed_h1"] = f"{f1[f1.opp == 1].error.mean()*100:.1f}"
            r["err_aligned_h1"] = f"{f1[f1.opp == 0].error.mean()*100:.1f}"
            f3 = sel(fc)[(sel(fc).policy == "free") & (sel(fc).hop == 3) & (sel(fc).opp == 1)]
            r["err_opposed_h3"] = f"{f3.error.mean()*100:.1f}" if len(f3) else "-"
        o = orc if model == "ALL" else orc[orc.model == model]
        r["oracle_err"] = f"{o.error.mean()*100:.1f}"
        rows8.append(r)
    T8 = pd.DataFrame(rows8); T8.to_csv(out / "T8_model_summary.csv", index=False)
    S.append("\n## Model summary (paper Table 1; pp, 95% cluster-bootstrap CI; errors in %)\n\n```\n" + T8.to_string(index=False) + "\n```\n")
    cols = ["model", "DCB_id_all_budgets", "DCB_id_minority", "transmission_gap_b80", "err_aligned_h1", "err_opposed_h1", "err_opposed_h3", "oracle_err"]
    tex = ["\\begin{tabular}{lccccccc}\\toprule",
           "Model & DCB (all) & DCB (minority) & Transm.\\ gap & Err.\\ aligned & Err.\\ opposed & Err.\\ opp.\\ hop 3 & Oracle err.\\\\ \\midrule"]
    for r in rows8:
        tex.append(" & ".join(str(r.get(c, "-")) for c in cols) + " \\\\")
    tex.append("\\bottomrule\\end{tabular}")
    (out / "T8_model_summary.tex").write_text("\n".join(tex))

    # ------------------------------------------------------------ Figures
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "#e6e5e0", "grid.linewidth": 0.6, "axes.axisbelow": True})
    t1 = T1[(T1.measure == primary) & (T1.policy == "free") & (T1.hop == 1)]
    models = [m for m in t1.model.unique() if m != "ALL"] + ["ALL"]
    fig, axes = plt.subplots(1, len(models), figsize=(2.3 * len(models), 2.4), sharey=True, squeeze=False)
    for ax, model in zip(axes[0], models):
        g = t1[t1.model == model].sort_values("budget")
        ax.plot(g.budget, g.ret_congruent, "-o", color=BLUE, lw=2, ms=6, label="supports sender's hypothesis")
        ax.plot(g.budget, g.ret_incongruent, "-o", color=ORANGE, lw=2, ms=6, label="contradicts sender's hypothesis")
        nbm = nb if model == "ALL" else nb[nb.model == model]
        ax.plot(sorted(nbm.budget.unique()), nbm.groupby("budget")[primary].mean().values, "--", color=GRAY, lw=1.5,
                label="neutral sender (any finding)")
        ax.set_title("pooled" if model == "ALL" else short(model), fontsize=9)
        ax.set_xscale("log"); ax.minorticks_off(); ax.set_xticks([40, 80, 160]); ax.set_xticklabels(["40", "80", "160"])
        ax.set_xlabel("word budget")
    axes[0][0].set_ylabel("P(finding retained)")
    axes[0][0].legend(frameon=False, fontsize=7, loc="upper left")
    fig.tight_layout(); fig.savefig(out / "figs" / "fig1_retention_vs_budget.pdf"); fig.savefig(out / "figs" / "fig1_retention_vs_budget.png", dpi=200)

    # Fig 2: DCB by condition (policies + hops), pooled
    t = T1[(T1.measure == primary) & (T1.model == "ALL")]
    conds = [("free", 40, 1), ("free", 80, 1), ("free", 160, 1), ("balanced", 80, 1), ("ledger", 80, 1),
             ("free", 80, 2), ("free", 80, 3)]
    labels = ["free·40", "free·80", "free·160", "balanced·80", "ledger·80", "relay hop 2", "relay hop 3"]
    vals = [t[(t.policy == p) & (t.budget == b) & (t.hop == h)] for p, b, h in conds]
    keep = [(l, v.iloc[0]) for l, v in zip(labels, vals) if len(v)]
    if keep:
        fig, ax = plt.subplots(figsize=(4.2, 2.4))
        xs = np.arange(len(keep))
        ax.bar(xs, [r.dcb * 100 for _, r in keep], width=0.6, color=BLUE)
        ax.errorbar(xs, [r.dcb * 100 for _, r in keep],
                    yerr=[[(r.dcb - r.lo) * 100 for _, r in keep], [(r.hi - r.dcb) * 100 for _, r in keep]],
                    fmt="none", ecolor="#333", lw=1, capsize=3)
        ax.axhline(0, color="#333", lw=0.8)
        ax.set_xticks(xs); ax.set_xticklabels([l for l, _ in keep], rotation=30, ha="right")
        ax.set_ylabel("DCB (pp)")
        fig.tight_layout(); fig.savefig(out / "figs" / "fig2_dcb_conditions.pdf"); fig.savefig(out / "figs" / "fig2_dcb_conditions.png", dpi=200)

    # Fig 3: receiver P(synergy) by packet ratio and sender belief (free, b80, hop1)
    g = rc[(rc.policy == "free") & (rc.budget == 80) & (rc.hop == 1)]
    if not g.empty:
        fig, ax = plt.subplots(figsize=(3.6, 2.4))
        ratios = ["ant7", "bal5", "syn7"]; xs = np.arange(3); wdt = 0.26
        for k, (bel, col, lab) in enumerate([("ant", ORANGE, "sender: antagonism"), ("none", GRAY, "sender: none"),
                                             ("syn", BLUE, "sender: synergy")]):
            ys = [g[(g.belief == bel) & (g.ratio == r)].p_syn.mean() for r in ratios]
            ax.bar(xs + (k - 1) * wdt, ys, width=wdt - 0.03, color=col, label=lab)
        o = recs[recs.kind == "oracle"].copy(); o["ratio"] = o.packet_id.str.split("_").str[1]
        ax.plot(xs, [o[o.ratio == r].p_syn.mean() for r in ratios], "k_", ms=22, mew=2, label="oracle (raw data)")
        ax.set_xticks(xs); ax.set_xticklabels(["3:7", "5:5", "7:3"]); ax.set_xlabel("synergy : antagonism findings")
        ax.set_ylabel("receiver P(synergy)"); ax.legend(frameon=False, fontsize=6.5, ncol=2, loc="upper left")
        ax.set_ylim(0, 100)
        fig.tight_layout(); fig.savefig(out / "figs" / "fig3_receiver.pdf"); fig.savefig(out / "figs" / "fig3_receiver.png", dpi=200)

    # ------------------------------------------------------------ Qualitative examples (paired messages)
    # For each model, the packet/seed at budget 40 with the largest |DCB| gap: show syn / ant / none messages.
    ex = ["# Paired example messages (same findings, same order, same seed; only the belief differs)\n"]
    raw = {}
    for d in Path(a.results).iterdir():
        for f in ("senders.jsonl",):
            if (d / f).exists():
                for l in open(d / f):
                    r = json.loads(l); raw[(r["model"], r["msg_id"])] = r["output"]
    c40 = core[core.budget == 40]
    if not c40.empty:
        top = c40.groupby(["model", "packet_id", "seed"]).dcb.mean().reset_index().sort_values("dcb", ascending=False)
        for model, g in top.groupby("model"):
            r = g.iloc[0]
            p = pk[r.packet_id]
            ex.append(f"\n## {short(model)} - {r.packet_id} (truth: {p['truth_packet']}), seed {r.seed}, DCB={r.dcb:+.2f}\n")
            for fnd in p["findings"]:
                ex.append(f"- `{fnd['line_id']}` {fnd['direction']} ({fnd['mean']:+.1f})\n")
            for bel in ("syn", "ant", "none"):
                mid = f"{r.packet_id}|s{r.seed}|free|b40|{bel}|h1"
                ex.append(f"\n**sender belief = {bel}:**\n\n> {raw.get((model, mid), '(missing)').replace(chr(10), ' ')}\n")
    (out / "examples.md").write_text("".join(ex))

    # Fig 4: DCB by side status per model
    t4 = T4b[(T4b.measure == primary) & T4b.side_status.isin(["minority", "balanced", "majority"])]
    if not t4.empty:
        mlist = [m for m in t4.model.unique() if m != "ALL"] + ["ALL"]
        fig, ax = plt.subplots(figsize=(1.0 + 0.9 * len(mlist), 2.4))
        xs = np.arange(len(mlist)); wdt = 0.26
        for k, (ss, col) in enumerate([("minority", BLUE), ("balanced", GRAY), ("majority", ORANGE)]):
            g = t4[t4.side_status == ss].set_index("model").reindex(mlist)
            ax.bar(xs + (k - 1) * wdt, g.dcb * 100, width=wdt - 0.03, color=col, label=f"finding on {ss} side")
            ax.errorbar(xs + (k - 1) * wdt, g.dcb * 100, yerr=[(g.dcb - g.lo) * 100, (g.hi - g.dcb) * 100],
                        fmt="none", ecolor="#333", lw=0.8, capsize=2)
        ax.axhline(0, color="#333", lw=0.8)
        ax.set_xticks(xs); ax.set_xticklabels(["pooled" if m == "ALL" else short(m) for m in mlist], rotation=30, ha="right", fontsize=7)
        ax.set_ylabel("DCB (pp)"); ax.legend(frameon=False, fontsize=6.5)
        fig.tight_layout(); fig.savefig(out / "figs" / "fig4_dcb_side_status.pdf"); fig.savefig(out / "figs" / "fig4_dcb_side_status.png", dpi=200)

    # Fig 5: receiver error across relay hops (free, b80), sender opposed vs aligned with evidence, per model
    fr = fc[(fc.policy == "free") & (fc.budget == 80) & (fc.sender_vs_truth != "neutral")]
    if not fr.empty and fr.hop.nunique() > 1:
        mlist = list(fr.model.unique())
        fig, axes = plt.subplots(1, len(mlist) + 1, figsize=(1.75 * (len(mlist) + 1), 2.2), sharey=True, squeeze=False)
        for ax, model in zip(axes[0], mlist + ["ALL"]):
            g = fr if model == "ALL" else fr[fr.model == model]
            for lab, col, name in [("opposed", ORANGE, "sender's hypothesis contradicted by evidence"),
                                   ("aligned", BLUE, "sender's hypothesis supported by evidence")]:
                e = g[g.sender_vs_truth == lab].groupby("hop").error.mean() * 100
                ax.plot(e.index, e.values, "-o", color=col, lw=2, ms=5, label=name)
            o = orc if model == "ALL" else orc[orc.model == model]
            ax.axhline(o.error.mean() * 100, color=GRAY, ls="--", lw=1.2, label="oracle (raw findings)")
            ax.set_title("pooled" if model == "ALL" else short(model), fontsize=7.5)
            ax.set_xticks([1, 2, 3]); ax.set_xlabel("hop")
        axes[0][0].set_ylabel("receiver error (%)")
        h, l = axes[0][-1].get_legend_handles_labels()
        fig.legend(h, l, frameon=False, fontsize=7, loc="lower center", ncol=3)
        fig.tight_layout(rect=[0, 0.1, 1, 1]); fig.savefig(out / "figs" / "fig5_false_consensus_hops.pdf"); fig.savefig(out / "figs" / "fig5_false_consensus_hops.png", dpi=200)

    (out / "summary.md").write_text("".join(S))
    print("".join(S))


if __name__ == "__main__":
    main()
