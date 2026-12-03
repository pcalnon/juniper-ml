# Line L1 -- disposition of the 14 PDFs in `papers/`

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L1)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: complete for the 14 PDFs; the four `.md` files in `papers/` (Dash testing, disabled buttons, React inputs,
ARIA tooltips) are web-UI notes outside every research question and are not dispositioned further
**Binds**: pre-registration v1.0, sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (PR-5.1, PR-5.6)

A local copy is never cited: every source the literature review note cites was fetched raw from its identifier
(`util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`) and its sha256 is in `catalogue.json`. The column "fetched copy"
compares the local file's sha256 (first 16 hex digits) with the raw fetch.

| PDF in `papers/` | Local sha256 | Identity | Disposition | Fetched copy |
| --- | --- | --- | --- | --- |
| `NeurIPS-2019-legendre-memory-units-...-Paper.pdf` | `13e1a811ac82a8fc` | Voelker, Kaji&#263; and Eliasmith, NeurIPS 2019 (the LMU paper) | IN (RQ1, RQ2): catalogue key `lmu2019` | fetched from proceedings.neurips.cc, sha256 `a7e5fd5a6db60f0d`: DIFFERENT bytes (11 pages against 10); claims cite the fetched copy |
| `...-Paper_annotated.pdf` | `523dd0a0bb95b25f` | the same paper with annotations | DUPLICATE of `lmu2019`; the annotations are the reader's, not a source | not fetched (no separate identity) |
| `Parallelizing Legendre Memory Unit Training.pdf` | `8ecc35a70c4e4a7e` | Chilkuri and Eliasmith, ICML 2021, arXiv 2102.11417 | IN (RQ1): `plmu2021` | arXiv v2: IDENTICAL bytes |
| `Reservoir Computing Approaches to ... LukoseviciusJaeger09.pdf` | `2d09f2f7ae66161d` | Luko&#353;evi&#269;ius and Jaeger, Computer Science Review 2009, 10.1016/j.cosrev.2009.03.005 | IN (RQ7): `rc2009` | author-group copy (ai.rug.nl): IDENTICAL bytes |
| `RECURRENT_NEURAL_NETWORKS_FOR_MULTIVARIATE_SERIES_WITH_MISSING_VALUES-1606.01865v2.pdf` | `cc2bb89fde8ee3d9` | Che et al. (GRU-D), arXiv 1606.01865 | IN (RQ6): `grud2018` | arXiv v2: IDENTICAL bytes |
| `Latent-ordinary-differential-equations-...-NeurIPS-2019-.pdf` | `80f434206d15c7b1` | Rubanova, Chen and Duvenaud, NeurIPS 2019, arXiv 1907.03907 | IN (RQ6): `latentode2019` | arXiv v1, sha256 `b8405e684da02cad`: DIFFERENT bytes (the local file is the proceedings version) |
| `MULTI-TIME_ATTENTION_NETWORKS_...-2101.10318v2.pdf` | `b0a4ca9b9724df3a` | Shukla and Marlin (mTAN), ICLR 2021 | IN (RQ6): `mtan2021` | arXiv v2: IDENTICAL bytes |
| `Set_Functions_for_Time_Series-1909.12064v3.pdf` | `b0e9ac77ee5afda9` | Horn et al. (SeFT), ICML 2020 | IN (RQ6): `seft2020` | arXiv v3: IDENTICAL bytes |
| `The_Neural_Hawkes_Process-...-1612.09328v3.pdf` | `b9afa5898a37ad3a` | Mei and Eisner, NeurIPS 2017 | IN (RQ6): `hawkes2017` | arXiv v3: IDENTICAL bytes |
| `NIPS-1990-the-recurrent-cascade-correlation-architecture-Paper.pdf` | `08ae04d63ba88f60` | Fahlman, NIPS 3 (1990) | OUT: recurrent cascade-correlation (juniper-cascor's lineage) answers no RQ of this arc: it is neither an LMU relative nor a forecasting evaluation | not fetched |
| `On The Expressivity of Recurrent Neural Cascades-2312.09048v2.pdf` | `60c2f560c41803a6` | Knorozova and Ronca, arXiv 2312.09048 | OUT: expressivity theory of recurrent cascades, no RQ of this arc (fetched once as `rnc2024` to settle identity) | arXiv v2: IDENTICAL bytes |
| `Evolving Neural Networks through-stanley.ec02.pdf` | `9653947f63d9dc2f` | Stanley and Miikkulainen (NEAT), Evolutionary Computation 10(2), 2002 | OUT: neuroevolution, no RQ of this arc | not fetched |
| `The Rise of Computerized High Frequency Trading_ Use and Controve.pdf` | `66ee5f869c0b9a3c` | McGowan, Duke Law and Technology Review iBrief (2010) | OUT for E5 and PES (PR-5.1): a legal and market-structure review with no out-of-sample forecast; the set's only finance document, it bears on no RQ's evidence | not fetched |
| `timeseries_introduction.pdf` | `000d45ec20fd30c5` | lecture slides, "Neural Networks for Time Series Prediction", 15-486/782, Fall 2006 | OUT: teaching material (documentation grade), no claim needed | not fetched |

Summary: 9 of 14 in scope (one of them a duplicate), 5 out. Of the 8 distinct in-scope papers, 6 fetched copies are
byte-identical to the local files and 2 differ (the LMU paper and the latent ODE paper: other builds of the same
papers); the citations use the fetched copies.
