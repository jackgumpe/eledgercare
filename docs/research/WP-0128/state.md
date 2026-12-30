# Does a liquid state help read a static line?

**Start with a line reader and an ordinary discrete gate.** Test measured spacing only where a recognizer actually samples a line unevenly. A small selective state-space model (SSM) can already account for the distance between samples, with an exact solution for a held input. A nonlinear liquid cell has to earn the extra serial work by recognizing text that this simpler rule misses.

The [original register](../WP-0113/findings.md) lost three pages to strict parsing. The field-only diagnostic found all 444 order occurrences, with no word edits, even on those outputs. The [four placement challenges](../WP-0126/findings.md) implicated a repeated block opener after a box comma. Neither finding diagnoses deficient character memory. A separate detector, reading-order stage and line recognizer could remove the need to generate box punctuation as text. That would be a **new trained model**. Line recognition alone cannot recover a missed box, assign a line to a cell or guarantee the correct order of duplicates. Retain the released checkpoint path as an end-to-end comparator.

## Evidence that changes the choice

| Primary work | What was tested and what transfers |
| --- | --- |
| [Hasani et al., Liquid Time-constant Networks, Algorithm 1 and Table 3](https://arxiv.org/pdf/2006.04439) | A state-dependent decay and a numerical update on sequences including occupancy, gestures and sequential MNIST. On the latter the reported mean accuracy was 97.57% for the liquid time-constant network (LTC) and 98.41% for long short-term memory (LSTM). Classifying one digit leaves alignment and transcription untested. |
| [Hasani et al., Closed-form continuous-time neural networks, equations 1–4 and Table 4](https://www.nature.com/articles/s42256-022-00556-7) · [open paper](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf) | Their approximate scalar derivation motivates a solver-free closed-form continuous-time (CfC) cell. Tests include irregular event sequences derived from MNIST, activity recognition and vehicle steering. The solver comparison does not predict a win over an optimized discrete OCR reader. |
| [Shi, Bai and Yao, CRNN, §2](https://arxiv.org/pdf/1507.05717) · [Du et al., SVTRv2](https://arxiv.org/pdf/2411.15858) | Scene text can be read with convolutional columns, bidirectional LSTMs and connectionist temporal classification (CTC). SVTRv2 tackles scale and alignment through resizing and feature rearrangement. Include a strong visual CTC baseline so improvements in alignment are visible. |
| [Agbeti-Messan et al., historical newspaper OCR, §§3–5, Table 4](https://arxiv.org/pdf/2604.00725) | On Antiqua printed lines on an A100, Mamba-CTC reported 2.18% character error rate (CER), 7.74 ms/image and 543 MB inference memory. VAN, their attention and LSTM comparator with CTC, reported 1.85%, 6.19 ms and 1,379 MB. Autoregressive Mamba reached 1.83% at 53.3 ms. Different model sizes and heads confound attribution to the recurrent cell. |
| [Agbeti-Messan et al., scaling from lines to paragraphs, §§5–7](https://arxiv.org/pdf/2606.23524) | In this follow-up, autoregressive Mamba and DAN both stayed below 1% CER on clean synthetic paragraphs. Their reported IAM handwriting paragraph scores differed sharply, 10.02% versus 3.51%. This comparison includes published baselines. Treat the second study as related evidence, with different domains and data regimes. |

These papers do not establish a liquid advantage for full-page printed OCR. The two newspaper studies are cited as preprints. Their closest line-level comparison favors testing CTC and measuring speed separately from memory.

## What the independent variable means

Limit the experiment to one cropped, monotone Latin text line. For each predicted baseline let $s$ denote arclength in source pixels and $H(s)>0$ the estimated line height in the same pixels. Split the crop into $T$ consecutive strips with edges $s_0<\dots<s_T$. For strip $i=1,\dots,T$ define

$$
\Delta_i=\int_{s_{i-1}}^{s_i} \frac{ds}{H(s)} .
$$

This is travel in local line heights. It has no wall-clock meaning. Rectification must carry the inverse map back to source edges. Doubling both lengths under a uniform resize cancels in the ratio. Reset states to zero at each line, mask padding entirely and scan the same supports in reverse for right context. Reject invalid or folded support maps and count affected lines as missing. A new line across a gutter is a reset, even if its first glyph is near the previous line's final glyph.

Use the same visual encoder, support map and head throughout. Let $x_i\in\mathbb R^D$ contain strip features and the observed width and background indicators. A fixed indicator $b_i$ is zero for an empty strip and one otherwise. For a controlled white-background fixture, classify a strip as empty if all pixels before resizing are at least 0.95 on a black-to-white scale of 0 to 1. Faint ink and noise break this test. Evaluate that failure explicitly. Keep all $T$ output positions, even empty ones. Feed the local features and both directional outputs to a shared-form linear CTC classifier. Blank image support can carry a printed space. It never forces the CTC blank symbol.

**Prior art and proposed distinction.** [Tallec and Ollivier](https://arxiv.org/pdf/1804.11188) connect learned gates to time warping. [Liquid-S4](https://arxiv.org/pdf/2209.12951) already links linear liquid dynamics and structured SSMs on long sequences. [Schöne et al., STREAM, §3.2](https://arxiv.org/pdf/2411.12603) explicitly use spatial coordinate differences for SSM steps on sparse geometric inputs, including point clouds and events. The proposal here tests a specific OCR hypothesis. Hold the physical blank span fixed while changing the number of visual samples, preserve every alignment position, and separate any benefit of measured width from any benefit of state-dependent conductance. No priority claim follows.

## Which cell has to do more work?

A discrete gated recurrent unit (GRU) provides a reference. With preceding state $h\in\mathbb R^D$, write gate $z$, reset gate $r$, concatenation $[\,]$, elementwise product $\odot$ and logistic function $\sigma$, one convention is

$$
(z,r)=\sigma(W[x_i,h]+c),\quad
v=\tanh(V[x_i,r\odot h]+d),\qquad h^+=(1-z)\odot h+z\odot v .
$$

The learned affine maps produce $2D$ and $D$ values respectively. The [original gated unit](https://aclanthology.org/D14-1179/) was used in machine translation. A GRU can use width in $x_i$ without an ODE. Its state and the hidden plus cell states of a bidirectional LSTM are useful discrete controls.

For a **restricted spatial LTC variant**, consider one coordinate of a $D$-vector. Within a strip let $\tau$ measure travel, $0\le\tau\le\Delta_i$. Choose a bounded target $A_i=\tanh(v_A^\top x_i+c_A)$, leak $\lambda>0$ and maximum conductance $Q>0$ in inverse line heights. Here $v_A,w\in\mathbb R^D$ and $c_A,\beta,u$ are scalars per coordinate. Use

$$
q_i(y)=b_i Q\,\sigma(w^\top x_i+\beta+u y),\qquad
\frac{dh}{d\tau}=-\lambda h+q_i(y)(A_i-h).
$$

The LTC form is leak plus a nonlinear drive toward a reversal level. The strip-dependent target, blank rule and scalar feedback restriction are design choices here. Features mix channels between layers. Inside the strip compare two parameter-matched choices.

**S, input only.** Put $y=A_i$. With $q=q_i(A_i)$, $a=\lambda+q$, $m=qA_i/a$, the derivative of $h-m$ is $-a(h-m)$. Over distance $\delta$ this gives

$$
F_{\delta,q}(h)=m+(h-m)e^{-a\delta}=(1-z)h+zm,
\qquad z=1-e^{-a\delta}.
$$

Use $\delta=\Delta_i$. At positive distance $z=\sigma(\log(\exp(a\delta)-1))$. On a uniformly rectified grid, distance supplies only a constant scale. This is an input-controlled discrete gate with a constrained target. Even on an irregular grid a discrete gate evaluating the same expression is identical. When strip evidence is held fixed, $F_{d_2,q}\circ F_{d_1,q}=F_{d_1+d_2,q}$ by multiplication of exponentials. The hidden endpoint is unchanged. Resampling may change the CNN features, CTC alignments and transcript.

**L, feedback.** Put $y=h(\tau)$. Freezing $q$ at the start of each of $K$ equal substeps and applying $F_{\Delta_i/K,q}$ gives an explicit exponential integrator. It is exact for the frozen problem. For smooth bounded feedback the change of $q$ during a substep is $O(\delta)$, so the integrated local error is $O(\delta^2)$ and on a fixed length the global error is $O(\delta)$ under the stability condition below. With one step this is another discrete gate. Multiple steps test whether resolving feedback helps. On blank strips $q=0$ and both S and L reduce exactly to $h^+=e^{-\lambda\Delta_i}h$.

For comparison the [published fused LTC step](https://arxiv.org/pdf/2006.04439#page=2) with held $q$ uses $(h+\delta qA_i)/(1+\delta a)$, also a convex mixture. It lacks the exact split property. For $h=1$, $a=1$, $A_i=0$ and $\delta=3$, explicit Euler gives $-2$, the fused step gives $0.25$ and the exact value is $e^{-3}\approx0.0498$. Numerical boundedness leaves a large possible transcription-relevant discrepancy.

**CfC.** Adapting the [published gated model, equation 4](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf#page=4) to strip width gives $p=\sigma(-f(h,x_i)\Delta_i)$ and $h^+=p\odot g(h,x_i)+(1-p)\odot k(h,x_i)$ for learned vector heads $f,g,k$. This uses one sequential step. Bounded heads bound the output, but no exact flow is guaranteed. With $g(h)=h$, $k=0$, $f=1$ and $h=1$, a zero step returns $1/2$. Two unit steps give $0.0723$ against $0.1192$ for one double step. An explicit padding bypass is essential. Compare it as a learned gated reader, never as the exact solution of L.

## Stability and a cost of forgetting

For $|h(0)|,|A_i|\le1$, the continuous field points inward at $h=\pm1$. Each frozen update also preserves $[-1,1]$ because $|m|\le1$ and $z\in[0,1]$. This bounds a single state. For two trajectories with the same features, let $J=Q|u|/4$, a Lipschitz bound for $q$ since $\sigma'\le1/4$. For difference $e=h_1-h_2$,

$$
e'=-(\lambda+q(h_1))e+(q(h_1)-q(h_2))(A_i-h_2).
$$

Thus the upper right derivative of $|e|$ is at most $-(\lambda-2J)|e|$. If $2J<\lambda$, separation decays exponentially. With both gates frozen at their respective starting states the forcing term is instead bounded by $2J|e(0)|$. Integrating against $e^{-\lambda\tau}$ bounds the substep multiplier by

$$
e^{-\lambda\delta}+\frac{2J}{\lambda}(1-e^{-\lambda\delta})<1\quad(\delta>0).
$$

These are per-layer, fixed-input bounds. A classifier, a different feature sequence or unconstrained learned weights need separate checks. A counterexample uses $\lambda=1$, $A_i=1$, $q(h)=2\sigma(16(h-1/2))$. At $h=1/2$ the state is stationary, yet the field's slope there is $-2+8/2=2$. Nearby states initially separate despite bounded outputs.

Use $\lambda=0.25$, $Q=2$ and $|u|\le0.2$ as illustrative choices, giving $2J\le0.2$. In [the scalar check](state128.py), $h(0)=-0.8$, $A_i=0.9$, $u=0.2$, $b_i=1$, $w^\top x_i+\beta=0$ and $\Delta_i=1$. One frozen step gives 0.23985. Four give 0.26878 versus approximately 0.27677 from refined fourth-order Runge–Kutta. Test the solver at fixed coefficients before allowing any training to absorb the discrepancy.

The blank half-life is $\ln(2)/\lambda=2.773$ line heights. Starting at 1, blank distances 1 and 4 yield 0.7788 and 0.3679. A toy threshold of 0.5 separates them. A reader given identical blank samples with no width information must give the same answer for both. A gate with width already resolves the example. Overestimating height twofold turns the long gap into distance 2 and changes the answer to 0.6065. Strong contraction can erase useful context across a wide field. The model should not carry order identity across lines.

These arguments use real arithmetic. Compute the write fraction via `-expm1(-a*delta)` and accumulate in FP32. A multiplier $\exp(-0.001)$ rounds to 1 in BF16, so 1,000 such rounded multipliers retain 1 instead of $e^{-1}$. This is a constructed precision risk. A particular fused kernel needs its own check.

## Context, alignment and the 16 GB question

In a selective diagonal SSM a channel can carry a vector of $N$ states,

$$
v_i=\bar A_i\odot v_{i-1}+\bar B_i x_{i,c},\qquad o_i=C_i^\top v_i .
$$

Here $x_{i,c}$ is one scalar channel and the three $N$-vectors are available from the inputs before scanning the layer. S is a scalar affine transition with offset $zm$, representable with a constant input channel and a learned input-dependent offset. [Gu and Dao, Mamba, §3 and Theorem 1](https://arxiv.org/pdf/2312.00752) give the related selection and gate connection on sequence tasks including language, audio and genomics. [Feng et al.](https://arxiv.org/pdf/2410.01201) obtain parallel scans by removing hidden-state dependencies from GRU and LSTM gates. S is a small special construction. A full Mamba block adds projections, causal convolution and mixing.

For successive scalar maps $(a,b)$ and $(c,d)$ representing multiplier and offset, composition gives $(ca,cb+d)$. Function composition is associative. All prefixes admit a work-efficient tree scan with linear work and logarithmic depth. This applies to S and diagonal input-conditioned SSMs. For L, CfC and ordinary GRU the next coefficients depend on the preceding state, preventing that fixed-size affine scan in general. Directional scans can run concurrently. An autoregressive text generator still needs the previous emitted token regardless of its recurrent kernel.

**Alignment floor.** [CTC](https://www.cs.toronto.edu/~graves/icml_2006.pdf) collapses adjacent equal path symbols before deleting blanks. For target string $y$, the minimum frame count is

$$
T_{\min}(y)=|y|+\sum_{i=2}^{|y|}\mathbf 1[y_i=y_{i-1}].
$$

Each adjacent equal pair needs a separating blank, and inserting exactly those blanks constructs a valid path. Counting [WP-0113 truth](../WP-0113/truth.json) by printed line, spaces included and no line terminators, gives 1,116 lines, 49,306 characters and 444 adjacent equal pairs on 391 lines. These pairs are unrelated to the 444 order occurrences. The longest line has 63 characters. At $T=64$ exactly one line is impossible, page 5 line 42. “Order 344 included a box of yellow bottles for the local shop.” has 62 characters plus three separators for `44`, `ll` and `tt`. Increasing $T$ to 65 resolves feasibility alone. Never prune positions based on ink before auditing this bound.

**Illustrative inference budget.** Consider $B=16$ RGB crops at $48\times1024$, width stride 4, $T=256$, context width $D=256$ per direction, $R=2$ directions and $M=4$ layers. A dense register page has 46 lines and needs three such batches. Use 95 printable ASCII labels plus blank, $V=96$, for the synthetic evidence only. Assume no extra horizontal padding or stride losses. Let a comparison SSM have internal width $C=512$ and $N=16$ states per channel. The alternatives below have different lifetimes. One MiB is $2^{20}$ bytes.

| Allocation | Bytes | MiB |
| --- | ---: | ---: |
| All hypothetical model weights, 100 million BF16 parameters | $2(10^8)$ | 190.735 |
| BF16 crops, two projected buffers, both directional outputs and FP32 logits | $2B(3\cdot48\cdot1024+TD(2+R))+4BTV$ | 14 |
| One BF16 full-size 64-channel reader feature map | $2B\cdot48\cdot1024\cdot64$ | 96 |
| FP32 recurrent carry across all layers, one state per unit | $4BRMD$ | 0.125 |
| FP32 SSM carry plus three retained convolution inputs | $4BRMC(N+3)$ | 4.75 |
| FP32 scan multiplier and offset, one layer, S or expanded SSM | $8BTRD$ or $8BTRCN$ | 16 or 512 |
| BF16 attention score array, eight heads, one encoder layer | $2B\cdot8T^2$ | 16 |

LSTM doubles the one-state carry. A complete bidirectional pass also buffers line features. Small streaming state does not imply constant total storage. The expanded SSM array is avoidable with a fused scan, just as [FlashAttention](https://arxiv.org/pdf/2205.14135) avoids storing the entire attention matrix. Static line attention needs no persistent autoregressive key/value cache.

For a deliberately conservative overlap of the listed SSM quantities, the subtotal is $190.735+14+96+4.75+512=817.485$ MiB. A nominal $16\times10^9$ bytes is 15,258.79 MiB. Under this overlap assumption everything **unpriced** must fit the remaining 14,441.30 MiB. This arithmetic does not establish fit. Measure full-page detection and rectification, additional feature maps, workspaces, both allocated and reserved peaks, device context, other occupants and worst-width batches. Release stage buffers between detection and reading. Recount for a multilingual head or larger detector. At this scale recurrent carry alone offers little reason to choose liquid dynamics.

A strip costs $O(D^2)$ to project dense inputs for a gate. Here feedback during each substep is diagonal, adding $O(KD)$ per strip. An SSM scan adds $O(CN)$ per strip plus its own projections. With parallel directions and a barrier per layer, GRU or CfC has $MT=1,024$ dependent update stages. L with $K=4$ has 4,096. An ideal affine up/down scan needs at most $2M\lceil\log_2 T\rceil=64$ combine stages here. These counts exclude projections and the visual network. Latency also depends on width, batching, memory traffic and kernel overhead. A fused GRU can beat a short scan.

**Training is a separate cost.** For the same hypothetical 100 million trainable parameters, BF16 weights and gradients, FP32 master weights and two FP32 Adam moments total 16 bytes each, about 1,526 MiB. Saving only FP32 state after each L substep costs $4BRTMDK=128$ MiB. Retaining every expanded SSM state takes $4BRTMCN=1,024$ MiB before any recomputation. Gates, image activations, CTC loss tables, backward workspaces and optimizer temporaries are extra. No assumption of available labels, trainable checkpoint compatibility, training throughput or single-card training feasibility follows.

## The smallest experiment worth doing

First inspect actual strip widths. If every line is sampled at constant intervals in normalized coordinates, stop the spatial dynamics claim there. If widths genuinely vary, freeze a single detector, rectifier, visual encoder, vocabulary, greedy CTC collapse and split by document family. Do not train on the register. The following is a proposed comparison, conditional on separate authorization, permitted labels and a viable visual baseline.

1. **Isolate spacing with two readers.** On the same source lines draw two rectifications, one uniform and one redistributing strip edges across the line while preserving endpoints, monotonicity and frame count. For a reproducible irregular control use normalized edges $j/T+0.5\sin(2\pi j/T)/(2\pi)$ for $j=0,\dots,T$, which have relative slope from 0.5 to 1.5. This control varies density independently of ink. Feed identical observed features, including actual widths, to both readers within each view. Compare S using the line's mean width in its transition against S using $\Delta_i$. Keep $b_i$, input projections, parameter count and training budget matched. Sweep the geometric width only at inference as a paired sensitivity check, including shuffling widths within a line. Any advantage here concerns the explicit width dependence. Neither arm solves a nonlinear ODE.
2. **Test what only the extra feedback buys.** On the same irregular samples compare S with L at $K=1$, replacing $uA_i$ by $uh$ only. Then compare $K=1$ with $K=4$ both at fixed weights and after matched training. The first contrast tests state dependence, the second tests numerical resolution. Include a width-aware BiGRU, gated CfC, a bidirectional selective SSM and a strong visual CTC reader as competitive controls before selection. Report actual parameters and measured latency for each. Match tuning budgets, data order and seeds. A larger model or different kernel cannot identify the cause of an accuracy change.
3. **Score the same labels each time.** With reference line crops first, use sum of character edit distances divided by total reference characters, separately by sampling scheme, plus exactly transcribed lines over all lines. Compare paired per-document changes over independently held-out families and multiple seeds. Keep each source and all its resamplings together. Report a family-clustered uncertainty interval and seed spread. An absent line counts as deletion of its whole string, extra output counts as insertions. Reject incomplete runs. The register is one descriptive stress test. It cannot supply independent families.
4. **Decide before scaling.** Test the contrasts in the order given. Require a lower irregular-view CER than the simpler arm for each of three matched seeds, a 95% paired family bootstrap interval for the seed-mean CER difference wholly below zero, and no increase in aggregate uniform-view CER. Resample families with replacement, carrying both predictions and all seeds together and recomputing the corpus ratios. Use this as an exploratory screen, with an untouched confirmation set for any selected design. Otherwise retain the simpler arm. Without enough independent families, leave the comparison unresolved. For deployment research, repeat with predicted boxes and reading order. Compare all 192 register pages, 444 page-owned orders and 30 repeated occurrences with the unchanged checkpoint, charging failed pages in full. Check geometry separately. Require no lost page or repeat, measured peak within available memory and an end-to-end advantage in strict recovery or matched-quality time on the same card. Report warm and cold wall time, throughput and tail latency with all preprocessing and rejected attempts visible.

**Strongest reason to reject L.** If width explains a gain, S already handles it with exact interval composition. If only $K=1$ helps, a discrete feedback gate suffices. Without a reproducible additional benefit from resolving nonlinear feedback, paying for substeps has no OCR justification. The decisive missing observation is a matched recognition improvement at equal visual evidence and geometry after the one-step control has failed.

### Reproduction and scope

Use the frozen [assignment](../../coordination/WP-0128/assignment.md) and register at `a2541c6052074c649d51a3cf9d0286cc1013af78`. Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0128/state128.py` with CPython 3.12 from the repository root. The script checks the truth digest, counts CTC frames, exercises synthetic scalar dynamics and calculates byte counts. No training or inference has been performed for this proposal.
