---
title: "Recall across sessions"
description: "Combine base-level activation with a noisy threshold to predict recall of a fact when time between sessions is rescaled."
---

[van der Velde et al. (2026)](https://doi.org/10.1038/s41539-026-00447-1) find that no single forgetting curve describes recall both within a study session and weeks later. In one of the models they consider, the time between sessions is multiplied by a factor $h$.

If a fact was last used at ages $t_{w,j}$, measured within the sessions, and the sessions were $t_b$ apart, its effective ages at the first test of the second session are $t_j = t_{w,j} + h\, t_b$, with $h \geq 0$. The probability of recall is

$$P = \frac{1}{1 + e^{-(A - \tau)/s}}, \qquad A = \log \sum_j t_j^{-d},$$

which combines [base-level activation](../traces.qvr.md#base-level-activation-in-act-r) with a [noisy threshold](../choice.qvr.md).

In the example, the ages within the session are 1 and 3, $t_b = 6$, and $h = 1/2$, so the effective ages are 4 and 6. With $d = s = 1$ and $\tau = 0$, the probability is $\frac{5/12}{1 + 5/12} = 5/17$.

```qvr
import memory_mechanisms.choice as C
import memory_mechanisms.traces as Trace

define recall_probability[k : Nat](ages : Real[Fin k], between_sessions : Real, time_scale : Real, decay : Real, threshold : Real, noise : Real) : Real !{} =
    let activation <- Trace.base_level[k](ages + time_scale * between_sessions, decay)
    C.threshold_probability(activation, threshold, noise)

define two_sessions() : Real !{} =
    recall_probability[2]([1.0, 3.0], 6.0, 0.5, 1.0, 0.0, 1.0)

define long_interval() : Real !{} =
    recall_probability[1]([1.0], 100000.0, 1.0, 100.0, 0.0, 0.5)

test "between-session scaling applies to every earlier encounter" [numbers=float64] =
    expect two_sessions() == 0.29411764705882354 within 1e-14

test "a long interval and large exponent approach zero recall" [numbers=float64] =
    expect long_interval() == 0.0 within 1e-14
```

## References

- van der Velde, M., Sense, F., Borst, J. P., & van Rijn, H. (2026). Explaining forgetting at different timescales requires a time-variant forgetting function. *npj Science of Learning*, 11, 64. [doi:10.1038/s41539-026-00447-1](https://doi.org/10.1038/s41539-026-00447-1)
