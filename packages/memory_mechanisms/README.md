# Memory mechanisms

Theories of human memory make claims about what is stored, how it is retrieved, and how it changes, but an experiment records only responses. Two theories that store different things can thus predict the same responses in one experiment and different responses in another. `memory_mechanisms` provides [QVR](https://quivers.dev/reference/qvr/) programs for the operations that such theories share, such as the sum of stored traces weighted by their match to a cue, so that theories built from them can be compared on the same predictions.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically, gives the source of each, and includes examples that `qvr test` checks.

## Getting started

Use Quivers >=0.91 with its `layers` extra. In a local project, set the `memory_mechanisms` dependency to the path of this package before running `qvr lock`. Import `memory_mechanisms` in a QVR module. The [first worked example](src/memory_mechanisms/examples/fact_recall.qvr.md) contains a runnable QVR test.

## Interface

| Module | Role |
| --- | --- |
| [`memory_mechanisms`](src/memory_mechanisms.qvr.md) | Human Memory |
| [`memory_mechanisms.association`](src/memory_mechanisms/association.qvr.md) | Cue-weighted sums over stored traces, outer-product association matrices, and binary Hopfield networks for storing and completing patterns. |
| [`memory_mechanisms.choice`](src/memory_mechanisms/choice.qvr.md) | Two response rules: confidence ratings from ordered criteria, and the logistic retrieval probability of ACT-R given activation and threshold. |
| [`memory_mechanisms.context`](src/memory_mechanisms/context.qvr.md) | Drift of a unit-length context vector, as in the temporal context model, each time an item is studied or recalled. |
| [`memory_mechanisms.traces`](src/memory_mechanisms/traces.qvr.md) | Multiple-trace computations: the MINERVA 2 echo for familiarity and cued recall, feature masking, and base-level activation in ACT-R. |
| [`memory_mechanisms.motor`](src/memory_mechanisms/motor.qvr.md) | Multi-rate state-space updates for motor adaptation, in which each process retains part of its state and learns from trial error. |
| [`memory_mechanisms.interference`](src/memory_mechanisms/interference.qvr.md) | Item-context bindings, cued activations, and proportional or Gumbel choice rules for direct retrieval in an interference model of working memory. |

### Add to a QVR project

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/memory_mechanisms
```

It depends only on the standard library of Quivers. To compute the probability of a whole experimental record, combine it with [`interaction`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/README.md), which runs a model through a task that can respond to it.

### What the package provides

| Module | Main definitions | What they compute |
|---|---|---|
| [`memory_mechanisms.association`](src/memory_mechanisms/association.qvr.md) | `pool`, `bind`, `read`, `bind_binary`, `update_site` | sums of traces weighted by their match to a cue; association matrices; the binary attractor network of Hopfield (1982) |
| [`memory_mechanisms.traces`](src/memory_mechanisms/traces.qvr.md) | `echo`, `masked`, `base_level` | the MINERVA 2 echo; base-level activation $\log \sum_i t_i^{-d}$ in ACT-R |
| [`memory_mechanisms.context`](src/memory_mechanisms/context.qvr.md) | `drift`, `contexts`, `unit` | gradual change in temporal context, one input at a time or over a list |
| [`memory_mechanisms.interference`](src/memory_mechanisms/interference.qvr.md) | `encode`, `activation`, `choice_probabilities`, `gumbel_probabilities` | binding and interference in working memory |
| [`memory_mechanisms.motor`](src/memory_mechanisms/motor.qvr.md) | `expression`, `update`, `adapt` | motor adaptation with several rates of learning, one trial at a time or over a schedule |
| [`memory_mechanisms.choice`](src/memory_mechanisms/choice.qvr.md) | `rating`, `threshold_probability` | responses based on criteria and on noisy thresholds |

The [API reference](README.md) lists every exported definition with its signature, and the [references](README.md) list the published sources of the models.

### Examples

The [example of recall across sessions](src/memory_mechanisms/examples/fact_recall.qvr.md) combines base-level activation with a noisy threshold to predict recall after a delay between sessions. The [examples in experimental tasks](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/README.md), in the workspace, use `interaction` to compute the probabilities of whole records in recognition, motor adaptation, and prospective memory.

### Relations among models

The documents in `docs` ask when one model of memory can replace another without changing any prediction, and they apply the answer to published models.

- [Reductions between models](README.md) states two conditions under which a replacement preserves the probability of every record, and it applies them to the models that the package implements.
- [Coverage](README.md) lists published models with the observations for which such a replacement holds, and the [model audit](README.md) derives each entry. The [survey](README.md) describes how the models were selected.
- [Summaries of memory for retrieval](README.md) derives summaries of fixed size for three retrieval models, including one of retrieval during parsing. [Composing cognitive models](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/cognitive_interface/COMPOSITION.md) states how a memory is combined with a parser and a task.
- [Checking the package](README.md) describes what the tests show.

### Run the tests

From this directory, run

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

### module memory_mechanisms.association

Imports: `std.data`

### `bind` (computation)

`define bind[n : Nat, m : Nat](store : Real[Fin n, Fin m], key : Real[Fin m], value : Real[Fin n], gain : Real) : Real[Fin n, Fin m] !{}`

### `bind_binary` (computation)

`define bind_binary[n : Nat](store : Real[Fin n, Fin n], bits : Real[Fin n]) : Real[Fin n, Fin n] !{}`

### `dot` (computation)

`define dot[n : Nat](left : Real[Fin n], right : Real[Fin n]) : Real !{}`

### `pool` (computation)

`define pool[T : Type, Q : Type, V : Type](zero : V, accumulate : V * Real * T -> V !{}, match : Q * T -> Real !{}, cue : Q, traces : D.List[T]) : V !{}`

### `read` (computation)

`define read[n : Nat, m : Nat](store : Real[Fin n, Fin m], cue : Real[Fin m]) : Real[Fin n] !{}`

### `update_site` (computation)

`define update_site[n : Nat](store : Real[Fin n, Fin n], bits : Real[Fin n], threshold : Real[Fin n], chosen : Bool[Fin n]) : Real[Fin n] !{}`

# module memory_mechanisms.choice

### `rating` (computation)

`define rating[k : Nat](score : Real, criteria : Real[Fin k]) : Int !{}`

### `threshold_probability` (computation)

`define threshold_probability(activation : Real, threshold : Real, scale : Real) : Real !{}`

# module memory_mechanisms.context

Imports: `memory_mechanisms.association`

### `contexts` (computation)

`define contexts[k : Nat, n : Nat](context : Real[Fin n], inputs : Real[Fin k, Fin n], beta : Real) : Real[Fin k, Fin n] !{}`

### `drift` (computation)

`define drift[n : Nat](context : Real[Fin n], input : Real[Fin n], beta : Real) : Real[Fin n] !{}`

### `unit` (computation)

`define unit[n : Nat](input : Real[Fin n]) : Real[Fin n] !{}`

# module memory_mechanisms.traces

Imports: `memory_mechanisms.association`

### `Echo` (family)

`family Echo[n : Nat] : Type = {intensity : Real, content : Real[Fin n]}`

### `base_level` (computation)

`define base_level[k : Nat](ages : Real[Fin k], decay : Real) : Real !{}`

### `echo` (computation)

`define echo[k : Nat, n : Nat](cue : Real[Fin n], traces : Real[Fin k, Fin n]) : Echo[n] !{}`

### `masked` (computation)

`define masked[n : Nat](event : Real[Fin n], keep : Bool[Fin n]) : Real[Fin n] !{}`

# module memory_mechanisms.motor

### `Trial` (record)

`record Trial {perturbation : Real, clamped : Bool}`

### `adapt` (computation)

`define adapt[k : Nat, n : Nat](states : Real[Fin n], retention : Real[Fin n], sensitivity : Real[Fin n], trials : Trial[Fin k]) : Real[Fin k, Fin n] !{}`

### `expression` (computation)

`define expression[n : Nat](states : Real[Fin n]) : Real !{}`

### `update` (computation)

`define update[n : Nat](states : Real[Fin n], retention : Real[Fin n], sensitivity : Real[Fin n], error : Real) : Real[Fin n] !{}`

# module memory_mechanisms.interference

Imports: `memory_mechanisms.association`

### `activation` (computation)

`define activation[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], cue : Real[Fin m], output_retention : Real, uncued : Real[Fin n], background : Real) : Real[Fin n] !{}`

### `choice_probabilities` (computation)

`define choice_probabilities[n : Nat](strengths : Real[Fin n]) : Real[Fin n] !{}`

### `encode` (computation)

`define encode[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], profile : Real[Fin n], similarity : Real[Fin m], primacy : Real, retention : Real) : Real[Fin n, Fin m] !{}`

### `gumbel_probabilities` (computation)

`define gumbel_probabilities[n : Nat](strengths : Real[Fin n], scale : Real) : Real[Fin n] !{}`

### Model coverage

Each row below concerns one variant of a published model in one experiment. It names the source, the state and parameters that a translation into the operations of `memory_mechanisms` needs, and the observation whose probability the translation preserves. The [model audit](README.md) gives the derivations, and [Checking the package](README.md) describes the tests. The last column uses the following terms.

- **QVR**: the translation is implemented, and a test checks it for the parameters that the test states.
- **Exact**: the equality is derived on paper for the stated experiment, with no test of the whole experiment in QVR.
- **Component**: the equality holds for an intermediate state or for one step, and the rest of the model can still affect the published observation.
- **Approximate**: a finite calculation approximates the stated probabilities, within the error and for the tasks that the row gives.
- **Open**: no reduction is known for the mechanism that produces the observation.
- **Constraint**: the study reports an observation that a model should explain, without stating a model of it.

### Short-term and working memory

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Atkinson and Shiffrin 1968](README.md#atkinson-and-shiffrin-1968), modal architecture, §§II–III and Figs. 1–2 | Sensory register, short-term store (STS), long-term store (LTS), and subject-controlled copying, coding, rehearsal, and search | The three stores and copy operations are representable. A task-independent law for register decay, selection of strategy, or coding is unspecified. | **Constraint** |
| [Atkinson and Shiffrin 1968](README.md#atkinson-and-shiffrin-1968), Experiments 1–4, §§IV.A–D | Fixed-size buffer, current cue-pair tokens, LTS trace strength, admission and eviction policy, marked recovery and guessing. Study follows test. Retain a trace across reinforcements only for the same current pairing. Overt rank-sensitive eviction requires a recency convention for in-buffer replacement | Joint correctness under supplied trial schedules and matched update conventions. Covers conditional lag curves, spacing for repeated pairings, and covert versus overt policy changes. Earlier-pair intrusions and fit replication remain open. | **Exact** finite conditional law. Experiment 1 lag-one accuracy worked in the audit |
| [Atkinson and Shiffrin 1968](README.md#atkinson-and-shiffrin-1968), Experiments 5–7, §IV.E | Known status from the design, retrieval versus guess mark, and given mean latency and lag-guess parameters. Use the conditional normalization for latency given correctness | Occupancy under known-item bypass, mean response timing under the retrieval/guess mixture, and conditional mean lag judgments. The printed latency shortcut uses the unconditional retrieval weight. Full timing and temporal-estimate distributions remain open. | **Component** |
| [Baddeley and Hitch 1974](README.md#baddeley-and-hitch-1974), §§II–V, Figs. 3–5 and Table X | Original limited workspace and peripheral phonemic buffer. Compare verbal reasoning, comprehension, and free recall under digit preload, continuous load, or concurrent articulation | Near-span load impairs processing and early-list recall, with little effect on immediate recency in the concurrent-load design. A quantitative allocation, rehearsal, and retrieval law is unspecified. | **Constraint** |
| [Oberauer and Lin 2024](README.md#oberauer-and-lin-2024), direct-route IM and IMcat, Eqs. 1–6, 9–13 and Appendix A | Item-by-cue binding matrix, finite cue and response grids, given profiles and similarities, primacy and retention, no attentional focus or indirect path | Full categorical vector at each probe and output position. Covers the direct-path signal for the three recency formulations in the inspected comparison. Focus, scanning, mediated retrieval, and the published fits remain open. | **QVR** |
| [Zhang and Luck 2008](README.md#zhang-and-luck-2008), Fig. 1b and online methods and supplement | Given target angle, memory probability, and conditional report width. Fixed response bins with von Mises and uniform bin integrals | Report-category probabilities. Allocation across repeats and probe or cue interventions require a separate encoding law. | **Exact** observation law |
| [van den Berg et al. 2012](README.md#van-den-berg-et-al-2012), variable precision and fixed-precision comparators, SI Eqs. S1–S15 and S18–S23 | Circular noisy measurement plus independent motor error, item precision drawn independently from the Gamma law with set-size-dependent mean. In change localization, one changed item and a uniform prior over its location | Exact finite-bin report masses if component integrals are given. A finite mixture over representative precisions approximates the variable-precision report law. The change-location decision preserves the posterior ranking conditional on measurements and precisions. Exact random precision and continuous report generation are open. | **Exact** for specified bin masses and conditional decision, **approximate** for quadrature over precision |

### Episodic and contextual memory

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Howard and Kahana 2002](README.md#howard-and-kahana-2002), original Temporal Context Model (TCM), Eqs. 1–14 and §4 | Orthonormal item codes, unit initial context, unit nonzero inputs, nonzero mixed retrieval context, drift rate in $(0,1)$, item-specific scaling of the retrieved column and post-drift binding, separate zero-input handling, fixed current-list candidate and distractor schedules | Study state, first-choice law, and one recall transition conditional on matched eligibility. Includes immediate, delayed, and continual-distractor schedules with the same effective distractor inputs. Later output control, intrusions, stopping, and elapsed recall times are open. | **Exact** study and early-output law |
| [Polyn et al. 2009](README.md#polyn-et-al-2009), original Context Maintenance and Retrieval (CMR), Eqs. 1–10 and Appendices A–C | Temporal and source subregions, item and source features, separate drift and binding gains, pre-experimental matrices, post-item study context, orthogonal task-boundary input where specified | Study-context trajectory, learned association blocks, retrieval cue values, and reinstatement conditional on a given recall prefix and boundary schedule. Random race winners, repeat handling with persistent inhibition, deadlines, and joint order and latency require the accumulator. | **Component**. Unit geometry has a QVR fixture. Whole retrieval law open |
| [Lohnas et al. 2015](README.md#lohnas-et-al-2015), continuous-memory CMR (CMR2), Eqs. 1–2, A1–A8, and erratum | Previous-context binding and session-wide matrices, supplied semantics and boundary events, top activated candidates, retrieval thresholds updated on every generated winner, and context-based editing. List-before-last uses an additional mode and contextual reference | Conditional context and threshold paths, and immediate versus externalized free recall records from a common timed sequence of generated winners. The erratum changes the list-before-last rule and fitted parameters. The joint random race, fitted intrusion rates, and controls over task-dependent drift remain open. | **Component** |
| [Paron et al. 2025](README.md#paron-et-al-2025), TCM-DR, Eqs. 1–11 and §4 | Positive row and column totals, simplex context, normalized bidirectional reads, power sharpening. Hold the association matrix fixed during each search and match initialization, thresholds, and deadline | Encoded state and the discrete retrieval trajectory, including item or omission and iteration latency conditional on inputs. The .7/.8 threshold discrepancy, cross-search suppression implementation, and continuous population mixture remain outside this equality. | **Exact** conditional discrete law |

### Semantic and associative memory

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Collins and Loftus 1975](README.md#collins-and-loftus-1975), Assumptions 1–13 and Table 1 | Directed typed concept links, distinct lexical network, source-specific activation, and a timed prime schedule. Evaluator distinguishes signed evidence types | An additive propagation rule gives a possible implementation conditional on chosen link, decay, and arrival functions. Source labels and typed paths must survive until evaluation. The paper leaves choice and latency laws underspecified. | **Constraint**. Linear propagation is one restricted realization |
| [Hintzman 1984](README.md#hintzman-1984), MINERVA 2, Eqs. 1–4 and pp. 97–100 | Ternary occurrence vectors, realized store shared across probes, original similarity denominator, fixed criteria. Independent coordinate retention in the two-feature fixture | Echo intensity and content, partial-cue content, and joint old/old and mixed-probe response masses in the checked study. Learning to criterion, iterative probes, and intervention on the compressed state remain open. | **QVR** fixtures and algebraic support-block factorization |
| [Abbott et al. 2015](README.md#abbott-et-al-2015), four graph walks, Eqs. 2–4, and cluster-only walk, Eq. 6 | Fixed finite directed weight graph, current vertex, eligible response set, visited eligible vertices, walk index and previous first-hit index. Reset option samples the cue's outgoing column on that step. Same walk horizon and initial vertex | Joint first-visit response order, intervening step counts, and exhaustion of the walk horizon. Training or estimating the graph, a physical response-time law, and strategic patch-leaving are separate commitments. | **Exact** for the stated finite walks |

### Recognition

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hintzman 1984](README.md#hintzman-1984), intensity and recognition criterion | Realized ternary traces and common criterion map across fixed probes | Recognition probabilities in the shared-store fixture. Conditional similarity evidence can also be read out at ordered criteria. | **QVR** for fixed-probe joint binary outcomes |
| [Yonelinas 1994](README.md#yonelinas-1994), dual-process receiver-operating characteristic (ROC), pp. 1343–1345 | Given recollection probability and Gaussian equal-variance familiarity separation, fixed confidence boundaries. Recollection is independent and routed by true list and instruction to the appropriate extreme. New items have no recollection branch | Whole finite confidence distribution and cumulative ROC for inclusion, exclusion, and old/new under the stated routing. Normal bin integrals are caller inputs. Partial recollection, endogenous criteria, and latency remain open. | **Exact** finite readout |
| [Shiffrin and Steyvers 1997](README.md#shiffrin-and-steyvers-1997), REM.1–5 and Appendix B | Sparse integer features, known comparison values, geometric feature base rates, storage and accuracy parameters, variant-specific activation filters and image identity | REM.1 fixed-design study-to-recognition law and REM.2 single-word odds. The REM.3–5 and Appendix B readouts preserve odds conditional on matching realized representations and thresholds. Random word-generation and the full repetition and extralist policies remain open. | **Exact** fixed-design reduction for REM.1 and REM.2 restriction, **component** elsewhere. REM.1 Fig. 1 odds worked in the audit |

### Free recall, cued recall, and serial order

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Atkinson and Shiffrin 1968](README.md#atkinson-and-shiffrin-1968), single-probe serial display Experiment 8, §V.A, Models I–III | Position-indexed tokens, ranked eviction, occupancy-divided transfer. Model I uses graded strength with a list-size multiplier. Models II–III use one copy per item with finite search or failure-induced disruption | Single-probe accuracy. Model I also gives the most-confident marginal. A joint rating and correctness law needs a coupling. The exact Model II count law requires integer $R$, while the reported fit uses $R=3.15$. | **Exact** per-probe restrictions |
| [Atkinson and Shiffrin 1968](README.md#atkinson-and-shiffrin-1968), LTS free recall, §V.B and Table I, Models I–IV | Buffer residence, constant or occupancy-divided transfer, fixed number of current-list searches, independent recovery per hit or persistent recoverability per item. Remove direct buffer output or restrict to LTS-only predictions | Recall inclusion and latent attempt law. Immediate-recall recency, physical latency, and between-list intrusions require more structure. | **Exact** for the stated LTS-only variants |
| [Raaijmakers and Shiffrin 1981](README.md#raaijmakers-and-shiffrin-1981), Search of Associative Memory Simulation (SAMS), Eqs. 1–3, Figs. 1–3 and §III | Given strengths and search state, including attempted cue–image pairs and first recoveries. Finite study list and cue set. The part-list variant distinguishes provided items, recovered items, and audible critical recalls | Per-attempt sample and recovery law. A matrix alone loses repeated-failure conditioning, cue-dependent incrementing, and search control. The whole rehearsal, rechecking, and termination policy lacks a checked adapter. | **Component** |
| [Henson 1998](README.md#henson-1998), Start–End Model (SEM), Eqs. 1–3 and Appendix B | Episodic tokens with item- and group-position codes, a maximum within each type, suppression per type, threshold, and categorical Gaussian competition. Fixed list and grouping. Phonological stage bypassed in demonstrations 1–5 | Positional support and exact per-position output and omission weights if integrated under Gaussian competition. With the specified suppression update and fixed outputs this gives the single-trial response-sequence law. Joint noise and recoding are needed for the additional phonological and cross-trial predictions. | **Exact** analytic single-trial one-stage readout and sequence, **component** for the full variant |
| [Polyn et al. 2009](README.md#polyn-et-al-2009), CMR retrieval competition, Eq. 10, Fig. 4 and Appendix A | Rectified noisy leaky accumulator with lateral inhibition, finite deadline, reset and inhibition on previous winners | The translated cue input conditions the race. The published joint law of free-recall order, inter-response times, and stopping is open. | **Open** joint sequence law |

### Retrieval and forgetting

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Murre and Dros 2015](README.md#murre-and-dros-2015), savings replication and Memory Chain Model (MCM), pp. 3–7 and 15–20, Tables 1–5 | Same relearning criterion and cost measure, positive initial learning cost. For MCM, two exponential stores, linear transfer, zero initial second-store strength, and additive readout | Savings as a functional of the stopping records. The MCM summed retention curve is equivalent to a two-exponential curve after translating amplitudes. The aggregate law leaves relearning paths, first-probe accuracy, and the cause of the day-one deviation open. | **Exact** functional and aggregate curve |
| [Anderson and Schooler 1991](README.md#anderson-and-schooler-1991), Eqs. 9–11 and Fig. 13 | Timestamp per encounter and encounter-specific power determined by previous spacing. Fix positive ages, positive gaps, the first exponent, and the scale | Exact trace-strength sum, including evaluations across varied study gaps. Recall odds, rank-derived latency, and savings require their own measurement assumptions. | **Component** |
| [Brown et al. 2007](README.md#brown-et-al-2007), SIMPLE, Eqs. 1–6 and Appendix Table A1 | One trace per episode, positive ages at each probe, finite competitor set, fixed psychological coordinates and attention weights, response schedule, and threshold parameters | Conditional confusion and reported retention probabilities, including fixed-schedule serial and free recall summaries. The appendix uses the serial diagonal and capped free-recall column sums. A joint free-recall order or latency law remains unspecified. | **Exact** conditional scores and published marginals. Table A1 summaries worked in the audit |
| [van der Velde et al. 2026](README.md#van-der-velde-et-al-2026), Eqs. 1, 2 and 5 | Fixed encounter history, interval-specific parameters, positive effective ages, first second-session probe | Bernoulli recall probability given history and parameters. Fitting, learning policy, and full ACT-R competition remain open. | **QVR**, in the [example](src/memory_mechanisms/examples/fact_recall.qvr.md) |

### Consolidation and neural mechanisms

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hopfield 1982](README.md#hopfield-1982), Eqs. 1–3 | Binary state, zero diagonal, thresholds, given one-hot site attempts, ties retain the bit | State trajectory conditional on the same attempt order, and its mixture under a shared law on schedules. Published clock and capacity simulations remain open. | **QVR**, corrupted-pattern fixture |
| [Fusi et al. 2005](README.md#fusi-et-al-2005), synaptic cascade, Fig. 2 and Eqs. 4–12 | Sign and metaplastic depth per synapse, marked potentiation or depression attempts, per-depth transition probabilities. Fixed finite event schedule and conditionally independent synapses if taking products | Occupancy trajectory and expressed efficacy conditional on the attempts. For Poisson clocks, truncation omits a Poisson tail. The continuous-time law and map to human behavior remain open. | **Exact** conditional jump chain |
| [McClelland et al. 1995](README.md#mcclelland-et-al-1995), Complementary Learning Systems (CLS), Fig. 14 and Eqs. 3–9 | Discrete hippocampal and cortical strengths, decay and transfer rates, fixed replay interval and lesion time, retrieval and guessing probabilities | Two-compartment strength paths and conditional response probabilities for intact and lesioned trajectories. Separate cortical network simulations and the hippocampal learning mechanism remain open. | **Exact** for the simplified model, **component** for the neural simulation readout |
| [Spens and Burgess 2024](README.md#spens-and-burgess-2024), modern Hopfield teacher, SI Eq. 3 and main Methods | Fixed stored columns, inverse temperature, given partial or noise cue, common iteration and stopping rules | Continuous-valued vector at each deterministic update and conditional replay output. A replay mixture requires the same cue law. Teacher–student training, experimental lesion effects, the decoder, and changes in semantic recall across training remain open. | **Component** |

### Procedural and motor memory

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Heald et al. 2021](README.md#heald-et-al-2021), COIN analytic channel and single-trial cases, SI §§5.2–5.3, Eqs. S53–S55 and S59–S60 | Fixed learned transitions and affine state dynamics, absent or uninformative cues and no feedback in the channel phase, initial beliefs and state means independent. For the single-feedback contrast, use zero baseline, zero drift and unit retention, common gain and error, and given context weights | No-feedback motor command path and conditional change between force-channel probes. The analytic cases use simplifying assumptions relative to the full inference model. | **Exact** for the stated analytic cases. Channel commands worked in the audit |
| [Heald et al. 2021](README.md#heald-et-al-2021), COIN filter and prior, Methods Eqs. 1–20 and SI Eqs. S5–S18, S37, Algs. 1–4 | Fixed-parameter filter with conditionally independent Gaussian states, finite contexts, realized cue and numeric feedback, and a separate mixture component per context history. Finite-horizon prior keeps both franchises' tables and counts | Conditional motor expression and Gaussian-mixture filtering law under fixed parameters. The discrete prior preserves context and cue partitions. Feedback-driven creation, parameter learning, and the nested likelihood calculation remain open for fitted COIN. | **Exact** conditional filter and discrete prior components. **Open** full fitted model |
| [Smith et al. 2006](README.md#smith-et-al-2006), Eqs. 1 and 3, Methods and Figs. 2–3 | One or two retained states, fixed scalar gains and retention, scalar environmental error, force field or clamp, noiseless readout | Motor output per trial and stopping under a response-dependent clamp. One-sided or gain-specific learning needs separate assumptions. | **QVR** recurrence and adaptive protocol fixtures and analytic cascade translation |
| [Logan 1988](README.md#logan-1988), instance theory, Appendix A, Eqs. A1–A7 and Experiment 5 | Store each eligible exposure to the attended item and goal. Independent finishing times with fixed parent distributions. For the closed-form joint readout, common-shape Weibull clocks with a common origin, including exponential clocks | Minimum-time law, and joint binned winner and latency for the common-shape race. Preserves item-specific practice and distinct counts by task cue. A shared exact power exponent needs the stated clock assumptions. Unspecified strategy switching, cross-item transfer, and the frequency-estimate response law remain open. | **Exact** restricted race. General timer survival is a **component** |
| [Taatgen and Lee 2003](README.md#taatgen-and-lee-2003), ACT-R 5 production compilation, pp. 62–71, Tables 1–2 and Figs. 4–6 | Declarative instructions and buffer bindings, production guards and actions, successive firing and specialization, changing utility and device-time states | A deterministic action pair can only be collapsed under fixed successful retrieval and ignored intermediate timing. Rule acquisition, competition, transfer, task latency and keystroke records remain open. | **Open** |

### Prospective memory

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Heathcote et al. 2015](README.md#heathcote-et-al-2015), Delay Theory, Experiments 1–2, Tables 1–6 and appendix | Retained nontarget trials. Two LBA clocks with matched stimulus, accumulator, block, and condition parameters, including the selected rate variability in Experiment 2. The Ratcliff diffusion (RD) comparator has a single noisy state between two boundaries | Ongoing-task response and binned latency law, conditional on parameters. Threshold settings can change with what participants know about the target context. The article leaves a PM response process unspecified. The RD comparison needs a two-boundary first-passage law. | **Exact** LBA finite readout with integrated masses. **Open** native RD mechanism |
| [Strickland et al. 2018](README.md#strickland-et-al-2018), Prospective Memory Decision Control (PMDC), Figs. 1–2, Experiments 1–2 and supplement | Two or three independent Gaussian-rate ballistic clocks, uniform starts, common non-decision shift, thresholds indexed before stimulus, cue-dependent rates. Single replacing response. Use matched bin integrals and the same nonfinish or conditioning rule | Joint winner and latency-bin law for focality and importance designs conditional on parameters. The most flexible, fixed-nontarget-rate, and fixed-variance variants use different restrictions on that law. Recovery and ablation results concern the authors' fits. Continuous likelihood, endogenous checking, and intention trigger failures remain open. | **Exact** finite race readout with integrated clock masses. Masses for one focal cell worked in the audit |
| [Smith and Bayen 2004](README.md#smith-and-bayen-2004), original three- and four-response multinomial processing trees, Figs. 1 and 6, Appendix A | Match/nonmatch and target/nontarget inputs. Preparatory and detection probabilities shared across the appropriate branches. Experiment 4 requires the ongoing response first. Use $M_1=M_2$, $g=.1$, and $c=.5$ for the fitted version | The three collapsed probabilities and the four joint color-by-intention probabilities. Pooling the two intention cells recovers the three-response law at matched parameters. Response latencies and violations of the prescribed response order remain open. | **Exact** for both specified readouts. The QVR example uses the three-category projection |
| [Blondelle et al. 2024](README.md#blondelle-et-al-2024), multinomial processing tree (MPT), Fig. 1 and appendix | Given target class and color match, seven fixed branch parameters within condition, intention key replaces the ongoing judgment | Three categorical response masses for each of four trial types. Fit and process timing remain open. | **QVR**, all twelve cells in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/prospective.qvr.md) |
| [Horn et al. 2011](README.md#horn-et-al-2011), three-response MPT, Fig. 1 and appendix | Same four input types and three branches of observed responses after coding. Match their constraints $M_1=M_2$, $c=.5$, and $g=.1$ when comparing the fitted variant | Three collapsed response categories. In the versions that collected two responses, this preserves the coded counts and leaves order and joint responses open. | **Exact** restriction of the implemented tree |
| [Laera et al. 2025](README.md#laera-et-al-2025), Experiments 1 and 2, Figs. 1–3 | Check requests, display conditioned on request and time or probability schedule, focal and non-focal event cues, self-timed intention windows | Task contrast constrains any account of the joint check, ongoing-task, and intention record. The study gives no stochastic monitoring or action policy to translate. | **Constraint** |

### Primary model audit

This document takes the models selected in the [survey](README.md) one at a time and asks which of their predictions can be computed exactly with the operations of the package. A translation preserves a prediction if it gives the same distribution over a stated record for the same interventions and corresponding parameters. The record matters: a translation that preserves the probability of the first response may say nothing about what follows a failed attempt.

For each model we state which of three cases holds: (i) the package's operations compute the published law for a finite experiment; (ii) the package shares a mechanism with the model but lacks some of the model's other operations; or (iii) the study gives an observation that constrains a model without specifying one. The [coverage table](README.md) summarizes the result for each model, and [Reductions between models](README.md) covers the cases that are implemented. The sections follow the nine domains of the table.

### Short-term and working memory

#### Atkinson–Shiffrin rehearsal and control

The modal architecture distinguishes a sensory register, an auditory-verbal-
linguistic short-term store (STS), and a long-term store (LTS). Copying a
selected representation preserves its source. A rehearsal buffer is one
control policy within STS. The chapter leaves the selection of this policy,
the form of register decay, and much of the coding and search machinery open.
These commitments constrain a model family. The continuous tasks specify
particular members of that family ([Atkinson and Shiffrin, 1968, §§II–IV](README.md#atkinson-and-shiffrin-1968)).

In Experiment 1, store the current stimulus-response tokens in an $r$-slot
buffer and give each current pairing a scalar LTS trace. Test the cue before
studying its replacement. A study token whose cue is already in the buffer
replaces that cue's old pairing with probability one. Otherwise, leave the
buffer unchanged with probability $1-\alpha$ or replace each resident with
probability $\alpha/r$. At lag zero, the most recent pairing is directly
available from STS. At other lags, a resident gives the correct response.
An item evicted after $j$ trials and tested at lag $i\ge j$ has strength
$u=j\theta\tau^{i-j}$, with $\theta$ the per-trial transfer and $\tau$ the
per-trial retention after eviction. A never-admitted pairing has $u=0$.
On an LTS miss after a recovery attempt of probability $1-e^{-u}$, guess
with correctness probability $g=1/26$. The split between successful
retrieval and guessing matters in Experiment 3 ([Atkinson and Shiffrin, 1968, §IV.A, pp. 127–130 and §IV.C, pp. 142–146](README.md#atkinson-and-shiffrin-1968)).

For a full buffer, a uniform target cue independent of its contents at study,
and independent uniform cue draws thereafter, condition on lag $i$ by excluding
the target during its $i$ intervening trials. Admission mass is then
$\eta=r/s+(1-r/s)\alpha$ in a stimulus set of size $s$. Conditional on
target residency, each intervening cue evicts it with constant probability
$h=\alpha(s-r)/(r(s-1))$. Thus the marks for absent from study, eviction at
$j=1,\ldots,i$, and still resident at test have masses $1-\eta$,
$\eta(1-h)^{j-1}h$, and $\eta(1-h)^i$. This yields the printed mixture
over residence times. The full buffer transition also handles intervening
all-same and all-different schedules, for which the scalar $h$ need not apply.
Experiment 2 admits every new pairing with probability $\alpha$ and uses
uniform replacement even if the preceding test makes a resident useless.
This gives $\eta=\alpha$ and $h=\alpha/r$ for its unconditional lag curve
after the buffer is full, so the active-set size drops out. Branch composition
preserves correctness under the supplied test and study sequence. Word or
letter identity on erroneous guesses requires an explicit guessing law ([Atkinson and Shiffrin, 1968, §§IV.A–B, Figs. 4–9](README.md#atkinson-and-shiffrin-1968)).

Experiment 3 retains the same pairing across its assigned reinforcements.
Keep the trace for that pairing across visits, add $\theta$ per resident
trial, and multiply by $\tau$ on subsequent out-of-buffer trials. A repeat
that is outside the buffer and was just retrieved from LTS bypasses admission.
A correct guess leaves the usual admission probability $\alpha$. Conditional
on the reinforcement and trial schedule, branching on the retrieval mark
before the buffer update preserves successive correctness, including
spacing-by-lag contrasts. It leaves the old-pair intrusion and the
success/error crossover in Fig. 16 unexplained. For Experiment 4, keep a
recency-ordered buffer. The overt regime admits every item and chooses rank
$k$ from oldest to newest with mass
$\delta(1-\delta)^{k-1}/[1-(1-\delta)^r]$. The covert regime uses $\alpha$
and the uniform limit as $\delta\to0$. The source leaves detailed rank
bookkeeping on an in-buffer cue replacement implicit. A translation must
use the same convention when conditioning on subsequent rank-sensitive
evictions ([Atkinson and Shiffrin, 1968, §§IV.C–D, Figs. 11–20](README.md#atkinson-and-shiffrin-1968)).

Experiments 5–7 give narrower readouts. Experiment 5 takes known items as
zero-admission events and compares all-known and all-unknown interveners.
This preserves the two buffer occupancy laws conditional on known status.
Experiment 6 gives mean latencies for a two-component retrieval/guess mixture.
Writing $x_i$ for recovery probability, $g$ for guessing accuracy, and
$\lambda,\lambda'$ for retrieval and guessing means, the law implies
$E[T\mid\mathrm{correct},i]=(x_i\lambda+(1-x_i)g\lambda')/
[x_i+(1-x_i)g]$. The expression printed on p. 161 uses $x_i$ as the
mixture weight where conditioning requires $x_i/[x_i+(1-x_i)g]$.
The two expressions agree at the endpoints. The chapter does not specify
a full timing distribution. In Experiment 7, the age readout uses true
lag as the mean for buffered items and an age-independent guess law
outside the buffer. This preserves the stated conditional means once
the mean guess is given ([Atkinson and Shiffrin, 1968, §IV.E, pp. 158–163](README.md#atkinson-and-shiffrin-1968)).

The translation uses marked finite branches in the experiment runner of
`interaction`, with affine strength increments and retention. The mark
carries the admitted or evicted token and the retrieval outcome to the next
transition. For Experiment 1 with the published
$r=2,\alpha=.39,\theta=.40,\tau=.93$ and $s=6$, enumerating the full-buffer
transitions for lags 1–8 gives the residence-time masses above, and the
lag-one accuracy is $.54931587$. This value assumes a full buffer at the
start. The published fits and the start of a session involve further
details of the design.

The 1974 working-memory proposal distinguishes a limited workspace for
control and storage from a peripheral phonemic response buffer. The buffer
can support a subspan digit load with relatively little demand on the
workspace. As the load approaches span, the executive may devote more of
its resources to recoding, rehearsal, and interpreting the retrieved
sequence. The concurrent-load experiments separate a cost to reasoning,
comprehension, or early-list recall from preservation of free-recall
recency. In Experiment IX the digit task runs through word-list input and
ends before recall. A reduction would need to preserve that intervention
and the resulting dissociation, with a separate account of recency. The
chapter provides no allocation or rehearsal probabilities. It also leaves
open whether the visual and verbal subsystems share a central processor ([Baddeley and Hitch, 1974, §§II–V, especially Experiment IX and Table X](README.md#baddeley-and-hitch-1974)).

The visual variable-precision model (VP) draws an independent precision
$J_i$ for each item at a given set size $N$. In the delayed-estimation version,
$J_i\sim\mathrm{Gamma}(\bar J/\tau,\tau)$ in shape–scale notation, where
$\bar J=J_1 N^{-\alpha}$. For the von Mises measurement law, the parameter
$\kappa$ satisfies $J=\kappa I_1(\kappa)/I_0(\kappa)$. The readout adds
independent circular motor error. If $G_B(\kappa)$ is the integral of the
resulting circular convolution over response bin $B$, the VP observation
is
$$
p_B=\int G_B(\kappa(J))\,dF_N(J).
$$
The finite readout represents the response law exactly with these integrated
bin masses. The infinite-limit and slots-and-averaging comparison models
in the supporting information have finitely many conditional precisions at
fixed set size. For those models, a finite branch per precision, plus the
unencoded uniform branch where specified, preserves the bin law given exact
component integrals. The 2008 slots-and-averaging mixture implemented at the
observation boundary in the matrix remains tied to its own report model ([van den Berg et al., 2012, SI S1–S15](README.md#van-den-berg-et-al-2012); [Zhang and Luck, 2008](README.md#zhang-and-luck-2008)).

A quadrature $\sum_i w_iG_B(\kappa_i)$ with nonnegative weights approximates VP.
If each node represents a cell of $J$ values with weight equal to that cell's
true probability, its error is bounded by the mass-weighted oscillation of
$G_B\circ\kappa$ on the cells. Any omitted tail contributes at most its
probability. The change-localization experiment has a different observer.
With the two noisy displays and the per-location precisions held fixed, the
uniform single-change prior and the likelihood ratios from S18–S23 give the
same winning location under a common maximum and tie rule. The model's
integration over what was encoded and over noisy measurements is needed to
predict accuracy. In particular, low precision can generate nearly uniform
reports even with an encoded item, so a uniform component by itself can leave
encoding failures and weak encodings empirically unresolved ([van den Berg et al., 2012, Figs. 2–5 and supporting information](README.md#van-den-berg-et-al-2012)).

### Episodic and contextual memory

In the original Temporal Context Model (TCM), take an orthonormal item
code $f_i$ and let $u_i=M^{FT}f_i$. Apply `drift` to update the unit
context $t_i$ with unit input $u_i$ and $0<\beta<1$. An unfilled interval with
zero input leaves $t$ fixed. At encoding, assume $c u_i+t_i\ne 0$ and
compute $B_i=\|c u_i+t_i\|^{-1}$ and $A_i=cB_i$, where $c$ controls the relative weight of retrieved prior
context and just-encoded context. With `bind` adding a value–key outer
product, the two learned associations update as
$$
M^{FT}_{i+1}=M^{FT}_i+\big[(A_i-1)u_i+B_i t_i\big]f_i^\top,\qquad
M^{TF}_{i+1}=M^{TF}_i+f_i t_i^\top .
$$
The first identity follows by expanding the projection onto unit $f_i$ in
Eq. 12. It updates only the probed column in the basis of item codes, so
orthogonal item inputs stay unchanged. The second uses post-item context
and starts with a fresh list matrix. Equality follows at each study step
given matched initial matrices and the same distractor inputs. The
effective distractor interval in the published fits is a parameter ([Howard and Kahana, 2002, Eqs. 1–12 and Table 1](README.md#howard-and-kahana-2002)).

At test, score each eligible item by $a_j=f_j^\top M^{TF}t$. The
squared-distance choice in Eq. 13 cancels the terms common to equal-norm
item codes, yielding the package's softmax with scale $\psi/2$. Given the
same first output, feed back its learned context by reading $M^{FT}$ and
applying `drift`, then repeat the categorical readout on the same
eligible set. The pair of choices preserves the first-output probabilities
and the transition contributions to the first lag curve under the same
analysis and eligibility rules. The original study evaluates these early
outputs. Later recall requires additional rules for editing or inhibiting
repetitions. No common clock or stopping law follows from the two draws ([Howard and Kahana, 2002, Eqs. 13–14 and §§4–5](README.md#howard-and-kahana-2002)).

In the original Context Maintenance and Retrieval model (CMR), carry a
temporal context and a source context, plus feature-to-context and
context-to-feature matrices. Initialize these matrices from the source's
pre-experimental blocks and the stated initial context. Apply the
pre-experimental and experimental gains per destination subregion or
association block, including the source-specific gain restrictions and the
context-to-feature primacy schedule. If $f_i$ is an item-and-source feature
vector and $c_i$ is context after processing that study item, the new
feature-to-context association is proportional to $c_i f_i^\top$ and the
new context-to-feature association to $f_i c_i^\top$. Separate calls to
`bind` implement the scaled block increments. `read`, `unit`, and
`drift` implement the corresponding matrix input and separate normalized
updates. Use the context index specified by the 2009 equations. Moving the
binding across the drift step generally changes the learned matrices ([Polyn et al., 2009, Eqs. 1–9 and Appendices A–C](README.md#polyn-et-al-2009)).

At study, an appropriately orthogonal input produces context disruption at a
task boundary without storing a word there. At test, retrieved features
include the item and omit the externally presented source feature, so the
source update depends on reinstatement. Induction over the study schedule
and a *given* sequence of prior test winners gives equality of $c$, the
association blocks, and the next cue input $M^{CF}c$. This equality extends
to the disjoint block state after specified changes to task boundaries or
association gains, provided those changes affect both executions at the
same event. For the unconditional recall record, the state also needs the
accumulator, noise, reset, and stopping law. Two trials with equal
$M^{CF}c$ can have different next-output laws when the inhibition state
differs. A conditional match on recalled items thus leaves the explanatory
claims about clustering and inter-response times open ([Polyn et al., 2009, Fig. 4 and Eqs. 8–10](README.md#polyn-et-al-2009)).

The Temporal Context Model with Dynamic Retrieval (TCM-DR) has a different
context update. Use a nonnegative association matrix $M$ and an
$L^1$-normalized context $c$. Let $C=M D_{\rm col}^{-1}$ and
$B=M^\top D_{\rm row}^{-1}$, where the diagonals are the positive column
and row sums of $M$. At encoding, apply $C$ to the item indicator, move
$c$ toward that input with rate $\zeta$ by a convex combination, then
bind the resulting context with primacy gain $\phi_t$. The two reads
and the bind use the package's matrix operations. The convex combination
preserves unit $L^1$ mass on this domain and generally differs from
`context.drift`'s unit-$L^2$ rule. Keep the unnormalized matrix during
encoding, since future increments interact with its scale ([Paron et al., 2025, Eqs. 1–7](README.md#paron-et-al-2025)).

For a fixed within-search matrix, write $h=Bc$ for the unsharpened
features and $F(h)=h^{\odot\eta}/\sum_j h_j^\eta$. The feature-space
state update follows by applying $B$ to the convex context update.
$$
h'=(1-\zeta)h+\zeta BC F(h).
$$
The same positive power normalization is obtained by proportional
choice on the powered scores, with no draw from the vector. This
eliminates context within an uninterrupted search while preserving all
iterations of $h$ and $F(h)$. With matched initialization, stopping and
decision thresholds, and an iteration deadline, it preserves the item
or omission and its iteration count. This is stronger than matching the
terminal fixed point, since the recurrence also preserves how early the
thresholds are met. For an adaptive recall experiment, retain $c$ at
search boundaries if suppressing a column and recomputing $B$, as two
contexts with the same old $Bc$ need not agree under the new read map ([Paron et al., 2025, Eqs. 8–11 and Table 1](README.md#paron-et-al-2025)).

The paper prints .7 in the text for the converged-item threshold and .8
in Table 1. Its free-recall simulation also uses an early threshold and
suppression after recovering an already reported item. The equality is
conditional on matching the chosen threshold, exact column suppression,
and restart schedule. Continuous variability in pre-experimental
associations and context, as used in the fit, requires marginalizing
over initial states. A finite fixture can preserve a finite mixture over
fixed initial states. The fitted distribution with uniform continuous
initial draws and comparison to diffusion are additional claims ([Paron et al., 2025, §§4–5](README.md#paron-et-al-2025)).

#### Context Maintenance and Retrieval with Continuous Memory

The continuous-memory version (CMR2) carries episodic association
matrices across lists. For each study event use a one-hot item $f_i$,
compute its normalized input from the item-to-context matrix, and
apply unit context drift with the encoding rate. Save $c_{i-1}$ before
drift. Equation A3 binds $f_i$ and $c_{i-1}$ in both directions, which
differs from the post-update binding in original CMR. Equation A4
mixes the item-to-context store with a pre-experimental identity.
In the other direction it combines identity, an off-diagonal semantic
matrix scaled by $s$, and the episodic term weighted by the primacy
gain for the item's list position. For the stated distinct-item lists,
this gain can be folded into the episodic update for the corresponding
item row. Before the first study event, use the initialization
distractor to set a unit context. At subsequent list boundaries, insert
the specified distractor with the post-recall or post-pause drift rate.
The boundary distractors enter neither the learned matrices nor the
retrieval competition ([Lohnas et al., 2015, Fig. 1 and Appendix A, Eqs. A1–A6](README.md#lohnas-et-al-2015)).

This translation gives a deterministic transition after every generated
winner, including a winner that is subsequently censored. At that
event, evaluate the normalized item-driven input against the pre-update
context as in Eq. 2 and drift toward that input. Track each item's
threshold excess over one. Set the winner's excess to $\omega$ and
multiply the others' by $\alpha$, which implements Eq. A8 on generated
retrieval steps. Immediate free recall emits the accepted items.
Externalized free recall emits the same generated items with a rejection
mark when editing fails. Conditional on the same generated items,
timings, and order of events, projecting the externalized record
by dropping rejections gives the immediate-recall readout. This
result concerns the model assumption of a shared generator in
Simulation 2. It makes no claim that both experimental groups had
the same realized sequence ([Lohnas et al., 2015, Eq. 2, Simulation 2, Eq. A8, and Appendix C](README.md#lohnas-et-al-2015)).

List-before-last recall adds a mode before the first putative target
item when a band of similarity values is accepted. The erratum sets
the initial lower bound to zero for the first target list. After the
first putative target item it describes a criterion reset from the
current context and the final item of the list before the target,
with a zero-bound case in the early lists. Preserve that historical
reference and the mode change if modeling the corrected experiment.
The erratum also changes the fitted accumulator noise in all four
simulations and some editing parameters. For instance, the corrected
Simulation 2 values include $\eta=.041$ and $c_{\rm thresh}=.194$.
The context transition and editing rule do not generate the leaky
accumulator winner of Eq. A7. Its rectified state, lateral inhibition,
simultaneous crossings, and common recall deadline matter for the
unconditional law. Thus the conditional reduction leaves the
published multi-list intrusion and interference predictions open ([Lohnas et al., 2015, Simulation 3, Appendix A and author erratum](README.md#lohnas-et-al-2015)).

### Semantic and associative memory

The extended spreading-activation theory treats activation as
source-specific. It spreads across typed conceptual and lexical links,
attenuates with link accessibility and over time or intervening activity,
and triggers evaluation when contributions from different sources reach
threshold at an intersection. A finite synchronous specialization retains
one vector $x_s$ for each origin. If scalar persistence $d$ and weighted
propagation $W$ are fixed and additive, the next vector is
$x'_s=d x_s+W x_s+u_s$, where $u_s$ is the externally driven source.
The matrix product is a package `read`. Given source-specific path
evidence with matched arrival times, signed evidence can also be summed
to the first decision boundary. Reducing the trace to a single activation
per node loses the provenance needed to reconstruct paths. In particular,
fast rejection on discovering a mutually exclusive subordinate and slow
rejection under conflicting property evidence may require different
paths at similar activation levels. Neither the article's priming account
nor the network search it extends fixes the quantitative weights, a
stochastic clock, or a response-time distribution ([Collins and Loftus, 1975, Assumptions 1–13 and Table 1](README.md#collins-and-loftus-1975)).

In the four semantic-network walks, let $M$ contain outgoing probabilities
in columns, with uniform weights on edges or normalized association
frequencies. Initialize the node $v$ at the cue $c$. Read with indicator
vectors $e_v$ and $e_c$. For restart probability $\rho$, the next-node
vector is $(1-\rho)Me_v+\rho Me_c$. The restarted step draws *from* the cue
column. Inserting an additional observed step at the cue can change a
first-hit time. A branch weight is the corresponding vector entry.
The observation state consists of the step index, already emitted eligible
labels, and the last first-hit index. Ineligible nodes and revisits advance
the step index without emitting. On a first hit, emit the label and elapsed
steps. With the same fixed horizon, every node path has the same product of
column probabilities, and this deterministic observation map gives equality
of the full record law. The cluster-only walk substitutes the Eq. 6 column,
using valid within- and between-cluster denominators. The restriction on
elapsed time is substantive. The paper's simulation compares latent walk
steps with human inter-response patterns after normalization ([Abbott et al., 2015, Eqs. 2–4 and 6](README.md#abbott-et-al-2015)).

This translation reuses one mechanism across graph weights, restart
conditions, and response sets. The paper's graph walk and the walk on a
similarity space have different weight matrices. The simulations' partial
agreement with the behavioral signatures of patch departure leaves room
for competing search policies. A hint request that depends on search
progress would change the experiment. Equality in that experiment would
require the same hint acquisition and use laws ([Abbott et al., 2015, Figs. 1–5 and Discussion](README.md#abbott-et-al-2015)).

### Recognition

In the 1994 dual-process recognition model, fix a probe's status and its
test instruction. Let $R$ be the recollection probability for a studied
item, and let $U_j$ be its familiarity upper tail at confidence boundary
$j$. For new items use the corresponding lure tail and $R=0$. Assign the
recollected mass to the confidence endpoint licensed by the recovered
source and instruction. Thus an interior cumulative acceptance probability
is $R+(1-R)U_j$ for inclusion or ordinary old/new recognition and
$(1-R)U_j$ for exclusion. Assign each familiarity interval its Gaussian CDF
difference, and sum it with the recollection mass if routed to the same
category. This gives the same finite confidence probability vector as
thresholding the continuous familiarity independently of recollection. The
normal integrals are part of the adapter. A fixed logistic decision scale
in the package generically gives different tails. Matched criteria and
process probabilities across paired inclusion and exclusion conditions let
their acceptance difference recover $R$ at the corresponding cut. The
paper's departures at some extremes qualify the empirical adequacy of
this endpoint policy ([Yonelinas, 1994, pp. 1343–1345 and 1351–1353](README.md#yonelinas-1994)).

Retrieving Effectively from Memory (REM) also uses an explicit list of
occurrences, with positive integer features and zero for an unfilled
feature. Its match differs from the cubic MINERVA echo. Let
$G(v)=g(1-g)^{v-1}$ denote the system's base rate assigned to value
$v>0$. A trace coordinate contributes one if unfilled, $1-c$ for an
observed mismatch, and $1-c+c/G(v)$ for a match at $v$. Multiply across
coordinates to get image likelihood ratio $\lambda_i$. Pool the
likelihood ratios with unit values and divide by the number of images.
The resulting odds under REM.1 use unit prior odds and one equally
likely same-item image under the old hypothesis. Apply the same strict
threshold at one, or the ordered confidence criteria with the same
boundary convention. The printed vectors and
parameters of Fig. 1 give distractor odds $11027/12000$ and target
odds $96883/18000$, giving its correct rejection and hit respectively ([Shiffrin and Steyvers, 1997, Eqs. 1–4, Fig. 1, and Appendix A](README.md#shiffrin-and-steyvers-1997)).

For a fixed finite set of studied feature vectors and test probes, the
REM.1 encoding law also has an exact finite quotient. At each coordinate,
keep zero and the feature values that can ever be compared, and pool
the remaining positive values into one symbol. On an encoding attempt
at an empty coordinate, success with probability $u^*$ either copies the
input with probability $c$ or draws from a geometric base rate. Put the
sum of the probabilities of all collapsed values on their symbol. A
filled coordinate retains its value. Any collapsed value at a queried
coordinate always gives the same mismatch factor and receives the same
later storage updates. These conditions give equality of both transition
and observation laws, including shared-store dependence across test
probes. An arbitrarily generated new probe may itself have a tail value
whose identity and base rate matter. The quotient is for known comparisons ([Shiffrin and Steyvers, 1997, Storage, Retrieval, and Appendix A](README.md#shiffrin-and-steyvers-1997)).

REM.2 concatenates pairs and compares both half-images when recognizing one
word. Flattening those halves reproduces the single-word odds, while
recalling its associate needs the pair identity. REM.3 compares the
studied pair against previously encoded pairs to decide whether to add a
new image or complete the strongest qualifying image, using different
numbers of storage attempts in the two cases. Its recognition odds
component survives if given the resulting images. REM.4 thresholds
context-feature likelihood ratios before pooling word evidence. REM.5
applies that selection to extralist images with their own feature-replacement
context history and experience frequencies. With those images given,
the two-filter readout has the same odds as the source calculation.
The Appendix B variants implement a different single-pass rule. For a
feature with original ratio $\ell$, use $\ell/(b\ell+1-b)$, and filter by
both likelihood and number of represented shared coordinates before
pooling. This attenuates rare matches even when the original context
selection would accept the image. The exact feature-comparison quotient
above applies to REM.1's fixed design. A port of the full REM.3 or REM.5
study policy and fits for the other variants remain open ([Shiffrin and Steyvers, 1997, pp. 154–157 and Appendix B](README.md#shiffrin-and-steyvers-1997)).

### Free recall, cued recall, and serial order

Atkinson and Shiffrin's single-probe serial-display experiment uses eligible
tokens indexed by card position, even when colors repeat. The buffer starts
empty, admits every token, and uses the rank-weighted eviction of Experiment
4 once full. Model I gives each resident $\theta/j$ per interval when $j$
tokens are resident, and at probe uses the strength $u=I\tau^{d-1}$ for
accumulated information $I$ and list length $d$. If the queried card is
absent from the buffer, recover with $1-e^{-u}$ and guess among four colors
on failure. The most-confident rating has marginal probability
$1-e^{-c_1u}$ off-buffer and one in-buffer. A joint confidence-by-accuracy
law would require coupling the confidence and recall outcomes. Model II
instead allows one copy to be stored per item, with hazard $\theta/j$
while resident. Given $m>0$ copies including the target, $R$ independent
uniform searches with replacement find it with probability
$1-(1-1/m)^R$. Here $R$ is a nonnegative integer. The reported fit
$R=3.15$ needs an additional count or interpolation convention.
Model III uses the same copy state and may disrupt the target after
each unsuccessful sample with probability $R'$. If a target exists,
sampling with replacement to the first target encounter gives intact
recovery probability $1/[1+(m-1)R']$ by summing the surviving geometric
series. All three give a single-probe law under their stated assumptions.
The near matches of their fitted position curves leave interference and
search as competing explanations ([Atkinson and Shiffrin, 1968, §V.A, pp. 165–174, Figs. 25–26](README.md#atkinson-and-shiffrin-1968)).

For the free-recall variants, use uniform eviction once full, replace
buffer contents through the specified distractor schedule before testing,
and preserve each item’s exposure time in the buffer. Let $u_i$ be its
LTS strength from constant per-second transfer in Models I and III or
occupancy-divided transfer in Models II and IV. A search draws $i$ with
$w_i=u_i/\sum_k u_k$ from the current list. Let $r_i=1-e^{-u_i}$.
For $R$ independent searches, the inclusion probability in Models I and
II is $1-(1-w_i r_i)^R$. In Models III and IV, keep a persistent recovery
mark drawn once with probability $r_i$. The inclusion probability
becomes $r_i[1-(1-w_i)^R]$. These two finite constructions preserve
the joint set law and the ordered sequence of latent attempts. Emitting
only first successes gives a particular order rule with duplicate
suppression. The chapter compares serial-position marginals with direct
buffer recall removed or recency positions excluded. It leaves a complete
immediate-recall output policy, prior-list intrusions, and physical
response times open ([Atkinson and Shiffrin, 1968, §V.B, pp. 175–182 and Table I](README.md#atkinson-and-shiffrin-1968)).

In Search of Associative Memory Simulation (SAMS), let row $j$ contain
the strengths $S_{ji}$ from cue $j$ to each image $i$. At study, the
short-term buffer draws the replaced member uniformly once the buffer is
full. Total and joint dwell times determine context, self, and inter-item
strengths by the gains $a,c,b$, with residual $d$ for unpaired words.
Conditional on that realized matrix, read the strength rows for the offered
cue set. Candidate weight $w_i=\prod_j S_{ji}^{u_j}$ is normalized across
the search set, retaining zero-mass candidates as zeros if some other
weight is positive. This is also softmax on $\sum_j u_j\log S_{ji}$ for
strictly positive scores. Once an image has been sampled, a fresh name
recovery has probability $1-\exp(-\sum_j u_j S_{ji})$ under the stated
strength law. SAMS uses $u_j=1$. Sampling and recovery thus aggregate
the same strengths differently ([Raaijmakers and Shiffrin, 1981, Eqs. 1, 2, 4 and 7](README.md#raaijmakers-and-shiffrin-1981)).

The first sample of an image with a genuinely new cue can enable a fresh
recovery attempt. With previous failures recorded, reuse or suppress
recovery as specified, including failure with context alone after failure
with context plus a word. Keep already recovered items in the sampling
set. They can occupy attempts without producing a new response. At fixed
strength and zero increments, a new and an already failed retrieval
attempt for the same image and cues can thus have different outcome laws.
The full experiment requires the once-per-link increments of Eq. 3,
current-word switch and failure counters, control and cued strategies, and
the rechecking list in addition to the translated sampling and recovery
laws. In the part-list variant, a first recovery of an externally provided
item counts as successful for search while remaining outside critical
recall. This difference affects stopping even if the item is suppressed in
the emitted record. Counting attempts gives the step-based time measure
discussed in §IV. Predicting continuous inter-response time requires a
timing law. The published part-category variant's extracategory-cue
misprediction is relevant to any generalization of its cue-use policy ([Raaijmakers and Shiffrin, 1981, §§I, III–IV](README.md#raaijmakers-and-shiffrin-1981)).

CMR takes a different approach to selecting the next word. Its rectified,
noisy leaky accumulators receive the context-derived values and inhibit one
another. Retaining only the category with highest expected input erases
the first-crossing law and the possibility of a deadline without a
response. A finite-state reduction of SAMS-style attempts thus says nothing
about this CMR retrieval component ([Polyn et al., 2009, Eq. 10](README.md#polyn-et-al-2009)).

The Start–End Model (SEM) gives each token two pairs of markers, one for
item-in-group and one for group-in-list. With position $k$ and length $n$,
a pair takes the form $(S_0S^{k-1},E_0E^{n-k})$. The overlap of two pairs
$a,b$ is $\sqrt{a^\top b}\exp(-\lVert a-b\rVert_2)$. Multiply overlaps
over marker pairs, and reduce the token matches to a *maximum per type*
before applying the corresponding suppression multiplier $1-r_u$.
A trace fold initialized with a zero score per type can implement that
reduction with componentwise maxima. Addition would make repeated tokens
contribute extra support and change the relative weight of other types ([Henson, 1998, Eqs. 1–3 and B1–B4](README.md#henson-1998)).

For the single-trial variant with the phonological stage bypassed, let
$m_u$ be the resulting suppressed mean score for type $u$. For independent
Gaussian perturbations with common standard deviation $G_C>0$, write
$f_u,F_u$ for the density and distribution of that type's noisy score.
With threshold $T_O$, output $u$ has weight
$\int_{T_O}^\infty f_u(x)\prod_{v\ne u}F_v(x)\,dx$.
The omission weight is $\prod_v F_v(T_O)$. At zero noise, use deterministic
maximum, threshold, and a matched tie rule. After output, reset the
selected type's suppression to one, decay other suppression values by
$\exp(-R_S)$, and advance one position. On omission the existing
suppression values decay with the same clock. Given the paper's finite
candidate vocabulary, grouping, and horizon, exact branch integrals at
each history preserve the complete string of responses and omissions.
No assumption equating Gaussian competition to the package's Gumbel
choice is required ([Henson, 1998, Eqs. B4–B6 and demonstrations 1–4](README.md#henson-1998)).

The multiple-trial simulation also uses the overlap with a decayed token
context and recodes each successful response at its *output* position.
This makes a previous transposition an input to later intrusion
predictions. With phonological selection enabled, Eq. B5 reuses the
noisy categorical scores and adds similarity-weighted transient
activation and new noise. Passing on the categorical winner alone loses
that dependence. A port must carry the activations, match the episode
schedules and token retention limit, and integrate the two competitions
jointly to predict transpositions, protrusions, phonological confusions,
and omissions across trials ([Henson, 1998, demonstrations 5–6 and Eqs. B5–B9](README.md#henson-1998)).

### Retrieval and forgetting

Murre and Dros's replication records an initial learning cost $L_1>0$
and relearning cost $L_2$ to the same once-correct serial criterion.
The savings readout is $1-L_2/L_1$. The public experiment runner can
retain the order of the practice, study, first exposure at relearning,
and test events and report this functional of each pair of stopping
records. Costs can be counts or adjusted elapsed times, and averaging
the ratios can differ from taking the ratio of average costs. For
instance, the 20-minute first list in Table 2 gives
$1-670/1405\simeq .523$. Using the average repetition counts in Table 1
gives $1-16.26/30.77\simeq .472$ as in Table 3. First-attempt recall
in the replication follows another exposure to the row. Its relative
insensitivity at some serial positions and the savings curve measure
different records. An account of savings from item-level retrieval
requires a policy for rehearsal, output, repetition, and stopping ([Murre and Dros, 2015, pp. 3–7 and 12–15, Tables 1–3](README.md#murre-and-dros-2015)).

The article compares several aggregate curves, including a positive-time
power function with an optional step after one day and a two-store
Memory Chain Model (MCM). For the MCM let the store state start at
$(\mu_1,0)$, with decay rates $a_1,a_2$ and transfer $\mu_2$ from the
first store to the second. For an interval $\Delta$ the state transition
is a matrix read with diagonal entries $e^{-a_1\Delta},e^{-a_2\Delta}$
and lower-left entry
$c(\Delta)=\mu_2(e^{-a_2\Delta}-e^{-a_1\Delta})/(a_1-a_2)$.
For equal rates the coefficient is $\mu_2\Delta e^{-a_1\Delta}$.
Summing the states gives the reported savings curve. At unequal rates,
the two exponential amplitudes are
$(\mu_1-\mu_1\mu_2/(a_1-a_2),\mu_1\mu_2/(a_1-a_2))$. If
$a_1>a_2$ and $0\le\mu_2\le a_1-a_2$, both amplitudes are nonnegative.
This explains the matching fits in Table 5 and why the aggregate curve
cannot distinguish a transfer between stores from independent decay.
An intervention on one store would require the states themselves. The
optional one-day step adds an age-gated offset to the power curve. Its
fit varies across individuals and the experiment does not identify the
cause of that deviation ([Murre and Dros, 2015, pp. 15–21, Tables 4–5 and Figs. 2–4](README.md#murre-and-dros-2015)).

In scale-independent memory, perception, and learning (SIMPLE), store
each episode's offset $\tau_i$ and any nontemporal coordinates. At a
fixed probe time $T$, its temporal coordinate is $m_i=\log(T-\tau_i)$,
with strictly positive age. Let $D_{ij}$ be absolute separation for one
dimension or weighted city-block separation for several. Then
$$
s_{ij}=\exp(-cD_{ij}),\qquad
p(j\mid i,T)=\frac{s_{ij}^{\gamma}}{\sum_{k\in\mathcal C}s_{ik}^{\gamma}} .
$$
On the temporal dimension alone, $s_{ij}$ is the smaller age divided by
the larger, raised to power $c$. Use the same finite competition set
$\mathcal C$ for both views, including any eligible prior-list traces. In
the article's simulations $\gamma=1$. The package can compute the
similarities then use proportional choice, or use a softmax on the
distances with coefficient $-c\gamma$. The mechanism of forgetting
appears even with unchanging traces, since increasing $T$ may bring the
log ages closer together. When all relevant ages scale by the same
positive constant, the time-only distance and response law are invariant
for fixed parameters. A fixed response delay or an unscaled prior list
can break that equality ([Brown et al., 2007, Eqs. 1–5 and Appendix](README.md#brown-et-al-2007)).

For the 2007 recall summaries, apply `threshold_probability` to each
conditional score with threshold $t$ and scale $1/s$. The appendix then
uses the diagonal for forward serial recall and caps the column sums at
one for free recall. The age arrays of Table A1 with
$c=7$, $t=.6$, $s=8$ give free proportions $(.730385,.587195,.635830,.846897)$
and serial proportions $(.901072,.616400,.441507,.514154)$, which round
to the published summaries. The column sum is a reported scoring rule.
It generally differs from the probability of at least one success across
independent probes. Where the source renormalizes a row, preserve that
operation. Its reconstruction simulations also iteratively remove marginal
response bias. A matrix of adjusted marginals leaves a distribution on
whole permutations unspecified. Rehearsal generation, endogenous query
order, and latency are open ([Brown et al., 2007, Eq. 6, pp. 545 and 558–559, and Table A1](README.md#brown-et-al-2007)).

In the strength formulation of Anderson and Schooler, an occurrence has
an age $t_i$ and an exponent $d_i$. Store its presentation time and compute
its $d_i$ from the preceding positive study lag $\Delta_i$ at encoding.
The first occurrence uses $d_1$, and subsequent occurrences use
$\max(d_1,b\Delta_i^{-d_1})$. Here $\Delta_i$ denotes the positive elapsed
interval described in the text. Pool scalar values with match
$A t_i^{-d_i}$ at the test time. This gives Eq. 9 with the per-occurrence
strength of Eq. 10. In the common-exponent case with at least one positive
age, $\log S-\log A$ equals `traces.base_level`. With a common positive
exponent, making an earlier exposure older while holding the last exposure
fixed can only decrease the sum. The dependence of $d_i$ on spacing
permits the paper's crossover in predicted strength. The paper uses
need odds to motivate behavioral relationships and leaves the particular
strength-to-behavior map open. Savings, probability, and latency thus
remain distinct readouts ([Anderson and Schooler, 1991, pp. 400–407 and Eqs. 9–11](README.md#anderson-and-schooler-1991)).

### Consolidation and neural mechanisms

In the synaptic cascade, state $(\sigma,i)$ contains expressed sign and
metaplastic depth. For a positive attempt, a weak synapse at depth $i$
switches to the strongest plastic level of the strong sign with
probability $q_i$. A strong synapse at depth $i$ moves deeper with
probability $p_i^+$ where allowed. Allocate the remaining probability
to no change. Negative attempts implement the complementary transitions
with the paper's parameters. Two states with the same sign can have
different switch probabilities, so strength alone fails to preserve the
joint response and next-state kernel. Explicit weighted branches on the
full depth state give the same trajectory conditional on the finite attempt
schedule. For several conditionally independent synapses, the product
kernel gives joint occupancy, and the efficacy projection yields the
appropriate cohort readout. For independent Poisson attempt times of rate
$r$ and mark mix represented by transition matrix $P$, row-state
probabilities evolve with generator $r(P-I)$. A finite attempt computation
approximates a fixed-time marginal by the Poisson mixture up to a cutoff,
with omitted mass $\Pr[N_r(t)>K]$ at cutoff $K$. Exact integration over
attempt time and the neural-to-behavior map remain separate ([Fusi et al., 2005, Fig. 2 and Experimental Procedures](README.md#fusi-et-al-2005)).

The original Complementary Learning Systems (CLS) paper gives three
levels of specification. Its functional account links rapid encoding of
conjunctions to slow neocortical learning from interleaved episodes. Its
neural simulations train a three-layer cortical network and use a modeled
hippocampal signal as a source of training examples. One simulation
reinstates the target association once per day until lesion, at constant
hippocampal strength. The other draws background examples, interleaves
discrimination training and replay, gives each exposure its own decaying
trace, and samples trace-dependent reinstatements. The latter's
hippocampal retrieval gate, given trace strengths $H_i$ and per-trace
parameter $R$, is $1-\prod_i(1-RH_i)$ under independent attempts, with
the cortical response consulted after failure. That gate is expressible
as finite branch composition. This leaves the cortical learning history
and its generalization under modified interleaving open ([McClelland et al., 1995, pp. 440–444 and Figs. 12–13](README.md#mcclelland-et-al-1995)).

A separate fit uses hippocampal and cortical scalar strengths $H,S$,
initial values in $[0,1]$, hippocampal and cortical decay $D_h,D_c$, and
consolidation gain $C$ equal to learning rate times reinstatement rate.
The discrete update printed in Eqs. 3–5 is
$$
H'=(1-D_h)H,\qquad
S'=(1-D_c-CH)S+CH .
$$
The same affine recurrence as `motor.update` can express this step on
the vector $(H,S)$ with retention $(1-D_h,1-D_c-CH)$, sensitivity $(0,C)$,
and scalar input $H$. Set $H=0$ after lesion, preserving $S$. For a
single evaluation given replay to the selected lesion time and a fixed
test delay, the probability of a successful hippocampal retrieval is
$R_h H$, the cortical retrieval probability on the fallback branch is
$R_c S$, and the response guess probability after both fail is $b_p$.
The shared finite readout gives
$R_hH+(1-R_hH)[R_cS+(1-R_cS)b_p]$, which is Eqs. 6–9. Matching state
and administration of the lesion at the same step preserves the state
trajectory and conditional response probability. The translation concerns
the expected cortical-strength recurrence printed for the simplified
model. A stochastic trajectory of individually replayed episodes, the
backpropagation simulations, and an account of residual detail after
hippocampal damage make additional commitments ([McClelland et al., 1995, Fig. 14 and Eqs. 3–9](README.md#mcclelland-et-al-1995)).

In the modern Hopfield teacher used by Spens and Burgess, keep explicit
stored patterns $x_i$, cue $\xi$, and inverse temperature $\beta$.
`association.pool` with match $\exp(\beta x_i^\top\xi)$ can accumulate
$(\sum_i w_ix_i,\sum_i w_i)$. Dividing the first result by the second gives
Supplementary Eq. 3. This preserves the full update for each fixed cue
and every finite sequence of such updates with the same stopping rule.
The simulated basic teacher uses $\beta=20$. Treating a large finite
$\beta$ as a literal argmax generally changes the output. The noise cue
distribution also matters for which attractor will be replayed, even with
the update matched exactly ([Spens and Burgess, 2024, Methods and Supplementary A.2.2](README.md#spens-and-burgess-2024)).

The student in those simulations learns a variational model from replayed
teacher outputs using a reconstruction loss and a latent-distribution
penalty. In the extended model, changing the student's reconstruction
changes the sensory mask used for hippocampal encoding, and recall decodes
conceptual features before overwriting predicted details with stored
sensory details. If two students have different parameters while their
teacher stores coincide, some identical cues or replay episodes will
produce different subsequent images. A state translation that keeps
only the associative store cannot preserve this law. The printed
reconstruction and lure effects compare different readouts across tasks.
The simulation also leaves long-term teacher deletion and capacity
dynamics unspecified ([Spens and Burgess, 2024, Figs. 1–7 and Supplementary A.1–A.2](README.md#spens-and-burgess-2024)).

### Procedural and motor memory

#### Contextual inference in motor adaptation

In Contextual Inference (COIN), a latent context determines the cue
distribution and which motor memory generates feedback. Fix the context
set and parameters $\Pi,\Phi,(a_j,d_j)_j,Q,R$, where $\Pi$ gives
context transitions, $\Phi$ gives cue likelihoods, and $Q,R$ are the
process and feedback variances. Given conditionally independent Gaussian
initial states, keep a weighted component for every discrete context
history. Propagate its state means and variances as
$m_j^-=a_jm_j+d_j$ and $V_j^-=a_j^2V_j+Q$. Extend a parent ending in $i$
by choice $j$, multiplying its weight by $\Pi_{ij}\Phi_{j,q}$ for
observed cue $q$. Normalize jointly over parents and choices. Before
feedback, the commanded compensation is the weighted mean of the
active $m_j^-$. After numeric feedback $y$, multiply each extended
component's weight by the normal density with mean $m_j^-$ and variance
$V_j^-+R$. Normalize again and update only its active coordinate with
$K_j=V_j^-/(V_j^-+R)$,
$m_j^+=m_j^-+K_j(y-m_j^-)$, and $V_j^+=(1-K_j)V_j^-$.
Both the feedback weight and the measurement update are skipped on a
channel trial. Branch composition and weighted pooling give the exact
motor command and history-conditional belief law for this finite,
fixed-parameter filter using caller-provided Gaussian densities and
numeric feedback. Collapsing the context histories can lose the
dependence between a state's mean and its assignment probability ([Heald et al., 2021, Methods Eqs. 3–6, 11–17 and SI Eqs. S14–S18, Algs. 2–3](README.md#heald-et-al-2021)).

The paper also derives a more restricted channel-phase solution starting
from the states and beliefs after the evoking trials. Hold $\Pi,a,d$ fixed,
omit informative cues and feedback, and start with state means $m_0$
independent of the initial context. Then a matrix read applies
$q_{n+1}=\Pi^\mathsf T q_n$, the motor update applies
$m_{n+1}=a\odot m_n+d$ with unit input, and a dot product gives
$u_n=q_n\cdot m_n$. This reproduces SI Eqs. S53–S55. With the published
coefficients $\Pi_{11}=.99,\Pi_{22}=.90$, $a_j=.95$, and
$d=(.0075,-.0075)$, use illustrative $m_0=(1,-1)$ and
$q_{0,1}=1/2$ or $1$. The two first channel commands are $.086175$
and $.93835$. As $n$ grows, both commands tend to $27/220$.
The equality with the paper's channel solution is exact. That solution
approximates the full learner, which can continue to update parameter
statistics in the absence of feedback ([Heald et al., 2021, SI §§2.7 and 5.2.2, Eqs. S53–S55](README.md#heald-et-al-2021)).

The single-trial learning derivation gives a further conditional readout.
With zero starting means, negligible retention and drift across the
channel–feedback–channel triplet (retention coefficient one and drift
zero in the equality), common signed error $e$ and common Kalman gain
$K$, the predicted change is $K e\,\gamma_t\cdot\psi_{t+1}$. The
responsibility for updating on the feedback trial and the prediction
of context on the second channel trial are separate inputs. Their
overlap captures the cue-consistency contrast conditional on those
vectors. Generating those vectors requires an inference model ([Heald et al., 2021, SI §5.3, Eqs. S59–S60](README.md#heald-et-al-2021)).

The sticky Chinese restaurant franchise for context transitions and the
corresponding cue franchise give finite categorical prior branches on a
finite horizon. Keep occupied tables, their served identities, and separate
considered-identity counts when stickiness overrides an assignment. Each
new identity can be represented by the next unused label. This preserves
the joint prior on partitions by induction over table updates.
The paper's full inference also learns continuous dynamics and cue
and transition probabilities, creates contexts in response to evidence, and
uses nested sequential Monte Carlo to integrate over feedback unavailable
to the experimenter. In particular, its motor expression averages
weighted states within each particle before averaging particles. Neither
the fixed-parameter filter nor the franchise update recovers the full
fitted motor trajectories, likelihood, or latent contextual statistics ([Heald et al., 2021, SI Eqs. S5–S10 and S37, §§2.7–2.9](README.md#heald-et-al-2021)).

Logan's instance theory stores each attended encounter with a stimulus
and goal separately. On the $r$th presentation under consistent mapping,
all $n=r-1$ earlier item instances race with an algorithm in the simulated
variant. With independent timers, per-instance survival $S(t)$, and
algorithm survival $S_A(t)$, the minimum has survival
$S_A(t)S(t)^n$. Removing the algorithm gives Eq. A1. Use a trace store keyed
by item and goal, and use `pool` to count eligible traces or to multiply
their survival terms. The count can be reused across clock queries when
the eligible traces share a fixed parent law. An item-only count includes
both task interpretations of the item and can be queried separately from
the goal-conditioned race. Predicting the actual frequency estimates from
Experiment 5 would require a response model ([Logan, 1988, pp. 495–501 and 509–510, and Appendix A](README.md#logan-1988)).

For the exponential case in Appendix A, the combined rate is
$\Lambda=\lambda_A+n\lambda_M$ and the algorithm wins with probability
$\lambda_A/\Lambda$. This winner is independent of the minimum duration.
More generally, the same result holds for independent Weibull clocks with
common shape $k$ and common time origin, using rates $a_i^{-k}$ for
scales $a_i$ on the transformed clock $t^k$. Consequently, for winner
class $j$ and bin $(l,u]$ measured from that origin, the complete finite
weight is
$$
\frac{\lambda_j}{\Lambda}
    \left[\exp(-\Lambda l^k)-\exp(-\Lambda u^k)\right].
$$
Here the memory class rate is $n\lambda_M$. Use rate-proportional choice
and branch over the time bins, including the appropriate survivor mass at
a finite deadline. This derives the finite joint readout from parameters
without providing the full response record in advance. When only the
identical Weibull retrieval clocks race, multiplying $n$ by a factor
contracts the entire duration distribution by that factor to power
$-1/k$. Appendix A also proposes a broader asymptotic power law. A
positive lower endpoint alone is insufficient. If a parent has
$F(t)=\exp(-1/t)$ near zero, then
$1-(1-F(t))^n=p$ for fixed $p$ implies $t$ is of order $1/\log n$.
The exact survival identity holds for this example while the exact
Weibull scaling does not. Different clock shapes generally make the
winner dependent on the duration. Truncated-normal fits, adaptive
strategy shifts, and errors under varied mapping do not follow from
the restricted joint readout ([Logan, 1988, Appendix A and Experiment 4](README.md#logan-1988)).

Production compilation in the ACT-R 5 application makes a new production
from two successive firings. It specializes to the observed declarative
binding, removes the intervening request and retrieval test, and combines
the compatible operations while limiting the result to at most one
retrieval. A compiled rule and its source steps can yield the same terminal
action if the retrieved declarative binding is fixed, both sequences
succeed, and the environment cannot intervene at the intermediate step.
That equality cannot account for the trial-by-trial acquisition of new
rules or the change in manual and visual concurrency. The two-timescale
motor state can fit adaptation and recovery with a fixed action interface.
The procedural model changes the executable action sequence itself ([Taatgen and Lee, 2003, pp. 62–75](README.md#taatgen-and-lee-2003); [Smith et al., 2006](README.md#smith-et-al-2006)).

### Prospective memory

#### Delay Theory of ongoing-task costs

Delay Theory fits the two ongoing-task responses on retained nontarget
trials. For the Linear Ballistic Accumulator (LBA), use the two-clock
readout derived below, conditional on the fitted stimulus class, block,
participant, and any response-specific or order effects. Set the boundary
to $b_j=B_j+A_j$ and add $T_{\rm er}$ to the winning time. Experiments 1
and 2 use a common $A$ in their selected variants. In the instruction
contrast in Tables 5–6, the LBA changes the response-specific boundaries
before the trial, so the same parameter change affects both word and
nonword stimuli. These inputs preserve ongoing choice and RT-bin
probabilities given the same nonfinish convention. Keeping mean rates
fixed across blocks captures the selected restriction. Experiment 2's
selected LBA still allows the correct accumulator's rate variance to
change with PM demands ([Heathcote et al., 2015, pp. 387–389, 394–400, Tables 2 and 4–6](README.md#heathcote-et-al-2015)).

The Ratcliff diffusion (RD) comparison has one diffusion path with
boundaries $0$ and $a$, uniform start-point variability about $z$,
normally distributed drift across trials, within-trial diffusion
coefficient $s$, and a uniform delay over $[T_0,T_0+s_t]$. A change of
start point trades the distance to one boundary for distance to the
other. The independent-clock survivor product does not apply to the
two exits of this path. With externally evaluated two-boundary passage
probabilities, the runner can preserve the binned distribution after
mixing over start, drift, and delay. A native diffusion reduction
remains open. The two fits support a similar role for threshold
adjustment in these tasks, with some dependence on model choice for
non-decision time. Their fitted specifications concern ongoing-task
responses. To recover PM hits and misses one also needs a process for
the prospective response, as in PMDC ([Heathcote et al., 2015, pp. 384–386, 393–396 and 404–405](README.md#heathcote-et-al-2015)).

Smith and Bayen's original tree uses a common preparatory probability
$P$. The intention probabilities are $h_1=P[M_1+(1-M_1)g]$ on targets and
$h_0=P(1-M_2)g$ on nontargets. For color matches let
$y_1=C_1+(1-C_1)c$ be the Yes probability. For nonmatches let
$y_0=(1-C_2)c$. Holding trial type and parameters fixed, the
three-response model gives
$$
((1-h_x)y_z, (1-h_x)(1-y_z), h_x).
$$
Experiment 4 requires the color response on every trial. Its
four-category law retains color within the intention branches, replacing
the last cell by $h_x y_z$ and $h_x(1-y_z)$. The package can represent this
by returning an ordered color-and-intention record from a product of two
Bernoulli branches. Summing the last two outcomes recovers the
three-category implementation. Encoding-time and task-importance
conditions enter through parameter changes. The model does not generate
the change in parameters from exposure duration or instructions ([Smith and Bayen, 2004, Figs. 1 and 6, Experiment 4, and Appendix A](README.md#smith-and-bayen-2004)).

Appendix A gives inversion formulas when $M_1=M_2=M$ and the biases
are fixed. Then $h_1-h_0=PM$ and $h_0/g+(h_1-h_0)=P$. Recovery of
$M$ requires $P>0$. The three-category conditional color probabilities
also require nonzero probability of observing the color response in the
relevant cell. The unrestricted branch model can preserve the observable
law despite the nonidentifiability of its seven parameters. The
author-uploaded text of Eq. A8 includes two $M_1$ subscripts on the
nontarget branch, while the prose and Eqs. A9–A10 use $M_2$. The
translation follows the nontarget branch definition. For the illustration
in Eq. 1, the displayed expression sums one hit rate from each of two
color conditions. The hit rates per target trial are $.44$ and $.438$ for
the two parameter sets, since the color conditions have the same hit
probability within set ([Smith and Bayen, 2004, Eq. 1 and Appendix A](README.md#smith-and-bayen-2004)).

The Horn and colleagues' multinomial processing tree (MPT) shares preparation
and target-detection parameters across the color-detection branches.
Summing the branch products gives the intention masses
$P[M_1+(1-M_1)g]$ on target trials and $P(1-M_2)g$ on nontarget trials.
Given no intention response, a match report has probability
$C_1+(1-C_1)c$ when colors match and $(1-C_2)c$ when they differ. These
are the parameter translations in the [prospective memory example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/prospective.qvr.md). For the constrained
fit, set $M_1=M_2$ and the two guessing rates to the study's values.
This preserves the three coded cells in each input type, including
Experiments 2A and 2B after the projection onto coded categories. A
difference in response instructions can also affect timing and whether
two responses occur. These observables cannot be recovered from the
three-way projection ([Horn et al., 2011, Fig. 1 and appendix](README.md#horn-et-al-2011); [Blondelle et al., 2024](README.md#blondelle-et-al-2024)).

In Laera and colleagues' time-based task, the subject can ask for the clock
and must act within a time window. The event-based version can instead
reveal an estimate of target appearance on request. The actual cue
schedule, displayed numbers, and participant's check requests are separate
parts of the experiment. The reported concentration of time checks before
the deadline and the more uniform event-based monitoring constrain a model
of when a check is made, what the subject learns from it, and how it changes
the intended and ongoing responses. Giving a model the observed check
schedule would condition on part of the record the study seeks to explain.
The printed hypotheses and analyses leave a generative check policy
underdetermined ([Laera et al., 2025, Experiments 1–2](README.md#laera-et-al-2025)).

#### Prospective Memory Decision Control

The Prospective Memory Decision Control (PMDC) model uses two independent
Linear Ballistic Accumulator (LBA) clocks for control trials and adds
a third clock for the prospective response on every trial in a PM block.
On a given trial draw $Z_j$ uniformly on $[0,A]$ and $V_j$ normally with
mean $v_j$ and standard deviation $s_j$. Starts and rates are independent
within and across clocks conditional on the cell and participant. The
clock reaches threshold at $(B_j+A-Z_j)/V_j$ for $V_j>0$ and otherwise
has no finite finish. Thresholds are set before the stimulus and may
vary by block, day, and response accumulator. The stimulus and target
class affect the Gaussian rate parameters. Feedforward control is
expressed through these cell parameters. The observed response is the
first threshold crossing and its latency includes the common non-decision
shift $t_0$. The original experiments record a single replacing response.
Experiment 1 varies focality, with word-only targets. Experiment 2 varies
importance and uses substring targets in both words and nonwords ([Strickland et al., 2018, Figs. 1–2 and Experiments 1–2](README.md#strickland-et-al-2018)).

Let $F_j(t)$ be the probability of a finite finish by decision time $t>0$.
With $\Phi$ the standard normal cumulative distribution and $b_j=B_j+A$,
it is
$$
F_j(t)=A^{-1}\int_0^A
       \left[1-\Phi\left(\frac{(b_j-z)/t-v_j}{s_j}\right)\right]\,dz.
$$
The mass of winner $j$ and observed latency in $(l,u]$ is the integral of
$F'_j(t)\prod_{k\ne j}(1-F_k(t))$ over $(l-t_0,u-t_0]\cap(0,\infty)$.
A finite deadline at decision time $d$ leaves mass $\prod_j(1-F_j(d))$.
Without a deadline, the corresponding nonfinish mass for the raw
Gaussian clocks is $\prod_j\Phi(-v_j/s_j)$. If the observable is
conditional on a finite response, divide its finite bins by one minus
that mass. Conditioning each clock separately on positive rate would
give a different law. The article and supplement specify Gaussian rates
and the race. They leave the numerical likelihood treatment of the
all-nonpositive case implicit. The package's runner can use the integrated
race masses as finite branches with their winner and time-bin marks.
This preserves the joint binned law and thus categorical hits, misses,
false alarms, and accuracy, given the binning, parameters, and convention.
The package has no native continuous LBA likelihood or sampler ([Strickland et al., 2018, Fig. 1 and Experiment 1 Model Analysis](README.md#strickland-et-al-2018)).

The same readout applies to (i) the most flexible or top model with rates
allowed to differ on nontarget trials across blocks, (ii) PMDC with those
rates held fixed for matched nontarget stimuli and response accumulators,
and (iii) the reduced recovery model with $s_j=1$. The posterior
interventions replace thresholds by control values, equate selected
target-trial ongoing rates to their nontarget rates, or average prospective
thresholds or rates across PM blocks. These are interventions on the
model's inputs. Fits of constrained PMDC were visually similar to the top
model, while the reported information criterion favored the top model
in both experiments. The supplement's recovery checks concern the chosen
generating values, trial counts, and priors. Full-model recovery showed
greater uncertainty for rate variances, and fixing those variances
improved recovery of some mean rates. Allowing non-decision time to vary
weakened the focality threshold contrast and removed the Experiment 1
nonword increase. These comparisons leave serial checking,
within-trial feedback between accumulators, and a separate failure to
retrieve or initiate the intention outside the assessed model ([Strickland et al., 2018, Tables 2 and 7, SI Tables 3–5 and 10, Figs. 2–4, 9, 12, 19, and 23](README.md#strickland-et-al-2018)).

For instance, take rounded estimates for focal targets in Experiment 1,
$A=.34$, $t_0=.13$, and $(B,v,s)$ equal to
$(1.11,2.48,.39)$, $(1.30,.49,1.49)$, and $(1.19,-1.56,1.08)$
for prospective, word, and nonword responses respectively. In the latency
bin $(.5,.8]$ seconds, the joint masses of the three responses are
$.8432294064$, $.0532062707$, and $.0001212809$, and their sum equals the
change in the probability that no clock has finished. These values use one
parameter vector assembled from reported summaries, not the published
posteriors of the participants.

### Reductions between models of memory

A memory model has to specify how experience changes memory, how a cue
elicits evidence, and how that evidence generates a response. For instance,
a color report, a recognition judgment, and the order of several recalls
can depend on the same latent memory state while measuring different aspects
of that state. We ask which transformations preserve the law of those
measurements.

We make two structural claims. First, sums of independently cued trace
contributions admit a sufficient matrix representation when the matching
function factors through finite features and the allowed interventions
commute with the representation. Second, a state translation that commutes
with joint response and state transitions preserves complete records of a
shared adaptive experiment. We first state these claims and then
apply them to the models in the package, identifying for each the
predictions that require additional mechanisms.

### Cue-dependent superposition

Let occurrence $i$ have a key $k_i$, a value $v_i$, and gain $g_i$.
For real vectors and a fixed feature map $\phi$, suppose the response
evidence is

$$
E(q)=\sum_i g_i v_i\langle \phi(k_i),\phi(q)\rangle .
$$

Encode by adding $g_i v_i\phi(k_i)^\top$ to a matrix $B$, initialized
to zero or to a stated prior association matrix. Retrieve by multiplying
$B\phi(q)$. This gives the same evidence for every represented cue by
linearity. Distinct key and cue feature maps also work when their inner
product gives the match.

A potential worry is that any finite table can be represented with one-hot
keys. Such a representation can grow with the number of possible cues.
The useful reduction holds when the matrix dimensions are fixed before
the trial and the same read commutes with incremental encoding. The
matrix can then preserve retrieval while discarding occurrence identities.
Selective removal or metadata readout can require those identities. A
common retention factor $\delta$ commutes with the translation because
it acts by scalar multiplication on both sides. Since the commutation holds
for each encoding step, induction on the number of occurrences extends it to
any study sequence.

### Observable records

A protocol with state $w$ determines its next input from $w$, or declares
the trial complete. A model kernel at input $i$ gives a finite joint law of
the next state $s'$ and action $a$. The protocol uses $a$ to update $w$
and optionally records a value. The trial law is the sum, over paths with
a given record and ending, of the products of their conditional weights.

For a state map $f$, require
$$
(f\times \mathrm{id})_*K_{\mathrm{fine}}(s,i)
=K_{\mathrm{coarse}}(f(s),i)
$$
for every reachable state and offered input. This hypothesis preserves the
joint law of actions and translated successor states. It thus permits
induction through a protocol whose next input depends on a previous action.
In the simplest case the branches of the two kernels correspond one to one
after translation, and the induction gives equal lists of weighted records.
The condition also permits several fine successors to share one translated
successor. Their weights are then summed, and since multiplication
distributes over the sum, the mass of each complete record is unchanged.

The [runner](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction/runs.qvr.md#tasks-and-the-probability-of-a-record) distinguishes protocol completion from reaching the configured
input budget. If the protocol would still offer input, the record is marked
truncated. A recorded stop can be an action from the model, in which case
the choice between output and stopping is part of the transition law. A
single-probe match can leave both the stopping rule and the law of later
responses unidentified.

### MINERVA 2

In the 1984 model, state is one ternary feature vector $t_i$ per studied
occurrence. For a probe $q$, let $U_i$ be the number of coordinates
nonzero in either the probe or the trace. Equations 1–4 give
$a_i=(q^\top t_i/U_i)^3$, intensity $\sum_i a_i$, and content
$\sum_i a_i t_i$. `traces.echo` implements these as a single weighted
sum of values $(1,t_i)$. The probability of a feature surviving study is
the model's $L$. An adapter represents that event by drawing a mask and
passing the surviving features to `masked`. The recognition fixture
enumerates independent feature masks at $L=1/2$, then reuses the same
trace across both probes. The all-zero union has undefined normalization
in the printed formula. The implementation assigns it zero activation ([Hintzman, 1984](README.md#hintzman-1984)).

Arbitrary supports are handled directly. For a fixed trace support $S$,
the cubic numerator equals $\langle q^{\otimes3},t_i^{\otimes3}\rangle$.
Store a separate matrix for each support, with key $t_i^{\otimes3}$ and
value $(1,t_i)$. Read each block with $q^{\otimes3}$, divide by
$|S\cup\operatorname{supp}(q)|^3$, then sum. This gives an exact
algebraic compression of the realized echo, though the number of occupied
support blocks and cubic features can make direct pooling cheaper. A
second-moment matrix alone fails even for full supports. The two sets of
four ternary sign vectors with respectively positive and negative sign
products have identical first and second moments. Their intensities
against $(1,1,1)$ are respectively $8/9$ and $-8/9$.

A threshold yields an old/new or confidence category, and comparing two
intensities yields the preferred alternative given a tie rule. A partial
probe can return content in coordinates absent from the probe, giving a
paired-associate readout. The fixture checks that an independent encoding
event is shared by the two judgments and that a partially specified cue
recalls a feature outside its support. The translation extends to
externally specified trace erasure by coupling its masks. The compressed
echo alone does not identify which occurrence was erased. Iterative
normalization of the echo and the learning-to-criterion simulations
require further design choices.

### Direct working-memory interference

In the direct-route, no-focus restriction of Oberauer and Lin's
Interference Model (IM), let $u_i(x)$ be the response profile of item
$i$, either a von Mises density for the visual model or a one-hot profile
for the categorical model. Let $d_i(\ell)=\exp[-sD(L_i,\ell)]$ at each
cue on a fixed finite grid. At encoding step $i$, multiply the current
binding matrix by $\delta$ and add
$(1+\beta\pi^{i-1})u_i d_i^\top$. After $n$ study events, read the
column at the probed cue and multiply the resulting vector by
$\delta^{o-1}$ at output position $o$. This yields the per-item
coefficient in Equation 9 and the cue-dependent activation in
Equations 2 and 10. The uncued profile and background are separate ([Oberauer and Lin, 2024](README.md#oberauer-and-lin-2024)).

Normalize the resulting activation for the additive-background version
(Equation 5), or set the background contribution to zero and use softmax
with the stated Gumbel scale for the signal-detection version (Equation 6).
With fixed item profiles and cue grid, this preserves the full categorical
response law at every output position. For the visual experiment the grid
indexes the finite response options, and the values on the grid must use
the same response-density convention as the source. A normalized finite
grid is an approximation if the target is a continuous-angle density.

Appendix A equates automatic updating with multiplicative temporal-context
or end-marker cues for the same event count. An intervention that adds
retention events to only one mechanism falls outside that equivalence. The
direct-route restriction sets aside the fitted mixture of direct and
indirect access, the latter defined separately for mediation and scanning
in Appendix B, and the last-in-first-out attentional contribution. Thus
the fixture checks the restricted categorical law and does not reproduce
the authors' best-fit model or its model-selection results ([Oberauer and Lin, 2024](README.md#oberauer-and-lin-2024)).

The slots-and-averaging model provides a different use of the response
interface. Given a probe-color center and $P_m$, the measurement model
mixes the informed von Mises response law with uniform guessing. A finite
protocol can preserve bin probabilities exactly when passed integrals of
each component over the bins. A fitted width specifies the measurement
law for that condition. An allocation rule for slots is a separate
hypothesis, and its square-root prediction for width does not follow
from the mixture alone. This observation-law translation is analytic ([Zhang and Luck, 2008](README.md#zhang-and-luck-2008)).

### Binary attractor associations

For each stored binary pattern $v_i$, translate the key and value to
$2v_i-1$. Encode by an outer product with unit gain followed by
zeroing the diagonal, as in Hopfield's Equation 2. The read is the
postsynaptic field $Bv$ for the current binary state $v$. On an
asynchronous attempt, only the selected site changes, according to
the sign of its field relative to its threshold (Equation 1). The
implementation retains the old bit on a threshold tie. On a fixed
site-attempt schedule and away from ties, this preserves the entire
binary-state trajectory. A distribution over schedules preserves the
induced trajectory distribution if both representations use the same
clock law. The fixture fixes the first attempted site. The physical
clock, clipped synapses, and the asymmetric sequence extension are
outside the check ([Hopfield, 1982](README.md#hopfield-1982)).

### Time-variant fact recall

For the first factual probe in the second session, state is the earlier
encounter history of the probe item. In the scaled-age variant, compute
$t_j=t_{w,j}+h t_b$, where $t_b$ is time between sessions. The base
level is $A=\log\sum_j t_j^{-d}$. The recall law is
$\operatorname{Bernoulli}(\operatorname{logistic}((A-\tau)/s))$,
matching Equations 1, 2, and 5. The caller specifies which of
$h,d,\tau$ varies with the interval. With known parameters, the
translation preserves the conditional response law for each practice
history and corresponding probe. It does not constrain the architecture's
choice among competing chunks or its response times. The fixture uses
effective ages 4 and 6 and checks $5/17$ against the logistic transform
of $\log(1/4+1/6)$. The [fact recall example](src/memory_mechanisms/examples/fact_recall.qvr.md)
uses the public activation and criterion operations ([van der Velde et al., 2026](README.md#van-der-velde-et-al-2026)).

The model comparison suggests caution about mechanistic identification.
Changing the retrieval threshold and changing the rate of memory loss can
fit the same cross-session accuracy pattern. A shared time-dependent
activation and threshold interface reflects that difference in state and
intervention, even when a single binary response does not distinguish
them ([van der Velde et al., 2026](README.md#van-der-velde-et-al-2026)).

### Multirate motor adaptation

The two-state model maps $(x_f,x_s)$ directly to a retained state
vector, with retention $(A_f,A_s)$ and sensitivity $(B_f,B_s)$.
Read $y=x_f+x_s$ before updating. The input is either a perturbation
$p$, giving error $p-y$, or the intervention $do(e=0)$. Then
$x_i'=A_ix_i+B_ie$ for each state. This gives the same point mass on
the entire output trajectory for every disturbance and clamp schedule,
including protocols that switch phase based on the previous response.
The one-state model is the same update at dimension one. Equation 2's
gain-specific model adds sign clipping and does not have the same
linear update ([Smith et al., 2006](README.md#smith-et-al-2006)).

There is a further exact equivalence for $B_f\ne 0$. Let
$r=B_s/B_f$, $z=x_s-rx_f$. Then
$z'=A_sz+r(A_s-A_f)x_f$ and $y=(1+r)x_f+z$.
The fast state still reads the teaching error directly. The translated
state $z$ reads the fast state and has no direct error term. This
gives the cascade realization of the same input-output law. A scalar
compression to $y$ fails even under a zero-error intervention.
States $(-1,1)$ and $(0,0)$ both yield zero, then yield distinct
outputs if $A_s\ne A_f$. The response-contingent fixture begins
with the former pair and stops at the first observed rebound. A second
fixture uses the parallel model's reported Figure 3D coefficients ([Smith et al., 2006](README.md#smith-et-al-2006)).

### Event-based prospective memory

Figure 1 in Blondelle et al. has four cue conditions, crossing target
status with the ongoing color match. Its latent branches are detection
of the color relation, prospective preparation, retrospective target
discrimination, and guessing on either dimension. Let $q$ denote
the intention response probability. On a target trial,
$q=P[M_1+(1-M_1)g]$. On a nontarget trial,
$q=P(1-M_2)g$. The same expression holds for either of the color
detection outcomes. Thus in the branches without an intention response,
the match response has conditional probability
$b=C_1+(1-C_1)c$ on a match trial and $b=(1-C_2)c$ otherwise ([Blondelle et al., 2024](README.md#blondelle-et-al-2024)).

Summing leaves yields $(q,(1-q)b,(1-q)(1-b))$ for the intention,
match, and nonmatch responses. The resulting three branches preserve
the categorical law for all four cue conditions, and the same transition
can be used inside a protocol offering arbitrary sequences of these
conditions. The fitted application imposes $M_1=M_2$ and uses
$c=.50,g=.08$. The reduction concerns Figure 1 and the category
counts. It makes no timing prediction and does not identify a causal
monitoring process from the frequencies alone ([Blondelle et al., 2024](README.md#blondelle-et-al-2024)).

The [prospective memory example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/prospective.qvr.md)
computes $q$ and $b$, supplies its intention response with probability
$q$, and supplies the two ongoing branches as the fallback law with
weights $b$ and $1-b$. The [`replace`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step) operation composes these
transitions. It also admits a different successor state on the
replacement branch or on each fallback branch.

### Bounds on the generalization

The context module implements a reusable unit-vector update. If
$c' = \rho c + \beta u$ for unit vectors $c,u$, solving
$\|c'\|^2=1$ gives
$\rho = -\beta\langle c,u\rangle + \sqrt{1-\beta^2+\beta^2\langle c,u\rangle^2}$.
The fixture checks its geometry. Identifying a published model with
this operation also requires specifying when inputs come from
features, reinstatement, or source changes, and which race, suppression,
and stopping mechanism draws the next response. The package has no
checked full contextual free-recall reduction.

The main open questions are (i) which continuous-time response kernels
can preserve recall order, confidence, latency, and censoring jointly,
(ii) which replay-dependent updates preserve the predictions of
consolidation models, and (iii) which observable or intervention
distinguishes trace loss, context change, and response threshold shifts
when accuracy agrees. The [coverage matrix](README.md) gives the
specific variants that motivate each question.

### Summaries of memory for retrieval

A model of memory that stores every episode can be costly to run inside a parser or a task, since each retrieval compares the cue with the entire store. For some models, a summary of fixed size gives exactly the same predictions. Whether it does depends on what the retrieval reports, because a summary that preserves the probability of a target can lose the information needed to say which item was retrieved.

This document derives such summaries for three models. The first scores the phrases held by a parser by recency and by whether their category matches the cue, and it is used in the [recording examples of Parser Linking](https://github.com/aaronstevenwhite/parser-linking/blob/main/examples/recordings/neural/FACTORIAL.md#retrieval). The second is the echo of MINERVA 2, and the third is a binary attractor network, in which retrieval updates its own cue. The condition for exchanging one model for another in a larger model is given in [Composing cognitive models](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/cognitive_interface/COMPOSITION.md#when-one-model-can-replace-another).

### Cue-dependent superposition

Let a finite store contain occurrences $(x_i,v_i)$, with keys $x_i$ and vectors $v_i$. Suppose that the evidence for a cue $q$ is a sum of the vectors, each weighted by a match that factors through finitely many features,

$$
E(q)=\sum_i \kappa(q,x_i)v_i,\qquad
\kappa(q,x)=\psi(q)^\top\phi(x).
\tag{1}
$$

The maps $\phi$ and $\psi$ may be nonlinear, but their dimension is fixed and does not depend on the number of occurrences. With the matrix $B=\sum_i v_i\phi(x_i)^\top$, distributing the product over the sum gives $E(q)=B\psi(q)$ for every cue. Storing a new occurrence adds one outer product to $B$. Any observation that depends only on the evidence is thus unchanged if the store is replaced by $B$.

The assumption of finitely many features cannot be dropped. Suppose that the vectors are scalars and that an additive summary of dimension $d$ answers every cue by a linear readout. Applied to a store with one occurrence of value one, the summary and the readout factor $\kappa$, so the functions $q\mapsto\kappa(q,x)$ span a space of dimension at most $d$.

A nonlinear step, such as normalization or a criterion, may follow the sum. In a task that adapts to the responses, the summary must also support every intervention that the task allows, such as the removal of an item.

### Recency and category match

Suppose that a parser holds a set of moved phrases and must retrieve one of them when it reaches a selector of category $c$. Let $a_i$ be the number of words since phrase $i$ was introduced and $F_i$ its set of category features. Each phrase has the weight

$$
b_i=(1+a_i)^{-\alpha},\qquad
w_i(c)=b_i\exp(\beta\,\mathbf 1_{c\in F_i})
      =b_i\bigl(1+(e^\beta-1)\mathbf 1_{c\in F_i}\bigr),
\tag{2}
$$

and it is retrieved with probability $w_i(c)/\sum_j w_j(c)$. Phrases that do not match the cue compete as well. The Parser Linking examples take $\alpha=1$ and either $\beta=1$ or $\beta=0$, the second of which leaves recency alone. [`memory_mechanisms.interference.gumbel_probabilities`](src/memory_mechanisms/interference.qvr.md) computes these probabilities from the scores $\log w_i(c)$ at scale one.

The match in (2) has the form of (1) if the number of categories is finite. The features of the cue are a constant and an indicator of its category, and those of a phrase are a constant and an indicator of each category in $F_i$. For a nonempty set of phrases, the sums $W=\sum_i b_i$ and $W_c=\sum_{i:c\in F_i} b_i$ give the denominator $Z_c=W+(e^\beta-1)W_c$. A target $j$ whose age and features are known then has probability $w_j(c)/Z_c$, as before. With the further sums $L=\sum_i b_i\log b_i$ and $L_c=\sum_{i:c\in F_i}b_i\log b_i$, the entropy is

$$
H_c=\log Z_c-
\frac{L+(e^\beta-1)L_c+\beta e^\beta W_c}{Z_c},
\tag{3}
$$

which follows from $H_c=\log Z_c-\sum_i w_i(c)\log w_i(c)/Z_c$.

These sums preserve the surprisal of the target and the entropy for each analysis that the parser holds. They do not say which phrase was retrieved. If the parser needs to know, the summary must keep one weight for each phrase. The surprisal and the entropy are nonlinear in the probabilities, so they are computed for each analysis before any average over analyses is taken.

The summary is exact at the time of one request, but it cannot be carried forward as the phrases age. With $\alpha=1$, a phrase of age $a$ contributes $1/(1+a+d)$ after $d$ more words. For distinct ages these functions of $d$ are linearly independent: multiplying a vanishing combination of them by the common denominator gives a polynomial with infinitely many roots, and evaluating it at $d=-1-a$ shows that the coefficient for age $a$ is zero. No additive summary of fixed dimension with a linear readout thus gives the weights of arbitrary sets of phrases at all later times.

#### Two phrases

Suppose that two phrases are held, that the target was introduced one word ago and the other three words ago, and that $\alpha=\beta=1$. If only the target matches the cue, its probability is

$$
\frac{e/2}{e/2+1/4}=\frac{2e}{2e+1}\approx 0.84464,
\tag{4}
$$

and if both match, it is $2/3$. The two cases have the same number of held phrases, so a measure that counts them does not distinguish the two, though the retrieval model does.

The following module computes both values with `memory_mechanisms` and the `state_measures` package of [Parser Linking](https://github.com/aaronstevenwhite/parser-linking). It reads the request from a small parser state through a view that is limited to the prefix. To run it, save the block as `memory_link.qvr.md` in a package that depends on the two packages, then run `qvr lock` and `qvr test --no-cache .` there.

```qvr
import memory_mechanisms.interference as Memory
import state_measures as Measures

record Request { ages : Real[Fin 2], matches : Real[Fin 2], match_bonus : Real }
record ParserState { pending : Int, request : Request }

define retrieval_request(state : ParserState) : Request !{} =
    return state.request

define choice(request : Request) : Real[Fin 2] !{} =
    Memory.gumbel_probabilities[2](-log(1.0 + request.ages) + request.match_bonus * request.matches, 1.0)

define request_readout(view : Measures.View[Request, Measures.Prefix](Measures.Point)) : Real[Fin 2] !{} =
    Measures.point[Request, Real[Fin 2], Measures.Prefix](choice, view)

define parser_readout(state : ParserState) : Real !{} =
    let view = Measures.At(Measures.AtPrefix(state))
    let probabilities <- Measures.pullback[ParserState, Request, Real[Fin 2], Measures.Prefix, Measures.Point](retrieval_request, request_readout, view)
    return probabilities[0]

define fixture(distractor_match : Real) : Real !{} =
    let state : ParserState = {pending = 2, request = {ages = [1.0, 3.0], matches = [1.0, distractor_match], match_bonus = 1.0}}
    parser_readout(state)

test "recency and category match give the target probability" [numbers=float64] =
    expect fixture(0.0) == 0.8446375965030364 within 1e-14

test "same pending count with a matching distractor changes target probability" [numbers=float64] =
    expect fixture(1.0) == 0.6666666666666666 within 1e-14
```

### The echo of MINERVA 2

In [MINERVA 2](README.md#minerva-2), let $t_i$ be a stored trace with entries in $\{-1,0,1\}$, let $S_i$ be its set of nonzero coordinates, and let $Q$ be that of the cue. The trace has weight $(q^\top t_i)^3/|S_i\cup Q|^3$ and contributes the vector $(1,t_i)$. The first component of the sum over traces is the intensity of the echo, and the rest is its content. The weights can be negative, and the echo can restore a feature that the cue lacks.

Group the traces by their set $S$ of nonzero coordinates, and let

$$
B_S=\sum_{i:S_i=S}(1,t_i)(t_i^{\otimes3})^\top,\qquad
E(q)=\sum_S\frac{B_S\,q^{\otimes3}}{|S\cup Q|^3},
\tag{5}
$$

where a term with $S\cup Q$ empty is zero, as in [`traces.echo`](src/memory_mechanisms/traces.qvr.md). The second equation holds because $(q^\top t_i)^3=(q^{\otimes3})^\top t_i^{\otimes3}$ and the denominator is constant within a group. The number of groups and of cubic features depends on the number of features and not on the number of episodes, but it grows quickly with the former, and for a small store the direct sum may be cheaper.

Storing an episode adds the outer product of its trace to one group. If the two representations use the same random masks at study, they have equal echoes at every later probe, including probes chosen in response to earlier echoes. An episode can also be removed if the vector that was stored is available. Removing an episode by its label requires a separate record of which vector it left.

A parser can use the content of an echo. Suppose that introducing a phrase stores $(e_c,n)$, where $e_c$ encodes its category and $n\in\{-1,1\}$ its number, and that a later probe $(e_c,0)$ reads the number from the sign of the last component. For the traces $(1,0,-1)$ and $(0,1,1)$ and the probe $(1,0,0)$, that component is $-1/8$ in both representations. If the parser takes the sign as its hypothesis about number, with the same rule for ties, then (5) preserves the law of the resulting parse. The encoding and the use of the echo for agreement are hypotheses about language, and the equation does not bear on them.

### Retrieval that updates its cue

In the [binary attractor model](README.md#binary-attractor-associations), the output of each step is part of the next cue. Let the stored patterns $t_i$ have entries in $\{-1,1\}$, and let $J$ be the matrix $\sum_i t_it_i^\top$ with its diagonal set to zero. At a state $y$, pooling the patterns directly gives $\sum_i t_i(t_i^\top y)$, and removing the contribution of each unit to itself gives $Jy$. With the same order of updates, thresholds, and rule for ties, the two computations set each unit to the same value. By induction, the sequences of states are the same.

A common stopping rule and a common distribution over orders of updates thus give the same law of the retrieved pattern and the number of updates. To relate the number of updates to a response time, a model must also state how long an update takes.

### Where each assumption belongs

`memory_mechanisms` provides the stores, the retrieval operations, and the response rules of theories of memory. What a parser stores, when it sends a request, and which phrases are eligible are assumptions about parsing. They belong in an adapter beside the parser, as [Connecting a model](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/cognitive_interface/ADAPTERS.md) describes.

The package tests two of the facts above on small cases. The [MINERVA 2 module](src/memory_mechanisms/traces.qvr.md) checks that two sets of traces with equal first and second moments can have echoes of opposite sign, so moments of lower order than those in (5) are not enough. The [association module](src/memory_mechanisms/association.qvr.md) checks a pattern that is completed by one update.

### Literature survey across nine memory domains

We asked which published models of human memory can be expressed with the operations of `memory_mechanisms`, and which of their predictions are preserved when they are. This document describes how the models were selected and what remains to be assessed. The [coverage table](README.md) gives the result for each model, the [model audit](README.md) gives the derivations, and the [references](README.md) give the primary sources.

Predictions about which item is retrieved, or about the order of responses, are often preserved, provided that the translation carries the history and the clock that the source model uses. Predictions that depend on how evidence accumulates, on how representations are learned and reconstructed, or on when a participant decides to check for a cue usually need mechanisms that the package does not provide.

### Search

This is a scoping survey with inclusion criteria at the level of models. We
ran 86 queries on 16 December 2026, which returned 770 ranked results and 599
distinct URLs. These counts concern results and URLs, not studies, since one
study can appear as a PDF, an abstract, a repository record, and a publisher's
page.

A first pass searched for (i) known models and their lineages, (ii) task and
mechanism terms, to find more recent primary work, and (iii) formal reviews,
empirical contrasts, and primary sources across domains. A second pass
searched each domain by full titles, names of variants, authors' publication
lists, repositories, and supplementary materials, and it followed the
citations of work on retrieved context, semantic search, serial order, and
event memory to resolve particular contrasts. We did not export results from
subscription databases or follow every forward citation.

### Inclusion

A primary paper entered the audit if it specifies a mechanism and a way to
measure it, or if it isolates an identifiable part of such a mechanism. A
paper with only verbal commitments or task contrasts could contribute an
empirical constraint. Reviews served to find primary papers. Applications
without a formal claim about memory, duplicate versions of a paper, retrieval
systems from engineering, and papers on related language tasks without a
separate memory mechanism were excluded. Among the remaining papers we gave
priority to landmarks with distinct assumptions about state or control, and
to recent work that changed a mechanism or an observable. Each assessed paper
was read in full, including the appendices and supporting information on
which the assessment relies.

### Counts

Screening identified 68 candidate papers across nine domains. We read 34 in
full: 6 have a reduction implemented and tested in QVR, 24 have an analytic
translation of a law or of a component, 1 has an operative mechanism without
a reduction, and 3 give empirical constraints. Of the remaining 34, we
obtained the full text of 13 without assessing it, and 21 were identified
from citations or indexes without being obtained. Some of the latter describe
a research program or a task, not a single model.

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

### Assessed mechanisms and open comparisons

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

### Versions and supplements

The assessments use the published version of each article with its appendices. Three cases need a qualification. For CMR2, the audit uses the parameters as corrected in the published erratum ([Lohnas et al., 2015](README.md#lohnas-et-al-2015)). For Delay Theory, it uses the article and its appendix but not the separate supplement, which reports subsidiary results ([Heathcote et al., 2015](README.md#heathcote-et-al-2015)). For TCM-DR, it notes a discrepancy in the printed threshold for convergence ([Paron et al., 2025](README.md#paron-et-al-2025)).

### Disagreements among models

Some models that appear to disagree explain different measurements. Providing part of a list can reduce recall of the rest if the provided words bias the search toward their own clusters. That explanation concerns a different manipulation from cuing a position in serial recall, so the two cannot be compared directly.

In other cases one measurement fits several mechanisms. A random walk over a full semantic network can reproduce the reported statistics of clusters in fluency tasks under some representations of the network, but the same statistics are also compatible with a strategic search. Joint measurements can separate such accounts. A race between accumulators, for instance, predicts a relation between latency and response that a mixture of categorical responses does not.

The package does not represent semantic change through replay, decisions about when to check a clock, or the acquisition of new production rules.

### Checking the package

### Running the tests

With Quivers 0.91 installed, run these commands from the package directory. They test the modules and the [example of recall across sessions](src/memory_mechanisms/examples/fact_recall.qvr.md).

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

The [examples in experimental tasks](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/README.md), which also use `interaction`, are in the workspace, and their README gives the commands that run them.

### What the tests show

Expected values are calculated from the published equations, independently of the package, and they are small enough to check by hand. Probabilities of paths, the motor model, and the prospective-memory task are compared as exact rational numbers. Outer products and matrix products are computed in floating point, so the tests of association and interference allow an error of $10^{-14}$.

A test covers the parameters and inputs that it states. None of the tests fits a model to the responses of participants. The [coverage table](README.md) marks which reductions have a test in QVR and which are derived only on paper.

### Values worked in the model audit

The [model audit](README.md) also gives numerical values for several derivations that the package does not test, so that a reader can check them against an implementation of their own.

- For the rehearsal buffer of Atkinson and Shiffrin, the lag-one accuracy in Experiment 1 at the published parameters.
- For the COIN model, the first commands of two channel trials and their common limit.
- For Prospective Memory Decision Control, the joint probabilities of the three responses in one latency bin at one parameter vector.
- For REM and SIMPLE, the recognition odds of Fig. 1 and the recall summaries of Table A1, calculated from the published parameters.

### API reference

[`API.md`](README.md) is generated from the source by this command, run from the package directory.

```sh
qvr doc memory_mechanisms.association memory_mechanisms.choice memory_mechanisms.context memory_mechanisms.traces memory_mechanisms.motor memory_mechanisms.interference
```

## Examples

- [Recall across sessions](src/memory_mechanisms/examples/fact_recall.qvr.md) Combine base-level activation with a noisy threshold to predict recall of a fact when time between sessions is rescaled.

## Checks

Run `qvr ci source --member memory_mechanisms` at the workspace root to stage dependencies and check this package. With a lockfile in this package, `qvr test --no-cache src` runs the literate checks.

## Versions

The manifest identifies version 0.1.0. See the [changelog](CHANGELOG.md) for changes and migration notes.

## License

[Package license](LICENSE).
