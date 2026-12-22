---
title: "Random walks on a semantic network"
description: "Checked reductions of the four network walks and the cluster-only walk of Abbott, Austerweil and Griffiths (2015)."
---

## Abbott et al. 2015

Abbott et al. (2015) compare four random walks on a semantic network. Let the columns of $M$ contain the outgoing probabilities, which are either uniform over edges or normalized association frequencies, and let the walk start with its node $v$ at the cue $c$. With indicator vectors $e_v$ and $e_c$ and a restart probability $\rho$, the vector of probabilities for the next node is $(1-\rho)Me_v+\rho Me_c$, each term of which is a `read`, and the weight of a branch is the corresponding entry.

A restarted step draws from the cue's column, so that the walk moves to a neighbor of the cue on that step. Inserting an additional observed step at the cue itself can change a first-hit time.

The state of the observation consists of the step index, the eligible labels already emitted, and the index of the last first hit. Ineligible nodes and revisits advance the step index without emitting anything, and a first hit emits the label and the number of steps elapsed. With the same fixed horizon, every path over nodes has the same product of column probabilities in the two executions, and since the map from paths to observations is deterministic, the law of the full record is the same. The cluster-only walk substitutes the column of Eq. 6, with valid denominators within and between clusters.

```qvr
import memory_mechanisms.association as A
import memory_mechanisms.chance as Ch

object Trial : FinSet 1
object Restart : FinSet 2

# Six nodes. In the network, node 0 is the cue, nodes 1 to 4 are eligible
# responses and node 5 is an ineligible associate; entry [i, j] counts how
# often i was given as an associate of j. In the cluster walk, all six nodes
# are eligible, the clusters are {0, 1} and {2, 3, 4, 5}, and p = .25.
signature Network
    define columns() : Real[Fin 6, Fin 6] !{}
    define eligible() : Real[Fin 6] !{}

define counts() : Real[Fin 6, Fin 6] !{} =
    let c : Real[Fin 6, Fin 6] = [[0.0, 1.0, 1.0, 2.0, 0.0, 1.0], [3.0, 0.0, 3.0, 1.0, 0.0, 2.0], [2.0, 4.0, 0.0, 0.0, 0.0, 2.0], [1.0, 0.0, 0.0, 0.0, 4.0, 0.0], [0.0, 0.0, 0.0, 3.0, 0.0, 0.0], [1.0, 2.0, 1.0, 0.0, 1.0, 0.0]]
    return c

# Eq. 3: each column divided by the out-degree of its node.
define normalized(w : Real[Fin 6, Fin 6]) : Real[Fin 6, Fin 6] !{} =
    let totals = sum(w, axis=0)
    return for i : Fin 6, j : Fin 6. w[i, j] / totals[j]

define responses() : Real[Fin 6] !{} =
    return [0.0, 1.0, 1.0, 1.0, 1.0, 0.0]

module Uniform : Network
    export define columns() : Real[Fin 6, Fin 6] !{} =
        let c <- counts()
        normalized(select(c > 0.0, 1.0, 0.0))
    export define eligible() : Real[Fin 6] !{} =
        responses()

module Weighted : Network
    export define columns() : Real[Fin 6, Fin 6] !{} =
        let c <- counts()
        normalized(c)
    export define eligible() : Real[Fin 6] !{} =
        responses()

# Eq. 6: (1 - p) / C_j within the cluster of j, excluding j, and
# p / (n - C_j - 1) outside it.
module Clusters : Network
    export define columns() : Real[Fin 6, Fin 6] !{} =
        let p = 0.25
        let cluster = [0.0, 0.0, 1.0, 1.0, 1.0, 1.0]
        let same = for i : Fin 6, j : Fin 6. select(i != j && cluster[i] == cluster[j], 1.0, 0.0)
        let size = sum(same, axis=0)
        return for i : Fin 6, j : Fin 6. select(i == j, 0.0, select(same[i, j] > 0.0, (1.0 - p) / size[j], p / (6.0 - size[j] - 1.0)))
    export define eligible() : Real[Fin 6] !{} =
        return for k : Fin 6. 1.0

# Eq. 4: with probability rho the step restarts and draws from the column of
# the cue, and otherwise it draws from the column of the current node.
program step(columns : Real[Fin 6, Fin 6], cue : Int, rho : Real, from : Int, to : Int) : Trial -> Trial
    let restarts = [1.0 - rho, rho]
    marginalize restart : Restart <- Categorical(probs=restarts)
        let source = select(restart == 1, cue, from)
        let law = for i : Fin 6. columns[i, source]
        observe to <- Categorical(probs=law)
    return to

define weighed(columns : Real[Fin 6, Fin 6], cue : Int, rho : Real, from : Int, to : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        step(columns, cue, rho, from, to)

define transition(columns : Real[Fin 6, Fin 6], cue : Int, rho : Real, from : Int, to : Int) : Real !{} =
    let run <- weighed(columns, cue, rho, from, to)
    return exp(run[1])

define kernel(module N : Network, rho : Real) : Real[Fin 6, Fin 6] !{} =
    let columns <- N.columns()
    traverse(for to : Fin 6. to, to -> traverse(for from : Fin 6. from, from -> transition(columns, 0, rho, from, to)))

# Every record of five steps: record r names at step t the node d - 1, where
# d is the digit of r in base 7 at place t, and names no node when d = 0.
define places() : Real[Fin 5] !{} =
    return [1.0, 7.0, 49.0, 343.0, 2401.0]

define named() : Real[Fin 16807, Fin 5, Fin 6] !{} =
    let place <- places()
    let digit = for r : Fin 16807, t : Fin 5. floor(real(r) / place[t]) - 7.0 * floor(real(r) / (7.0 * place[t]))
    return for r : Fin 16807, t : Fin 5, u : Fin 6. select(digit[r, t] == real(u) + 1.0, 1.0, 0.0)

# The nodes a step may visit given the record: the named node when it is
# eligible and not yet visited, and otherwise an ineligible or an already
# visited node.
define allowed(eligible : Real[Fin 6]) : Real[Fin 16807, Fin 5, Fin 6] !{} =
    let hits <- named()
    let before = for r : Fin 16807, t : Fin 5, u : Fin 6. sum over s : Fin 5. select(s < t, hits[r, s, u], 0.0)
    let some = sum(hits, axis=2)
    let seen = select(before > 0.0, 1.0, 0.0)
    return for r : Fin 16807, t : Fin 5, u : Fin 6. select(some[r, t] > 0.0, hits[r, t, u] * eligible[u] * (1.0 - seen[r, t, u]), 1.0 - eligible[u] + eligible[u] * seen[r, t, u])

# The law of every record, by a forward pass over the five steps from the
# start at node 0.
define records(module N : Network, rho : Real) : Real[Fin 16807] !{} =
    let k <- kernel(N, rho)
    let eligible <- N.eligible()
    let mask <- allowed(eligible)
    let start = for r : Fin 16807, u : Fin 6. select(u == 0, 1.0, 0.0)
    let last <- fold(for t : Fin 5. t, start, alpha -> t -> advance(k, mask, alpha, t))
    return sum(last, axis=1)

define advance(k : Real[Fin 6, Fin 6], mask : Real[Fin 16807, Fin 5, Fin 6], alpha : Real[Fin 16807, Fin 6], t : Int) : Real[Fin 16807, Fin 6] !{} =
    return for r : Fin 16807, u : Fin 6. mask[r, t, u] * sum over v : Fin 6. k[u, v] * alpha[r, v]

# The total mass, the support size, the sum of squared masses and the first
# two moments of the record's code under a law, then the masses of six
# records.
define summary(law : Real[Fin 16807], picked : Int[Fin 6]) : Real[Fin 11] !{} =
    let code = for r : Fin 16807. real(r)
    let masses = for k : Fin 6. law[picked[k]]
    return [sum(law), sum(select(law > 0.0, 1.0, 0.0)), sum(law * law), sum(law * code), sum(law * code * code), masses[0], masses[1], masses[2], masses[3], masses[4], masses[5]]

# The records asked about and the values that enumeration of every path in
# exact rationals gives in human-memory-notes/derivations/abbott.py, one row
# for each of the uniform and weighted walks at rho = 0 and .2 and the
# cluster-only walk.
define asked() : Int[Fin 5, Fin 6] !{} =
    let t : Int[Fin 5, Fin 6] = [[13400, 1031, 7928, 161, 17, 0], [13400, 1031, 7928, 161, 17, 0], [13400, 1031, 7928, 161, 17, 0], [13400, 1031, 7928, 161, 17, 0], [10642, 4735, 1746, 7648, 16340, 13485]]
    return t

define enumerated() : Real[Fin 5, Fin 11] !{} =
    let t : Real[Fin 5, Fin 11] = [[1.0, 97.0, 0.027064593930993752, 1876.8983410493827, 13433799.593557099, 0.0023148148148148147, 0.03009259259259259, 0.009259259259259259, 0.02546296296296296, 0.07175925925925926, 0.001736111111111111], [1.0, 230.0, 0.02055918886366363, 2104.244733584105, 15679924.027035514, 0.002128703703703704, 0.025944675925925927, 0.006016666666666667, 0.021288136574074076, 0.06097922453703704, 0.001690451388888889], [1.0, 97.0, 0.09774836042083027, 1152.1291111111111, 7766268.82488254, 0.003498542274052478, 0.05347771761765931, 0.008707482993197279, 0.0317201166180758, 0.16373177842565598, 0.00011661807580174928], [1.0, 230.0, 0.07401265302115055, 1462.8550907936508, 10728771.134655228, 0.004059108704706373, 0.047634552269887546, 0.006552149937526031, 0.0275835697030999, 0.1436587250550366, 0.0001131147736062355], [1.0, 1825.0, 0.0596334938891232, 4484.367095947266, 48953034.4365387, 0.006591796875, 0.0001220703125, 0.00048828125, 0.0, 0.000732421875, 9.1552734375e-05]]
    return t

# The largest relative distance between the summary of a walk's law and the
# enumerated values.
define deviation(module N : Network, rho : Real, row : Int) : Real !{} =
    let law <- records(N, rho)
    let picked <- asked()
    let expected <- enumerated()
    let s <- summary(law, picked[row])
    let scale = select(abs(expected[row]) > 1.0, abs(expected[row]), 1.0)
    return max(abs(s - expected[row]) / scale)

test "the record laws of the four network walks against path enumeration" [numbers=float64] =
    expect deviation(Uniform, 0.0, 0) == 0.0 within 1e-12
    expect deviation(Uniform, 0.2, 1) == 0.0 within 1e-12
    expect deviation(Weighted, 0.0, 2) == 0.0 within 1e-12
    expect deviation(Weighted, 0.2, 3) == 0.0 within 1e-12

test "the record law of the cluster-only walk against path enumeration" [numbers=float64] =
    expect deviation(Clusters, 0.0, 4) == 0.0 within 1e-12
```

The restriction on elapsed time is substantive. The paper's simulation compares the latent steps of the walk with the patterns of human inter-response times only after normalization ([Abbott et al., 2015, Eqs. 2–4 and 6](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#abbott-et-al-2015)).

This translation uses one mechanism across graph weights, restart conditions, and response sets. The paper's walk on a graph and its walk on a similarity space have different weight matrices. The simulations agree only partially with the behavioral signatures of patch departure, which leaves room for competing search policies. A request for a hint that depends on the progress of the search would change the experiment, and equality in that experiment would require the same laws for acquiring and using hints ([Abbott et al., 2015, Figs. 1–5 and Discussion](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#abbott-et-al-2015)).

