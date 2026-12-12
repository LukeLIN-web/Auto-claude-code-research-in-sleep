# Experiment Integrity Protocol

## Core Principle

**The model that writes experiment code must NOT be the model that judges experiment integrity.** This is the same principle as reviewer-independence, applied to experiments.

## Prohibited Patterns

### 1. Fake Ground Truth
- ❌ Creating synthetic "reference" from model outputs and comparing against it
- ❌ Using baseline model outputs as ground truth
- ❌ Generating pseudo-GT that is structurally similar to predictions
- ✅ Using dataset-provided ground truth
- ✅ Using official evaluation scripts when available
- ✅ Proxy evaluation is allowed IF explicitly labeled as `synthetic_proxy`

### 2. Score Normalization Fraud
- ❌ Dividing metrics by max/min of model's own output to get 0.99+
- ❌ Rescaling scores to hide poor performance
- ✅ Standard normalization (e.g., min-max across ALL methods including baselines)
- ✅ Reporting raw and normalized scores side by side

### 3. Phantom Results
- ❌ Claiming results from files that don't exist
- ❌ Referencing metrics from functions that are never called
- ❌ Reporting TRACKER status as DONE when it's still TODO
- ✅ Every claimed number must trace to an actual output file

### 4. Insufficient Scope
- ❌ Reporting 2-scene pilot as "comprehensive evaluation"
- ❌ Using words like "robust", "extensive", "across settings" for tiny experiments
- ✅ Honestly label scope: "pilot (N=2)", "preliminary", "limited evaluation"
- ✅ State exact scope: N scenes, N seeds, N configurations

### 5. Moved Evaluation Boundary
- ❌ Editing the scoring code, judge prompt or test data after results exist
- ❌ Switching benchmark, split or metric mid-project without saying so
- ❌ Adding, switching or dropping a benchmark after seeing the method's numbers on it (except dropping one at its ceiling, below)
- ❌ Subsampling, filtering or partly self-making the test data without saying so
- ❌ Reporting only the best of several seeds or configurations
- ✅ The benchmark's official scoring code, unmodified, on the split fixed in the plan
- ✅ Every switch, subsample and selection stated where the number is reported
- ✅ The benchmark set may grow or change as understanding of the benchmarks improves; each addition or switch is decided before the method's numbers on it are seen, logged with date and reason, and every benchmark that was run is reported (baseline numbers may be looked at first)
- ✅ One exception to reporting every benchmark that was run: a benchmark whose metric is at its ceiling, with the strongest rows (ours and the baselines' alike) all at the top so the table cannot rank them, may be left out of the paper even after its numbers are seen. The test is the ceiling, never who leads; the date and reason go in the process log and its numbers stay in the results record. Runs scheduled only to fill that benchmark's cells are shelved with it, since no outcome changes the paper (user ruling 2026-12-12)

## Evaluation Types (must be declared)

| Type | Label | What it means | Claim ceiling |
|------|-------|---------------|---------------|
| Real GT | `real_gt` | Dataset-provided ground truth | Full performance claims |
| Synthetic proxy | `synthetic_proxy` | Model-generated reference | "Proxy consistency" only |
| Self-supervised | `self_supervised_proxy` | No GT by design | Relative improvement only |
| Simulation | `simulation_only` | Simulated environment | "In simulation" qualifier |
| Human eval | `human_eval` | Human judges | Subject to inter-rater stats |

## Who Checks

The **reviewer model** (different family from executor) performs integrity checks via `/experiment-audit`. The executor collects file paths; the reviewer reads code and results directly.

**Never let the executor judge its own experiment integrity.**
