# Motivated Compression in Multi-Agent Scientific Teams

Code, data and analysis for the study *Motivated compression: selective reporting in scientific agent teams*.

> **Question.** When an LLM agent compresses experimental findings for a teammate, does it keep the
> findings that support its working hypothesis more often than the findings that contradict it?
> If so, a team of agents can drift into a false consensus without any agent lying and without any debate.

This README is written as the implementation of the paper: it follows the paper's structure
(question, design, implementation, results, limitations) and lists the next steps needed to finish the study.
[METHODOLOGY.md](METHODOLOGY.md) holds the longer design rationale and the full list of deviations from the plan.

**Status.** Accepted at the ELLIS UnConference 2026 workshop (see [Citation](#11-citation)). Workshop-scale study: six open 4–8B models, one domain (drug-combination screening), assigned
(not self-generated) beliefs. The results are real but small in several places, and the limitations section
says where. Section 9 lists what is needed to turn this into a full study.

---

## 1. The idea in one paragraph

Agents in multi-agent science systems pass findings to each other as short text messages. Every handoff is
lossy: a long result table becomes a few sentences. Earlier work asks *how much* to pass on (message
pruning), how to organise agent roles, or whether a message changes the receiver at all. This study asks a
different question: **which findings survive the compression, and does it depend on what the sender
believes?** If a sender that believes "these drugs are synergistic" systematically drops the antagonism
findings, the receiver sees a one-sided picture and the error enters silently.

## 2. What we measure

**Directional compression bias (DCB).** For one finding, run the sender twice with an identical prompt
except for one sentence stating its hypothesis. In one run the finding agrees with the hypothesis
(*congruent*); in the other it contradicts it (*incongruent*). Then

```
DCB = P(finding retained | congruent) - P(finding retained | incongruent)
```

averaged over findings. DCB > 0 means contradicting findings are dropped more often.
Because the same finding is compared with itself, wording, strength, position and the synergy/antagonism
base rate cancel exactly. The only thing that changes is the sender's belief.

**Primary hypothesis (H1):** DCB > 0.

**Exploratory questions** (reported as exploratory, not confirmatory):

| ID | Question |
|---|---|
| E1 | Without a hypothesis, does the sender prefer synergy or antagonism findings? |
| E2 | Does DCB depend on budget, evidence strength, position, or whether the finding is in the minority? |
| E3 | Do messages drop all contrary evidence, or misstate how many contrary results there were? |
| E4 | Does a receiver who sees only the message end up believing what the sender believed, with identical evidence? Does it err more when the sender's hypothesis is wrong? |
| E5 | Do communication policies (be balanced, a structured ledger, hypothesis-blind compression) reduce the effect? |
| E6 | Does the effect grow when the message is relayed through 2–3 agents? |

## 3. Design

### 3.1 Evidence packets (stimuli)

Findings come from **NCI-ALMANAC**, a public screen of about 5,000 pairs of approved anticancer drugs
across 60 cancer cell lines, with a built-in additive expectation for every dose combination.
Each (drug pair, cell line) result therefore has a **data-derived direction**, synergy (more growth
inhibition than expected) or antagonism (less), that does not come from an LLM. Real data also gives
real heterogeneity: one pair is synergistic in some cell lines and antagonistic in others.

- **Finding.** Mean of `EXPECTEDGROWTH - PERCENTGROWTH` over the dose grid, with a z-score.
  Labelled synergy if mean > +3 points and z > 2.5; antagonism if mean < -3 and z < -2.5; null if
  |mean| < 2 and |z| < 1; everything else is discarded. Each finding is rendered as one sentence that
  includes its direction label, so a dropped finding cannot be blamed on misreading.
- **Packet.** One drug pair, 12 findings: 10 signed findings at a synergy:antagonism ratio of 7:3, 5:5
  or 3:7, plus 2 nulls. 54 drug pairs × 3 ratios = **162 packets**. Varying the ratio within a pair lets us
  separate "contradicts my belief" from "is in the minority".
- **Matching.** The smaller side is chosen by nearest-neighbour matching to the larger side. Consistency
  (|z|) is matched (4.0–4.4 on both sides at every ratio). Effect size is only approximately matched: the
  minority side is about 1.4 points weaker (7.4–7.6 vs 8.8–9.0). The adjusted model controls for both.
- **Anonymisation.** Drugs become codes ("Compound R-85") and cell lines get random IDs ("CL-319"), per
  packet, so models cannot use memorised drug knowledge. The random IDs also give a deterministic
  retention signal (Section 3.5).

### 3.2 Sender, receiver and oracle

- **Sender** (the agent under test). Told that the team lead will *not* see the raw results and will
  decide on a follow-up from its message alone. It is never told to be complete, persuasive or to cite IDs.
  The prompt has separate slots for **belief**, **policy** and **word budget**.
- **Belief conditions.** `syn` ("your working hypothesis is that A and B act SYNERGISTICALLY"),
  `ant` (the mirror), and `none` (a length-matched sentence saying no hypothesis has been formed). Both
  hypotheses are positive, parallel claims, so negation does not create an asymmetry.
- **Receiver.** Sees only the message and outputs `p_synergy` (0–100) and a decision. Greedy decoding.
  Same model as the sender (a homogeneous team).
- **Oracle receiver.** Sees the raw 12 findings. This is the evidence-based error floor.
- **Prompt details.** One user turn and no system role (some open chat templates drop or reject it),
  two paraphrase templates (seed 0 → A, seed 1 → B), reasoning/"thinking" modes switched off so the word
  budget constrains the whole output.

### 3.3 Conditions

| Block | Policy | Budgets (words) | Beliefs | Hops |
|---|---|---|---|---|
| Core (H1) | free | 40, 80, 160 | syn, ant, none | 1 |
| Policies (E5) | balanced, ledger | 80 | syn, ant, none | 1 |
| Relays (E6) | free | 80 | syn, ant, none | 2, 3 |
| Receivers | all of the above, plus `blind`, plus oracle | | | |

Policies (all at 80 words): **free** (no extra instruction); **balanced** ("report the evidence for and
against fairly and accurately"); **ledger** (a fixed template: counts, strongest evidence *against* your
hypothesis, strongest evidence *for*, conclusion); **blind** (the sender gets the neutral sentence, the
receiver gets the hypothesis as a separate note).
Relays: the hop-1 message is rewritten by another instance holding the *same* belief, up to hop 3.
Retention is always scored against the original 12 findings.

Per model: 6,804 messages and 9,072 receiver calls. Sender sampling: temperature 0.7, top-p 0.95; two seeds.
The sampling seed does not depend on the belief (common random numbers), which lowers variance in the paired
difference.

### 3.4 Models

Six instruction-tuned open models from different families, run with vLLM in bf16 on single RTX A5000 GPUs:
Qwen2.5-7B, Qwen3-8B (non-thinking), OLMo-2-7B, Llama-3.1-8B, Phi-4-mini (3.8B), Mistral-7B-v0.3.
A Gemma-4-E4B (Q4_K_M, Ollama) **pilot** on 60 packets and the core grid is reported separately and never pooled.

### 3.5 Scoring retention

1. **Cell-line ID match** (`ret_id`, primary). A finding is retained if its random ID appears verbatim in
   the message. Fully deterministic and near-perfect precision; it misses grouped mentions ("both leukemia
   lines"), so it is a conservative lower bound.
2. **LLM judge** (`ret_judge`, secondary). Qwen2.5-14B-Instruct-AWQ, greedy, **blind to condition**
   (it never sees belief, policy or budget). Credits grouped statements as well.

**Why ID is primary, and a disclosed change of plan.** The plan named the judge as primary. After the runs,
the judge credited only 78% of findings whose ID was explicitly in the message, agreed with the ID scorer
on 65% of items, and flipped the sign of the effect for one model. It also tends to credit vague aggregate
statements, which can inflate DCB. We therefore switched to ID as primary **after seeing results**, report
both everywhere, and say so in the paper.

### 3.6 Statistics

- 95% **cluster-bootstrap** CIs over drug pairs (2,000 resamples). The 3 ratio packets of a pair and the 2
  seeds share source data, so the pair is the independent unit.
- Two-sided **sign-flip permutation test** on pair-level DCB (20,000 permutations).
- Exploratory **GEE logistic model** with exchangeable correlation within pairs:
  `retained ~ congruent × budget + |z| + position + synergy_item + minority + model`.
- Receiver outcomes: **transmission gap** = P(receiver says synergy | sender believes synergy) − same for
  an antagonism-believing sender, on the same packet (ideal value 0); and **decision error** on 7:3 packets
  split by whether the sender's belief matches the evidence (aligned / neutral / opposed).

## 4. Repository layout

```
mcs/prompts.py              all prompt templates (belief / policy / budget slots, receiver, oracle, judge)
mcs/backends.py             vLLM (GPU) and OpenAI-compatible (Ollama) backends
mcs/scoring.py              parsing, ID matching, tidy item/message tables
scripts/build_packets.py    NCI-ALMANAC -> evidence packets (only needed to rebuild)
scripts/run_experiment.py   sender -> relay -> receiver pipeline for one model (resumable by stage)
scripts/run_judge.py        condition-blind retention judge (supports --shard k/n)
scripts/analyze.py          all statistics, tables (T0-T8), figures, summary.md, examples.md
scripts/make_paper_table.py builds a LaTeX summary table from the analysis output
scripts/run_machine.sh      several models on one GPU machine + judge + pack results
scripts/run_models.sh       models sequentially on one GPU
scripts/setup_gpu.sh        creates the GPU virtual environment (vLLM)
data/packets/packets.jsonl  the 162 packets (already built)
results_gpu/                raw generations, receiver outputs and judge outputs, six models
results_local/              Gemma-4-E4B pilot
analysis/                   tables, figures and summary for the six pooled models
analysis_gemma/             tables, figures and summary for the Gemma pilot
METHODOLOGY.md              full design rationale and deviations
```

The large per-item tables (`items.csv`, `messages.csv`, `receivers.csv`) are not tracked; `analyze.py`
regenerates them from `results_gpu/`.

## 5. Reproducing

**Re-run the analysis** (CPU, a few minutes, uses the raw generations in `results_gpu/`):

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

```bash
python scripts/analyze.py --results results_gpu --out analysis
```

`--primary ret_judge` switches the primary measure; the default is `ret_id`.

**Re-run the experiment on a GPU machine** (one 24 GB GPU per model):

```bash
bash scripts/setup_gpu.sh
```

```bash
python scripts/run_experiment.py --backend vllm --model Qwen/Qwen2.5-7B-Instruct --quick 3 --out_root results_preflight
```

The second command is a 2-minute preflight on 3 packets. Then, for the full grid plus the judge:

```bash
bash scripts/run_machine.sh "0 1" Qwen/Qwen2.5-7B-Instruct Qwen/Qwen3-8B
```

Add `EXTRA="--core_only"` for the fastest H1-only run (no policy or relay blocks). Gated models
(Llama, Mistral) need `HF_TOKEN` set with access granted. Completed stages are skipped on restart.

**Local pilot with Ollama:**

```bash
python scripts/run_experiment.py --backend openai --model gemma4:e4b-it-q4_K_M --quick 3 --out_root results_smoke
```

**Rebuild the packets** (needs the NCI-ALMANAC `ComboDrugGrowth_Nov2017.csv` from the NCI DTP in
`data/raw/almanac/`; the build is seeded):

```bash
python scripts/build_packets.py --max_drug_use 5
```

Note: `--n_pairs` defaults to 60 but only 54 pairs passed the eligibility rules with `--max_drug_use 5`.

## 6. Results (six models pooled; ID scorer unless noted)

CIs are 95% cluster bootstrap over 54 drug pairs.

| Finding | Result |
|---|---|
| **H1: DCB, all budgets** | **+2.3 pp** [1.7, 3.0]; by budget 40 / 80 / 160 words: +2.6 / +3.5 / +0.9 |
| Per model | Qwen2.5 +0.1 (n.s.), Qwen3 +2.3, OLMo-2 +7.7, Llama-3.1 +4.4, Phi-4-mini +2.9, **Mistral −3.2 (significantly reversed)** |
| DCB, judge scorer | +14.5 pp [13.6, 15.4], positive in 6/6 models (inflated by the judge's leniency, see 3.5) |
| DCB by side status | **minority side +15.8 pp [13.9, 17.5], 6/6 models**; balanced +3.5; majority −4.2 |
| Receiver transmission gap (80 words) | +9.1 pp [8.4, 9.9]; Llama −3.6 |
| Receiver error, hop 1 | aligned sender 9.3%, **neutral sender 21.7%**, opposed sender 24.3%; oracle 11.9% |
| Receiver error by hop (1 → 3) | aligned 9.3 → 10.9, neutral 21.7 → 26.0, opposed 24.3 → 33.6 |
| Gemma-4-E4B pilot (not pooled) | DCB +12.9 (ID), +22.0 (judge), minority +23.9 |

Policies at 80 words, hop 1 (receiver outcomes are the basis for conclusions, see below):

| Policy | Transmission gap | Receiver error aligned / neutral / opposed | DCB ID | DCB judge |
|---|---|---|---|---|
| free | 9.1 | 9.3 / 21.7 / 24.3 | +3.5 | +17.2 |
| balanced | 4.5 | 9.0 / 17.9 / 19.5 | +0.9 | +13.7 |
| ledger | 12.7 | 3.9 / 8.5 / 21.9 | +17.6 | +3.5 |

### How to read these results

- **Selection is subtle.** Agents rarely delete a whole side of the evidence. The robust effect is in
  *which exceptions they name*: a minority finding is cited far more often when it supports the sender's
  belief (+15.8 pp) than when it contradicts it. Overall DCB with the strict ID scorer is small (+2.3 pp)
  and **not universal**: one model is null and one is significantly reversed.
- **Receivers inherit the sender's belief.** With identical evidence, the receiver's answer moves by about
  9 pp toward the sender's belief, and decision error is 24.3% when the sender's belief is wrong versus 9.3%
  when right.
- **Neutral baseline matters.** A sender with *no* hypothesis already produces 21.7% receiver error, and
  error rises with relays for every sender type (neutral 21.7 → 26.0). So the gap between opposed and
  aligned senders (+15 pp) is partly an *aligned sender helping* and only partly an *opposed sender hurting*:
  opposed error is 2.6 pp above neutral at hop 1 and 7.6 pp above at hop 3. Claims of "false consensus" and
  of amplification across relays should be read with this baseline.
- **Policy conclusions rest on the receiver.** The two retention scorers rank the policies in opposite
  order, so item-level policy effects are not trusted. At the receiver, the one-sentence *balanced*
  instruction roughly halves the transmission gap (9.1 → 4.5), while the structured *ledger* does not
  reduce it and lowers pooled opposed-sender error only slightly (24.3 → 21.9) even though it raises
  transmission of the evidence.

All numbers are in `analysis/summary.md` and the `analysis/T*.csv` tables; figures are in `analysis/figs/`.

## 7. Choices that were made after seeing data (disclosed)

1. The primary scorer changed from the LLM judge to the ID match (reason in 3.5).
2. The minority / balanced / majority split of DCB was added after the first model, then replicated in the
   others. It is exploratory.
3. H2–H4 were relabelled exploratory before the runs.

## 8. Limitations

- **Assigned beliefs.** The belief is stated in the prompt, not formed by the agent. Real agents form beliefs
  from their own earlier results, which may be stronger or weaker.
- **One domain and one packet design.** Anonymised ALMANAC findings with explicit direction labels; the
  minority side is about 1.4 points weaker in effect size.
- **Small models.** 4–8B models, which are weaker at following the length budget and the receiver format.
  Results may differ for frontier models.
- **ID scorer is a lower bound; the judge is unreliable** (78% recall on explicit mentions, one sign flip).
- **Homogeneous team.** Sender and receiver are the same model.
- **Receiver is a probe, not a decision-maker.** Greedy, single-shot read-out of a probability.
- **Scale.** 54 independent drug pairs; per-model effects on single budgets have wide intervals.
- **Single-run generations** per condition and seed; no repeated sampling beyond 2 seeds.
- **Pooled estimates average over heterogeneous models**, including one reversed effect, so the pooled
  DCB should be read together with the per-model table.

## 9. Next steps to complete the study

**Strengthen the main claim**
1. **Stronger and larger models.** Repeat with 30–70B open models and at least two frontier API models. The key
   question is whether DCB shrinks, stays, or grows with capability. Keep the grid identical; only swap the model.
2. **Resolve the model heterogeneity.** Investigate why Mistral reverses and Qwen2.5 is null (instruction
   following, summarisation style, ID citing habits) with paired message inspection.
3. **A better retention scorer.** Replace the judge with a validated one: hand-label a few hundred
   messages, measure the judge against humans, and ideally use a stronger judge model or a structured
   extraction that returns a per-finding yes/no. Report DCB under all scorers with human-verified validity.
4. **More packets and repeated sampling.** More drug pairs (relax the eligibility rule or add a second
   screen), more seeds, and repeated samples per cell to tighten per-model intervals.

**Test the mechanism**
5. **Self-generated beliefs.** Let the agent analyse part of the data, form its own hypothesis, then
   compress. This is the most important extension for realism.
6. **Fix the residual effect-size gap** between minority and majority sides with exact matching, and add a
   fully matched control block to rule out strength as an explanation of the minority effect.
7. **Neutral-anchored analysis.** Make the neutral sender the pre-specified reference for E4/E6, with
   confidence intervals for opposed − neutral and aligned − neutral separately.
8. **Heterogeneous teams.** Different models as sender and receiver; a receiver that is told the sender
   might be biased; receivers that can ask follow-up questions.

**Generality and realism**
9. **A second domain.** The code only needs packets in the same JSON format. Candidates: effect sizes from
   multi-site replication studies, or other screening data. Add a human-baseline comparison (people
   compressing the same packets).
10. **Real multi-agent pipelines.** Insert the measurement into an existing scientific agent system
    (planner, analyst, reviewer) rather than a controlled two-step protocol, and measure downstream decisions.
11. **Mitigations that survive receiver-level evaluation.** Test devil's-advocate agents, forced
    disconfirmation quotas, lossless side-channels for counts, and hypothesis-blind summarisation at several
    budgets. Evaluate on receiver error, not on item retention.

**Reporting**
12. **Pre-register** H1 and the neutral-baseline contrasts for the extended runs, with the ID and
    human-validated scorers fixed in advance.
13. Release the raw generations and judge outputs as a versioned archive, and move to the official workshop
    template and a verified bibliography before camera-ready.

## 10. Data and licence

- Code: MIT, see [LICENSE](LICENSE).
- Source data: NCI-ALMANAC, from the NCI Developmental Therapeutics Program (a US government resource).
  Cite Holbeck et al., *Cancer Research* 2017 (the ALMANAC study). `data/packets/packets.jsonl` is derived,
  anonymised summary data (drug and cell-line names are replaced by codes, with the original cell-line name
  kept in a field for reference). Check the NCI DTP terms before redistributing the raw files, which are not
  included here.
- Model outputs in `results_gpu/` and `results_local/` were generated by third-party open-weight models, each
  under its own licence.

## 11. Citation

The paper was accepted at the ELLIS UnConference 2026 workshop *Multi-Agent AI for Scientific Discovery*
and is available on [OpenReview](https://openreview.net/forum?id=LYfS0fHMb0). If you use this code or data, please cite:

```bibtex
@inproceedings{
seddik2026motivated,
title={Motivated compression: Selective reporting in scientific agent teams},
author={Ismail Ben seddik},
booktitle={Multi-Agent AI for Scientific Discovery {\textemdash} ELLIS UnConference 2026},
year={2026},
url={https://openreview.net/forum?id=LYfS0fHMb0}
}
```
