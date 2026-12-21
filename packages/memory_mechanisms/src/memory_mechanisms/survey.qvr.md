---
title: "Literature survey across nine memory domains"
---

The survey asks which published models of human memory can be expressed with the operations of `memory_mechanisms`, and which of their predictions are preserved when they are. This page describes how we selected the models and what remains to be assessed. The [coverage table](coverage.qvr.md) gives the result for each model, the [model audit](coverage.qvr.md#primary-model-audit) gives the derivations, and the [references](../memory_mechanisms.qvr.md#package-references) give the primary sources.

Predictions about which item is retrieved, or about the order of responses, are often preserved, provided that the translation retains the history and the clock that the source model uses. Predictions that depend on how evidence accumulates, on how representations are learned and reconstructed, or on when a participant decides to check for a cue usually need mechanisms that the package does not provide.

## Search

This is a scoping survey whose inclusion criteria apply at the level of models. We ran 86 queries on 16 December 2026, which returned 770 ranked results and 599 distinct URLs. These counts concern results and URLs and do not count studies, since one study can appear as a PDF, an abstract, a repository record, and a publisher's page.

The search had two passes. The first searched for (i) known models and their lineages; (ii) terms for tasks and mechanisms, to find more recent primary work; and (iii) formal reviews, empirical contrasts, and primary sources across domains. The second searched each domain by full titles, names of variants, authors' publication lists, repositories, and supplementary materials, and it followed the citations of work on retrieved context, semantic search, serial order, and event memory to resolve particular contrasts. We did not export results from subscription databases or follow every forward citation.

## Inclusion

A primary paper entered the audit if it specifies a mechanism and a way to measure it, or if it isolates an identifiable part of such a mechanism. A paper with only verbal commitments or task contrasts could contribute an empirical constraint, and reviews served to find primary papers. We excluded applications without a formal claim about memory, duplicate versions of a paper, retrieval systems from engineering, and papers on related language tasks without a separate memory mechanism.

Among the remaining papers, we gave priority to landmarks with distinct assumptions about state or control and to recent work that changed a mechanism or an observable. We read each assessed paper in full, including the appendices and the supporting information on which the assessment relies.

## Counts

Screening identified 68 candidate papers across nine domains, of which we read 34 in full. Of those 34, 6 have a reduction that is implemented in QVR and checked on a finite case, 24 have a translation of a law or of a component that is derived on paper, 1 has an operative mechanism without a reduction, and 3 give empirical constraints. Of the remaining 34, we obtained the full text of 13 without assessing it, and 21 were identified from citations or indexes without being obtained. Some of the latter describe a research program or a task and not a single model.

The following table reports these counts by domain. Its row sums give the candidates of each domain, and no domain has more than one implemented reduction.

| Domain | Candidates | Implemented | Analytic | Constraint | No reduction | Obtained, not assessed | Identified only |
|---|---|---|---|---|---|---|---|
| Short-term and working memory | 11 | 1 | 3 | 1 | 0 | 2 | 4 |
| Episodic and contextual memory | 9 | 0 | 4 | 0 | 0 | 3 | 2 |
| Semantic and associative memory | 8 | 1 | 1 | 1 | 0 | 3 | 2 |
| Recognition | 8 | 0 | 2 | 0 | 0 | 3 | 3 |
| Free recall, cued recall, and serial order | 8 | 0 | 2 | 0 | 0 | 1 | 5 |
| Retrieval and forgetting | 7 | 1 | 3 | 0 | 0 | 1 | 2 |
| Consolidation and neural mechanisms | 6 | 1 | 3 | 0 | 0 | 0 | 2 |
| Procedural and motor memory | 5 | 1 | 2 | 0 | 1 | 0 | 1 |
| Prospective memory | 6 | 1 | 4 | 1 | 0 | 0 | 0 |
| Total | 68 | 6 | 24 | 3 | 1 | 13 | 21 |

## Assessed mechanisms and open comparisons

The next table lists, for each domain, the mechanisms whose full text we assessed and the comparison that remains open. The last column says which intervention or observable the open comparison turns on, and so what a further reduction in that domain would have to represent.

| Domain | Full-text evidence considered | Outstanding contrast and its effect on coverage |
|---|---|---|
| Short-term and working memory | The modal chapter's continuous paired-associate models, the original multicomponent proposal, interference under fixed cues, fixed-resolution storage, and variable-precision sensory encoding | Time-based resource sharing and serial-order-in-a-box for complex span were not assessed. The executive schedule, forgetting during distractors, and removal from working memory require different interventions than a fixed probe. |
| Episodic and contextual memory | Original TCM, original CMR study and source reinstatement, continuous-memory CMR2 with outcome editing, and the power-rule TCM-DR variant with discrete convergence detection | Emotional CMR3 and latent event inference were not assessed. Initial context, boundary events, and feedback from covert and overt retrievals change later recall. Repeated trials and joint latency and recall can adjudicate competing variants. |
| Semantic and associative memory | Source-specific spreading activation, MINERVA 2 echo, and graph walks with reset or cluster-only comparisons | LSA, BEAGLE, and the recent extended Markov-network account were obtained but not assessed. Learned graphs, spatial similarity, and search policy can all affect clustering. Fixed-graph equality leaves acquisition and strategic patch switching open. |
| Recognition | MINERVA 2 old/new readout, the early dual-process confidence and inclusion/exclusion model, and REM image odds with variant-specific storage and activation | The context-noise BCDMEM and the diffusion and confidence timing accounts were obtained but not assessed. Matching old/new proportions or confidence bins leaves accumulation and latency open. |
| Free recall, cued recall, and serial order | Atkinson–Shiffrin single-probe and LTS free-recall variants, SAMS free and part-list cuing, CMR and TCM-DR, and the Start–End Model's positional recall and error classes | Absolute-position models, ordinal primacy gradients, and chaining accounts were not assessed. Cuing, list-length changes, grouping, repeated items, and cross-trial intrusions can expose different assumptions even when serial-position curves agree. |
| Retrieval and forgetting | History-dependent power traces, two-timescale fact recall, SIMPLE temporal distinctiveness, and savings and retention curves in the Ebbinghaus replication | The fuller ACT-R architecture, spaced-practice variants, and an item-level mechanism for savings remain open. Match the initial and delayed learning criteria to distinguish savings from single-probe retention. |
| Consolidation and neural mechanisms | Binary pattern completion, synaptic cascades, two-compartment Complementary Learning Systems, and a modern Hopfield teacher with a generative student | Full interleaved network training, competing long-term hippocampal-dependence accounts, and alternative synaptic dynamics remain open. Pattern completion, synaptic retention, and learned reconstruction require different state. |
| Procedural and motor memory | Single- and multirate motor adaptation, Contextual Inference (COIN), instance theory of automatization, and ACT-R 5 production compilation | The assessment covers the COIN fixed-parameter filter and channel predictions. The full learner assigns credit under uncertainty and creates new contexts as parameters change. Those commitments remain open alongside action-specific rule learning. |
| Prospective memory | Three- and four-response event-based trees, two later tree applications, Delay Theory, Prospective Memory Decision Control (PMDC), and a time-based versus event-based monitoring experiment | The two decision models yield restricted binned latency laws. The spontaneous initiation of intention retrieval and interventions on cue timing or the availability of clock information require additional state and a check policy. |

## Versions and supplements

The assessments use the published version of each article with its appendices. Three cases need a qualification. For CMR2, the audit uses the parameters as corrected in the published erratum ([Lohnas et al., 2015](../memory_mechanisms.qvr.md#lohnas-et-al-2015)). For Delay Theory, it uses the article and its appendix but not the separate supplement, which reports subsidiary results ([Heathcote et al., 2015](../memory_mechanisms.qvr.md#heathcote-et-al-2015)). For TCM-DR, it notes a discrepancy in the printed threshold for convergence ([Paron et al., 2025](../memory_mechanisms.qvr.md#paron-et-al-2025)).

## Disagreements among models

Some models that appear to disagree explain different measurements. Providing part of a list can reduce recall of the rest if the provided words bias the search toward their own clusters. That explanation concerns a different manipulation from cuing a position in serial recall, and so the two cannot be compared directly.

In other cases, one measurement fits several mechanisms. A random walk over a full semantic network can reproduce the reported statistics of clusters in fluency tasks under some representations of the network, but the same statistics are also compatible with a strategic search. Joint measurements can separate such accounts. For instance, a race between accumulators predicts a relation between latency and response that a mixture of categorical responses does not.

The package does not represent semantic change through replay, decisions about when to check a clock, or the acquisition of production rules.
