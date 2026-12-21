---
title: "Motor adaptation"
description: "Multi-rate state-space updates for motor adaptation, in which each process retains part of its state and learns from trial error."
---

When a force displaces a person's hand as they reach for a target, they learn over repeated trials to compensate for it. [Smith, Ghazizadeh and Shadmehr (2006)](https://doi.org/10.1371/journal.pbio.0040179) explain the time course of that learning and of its loss by two processes that learn from the same error, one that learns and forgets quickly and one that does both slowly. This module gives their update for any number of processes.

## States, expression and update

Let process $i$ have state $x_i$, retention $A_i$ and sensitivity to error $B_i$. On each trial the compensation expressed is the sum of the states, and each state is updated from the error $e$ of that trial,

$$y = \sum_i x_i, \qquad x_i' = A_i x_i + B_i e.$$

`expression` returns $y$ and `update` returns the new states. If the trial applies a perturbation $p$, the error is $e = p - y$, as in the Results of Smith et al. (2006). On an error-clamp trial the apparatus guides the hand along a straight path, so that $e = 0$ and each state only decays.

The type checker establishes that the states, retentions and sensitivities have one length. Neither function restricts the coefficients, so the ranges $0 \leq A_i \leq 1$ and $B_i \geq 0$ that the model assumes are left to the caller.

## A schedule of trials

A `Trial` gives the perturbation and whether the trial is clamped. `adapt` runs a fixed schedule of trials as a scan from the initial states, computing the error of each trial from the states before it. Row $k$ of its result holds the states after trial $k$. The compensation expressed on a trial is thus the expression of the previous row, or of the initial states on the first trial. On a clamped trial the perturbation is ignored.

A schedule that depends on the responses, such as one that ends when compensation reaches a criterion, cannot be given as a fixed vector of trials, and is a task for [`interaction.runs`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction/runs.qvr.md).

The block below defines `expression`, `update`, `Trial` and `adapt`.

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

The tests use the multi-rate coefficients that Smith et al. (2006) report in the legend of their Figure 3, $A = (0.59, 0.992)$ and $B = (0.21, 0.02)$, for two trials with a perturbation of 1 followed by one error-clamp trial. After the first trial the states are $(0.21, 0.02)$, so the second trial has error $0.77$, and the compensation that remains after the clamp is $635819/3125000 \approx 0.203$. The two tests check that the trials applied one at a time and the same schedule under `adapt` both give this value exactly. The value follows arithmetically from the update and these coefficients. The tests do not fit the model to the data of the source.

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

## Multirate motor adaptation

The two-state model of [Smith et al. (2006)](../memory_mechanisms.qvr.md#smith-et-al-2006) maps $(x_f,x_s)$ directly to a vector of retained states, with retention $(A_f,A_s)$ and sensitivity $(B_f,B_s)$. Read $y=x_f+x_s$ before updating. The input is either a perturbation $p$, which gives the error $e=p-y$, or the intervention $do(e=0)$, and each state then becomes $x_i'=A_ix_i+B_ie$.

This gives the same point mass on the entire output trajectory for every schedule of disturbances and clamps, including protocols that switch phase on the basis of the previous response. The one-state model is the same update at dimension one. The gain-specific model of Equation 2 adds sign clipping and so does not have the same linear update.

A further exact equivalence holds for $B_f\ne 0$. Let $r=B_s/B_f$ and $z=x_s-rx_f$. Then $z'=A_sz+r(A_s-A_f)x_f$ and $y=(1+r)x_f+z$. The fast state still reads the teaching error directly, while the translated state $z$ reads the fast state and has no direct error term. This is the cascade realization of the same input-output law.

A scalar compression to $y$ fails even under a zero-error intervention. The states $(-1,1)$ and $(0,0)$ both express zero and then express distinct outputs if $A_s\ne A_f$. The [motor example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/experiments.qvr.md) of the workspace begins a response-contingent clamp schedule from the former pair and stops at the first observed rebound. A test in the [`motor` module](motor.qvr.md) uses the coefficients that the source reports for the parallel model in Figure 3D.

## References

- Smith, M. A., Ghazizadeh, A., & Shadmehr, R. (2006). Interacting adaptive processes with different timescales underlie short-term motor learning. *PLoS Biology*, 4(6), e179. [doi:10.1371/journal.pbio.0040179](https://doi.org/10.1371/journal.pbio.0040179)
