---
title: "Semantic and associative memory"
---

This page covers spreading activation, MINERVA 2, and random walks on semantic networks. MINERVA 2 is the tested entry, and its tests concern the echo and one recognition fixture. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Collins and Loftus 1975](../../memory_mechanisms.qvr.md#collins-and-loftus-1975), Assumptions 1–13 and Table 1 | Directed typed links among concepts, a distinct lexical network, source-specific activation, and a timed schedule of primes. The evaluator distinguishes signed types of evidence. | An additive propagation rule gives one possible implementation, conditional on chosen link, decay, and arrival functions. Source labels and typed paths must survive until evaluation. The paper leaves the laws of choice and latency underspecified. | Constraint. Linear propagation is one restricted realization. |
| [Hintzman 1984](../../memory_mechanisms.qvr.md#hintzman-1984), MINERVA 2, Eqs. 1–4 and pp. 97–100 | Ternary occurrence vectors, a realized store shared across probes, the original similarity denominator, and fixed criteria. The two-feature fixture retains each coordinate independently. | Echo intensity and content, content from a partial cue, and the joint response masses for old/old and mixed probes in the checked study. Learning to criterion, iterative probes, and intervention on the compressed state remain open. | QVR fixtures, and an algebraic factorization into support blocks |
| [Abbott et al. 2015](../../memory_mechanisms.qvr.md#abbott-et-al-2015), four graph walks, Eqs. 2–4, and cluster-only walk, Eq. 6 | A fixed finite directed weight graph, the current vertex, the eligible response set, the visited eligible vertices, and the walk index with the previous first-hit index. The reset option samples the outgoing column of the cue on that step. The walk horizon and the initial vertex are matched. | The joint law of first-visit response order, intervening step counts, and exhaustion of the walk horizon. Training or estimating the graph, a physical law of response time, and strategic patch-leaving are separate commitments. | Exact for the stated finite walks |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.

The extended spreading-activation theory of Collins and Loftus (1975) treats activation as specific to its source. Activation spreads across typed conceptual and lexical links, attenuates with the accessibility of a link and with time or intervening activity, and triggers evaluation when contributions from different sources reach threshold at an intersection.

A finite synchronous specialization retains one vector $x_s$ for each origin $s$. If the scalar persistence $d$ and the weighted propagation $W$ are fixed and additive, then the next vector is $x'_s=d x_s+W x_s+u_s$, where $u_s$ is the external drive at the source, and the matrix product is a `read`. Given path evidence specific to each source with matched arrival times, signed evidence can also be summed up to the first decision boundary.

Reducing the trace to a single activation for each node loses the provenance needed to reconstruct paths. In particular, fast rejection on discovering a mutually exclusive subordinate and slow rejection under conflicting property evidence may require different paths at similar levels of activation. Neither the article's account of priming nor the network search that it extends fixes the quantitative weights, a stochastic clock, or a distribution of response times. The linear propagation above is thus one restricted realization of a theory that constrains models without specifying one ([Collins and Loftus, 1975, Assumptions 1–13 and Table 1](../../memory_mechanisms.qvr.md#collins-and-loftus-1975)).

Abbott et al. (2015) compare four random walks on a semantic network. Let the columns of $M$ contain the outgoing probabilities, which are either uniform over edges or normalized association frequencies, and let the walk start with its node $v$ at the cue $c$. With indicator vectors $e_v$ and $e_c$ and a restart probability $\rho$, the vector of probabilities for the next node is $(1-\rho)Me_v+\rho Me_c$, each term of which is a `read`, and the weight of a branch is the corresponding entry.

A restarted step draws from the cue's column, so that the walk moves to a neighbor of the cue on that step. Inserting an additional observed step at the cue itself can change a first-hit time.

The state of the observation consists of the step index, the eligible labels already emitted, and the index of the last first hit. Ineligible nodes and revisits advance the step index without emitting anything, and a first hit emits the label and the number of steps elapsed. With the same fixed horizon, every path over nodes has the same product of column probabilities in the two executions, and since the map from paths to observations is deterministic, the law of the full record is the same. The cluster-only walk substitutes the column of Eq. 6, with valid denominators within and between clusters.

The restriction on elapsed time is substantive. The paper's simulation compares the latent steps of the walk with the patterns of human inter-response times only after normalization ([Abbott et al., 2015, Eqs. 2–4 and 6](../../memory_mechanisms.qvr.md#abbott-et-al-2015)).

This translation uses one mechanism across graph weights, restart conditions, and response sets. The paper's walk on a graph and its walk on a similarity space have different weight matrices. The simulations agree only partially with the behavioral signatures of patch departure, which leaves room for competing search policies. A request for a hint that depends on the progress of the search would change the experiment, and equality in that experiment would require the same laws for acquiring and using hints ([Abbott et al., 2015, Figs. 1–5 and Discussion](../../memory_mechanisms.qvr.md#abbott-et-al-2015)).
