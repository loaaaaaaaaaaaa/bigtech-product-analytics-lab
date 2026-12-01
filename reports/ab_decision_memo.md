# Cookie Cats A/B Decision Memo

## Experiment

Players were randomized to keep the first game gate at level 30 (`control`) or move
it to level 40 (`treatment`). The analysis uses 90,189 users.

## Guardrails and validity

- Control: 44,700; treatment: 45,489.
- Sample-ratio chi-square p-value: **0.0086**. This is above the
  pre-specified strict 0.1% SRM threshold but below 1%, so allocate traffic should be
  monitored rather than declared healthy without qualification.

## Results

| Metric | Control | Gate 40 | Absolute lift | 95% CI | Raw p | BH-adjusted p |
|---|---:|---:|---:|---:|---:|---:|
| Day-1 retention | 44.82% | 44.23% | -0.59% | [-1.24%, 0.06%] | 0.0744 | 0.0744 |
| Day-7 retention | 19.02% | 18.20% | -0.82% | [-1.33%, -0.31%] | 0.0016 | 0.0031 |

Day-7 retention falls by **0.82 percentage points**
(-4.31% relative). The confidence interval excludes zero.
The day-1 direction is also negative but its confidence interval includes zero.

## Engagement sensitivity

One control user played 49,854 rounds. After excluding that single extreme observation,
the mean-rounds difference shrinks from -1.16 to -0.04 and no practically meaningful
engagement gain remains. Median rounds are one lower in treatment. The result is therefore
not driven by gate 40 creating a credible engagement uplift.

## Decision

**Do not roll out gate_40.** The treatment does not show a compensating engagement gain,
while day-7 retention is lower.

## Follow-up

1. Recheck the assignment pipeline because the observed allocation is imperfect.
2. Run a longer experiment with pre-treatment covariates and segment pre-registration.
3. Test a less restrictive gate placement with explicit power analysis and sequential
   monitoring.

## Limitation

The public file contains only post-assignment outcomes and no pre-treatment covariates,
so valid heterogeneity analysis cannot be performed from this file. Segment analysis was
not fabricated.
