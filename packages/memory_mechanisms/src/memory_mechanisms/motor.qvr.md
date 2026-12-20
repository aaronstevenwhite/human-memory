---
title: "Motor adaptation"
description: "Multi-rate state-space updates for motor adaptation, in which each process retains part of its state and learns from trial error."
---

When a force displaces a person's hand as they reach for a target, they learn over repeated trials to compensate for it. [Smith et al. (2006)](https://doi.org/10.1371/journal.pbio.0040179) explain the time course of this learning by two processes, one that learns and forgets quickly and one that does both slowly.

Let process $i$ have state $x_i$, with retention $A_i$ and sensitivity to error $B_i$. On each trial, the compensation expressed is the sum of the states, and each state is updated according to the error $e$,

$$y = \sum_i x_i, \qquad x_i' = A_i x_i + B_i e.$$

`expression` gives $y$, and `update` the new states, for any number of processes. If the trial applies a perturbation $p$, the error is $e = p - y$. On an error-clamp trial, the apparatus guides the hand along a straight path, so that $e = 0$ and the states only decay.

A `Trial` gives the perturbation and whether the trial is clamped. `adapt` runs a fixed schedule of trials as a scan: each row of its result holds the states after one trial, in order, so the compensation expressed on a trial is the expression of the previous row, or of the initial states on the first trial. The error of each trial is computed from the states before it. A schedule that depends on the responses, such as one that ends when compensation reaches a criterion, is a task for [`interaction.runs`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction/runs.qvr.md) instead.

```qvr
export define expression[n : Nat](states : Real[Fin n]) : Real !{} =
    return sum(states)

export define update[n : Nat](states : Real[Fin n], retention : Real[Fin n], sensitivity : Real[Fin n], error : Real) : Real[Fin n] !{} =
    return retention * states + sensitivity * error

export record Trial {perturbation : Real, clamped : Bool}

export define adapt[k : Nat, n : Nat](states : Real[Fin n], retention : Real[Fin n], sensitivity : Real[Fin n], trials : Trial[Fin k]) : Real[Fin k, Fin n] !{} =
    let after <- scan(trials, states, current -> trial -> respond(current, trial))
    return after
where
    define respond(current : Real[Fin n], trial : Trial) : Real[Fin n] !{} =
        let output <- expression[n](current)
        let error = select(trial.clamped, 0.0, trial.perturbation - output)
        update[n](current, retention, sensitivity, error)
```

## Example

The example uses the coefficients reported by Smith et al., with $A = (0.59, 0.992)$ and $B = (0.21, 0.02)$, for two trials with a perturbation of 1 and one error-clamp trial. The compensation that remains is $635819/3125000 \approx 0.203$, whether the trials are applied one at a time or with `adapt`.

```qvr
define field_fixture() : Real !{} =
    let retention : Real[Fin 2] = [0.59, 0.992]
    let sensitivity : Real[Fin 2] = [0.21, 0.02]
    let first <- update[2]([0.0, 0.0], retention, sensitivity, 1.0)
    let response <- expression[2](first)
    let second <- update[2](first, retention, sensitivity, 1.0 - response)
    let clamped <- update[2](second, retention, sensitivity, 0.0)
    expression[2](clamped)

test "reported motor coefficients under two field trials and a clamp" =
    expect field_fixture() == 635819/3125000 exactly

define scheduled_fixture() : Real !{} =
    let trials : Trial[Fin 3] = [{perturbation = 1.0, clamped = false}, {perturbation = 1.0, clamped = false}, {perturbation = 0.0, clamped = true}]
    let states <- adapt[3, 2]([0.0, 0.0], [0.59, 0.992], [0.21, 0.02], trials)
    expression[2](states[2])

test "a scan over the schedule gives the same compensation" =
    expect scheduled_fixture() == 635819/3125000 exactly
```

## References

- Smith, M. A., Ghazizadeh, A., & Shadmehr, R. (2006). Interacting adaptive processes with different timescales underlie short-term motor learning. *PLoS Biology*, 4(6), e179. [doi:10.1371/journal.pbio.0040179](https://doi.org/10.1371/journal.pbio.0040179)
