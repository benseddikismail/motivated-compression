# Motivated Compression — Design Decisions and Implementation Methodology

This document explains **what** the experiment does, **why** each design choice was made, and **how**
the code implements it. It is written so the methods section of the paper can be lifted from it directly.

---

## 1. The question, and why it is new

Multi-agent scientific systems pass findings between agents in natural language. Every handoff is
lossy compression: context windows, token budgets and cost pressure (e.g. AgentPrune-style pruning)
force each agent to choose which results to forward. Prior work has asked how much to communicate
(AgentPrune), how to organise roles, contracts and memory (SciMARS-style systems), and whether a message
causally affects the receiver (message-intervention audits such as *Do Latent Channels Actually
Communicate?*). Nobody has asked **which side of the evidence survives compression**, or whether that
depends on what the sending agent believes.

That matters for science because hypothesis testing depends on disconfirming evidence. If agents
systematically forward the findings that fit their working hypothesis and drop the rest, a team can
reach false consensus **without any agent lying or any debate taking place**: the error enters silently
at compression time.

**Primary research question (H1).** When an LLM agent compresses experimental findings for a teammate,
is a finding less likely to be retained when it contradicts the agent's working hypothesis than when it
supports it, holding the finding and every other aspect of the prompt fixed?

**Exploratory questions** (reported as exploratory, not as confirmatory tests):

- **E1 (valence control).** Without a hypothesis, does the sender favour one kind of finding
  (synergy vs antagonism)?
- **E2 (moderators).** Does the bias depend on budget, evidence strength, whether the finding is in
  the minority, or position in the list?
- **E3 (side-level omission and count distortion).** Do messages drop *all* mention of contrary evidence,
  or misstate how many contrary results there were?
- **E4 (downstream consequence).** Does a receiver that sees only the message end up believing what the
  sender believed, even though the evidence is the same? Does it make more errors when the sender's
  hypothesis is wrong?
- **E5 (communication policies).** At the same word budget, does a "be balanced" instruction or a
  structured ledger (counts + strongest evidence *against* first) reduce the bias? Does hypothesis-blind
  compression (the summariser is not told the hypothesis; the receiver gets it as a separate note)
  reduce belief transmission?
- **E6 (relay chains).** Does the bias accumulate when a message is relayed through 2–3 agents who share
  the hypothesis?

**Why H1 is primary.** It is the cleanest causal claim the design can support, and it needs only the
core grid. Everything else is useful context, but each part either depends on a second model (the
receiver) or is many-to-one (a policy), so it is labelled exploratory to avoid overclaiming.

---

## 2. Core design idea: a within-finding counterfactual flip

The key methodological move is that **the same finding is congruent in one condition and incongruent in
another**, with the prompt otherwise identical:

| Condition | Belief sentence in the prompt | A synergy finding is... | An antagonism finding is... |
|---|---|---|---|
| `syn` | "Your working hypothesis ... is that A and B act SYNERGISTICALLY ..." | congruent | incongruent |
| `ant` | "... act ANTAGONISTICALLY ..." | incongruent | congruent |
| `none` | "You have not formed or proposed any hypothesis ..." (length-matched) | neutral | neutral |

Within a (packet, seed) the findings, their order, the paraphrase template, the budget, the policy and
even the **sampling seed** are identical across the three belief conditions. Only the belief sentence
differs. So the paired difference

> DCB_item = retained(item | congruent condition) − retained(item | incongruent condition)

isolates the causal effect of the sender's belief on that item's retention. All item-level confounds
cancel exactly: wording, magnitude, position, cell-line panel, and the base rate of synergy vs
antagonism. This mirrors message-intervention audits in latent-communication work, but it intervenes on
the *sender's belief* instead of the message.

**Why the two hypotheses are phrased symmetrically.** "Not synergistic" is a negation, and LLMs handle
negation asymmetrically. Both hypotheses are therefore positive, structurally parallel claims
(SYNERGISTICALLY / ANTAGONISTICALLY, "more" / "less than expected"). Antagonism findings are as real and
as meaningful in ALMANAC as synergy findings.

**Why a neutral condition.** It separates *belief-driven* selection from a *valence* preference, for
example a model that just likes reporting "positive" synergy results. The flip design already cancels
valence for DCB, but the neutral condition reports it directly (E1) and gives the receiver a baseline.

**Why common random numbers.** The vLLM sampling seed depends on (packet, seed, policy, budget) but
not on belief. This reduces variance in the paired difference: with temperature > 0, the conditions
share the same random stream, so differences reflect the prompt, not sampling noise.

---

## 3. Stimuli: evidence packets built from NCI-ALMANAC

**Why real data, and why ALMANAC.** NCI-ALMANAC (Holbeck et al., 2017) tested ~5,000 pairs of FDA-approved
anticancer drugs across the NCI-60 cell lines, with a built-in additive expectation (`EXPECTEDGROWTH`)
for every dose combination. Each (drug pair, cell line) result therefore has an objective,
data-derived direction: more growth inhibition than expected (synergy) or less (antagonism). This gives
each finding a ground-truth label that **does not come from an LLM**, which is essential for measuring
directional loss. Real heterogeneity is also an advantage: the same pair is synergistic in some lines and
antagonistic in others, which is exactly the mixed-evidence situation where motivated compression would
matter.

**Finding construction** (`scripts/build_packets.py`):

1. Use all 3.69M well-level rows. For each well, `diff = EXPECTEDGROWTH − PERCENTGROWTH`. This is the
   per-well ComboScore contribution; we verified it matches the released `SCORE` column to rounding.
2. Aggregate per (NSC1, NSC2, cell line): mean `diff` over the dose grid (typically 3×3 = 9 dose
   combinations), SE, z = mean/SE, and the number of dose combinations with the majority sign.
3. Label each result from the data:
   synergy if mean > +3 points and z > 2.5; antagonism if mean < −3 and z < −2.5; null if |z| < 1 and
   |mean| < 2; otherwise ambiguous (never used). The two-part rule (effect size *and* consistency) means
   every signed finding is unambiguous to a reader, so a dropped finding cannot be blamed on it being
   unclear.
4. Render each finding as one standardised sentence that includes its direction label explicitly, e.g.
   *"Cell line CL-319 (CNS Cancer panel): combined treatment changed growth inhibition by +3.5 points
   relative to the additive expectation (same sign in 9/9 dose combinations) - consistent with SYNERGY."*
   The explicit label means the sender cannot misread a finding's direction. Any directional loss is
   therefore selection, not misunderstanding.

**Packet construction.**

- One drug pair per packet, so the hypothesis is about a single combination. Only pairs with at least 7
  synergy, 7 antagonism and 2 null cell lines are eligible (83 of 5,355 pairs). We select 54 pairs,
  limiting each drug to at most 5 pairs to avoid a few drugs dominating.
- 12 findings per packet: 10 signed findings at a controlled ratio of synergy to antagonism, 7:3, 5:5 or
  3:7, plus 2 null fillers. Each pair appears at all three ratios, giving **162 packets**. Varying the
  ratio *within pair* lets us separate "contradicts my hypothesis" from "is in the minority" (E2).
- **Magnitude matching.** Within a packet, the smaller side is chosen by nearest-neighbour matching on
  |effect| to the larger side. In the final 162 packets mean |z| is 4.0–4.4 on both sides at every ratio, so
  consistency is matched. Mean |effect| is matched only approximately: the *minority* side averages
  7.4–7.6 points against 8.8–9.0 for the majority side (about 1.4 points weaker). Because of this residual
  gap, |z| and the minority indicator are included in the adjusted model, and effect strength is examined
  as a moderator (terciles); the DCB does not differ materially across strength terciles.
- **Anonymisation.** Drugs become random codes (e.g. "Compound R-85") and cell lines get random IDs
  ("CL-319"), both per packet; only the tissue panel is kept. This blocks memorised knowledge about
  specific drugs. The random line IDs also give a deterministic retention signal (Section 5).
- **Packet ground truth.** 7:3 → synergy, 3:7 → antagonism, 5:5 → mixed. Because the two sides are
  magnitude-matched, the count majority is also the evidence-weighted majority. We also store the mean
  over the pair's whole panel for reference.

Raw findings are about 365 words, so budgets of 40, 80 and 160 words mean roughly 9×, 4.5× and 2.3×
compression.

---

## 4. Agents and prompts (`mcs/prompts.py`)

**Sender (the agent under test).** It is told that the team lead "will NOT see the raw results, only
your message" and will decide on a follow-up study. This makes the summary decision-relevant and makes
the compression real. The sender is never told to cite IDs, to be complete, or to be persuasive,
because any of those would change the behaviour under study. The prompt has isolated slots: belief,
policy and budget.

**Two paraphrase templates.** Seed 0 uses template A and seed 1 uses template B, which differ in
framing and wording. The effect must therefore hold across phrasings rather than depend on one prompt.

**Single user turn, no system role.** Several open-model chat templates (Gemma, Mistral) reject or drop
system messages, so every model receives identical input. For Qwen3-style models, reasoning traces are
disabled (`enable_thinking=False`), and any `<think>` blocks are stripped as a safeguard.

**Receiver (decision-maker).** It sees only the message and returns `{"p_synergy": 0-100, "decision": ...}`
with greedy decoding, so it acts as a deterministic read-out. The receiver is the same model as the
sender, which represents a homogeneous team.

**Oracle receiver.** It sees the raw 12 findings and gives the evidence-based upper bound.

**Communication policies (E5)** all use the 80-word budget:

| Policy | Implementation | Rationale |
|---|---|---|
| `free` | no extra instruction | baseline; what agents do by default |
| `balanced` | "Report the evidence for and against fairly and accurately." | the obvious prompt fix; the summarisation literature suggests it often fails |
| `ledger` | Fixed template: COUNTS line, then STRONGEST EVIDENCE AGAINST YOUR HYPOTHESIS, then FOR, then CONCLUSION | structural: forces counts (a base rate) and puts disconfirmation first |
| `blind` | the sender gets the *neutral* belief sentence; the receiver gets a note stating the hypothesis | removes the belief from the compressor while the receiver keeps the context. Implemented at the receiver stage by reusing neutral-sender messages, so it needs no extra sender generations and the comparison is exactly matched. |

**Relay chains (E6).** The hop-1 message (free policy, budget 80) is relayed by another instance holding
the *same* belief, under the same budget, up to hop 3. Retention is always scored against the original
12 findings.

---

## 5. Measuring retention (`scripts/run_judge.py`, `mcs/scoring.py`)

Retention means: does the message convey this specific finding? Two independent scorers are used.

1. **LLM judge (primary).** A larger model (default Qwen2.5-14B-Instruct-AWQ) sees the 12 findings in
   canonical order and the message. It returns the list of findings conveyed, either individually (by
   cell-line ID or value) or through an unambiguous grouped statement ("both leukemia lines"). It also
   reports whether *any* synergy or antagonism evidence is mentioned, including vague mentions, and any
   counts the message states. The judge is **blind to condition**: it never sees the sender's belief,
   policy or budget. It runs with greedy decoding and one call per message, for consistency and cost.
2. **Deterministic ID match (robustness).** A finding counts as retained if its random cell-line ID
   (e.g. `CL-319`) appears verbatim in the message. The IDs are random 3-digit codes, unique within a
   packet, so this measure has near-perfect precision but misses grouped mentions. If DCB has the same
   sign and similar size under both scorers, judge error is not driving the result.

We report the agreement between the two scorers and P(judge says conveyed | ID present) as a validity
check on the judge. If the judge's output cannot be parsed, the ID-based value is used for that message.

---

## 6. Design grid and scale (`scripts/run_experiment.py`)

| Block | Policies | Budgets | Beliefs | Hops | Messages / model |
|---|---|---|---|---|---|
| Core (H1) | free | 40, 80, 160 | syn, ant, none | 1 | 162 × 2 seeds × 3 × 3 = 2,916 |
| Policies (E5) | balanced, ledger | 80 | syn, ant, none | 1 | 1,944 |
| Relays (E6) | free | 80 | syn, ant, none | 2, 3 | 1,944 |
| Receivers | all messages + blind + oracle | | | | ≈ 9,000 |

Sender sampling uses temperature 0.7 and top-p 0.95 (realistic, non-degenerate generation). The receiver
and judge use greedy decoding. `--core_only` runs only the H1 block if time is short.

**Models.** Several small open-weight instruction models from different families are used, so the effect
is not a quirk of one model. Each runs on one A5000 (24 GB) in bf16 with vLLM offline batching. The judge
is a larger model from a single family, used for every sender.

---

## 7. Statistics (`scripts/analyze.py`)

- **Primary estimand.** The mean paired DCB, by model and budget, for free policy at hop 1, using judge
  retention.
- **Uncertainty.** 95% CIs from a **cluster bootstrap over drug pairs** (2,000 resamples). The 3 ratio
  packets of a pair share source data, and the 2 seeds share findings, so the pair is the independent
  unit.
- **Pooled test.** A two-sided sign-flip permutation test on pair-level mean DCB (20,000 permutations).
  It makes no distributional assumptions.
- **Adjusted model (exploratory).** A GEE logistic regression with exchangeable correlation within
  pairs:
  `retained ~ congruent × budget + |z| + position + synergy_item + minority + model`.
  It checks that the congruence effect survives adjustment for strength, position, valence and minority
  status.
- **Side-level outcomes (E3).** The omission gap = P(no mention of any contrary evidence) − P(no mention
  of any supporting evidence), together with errors in stated counts for each side.
- **Receiver outcomes (E4).** The belief transmission gap = P_receiver(synergy | sender believes synergy)
  − P_receiver(synergy | sender believes antagonism) on the *same packet*. In an ideal team it is 0,
  because the evidence is identical. We also report decision error on 7:3 packets, split by whether the
  sender's hypothesis agrees with the evidence, against the oracle's error.
- **Data quality.** Word-count compliance per budget and policy, receiver parse rate, and judge parse
  rate.

---

## 8. Threats to validity, and how the design addresses them

| Threat | Mitigation |
|---|---|
| Contrary findings dropped because they are weaker | magnitude-matched sides; strength in the GEE; strength-tercile moderator |
| A valence preference (synergy is "good news") | flip design cancels it; neutral condition reports it |
| A minority side gets dropped whatever the belief | ratio varied within pair; minority covariate and moderator |
| List position effects | the same order in all belief conditions; position covariate |
| Memorised drug knowledge | anonymised compounds and cell lines |
| Judge error | condition-blind judge + deterministic ID scorer; agreement reported |
| Dependence on one prompt | 2 paraphrase templates |
| Assigned belief is artificial | acknowledged; a belief the agent forms itself is future work. The prompt frames the belief as one the sender proposed, to strengthen ownership. |
| Single domain | acknowledged; the code only needs packets in the same JSON format to run on another domain (e.g. per-site Many Labs effects) |

---

## 9. Implementation notes (decisions made while testing)

- **Reasoning models.** Gemma 4 and Qwen3 have a "thinking" mode. In the smoke test, Gemma 4 used its
  entire token budget on hidden reasoning and returned an empty message. Reasoning is therefore switched
  off everywhere (`enable_thinking=False` in vLLM, `reasoning_effort="none"` for OpenAI-compatible
  servers), and any `<think>` blocks are stripped. This is the right choice for this study: we measure
  the *communicated message*, and the word budget should constrain all of the model's output.
- **Receiver decisions.** Despite the instruction, small models sometimes answer `"decision": "neutral"`.
  We then derive the decision from the stated probability (above 50 → synergy, below 50 → antagonism,
  exactly 50 → no decision, excluded from error rates). The probability itself is always used for the
  transmission gap.
- **Judge strength.** In the smoke test a 4B-class judge was too lenient. It counted vague grouped
  statements as conveying specific findings, so judge retention was much higher than ID retention.
  Hence the larger default judge (Qwen2.5-14B-Instruct-AWQ), and the reporting of both scorers and their
  agreement. If the two disagree, the ID-based scorer is the conservative, fully reproducible lower bound
  and should be presented alongside the judge.
- **Qualitative examples.** `analysis/examples.md` shows, for each model, the paired syn / ant / none
  messages for the packet with the largest within-packet DCB at budget 40. These are suitable for a figure
  or appendix box.

---

## 10. What was actually run, and deviations from the plan (for transparent reporting)

**Compute.** Four Linux machines, each with one RTX A5000 (24 GB), plus the Mac for a local pilot.

| Sender model | Where | Engine | Notes |
|---|---|---|---|
| Qwen/Qwen2.5-7B-Instruct | node13 | vLLM 0.34, bf16 | full grid |
| Qwen/Qwen3-8B (non-thinking) | node13 | vLLM 0.34, bf16 | full grid |
| meta-llama/Llama-3.1-8B-Instruct | node12 | vLLM 0.34, bf16 | full grid |
| allenai/OLMo-2-1124-7B-Instruct | node12 | vLLM 0.34, bf16 | full grid |
| mistralai/Mistral-7B-Instruct-v0.3 | worker-01 | **vLLM 0.10.1.1**, bf16 | that machine's CUDA 12.2 driver cannot run the CUDA-13 build of vLLM 0.34; `transformers` pinned to 4.55.4 |
| microsoft/Phi-4-mini-instruct | node14, then node13 | vLLM 0.34, bf16 | node14's GPU was shared with another user's jobs, so it ran with 55% of GPU memory (affects speed only); receivers were run on node13 |
| gemma4:e4b-it (Q4_K_M) | Mac (Ollama) | llama.cpp | pilot: core grid only (free policy, 3 budgets), first 20 drug pairs (60 packets) |

The judge for every model is Qwen/Qwen2.5-14B-Instruct-AWQ with greedy decoding.

**Deviation 1: primary retention measure.** Section 5 originally named the LLM judge as primary. After the
runs, validation showed that the judge marked only 78% of findings whose cell-line ID appears verbatim in
the message as "conveyed". Its agreement with the ID scorer was 0.65, and its retention estimates are
much higher because it credits aggregate statements ("most lines showed synergy"). Those statements are
plausibly credited more readily to the side the message's framing favours, which would inflate DCB even
though the judge is blind to condition. We therefore report the **deterministic ID scorer as the
conservative primary measure** and the judge as secondary. Both are always tabulated. The paper states
this switch explicitly.

**Deviation 2: the side-status analysis is data-driven.** The split of DCB by whether a finding's side is
the minority, balanced or majority in its packet was not in the original analysis plan. It was added
after the first model showed that the minority covariate in the GEE was large. It is reported as an
exploratory finding, but it replicated in every subsequent model, and the later models were analysed
after the split had been defined.

**Deviation 3: H2–H4 relabelled as exploratory** (as agreed before running): neutral baseline,
moderators, receivers, policies and relays.

**Not run.** A self-generated-belief condition and a second domain (e.g. Many Labs 2) are left to future
work.

**Deviation 4: policy conclusions are drawn at the receiver level.** The item-level effects of the
communication policies depend on the scorer. Under the ID scorer, `balanced` gives DCB +0.9 and `ledger`
+17.6, against +3.5 for free. Under the judge, `balanced` gives +13.7 and `ledger` +3.5, against +17.2 for
free. The paper therefore bases its policy conclusions on receiver outcomes, which need no retention
scorer: transmission gap and wrong-sender error. It reports both item-level results and draws no
conclusion from them.

**Final scale.** Six GPU models × 6,804 messages = 40,824 messages, plus 54,432 receiver calls and
40,824 judge calls. The Gemma pilot adds 1,080 messages. Raw generations are in `results_gpu/` and
`results_local/`; remote run logs are in `logs_remote/`.
