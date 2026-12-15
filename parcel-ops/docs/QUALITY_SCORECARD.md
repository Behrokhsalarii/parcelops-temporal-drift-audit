# Quality scorecard — current corrected release

These are self-assessed scores against the repository and available evidence, not an official instructor or employer grade. The model's **predictive performance is poor**; the quality claim is about the end-to-end analysis, reproducibility and willingness to make a no-go decision—not a successful predictor.

| Dimension | Score / 100 | Evidence and remaining gap |
|---|---:|---|
| Business framing / decision relevance | 87 | Clear operational hypothesis and actionable no-go; no real operations owner or cost inputs. |
| Scientific question / data | 84 | Real cited source, order grain, unknown labels preserved, conditional estimand explicit; non-commercial historical Brazil data and selection/censoring remain. |
| Methodology / temporal design | 85 | Time-based train/validation/holdout, baseline, leakage controls, holdout exposure disclosed; no untouched external confirmatory period. |
| Statistical evaluation | 82 | AUC/AP/Brier, fixed threshold, block-bootstrap intervals, Wilson prevalence, monthly metrics, PSI and calibration plot; no subgroup inference or prospective causal estimate. |
| Engineering / code quality | 89 | Installable package, 8 tests including label edge case, CI workflow, lint/format, schema/key checks, safe archive extraction, manifest. CI has not yet been observed on GitHub-hosted runners. |
| Reproducibility / data governance | 84 | Archive hash, environment versions, raw-data exclusion, data card and license note; dependency ranges are not a fully pinned lockfile. |
| Communication / documentation | 92 | Executive memo, research protocol, data/model cards, runbook, findings and decision gate; no stakeholder interview or live dashboard. |
| Operational readiness | 45 | Explicit no-go and deployment checklist; no serving, monitoring, on-call, SLA, user acceptance or pilot. |
| **Overall academic estimate** | **84** | Strong applied research artifact; lower than 85 because no untouched test, no subgroup/pilot evidence and operational readiness is incomplete. |
| **Overall employer / portfolio estimate** | **82** | Strong analytical judgement and engineering; model does not provide an effective risk ranking and no measurable business impact exists. |
| **Repository craftsmanship only** | **90** | Structure, tests, guardrails, docs and reproducible analysis are strong, but this is not the grade of the model or business outcome. |

The user-requested **85+ overall cannot be honestly certified** on this dataset. The project can still be compelling precisely because it finds a failure and stops deployment instead of hiding it. To claim 85+ externally, obtain an independent later dataset, complete subgroup/calibration analysis, validate the actual decision with an operations owner, and measure an intervention prospectively. A “100/100” or “nobody can raise an issue” is not a defensible promise.
