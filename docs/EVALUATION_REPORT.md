# Evalora — Evaluator Performance Benchmark

## Objective

Compare three LLM-based interview answer evaluation strategies in terms of scoring accuracy, ranking agreement, latency, reliability and token consumption.

## Evaluation Strategies

- Baseline: Generic LLM scoring and feedback.
- Rubric: Structured assessment using correctness, depth, clarity and practical considerations.
- Grounded: Rubric-based evaluation with reference answers, evidence extraction and deterministic quote validation.

## Experimental Methodology

- Model: Gemini 2.5 Flash, as configured during development.
- Temperature: 0.2.
- Dataset: 50 synthetic candidate answers across five technical domains.
- Development subset: 10 samples.
- Held-out subset: 40 available samples, of which 35 were reviewed and evaluated.
- Annotation: AI-assisted human review.
- Logical evaluations: 105.
- Successful evaluations: 97.
- Common successful samples: 28.

Questions previously used during evaluator development were excluded from the held-out benchmark.

## Common-Sample Results

| Metric | Baseline | Rubric | Grounded |
|---|---:|---:|---:|
| MAE | 1.6786 | 1.7143 | 1.5714 |
| Spearman correlation | 0.9448 | 0.9465 | 0.9019 |
| Average latency (ms) | 2609.09 | 2948.50 | 4007.40 |
| P95 latency (ms) | 5618.44 | 5757.65 | 7036.20 |
| Average tokens | 226.14 | 354.14 | 616.64 |

## Key Findings

- Grounded evaluation achieved a 6.39% relative MAE reduction compared with the baseline on 28 common successful samples.
- Rubric evaluation achieved the highest observed Spearman correlation of 0.9465.
- Grounded evaluation required approximately 53.59% higher average latency and 172.68% higher token consumption than the baseline.
- The benchmark completed 97 out of 105 logical evaluations despite provider rate limits and temporary unavailability.
- Checkpoint-based execution preserved completed evaluations and supported resumable processing.

## Consistency Analysis

Two candidate answers were selected for three repeated evaluations per strategy.

Observed average population standard deviations:

- Baseline: 0.0000 across two complete samples.
- Rubric: 0.4714 across one complete sample.
- Grounded: 0.4714 across one complete sample.

Only one sample completed all repetitions across all three strategies. The consistency results are exploratory and insufficient for establishing general reliability.

## Limitations

- Small synthetic dataset.
- AI-assisted rather than independent expert annotations.
- Five held-out samples remain unreviewed.
- Provider rate limits and availability affected completion rates.
- Fixed evaluator execution order may influence latency and failure comparisons.
- Common-sample filtering may introduce selection bias.
- Reference grounding and evidence validation were introduced together.
- Evidence validation verifies quote existence, not semantic correctness.
- No statistical significance testing or confidence intervals were performed.

## Conclusion

Grounded evaluation achieved the lowest observed scoring error while introducing additional latency and token consumption. Rubric evaluation achieved the highest observed ranking agreement.

These findings support offering different evaluation modes based on accuracy, explainability and performance requirements, while motivating further validation using larger independently annotated datasets.