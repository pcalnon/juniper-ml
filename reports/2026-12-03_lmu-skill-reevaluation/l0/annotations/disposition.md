# The annotated paper: every stroke, its reading and its disposition

Generated 2026-12-03T20:17:38Z by `util/ad-hoc/2026-12-03_lmu_reeval_l0p_ledger.py` from `annotations.json` (sha256 `60732ce618d3963b473c2399e895e8231ba034dfae04ace1fb5fcedc23007665`, written by `util/ad-hoc/2026-12-03_lmu_reeval_l0p_annotations.py`) and the readings recorded in the generating script. The annotated copy is `papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper_annotated.pdf` (sha256 `523dd0a0bb95b25f492aeac5f5accef7931aa60d9c057bdd01ab9645fb6cfa62`). Pre-registration v1.0, sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`.

## How the strokes were found and read

- **Located**: every `/Ink` annotation's `/InkList` points read with pypdf (141 strokes, all with appearance streams; no text and no author key), their bounding boxes in PDF points (origin at the page's bottom-left), grouped per page when their ink boxes come within 7 pt (28 groups).
- **Rendered**: each annotated page by poppler's `pdftoppm` in grayscale; per group a crop with a 24-pt context margin at 120 dpi (`<group>.png`), and per page an overview at 72 dpi with every group boxed and numbered (`pageNN_overview.png`); every PNG is under 400 KB. Colour crops at 170 dpi, used for reading, stay in scratch (`tmp/reeval/l0p/crops_color/`).
- **Read**: by viewing every group's colour crop. **No stroke is handwriting**: by shape, 123 strokes are horizontal highlighter swipes (at least three times as wide as tall, zig-zagging over the lines they mark), 15 are taps (two points, a 10 by 10 pt segment), and 3 are other marks (a scribble over a citation and two short marks in a margin and between columns, seen in the crops); no stroke is taller than 31.7 pt. A reading is therefore the printed text a group highlights, quoted as printed. Nothing was illegible.
- **Cross-checked**: the printed words each stroke passes over (poppler's `pdftotext -bbox`; a word whose box centre lies within 6 pt of the stroke's polyline) agree with every reading; where the extracted text adds a boundary word the swipe only touched, the row says so.
- **Colour**: five colours, used by topic: orange on pages 1 to 3 (the layer's equations and definitions, and citation [38]), blue on interpretive passages (n against d, kernels and encoders, Mackey-Glass, scalability, spiking precision), green on what the paper leaves optional (training the memory, variants, several memories), yellow on the three experiment headings, red on section 4 and reference [38]. No inference here rests on the colours. Strokes dated D:20261201201040-06'00' to D:20261201205702-06'00' (the `/M` key).

| Page | Strokes | Groups |
| --- | --- | --- |
| 1 | 3 | 3 |
| 2 | 17 | 4 |
| 3 | 65 | 9 |
| 4 | 2 | 2 |
| 5 | 7 | 2 |
| 6 | 18 | 4 |
| 7 | 13 | 2 |
| 8 | 14 | 1 |
| 10 | 2 | 1 |
| all | 141 | 28 |

All 141 strokes lie in exactly one group, and all 28 groups are dispositioned: 24 to ledger rows, 4 out of scope (taps with no content). Page 9 (references) carries no annotation.

## The groups

| Group | Page, where | Box (pt) [x0, y0, x1, y1] | Strokes (shapes) | Colour | Reading | Disposition | Crop |
| --- | --- | --- | --- | --- | --- | --- | --- |
| p01-g01 | 1, above the title | [113.2, 746.8, 123.2, 756.8] | 1 (1 tap) | orange | (none) | out of scope: a stylus tap (two points, a 10 by 10 pt segment) over no printed text: no content to read | `p01-g01.png` |
| p01-g02 | 1, left margin, beside the affiliations | [74.0, 542.5, 84.0, 552.5] | 1 (1 tap) | orange | (none) | out of scope: a stylus tap (two points, a 10 by 10 pt segment) over no printed text: no content to read | `p01-g02.png` |
| p01-g03 | 1, left margin, beside the abstract | [39.7, 339.7, 49.7, 349.7] | 1 (1 tap) | orange | (none) | out of scope: a stylus tap (two points, a 10 by 10 pt segment) over no printed text: no content to read | `p01-g03.png` |
| p02-g01 | 2, section 1, the Delay Network sentence | [182.4, 640.1, 205.4, 644.8] | 2 (2 swipe) | orange | highlights the citation '[38]' in 'the Delay Network [38] embraces these mechanisms to approximate an ideal delay line' | ledger P1, P2, P6: [38] (Voelker and Eliasmith 2018) is the delay network the memory comes from: equations (1) and (2) derive from it and P6's bound is cited to it | `p02-g01.png` |
| p02-g02 | 2, section 1, the time-cells sentence | [349.2, 616.0, 384.6, 629.5] | 2 (1 other, 1 swipe) | orange | scribbles over the citation '[13, 38]' in 'This model reproduces properties of "time cells" ... cortex [13, 38]' (the extracted text adds 'model' and 'and', touched by the scribble's ends) | ledger P1, P2, P6: the citation, as p02-g01; the time-cells claim itself is neuroscience, out of scope | `p02-g02.png` |
| p02-g03 | 2, section 1, the applies-the-memory-model sentence | [284.8, 587.2, 303.8, 597.8] | 5 (1 swipe, 4 tap) | orange | highlights '[38]' in 'This paper applies the memory model from [38] to the domain of deep learning', with four taps around it | ledger P1, P2, P6: the citation, as p02-g01 | `p02-g03.png` |
| p02-g04 | 2, section 1, last paragraph | [85.3, 521.6, 515.8, 555.1] | 8 (7 swipe, 1 tap) | orange | highlights 'We compare the efficiency and accuracy of this approach to state-of-the-art results on a number of benchmarks designed to stress-test the ability of recurrent architectures to learn temporal relationships spanning long intervals of time.' (the extracted text adds 'enables' from the line above, touched by the swipe's start) | ledger P12: the paper's benchmarks are long-interval memory tasks, each with its own d and theta (sections 3.1 to 3.3) | `p02-g04.png` |
| p03-g01 | 3, top-left margin | [50.8, 728.0, 60.8, 738.0] | 1 (1 tap) | orange | (none) | out of scope: a stylus tap (two points, a 10 by 10 pt segment) over no printed text: no content to read | `p03-g01.png` |
| p03-g02 | 3, section 2, Layer Design | [358.5, 579.2, 513.4, 581.7] | 1 (1 swipe) | orange | highlights 'the state is a function of the input,' | ledger P7 | `p03-g02.png` |
| p03-g03 | 3, section 2, Layer Design | [321.0, 565.9, 473.1, 569.9] | 1 (1 swipe) | orange | highlights 'previous state, and current memory:' | ledger P7 | `p03-g03.png` |
| p03-g04 | 3, section 2, equation (6) | [322.6, 545.1, 504.6, 549.7] | 3 (3 swipe) | orange | highlights equation (6), 'h_t = f(W_x x_t + W_h h_{t-1} + W_m m_t) (6)' | ledger P7 | `p03-g04.png` |
| p03-g05 | 3, section 2, after equation (6) | [319.8, 526.8, 504.7, 531.2] | 2 (2 swipe) | orange | highlights 'where f is some chosen nonlinearity' | ledger P7 | `p03-g05.png` |
| p03-g06 | 3, section 2, Figure 2's caption and the right column beside it | [102.1, 443.2, 521.4, 517.9] | 32 (1 other, 30 swipe, 1 tap) | blue, orange | orange over Figure 2's caption, 'Time-unrolled LMU layer. An n-dimensional state-vector (h_t) is dynamically coupled with a d-dimensional memory vector (m_t). The memory represents a sliding window of u_t, projected onto the first d Legendre polynomials.', and over '(e.g., tanh) and W_x, W_h, W_m are learned kernels.'; blue over 'Note this decouples the size of the layer's hidden state (n) from the size of the layer's memory (d), and requires holding n + d variables in memory between time-steps.' | ledger P7, P3, P13: the caption and the kernels: P7; the memory as a projection onto the first d shifted Legendre polynomials: P3; n against d: P13 | `p03-g06.png` |
| p03-g07 | 3, section 2, equation (7) | [317.6, 425.2, 496.5, 440.7] | 3 (3 swipe) | orange | highlights equation (7), 'u_t = e_x^T x_t + e_h^T h_{t-1} + e_m^T m_{t-1} (7)' | ledger P8 | `p03-g07.png` |
| p03-g08 | 3, section 2, after equation (7) | [94.9, 373.3, 522.4, 416.9] | 16 (14 swipe, 2 tap) | blue, green, orange | orange over 'where e_x, e_h, e_m are learned encoding vectors.'; blue over 'Intuitively, the kernels (W) learn to compute nonlinear functions across the memory, while the encoders (e) learn to project the relevant information into the memory.'; green over 'The parameters of the memory (Abar, Bbar, theta) may be trained to adapt their time-scales by backpropagating through the ODE solver [9], although we do not require this in our experiments.' | ledger P8, P7, P9, P11 | `p03-g08.png` |
| p03-g09 | 3, section 2, the layer's last paragraph | [101.2, 340.2, 512.7, 364.7] | 6 (6 swipe) | green | green over 'variants in the form of gating u_t, forgetting m_t, and bias terms may also be considered for more challenging tasks.' | ledger P7, P8, J5: variants the paper's experiments do not use; the model has none of them (its bias, J5, is a readout bias) | `p03-g09.png` |
| p04-g01 | 4, section 3.1 heading | [127.7, 711.5, 211.6, 714.3] | 1 (1 swipe) | yellow | yellow over the heading '3.1 Capacity Task' | ledger P12: section 3.1: d 100, theta T steps | `p04-g01.png` |
| p04-g02 | 4, section 3.2 heading | [126.3, 124.2, 277.1, 136.6] | 1 (1 swipe) | yellow | yellow over the heading '3.2 Permuted Sequential MNIST' | ledger P12: section 3.2: d 256, theta 784 | `p04-g02.png` |
| p05-g01 | 5, section 3.3 heading | [129.9, 101.8, 241.1, 108.0] | 1 (1 swipe) | yellow | yellow over the heading '3.3 Mackey-Glass Prediction' | ledger P12, P14: section 3.3: d 4, theta 4, four stacked layers | `p05-g01.png` |
| p05-g02 | 5, section 3.3, first paragraph | [106.0, 60.4, 516.3, 94.1] | 6 (5 swipe, 1 tap) | blue | blue over 'The Mackey-Glass (MG) data set [27] is a time-series prediction task that tests the ability of a network to model chaotic dynamical systems. MG is commonly used to evaluate the nonlinear dynamical' (the sentence continues on page 6: p06-g01) | ledger P12, P14: the paper's one forecasting task; that K0's notebook runs it as a recall (the plan's Part 3.3) is L4's and L5's (T2.1) to settle | `p05-g02.png` |
| p06-g01 | 6, section 3.3, top of page 6 | [93.1, 706.0, 250.6, 717.9] | 2 (2 swipe) | blue | blue over 'processing of reservoir computers [17].' (the end of p05-g02's sentence) | ledger P12, P14 | `p06-g01.png` |
| p06-g02 | 6, section 4, Linear-Nonlinear Processing | [104.9, 246.5, 534.1, 287.3] | 9 (8 swipe, 1 tap) | red | red over 'Linear units maximize the information capacity of dynamical systems, while nonlinearities are required to compute useful functions across this information [19]. The LMU formalizes this linear-nonlinear trade-off by decoupling the functional role of d linear memory units from that of n nonlinear hidden units, and then using backpropagation to learn their coupling.' | ledger P13, P7, P11 | `p06-g02.png` |
| p06-g03 | 6, section 4, Parameter-State Trade-offs | [111.2, 181.7, 511.3, 197.9] | 4 (4 swipe) | red | red over 'd and n can be set independently to trade storage for parameters while balancing linear memory capacity with hidden nonlinear processing.' | ledger P13 | `p06-g03.png` |
| p06-g04 | 6, section 4, Optimality and Uniqueness | [106.0, 115.3, 508.2, 143.7] | 3 (3 swipe) | red | red over 'the phase space of the memory maps onto the unique set of orthogonal polynomials over [0, theta] (the shifted Legendre polynomials) up to a constant scaling factor [24].' | ledger P13, P3 | `p06-g04.png` |
| p07-g01 | 7, section 4, Scalability | [109.8, 557.9, 521.2, 585.2] | 4 (4 swipe) | blue | blue over 'Equations 1 and 2 have been scaled to d = 10,240 to accurately maintain information across theta = 512,000,000 time-steps, as shown in Figure 4 [37]. This implements the dynamical system using O(d) time and memory, by exploiting the structure of (A, B) as shown in Figure 6.' (the extracted text adds 'We', the next sentence's first word) | ledger P13, J2, J11: the paper's O(d) realisation for very large d, against the eigen route's documented range of about 4 to 64 (J2, J11c) | `p07-g01.png` |
| p07-g02 | 7, section 5, Neural Precision | [101.7, 264.4, 514.8, 309.3] | 9 (1 other, 7 swipe, 1 tap) | blue | blue over 'By the variance sum law, repeating this for d independent populations yields an overall RMSE of O(sqrt(d/p)). Letting m = pd be the total number of neurons, we find that the error scales as O(d/sqrt(m)), as validated in Figure 5. This grants access to a free parameter that trades precision for energy-efficiency, while scaling to the original network in the limit of large m [37].', with a vertical mark in the left margin | ledger P6, X1: section 5's spiking-precision scaling, which the design record calls 'an O(d/sqrt(m)) delay-approximation error bound' (X1); the memory's delay-approximation error is O(theta omega/d) (P6). The spiking implementation itself is out of scope: the model has no spiking neurons | `p07-g02.png` |
| p08-g01 | 8, section 6, last paragraph | [101.6, 382.1, 517.4, 434.8] | 14 (14 swipe) | green | green over 'Lastly, we have proposed a single memory cell per layer, but in theory one can have multiple independent memory cells, each coupled to the same hidden state with a different set of encoders and kernels. Multiple memories would enable the same hidden units to write multiple streams in parallel, each along different time-scales, and compute across all of them simultaneously.' (the extracted text adds 'is' from the line above) | ledger J3, P8, P7: the model's one memory per feature (J3) is a form of this, on one shared time-scale, with identity encoders and no hidden state | `p08-g01.png` |
| p10-g01 | 10, references | [108.7, 391.6, 507.5, 406.4] | 2 (2 swipe) | red | red over reference [38], 'Aaron R. Voelker and Chris Eliasmith. Improving spiking dynamical networks: Accurate delays, higher-order synapses, and time cells. Neural computation, 30(3):569-609, 2018.' | ledger P1, P2, P6: the source of the memory model, as p02-g01 to p02-g03 | `p10-g01.png` |

## Ledger rows the annotations address

| Row | Groups |
| --- | --- |
| J2 | p07-g01 |
| J3 | p08-g01 |
| J5 | p03-g09 |
| J11 | p07-g01 |
| P1 | p02-g01, p02-g02, p02-g03, p10-g01 |
| P2 | p02-g01, p02-g02, p02-g03, p10-g01 |
| P3 | p03-g06, p06-g04 |
| P6 | p02-g01, p02-g02, p02-g03, p07-g02, p10-g01 |
| P7 | p03-g02, p03-g03, p03-g04, p03-g05, p03-g06, p03-g08, p03-g09, p06-g02, p08-g01 |
| P8 | p03-g07, p03-g08, p03-g09, p08-g01 |
| P9 | p03-g08 |
| P11 | p03-g08, p06-g02 |
| P12 | p02-g04, p04-g01, p04-g02, p05-g01, p05-g02, p06-g01 |
| P13 | p03-g06, p06-g02, p06-g03, p06-g04, p07-g01 |
| P14 | p05-g01, p05-g02, p06-g01 |
| X1 | p07-g02 |

The annotations concentrate on the paper's layer (equations (6) and (7), the hidden state and the encoders: page 3), its characteristics (section 4) and its source (reference [38]), which are the components the model omits (P7, P8, P11, P13) and the derivation it keeps (P1 to P3, P6); no annotation marks the discretisation (equations (4) and (5)), where the drive-timing deviation lies (P4).
