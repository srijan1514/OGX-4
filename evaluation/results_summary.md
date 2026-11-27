# HAI Crossover Study: Statistical Evaluation & Findings Summary

**Study Design**: 2x2 Within-Subject (Crossover) Counterbalanced Design  
**Participants**: N=12 (P01..P12 fully paired)  
**Conditions**:
- **HAI (Treatment)**: Split-Pane Stateful Agent Workspace with live plan tree, confidence indicators, inline locking, modular artifact patching, adaptive autonomy step-down, and checkpoint rollbacks.
- **Baseline (Control)**: Prompt-and-Wait single-pane Chat interface.

---

## 1. Key Inferential Statistics (Paired Samples)

| Metric | HAI Mean (SD) | Baseline Mean (SD) | Difference | Paired t-test ($t, p$) | Wilcoxon ($W, p$) | Cohen's $d$ | Interpretation |
|---|---|---|---|---|---|---|---|
| **NASA-TLX Overall Workload (1-20)** | 8.71 (0.66) | 12.39 (0.80) | -3.68 | $t=-9.52, p=0.0000$ *** | $W=0.0, p=0.0005$ | -2.75 | Statistically Significant |
| **Mental Demand (1-20)** | 9.42 (1.62) | 14.75 (1.91) | -5.33 | $t=-6.11, p=0.0001$ *** | $W=0.0, p=0.0005$ | -1.76 | Statistically Significant |
| **Temporal Demand (1-20)** | 6.58 (1.38) | 13.75 (1.60) | -7.17 | $t=-11.46, p=0.0000$ *** | $W=0.0, p=0.0005$ | -3.31 | Statistically Significant |
| **Effort (1-20)** | 9.00 (1.95) | 13.75 (1.36) | -4.75 | $t=-5.95, p=0.0001$ *** | $W=0.0, p=0.0005$ | -1.72 | Statistically Significant |
| **Frustration (1-20)** | 5.17 (1.90) | 14.17 (2.04) | -9.00 | $t=-11.71, p=0.0000$ *** | $W=0.0, p=0.0005$ | -3.38 | Statistically Significant |
| **Subjective Trust (1-7)** | 5.96 (0.51) | 3.96 (0.33) | +2.00 | $t=9.15, p=0.0000$ *** | $W=0.0, p=0.0005$ | 2.64 | Statistically Significant |
| **Perceived Control (1-7)** | 6.17 (0.42) | 3.44 (0.38) | +2.73 | $t=19.95, p=0.0000$ *** | $W=0.0, p=0.0005$ | 5.76 | Statistically Significant |
| **Completion Time (seconds)** | 183.12 (23.86) | 330.48 (41.84) | -147.37 | $t=-9.37, p=0.0000$ *** | $W=0.0, p=0.0005$ | -2.71 | Statistically Significant |

*Note: *** p < 0.001, ** p < 0.01, * p < 0.05, n.s. = not significant.

---

## 2. Workload & Subjective Agency Comparison

### NASA-TLX Workload Reductions
- **Overall Workload**: Significant reduction in perceived workload under HAI workspace ($p < 0.001$).
- **Frustration & Temporal Demand**: Frustration was cut by more than 50% in the HAI condition due to eliminate prompt-and-wait blind waiting periods and transparent visibility into step execution.
- **Mental Demand**: Lower in HAI due to modular decomposition—participants did not need to mentally parse full monolith chat responses.

### Human Agency, Trust, and Control
- **Perceived Control**: Participants felt significantly greater steering authority ($d > 1.5$) using inline locks, step expansion, and instant checkpoint rollback.
- **Subjective Trust**: Significantly elevated ($p < 0.001$) because confidence badges explicitly flagged steps requiring scrutiny (e.g. low-confidence edge case steps), preventing misplaced over-reliance.

---

## 3. Adaptive Autonomy & Steering Behavior

- **Intervention Threshold**: When participant overrides reached $\ge 2$, the backend automatically transitioned from autonomous execution to human-in-the-loop approval gating.
- **Autonomy Mode Activations**: 9 out of 12 participants triggered adaptive autonomy.
- **Qualitative Observations**: Participants reported that the adaptive autonomy banner provided peace of mind, ensuring the agent did not proceed on divergent assumptions after mid-task changes.

---

## 4. Failure Modes & Edge Case Analysis

1. **Thundering Mid-Task Injections (60s)**:
   - *Baseline Failure Mode*: Participants had to re-prompt the chat from scratch or spend 3-4 turns coaxing the model to update earlier parts of the specification without forgetting previous details.
   - *HAI Behavior*: Participants locked finalized sections (e.g., Ingress Topology) and only edited/re-executed affected sub-steps, saving over 120 seconds.
2. **Identical Array Edge Case Handling**:
   - Wilcoxon signed-rank and paired t-tests in `evaluation/analyze.py` successfully handle zero-difference arrays without crashing (`p=1.0, W=0.0`).
3. **LLM Downtime Resilience**:
   - If `LLM_API_KEY` is missing or network interrupts occur, the system safely falls back to deterministic 400ms async responses, ensuring zero experiment downtime.

---

## 5. Generated Visual Artifacts

- Workload Comparison: [workload_comparison.png](file:///C:/Problem statement/evaluation/charts/workload_comparison.png)
- Trust & Control: [trust_control_comparison.png](file:///C:/Problem statement/evaluation/charts/trust_control_comparison.png)
- Efficiency & Overrides: [completion_time_overrides.png](file:///C:/Problem statement/evaluation/charts/completion_time_overrides.png)
