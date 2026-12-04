"""Build paper/table_main.tex from analysis/T8_model_summary.csv (main models + pooled) and
analysis_gemma/T8_model_summary.csv (Gemma pilot, reported as a separate, unpooled row)."""
import pandas as pd
from pathlib import Path

COLS = [("DCB_id_all_budgets", "\\dcb{} (ID)"), ("DCB_judge_all_budgets", "\\dcb{} (judge)"),
        ("DCB_id_minority", "\\dcb{} minority"), ("transmission_gap_b80", "Transm."),
        ("err_aligned_h1", "Err.\\ al."), ("err_opposed_h1", "Err.\\ opp."), ("err_opposed_h3", "Opp.\\ hop 3"),
        ("oracle_err", "Oracle")]
NAMES = {"Qwen2.5-7B-Instruct": "Qwen2.5-7B", "Qwen3-8B": "Qwen3-8B", "OLMo-2-1124-7B-Instruct": "OLMo-2-7B",
         "Llama-3.1-8B-Instruct": "Llama-3.1-8B", "Phi-4-mini-instruct": "Phi-4-mini (3.8B)",
         "Mistral-7B-Instruct-v0.3": "Mistral-7B-v0.3", "pooled": "\\textbf{Pooled (6 models)}",
         "gemma4:e4b-it-q4_K_M": "Gemma-4-E4B$^\\dagger$"}


def fmt(v):
    v = "-" if pd.isna(v) else str(v)
    return v.replace("[", "{\\scriptsize[").replace("]", "]}")


main = pd.read_csv("analysis/T8_model_summary.csv")
rows = [r for _, r in main.iterrows() if r.model != "pooled"] + [main[main.model == "pooled"].iloc[0]]
gem = Path("analysis_gemma/T8_model_summary.csv")
extra = [r for _, r in pd.read_csv(gem).iterrows() if r.model != "pooled"] if gem.exists() else []
out = ["\\begin{tabular}{l" + "c" * len(COLS) + "}\\toprule",
       "Model & " + " & ".join(h for _, h in COLS) + " \\\\ \\midrule"]
for r in rows:
    if r.model == "pooled":
        out.append("\\midrule")
    out.append(NAMES.get(r.model, r.model) + " & " + " & ".join(fmt(r.get(c)) for c, _ in COLS) + " \\\\")
for r in extra:
    out.append("\\midrule")
    out.append(NAMES.get(r.model, r.model) + " & " + " & ".join(fmt(r.get(c)) for c, _ in COLS) + " \\\\")
out.append("\\bottomrule\\end{tabular}")
Path("paper/table_main.tex").write_text("\n".join(out) + "\n")
print("\n".join(out))
