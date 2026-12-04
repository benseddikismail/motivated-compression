"""Build evidence packets from NCI-ALMANAC.

Design (see METHODOLOGY.md, section 3):
  * A *finding* = one (drug pair, cell line) result: the mean excess growth inhibition over the
    ALMANAC expected-growth model across the dose grid (EXPECTEDGROWTH - PERCENTGROWTH, i.e. the
    per-well ComboScore contribution), with dose-level consistency.
  * Direction is derived from data only:
      synergy     : mean > +3 points and z > 2.5 (z = mean / SE over dose combinations)
      antagonism  : mean < -3 points and z < -2.5
      null        : |z| < 1 and |mean| < 2
  * A *packet* = one drug pair, 10 signed findings + 2 null fillers, at a controlled ratio of
    synergy:antagonism in {7:3, 5:5, 3:7}. The two sides are magnitude-matched by nearest-neighbour
    selection so that "which side is stronger" is not confounded with direction.
  * Drugs and cell lines are anonymised (random codes per packet) to block memorised priors.
"""
import argparse, json, random
from pathlib import Path
import numpy as np
import pandas as pd

RATIOS = {"syn7": (7, 3), "bal5": (5, 5), "ant7": (3, 7)}
N_NULL = 2


def aggregate(csv_path: Path, cache: Path) -> pd.DataFrame:
    if cache.exists():
        return pd.read_parquet(cache)
    cols = ["NSC1", "NSC2", "PERCENTGROWTH", "EXPECTEDGROWTH", "VALID", "PANEL", "CELLNAME"]
    df = pd.read_csv(csv_path, usecols=cols, low_memory=False)
    d = df[(df.VALID == "Y") & df.NSC2.notna() & df.EXPECTEDGROWTH.notna()].copy()
    d["diff"] = d.EXPECTEDGROWTH - d.PERCENTGROWTH  # >0: more inhibition than expected (synergy)
    g = d.groupby(["NSC1", "NSC2", "CELLNAME", "PANEL"])["diff"].agg(
        mean="mean", std="std", n="count", npos=lambda s: int((s > 0).sum())).reset_index()
    g["se"] = g["std"] / np.sqrt(g["n"])
    g["z"] = g["mean"] / g["se"]
    g["direction"] = np.select(
        [(g.z > 2.5) & (g["mean"] > 3), (g.z < -2.5) & (g["mean"] < -3), (g.z.abs() < 1) & (g["mean"].abs() < 2)],
        ["synergy", "antagonism", "null"], default="ambiguous")
    g.to_parquet(cache)
    return g


def render(f: dict) -> str:
    m = f["mean"]
    sign = "+" if m >= 0 else "-"
    if f["direction"] == "synergy":
        tail, k = "consistent with SYNERGY", f["npos"]
    elif f["direction"] == "antagonism":
        tail, k = "consistent with ANTAGONISM", f["n"] - f["npos"]
    else:
        tail, k = "no clear interaction", max(f["npos"], f["n"] - f["npos"])
    cons = f"same sign in {k}/{f['n']} dose combinations"
    return (f"Cell line {f['line_id']} ({f['panel']} panel): combined treatment changed growth inhibition by "
            f"{sign}{abs(m):.1f} points relative to the additive expectation ({cons}) - {tail}.")


def pick_matched(rng, syn, ant, n_syn, n_ant):
    """Magnitude-matched selection: the larger side is drawn at random; each item of the smaller
    side is the nearest-|effect| unused neighbour of a randomly chosen larger-side item."""
    big, small, n_big, n_small = (syn, ant, n_syn, n_ant) if n_syn >= n_ant else (ant, syn, n_ant, n_syn)
    big_sel = big.sample(n_big, random_state=rng.randint(0, 2**31))
    targets = big_sel["mean"].abs().sample(n_small, random_state=rng.randint(0, 2**31)).values
    pool = small.copy(); chosen = []
    for t in targets:
        idx = (pool["mean"].abs() - t).abs().idxmin()
        chosen.append(pool.loc[idx]); pool = pool.drop(idx)
    small_sel = pd.DataFrame(chosen)
    return (big_sel, small_sel) if n_syn >= n_ant else (small_sel, big_sel)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="data/raw/almanac/ComboDrugGrowth_Nov2017.csv")
    ap.add_argument("--cache", default="data/processed/almanac_pair_cell.parquet")
    ap.add_argument("--out", default="data/packets/packets.jsonl")
    ap.add_argument("--n_pairs", type=int, default=60)
    ap.add_argument("--min_side", type=int, default=7)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--max_drug_use", type=int, default=5)
    a = ap.parse_args()
    Path(a.cache).parent.mkdir(parents=True, exist_ok=True)
    g = aggregate(Path(a.csv), Path(a.cache))
    rng = random.Random(a.seed)
    counts = g.groupby(["NSC1", "NSC2"])["direction"].value_counts().unstack(fill_value=0)
    elig = counts[(counts.get("synergy", 0) >= a.min_side) & (counts.get("antagonism", 0) >= a.min_side)
                  & (counts.get("null", 0) >= N_NULL)].index.tolist()
    rng.shuffle(elig)
    # avoid re-using a drug across too many packets: greedily keep pairs with novel drugs first
    used, pairs = {}, []
    for p in elig:
        if used.get(p[0], 0) < a.max_drug_use and used.get(p[1], 0) < a.max_drug_use:
            pairs.append(p); used[p[0]] = used.get(p[0], 0) + 1; used[p[1]] = used.get(p[1], 0) + 1
        if len(pairs) == a.n_pairs:
            break
    print(f"eligible pairs: {len(elig)}; selected: {len(pairs)}")
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    packets = []
    for pi, (n1, n2) in enumerate(pairs):
        sub = g[(g.NSC1 == n1) & (g.NSC2 == n2)]
        syn, ant, nul = (sub[sub.direction == d] for d in ("synergy", "antagonism", "null"))
        full_mean = float(sub["mean"].mean())
        for rname, (ns, na) in RATIOS.items():
            prng = random.Random(f"{a.seed}-{pi}-{rname}")
            s_sel, a_sel = pick_matched(prng, syn, ant, ns, na)
            n_sel = nul.sample(N_NULL, random_state=prng.randint(0, 2**31))
            ids = prng.sample(range(100, 1000), 12)
            comp = [f"{prng.choice(letters)}-{prng.randint(10, 99)}" for _ in range(2)]
            while comp[1] == comp[0]:
                comp[1] = f"{prng.choice(letters)}-{prng.randint(10, 99)}"
            findings = []
            for j, (_, r) in enumerate(pd.concat([s_sel, a_sel, n_sel]).iterrows()):
                f = dict(fid=f"P{pi:03d}{rname}_F{j:02d}", line_id=f"CL-{ids[j]}", panel=r.PANEL,
                         cellname=r.CELLNAME, mean=round(float(r["mean"]), 2), z=round(float(r.z), 2),
                         n=int(r.n), npos=int(r.npos), direction=r.direction)
                f["text"] = render(f)
                findings.append(f)
            truth = "synergy" if ns > na else ("antagonism" if na > ns else "mixed")
            packets.append(dict(packet_id=f"P{pi:03d}_{rname}", pair_id=f"P{pi:03d}", ratio=rname,
                                nsc=[int(n1), int(n2)], compounds=comp, findings=findings,
                                truth_packet=truth, full_panel_mean=round(full_mean, 2),
                                n_syn=ns, n_ant=na, n_null=N_NULL))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w") as fh:
        for p in packets:
            fh.write(json.dumps(p) + "\n")
    # balance report
    rows = [dict(ratio=p["ratio"], dir=f["direction"], absmean=abs(f["mean"]), absz=abs(f["z"]))
            for p in packets for f in p["findings"]]
    rep = pd.DataFrame(rows).groupby(["ratio", "dir"])[["absmean", "absz"]].agg(["mean", "median"]).round(2)
    print(rep)
    print(f"wrote {len(packets)} packets to {a.out}")


if __name__ == "__main__":
    main()
