---
title: "Recognition"
---

This page covers three accounts of recognition judgments. The MINERVA 2 row is tested for fixed probes over a shared store, and the other two rows are derivations for fixed designs. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hintzman 1984](../../memory_mechanisms.qvr.md#hintzman-1984), intensity and recognition criterion | Realized ternary traces and a criterion map common to the fixed probes. | Recognition probabilities in the shared-store fixture. Conditional similarity evidence can also be read out at ordered criteria. | QVR for joint binary outcomes over fixed probes |
| [Yonelinas 1994](../../memory_mechanisms.qvr.md#yonelinas-1994), dual-process receiver-operating characteristic (ROC), pp. 1343–1345 | A given recollection probability, a Gaussian equal-variance familiarity separation, and fixed confidence boundaries. Recollection is independent and is routed by the true list and the instruction to the appropriate extreme. New items have no recollection branch. | The whole finite confidence distribution and the cumulative ROC for inclusion, exclusion, and old/new judgments under the stated routing. The caller supplies the normal bin integrals. Partial recollection, endogenous criteria, and latency remain open. | Exact as a finite readout |
| [Shiffrin and Steyvers 1997](../../memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997), REM.1–5 and Appendix B | Sparse integer features, known comparison values, geometric base rates of features, storage and accuracy parameters, and activation filters and image identity specific to each variant. | The fixed-design law from study to recognition for REM.1, and the single-word odds for REM.2. The readouts of REM.3–5 and Appendix B preserve odds conditional on matching realized representations and thresholds. Random word generation and the full policies for repetition and extralist items remain open. | Exact as a fixed-design reduction for REM.1 and a restriction of REM.2; Component elsewhere. The audit works the REM.1 odds of Fig. 1. |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.

In the dual-process model of recognition of Yonelinas (1994), fix the status of a probe and the instruction under which it is tested. Let $R$ be the probability of recollection for a studied item, and let $U_j$ be the upper tail of its familiarity at the confidence boundary $j$. An unstudied item has the corresponding tail of the lure distribution and $R=0$.

The mass of recollection is assigned to the confidence endpoint that the recovered source and the instruction license. Thus the cumulative probability of acceptance at an interior boundary is $R+(1-R)U_j$ under inclusion or ordinary old/new recognition and $(1-R)U_j$ under exclusion. Each familiarity interval receives its difference of Gaussian distribution functions, to which the mass of recollection is added if it is routed to the same category. This gives the same finite vector of confidence probabilities as thresholding the continuous familiarity independently of recollection.

The normal integrals are inputs to this readout and are not computed by the package. `threshold_probability` has logistic noise, and at a fixed scale its tails generically differ from the Gaussian ones.

With matched criteria and process probabilities across paired inclusion and exclusion conditions, the difference between their acceptance probabilities recovers $R$ at the corresponding boundary. Yonelinas reports departures from the model at some extremes, which qualify the empirical adequacy of this endpoint policy ([Yonelinas, 1994, pp. 1343–1345 and 1351–1353](../../memory_mechanisms.qvr.md#yonelinas-1994)).

Retrieving Effectively from Memory (REM; Shiffrin and Steyvers, 1997) also uses an explicit list of occurrences, with positive integers for feature values and zero for an unfilled feature. Its match differs from the cubic echo of MINERVA 2. Let $G(v)=g(1-g)^{v-1}$ be the base rate that the system assigns to the value $v>0$. A coordinate of a trace contributes a factor of one if it is unfilled, $1-c$ for an observed mismatch, and $1-c+c/G(v)$ for a match at $v$, and the product across coordinates is the likelihood ratio $\lambda_i$ of image $i$.

The odds are the mean of the likelihood ratios, which `pool` computes with unit contents before division by the number of images. Under REM.1, these odds assume unit prior odds and, under the hypothesis that the probe is old, one image of the same item that is equally likely to be any of the images. The response applies the same strict threshold at one, or the ordered confidence criteria with the same convention at a boundary.

The vectors and parameters printed in Fig. 1 give odds of $11027/12000$ for the distractor and $96883/18000$ for the target, and thus a correct rejection and a hit respectively. We calculated these two values from the published parameters, and no test in the package checks them ([Shiffrin and Steyvers, 1997, Eqs. 1–4, Fig. 1, and Appendix A](../../memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)).

For a fixed finite set of studied feature vectors and test probes, the encoding law of REM.1 also has an exact finite quotient. At each coordinate, the quotient keeps zero and the feature values that can ever be compared, and it pools the remaining positive values into one symbol. An encoding attempt at an empty coordinate succeeds with probability $u^*$, in which case it copies the input with probability $c$ and otherwise draws from a geometric base rate. The pooled symbol receives the sum of the probabilities of all the values collapsed into it, and a filled coordinate retains its value.

Any collapsed value at a queried coordinate always gives the same mismatch factor and receives the same later storage updates. These conditions give equality of both the transition law and the observation law, including the dependence across test probes that a shared store induces. The quotient holds for comparisons known in advance. An arbitrarily generated probe may itself have a value in the pooled tail, whose identity and base rate would then matter ([Shiffrin and Steyvers, 1997, Storage, Retrieval, and Appendix A](../../memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)).

The later variants each add a mechanism. REM.2 concatenates pairs and compares both half-images when one word is recognized. Flattening those halves reproduces the single-word odds, while recalling the word's associate requires the identity of the pair. REM.3 compares the studied pair against previously encoded pairs to decide whether to add an image or to complete the strongest qualifying image, with different numbers of storage attempts in the two cases. Its component for recognition odds survives if the resulting images are given.

REM.4 thresholds the likelihood ratios of context features before pooling the word evidence. REM.5 applies that selection to extralist images, which have their own history of feature replacement in context and their own experience frequencies. With those images given, the readout with two filters has the same odds as the calculation in the source.

The variants of Appendix B implement a different single-pass rule. A feature whose original ratio is $\ell$ contributes $\ell/(b\ell+1-b)$, and images are filtered both by likelihood and by the number of represented shared coordinates before pooling. This attenuates rare matches even when the original context selection would accept the image.

The exact quotient over feature comparisons applies to the fixed design of REM.1. A port of the full study policy of REM.3 or REM.5, and fits for the other variants, remain open ([Shiffrin and Steyvers, 1997, pp. 154–157 and Appendix B](../../memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)).
