# L2 part A: the D4 size checks, pooled over runs A and B

From `sims/size_summary.json` (sha256 `bcb4f212aa0588cc9a98b5635e498c22eb5cf96b7c82480b9a933d1100c227f4`) and `d4_rulings.json`, as revised after the result review of 2026-12-05 (R1's and U1's blocks inside each fold; U1 at c = 5 bp; R3 on every series; the decision rules' L = 2h candidate in the selection; Bartlett at b near 0.5 and 1 beside, post hoc; the model confidence set read at its own level). Rejection rates under the null at one-sided 5% (largest over the four designs and two readouts unless stated); SIZE-OK means at most 0.05 + 2 sqrt(0.05 x 0.95 / N) (DR-1).

## Table 1. U2 at the forecast level (the n series): the route per horizon by the decision rules

Largest size over designs and readouts per route; '(not OK)' marks a route not SIZE-OK on every cell.

| h | ruled route | rule | R2 at L_A | R2 at L_B | R2 at L_2h | R1 (in-fold blocks) | R3 | ruled route's largest size (MC SE) | ruled route's smallest power |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | R2_L_2h | DR-3 | 0.065 (not OK) | 0.065 (not OK) | 0.061 (not OK) | 0.062 (not OK) | 0.080 (not OK) | 0.061 (0.004) | 0.897 |
| 2 | R1_nob | DR-3 | 0.070 (not OK) | 0.070 (not OK) | 0.069 (not OK) | 0.060 (not OK) | 0.085 (not OK) | 0.060 (0.004) | 0.880 |
| 3 | R1_nob | DR-2 | 0.071 (not OK) | 0.071 (not OK) | 0.073 (not OK) | 0.056 | 0.091 (not OK) | 0.056 (0.004) | 0.883 |
| 5 | R1_nob | DR-2 | 0.070 (not OK) | 0.070 (not OK) | 0.078 (not OK) | 0.056 | 0.094 (not OK) | 0.056 (0.004) | 0.893 |
| 10 | R1_nob | DR-3 | 0.074 (not OK) | 0.074 (not OK) | 0.081 (not OK) | 0.059 (not OK) | 0.108 (not OK) | 0.059 (0.004) | 0.887 |
| 21 | R1_nob | DR-2 | 0.079 (not OK) | 0.072 (not OK) | 0.080 (not OK) | 0.053 | 0.115 (not OK) | 0.053 (0.004) | 0.864 |
| 42 | R1_nob | DR-2 | 0.082 (not OK) | 0.073 (not OK) | 0.082 (not OK) | 0.048 | 0.138 (not OK) | 0.048 (0.003) | 0.832 |
| 63 | R1_nob | DR-2 | 0.077 (not OK) | 0.069 (not OK) | 0.077 (not OK) | 0.046 | 0.152 (not OK) | 0.046 (0.003) | 0.817 |

## Table 1b. U2 at the method level (the centered differential, the decision rules' primary): the route per horizon by the decision rules

Largest size over designs and readouts per route; '(not OK)' marks a route not SIZE-OK on every cell.

| h | ruled route | rule | R2 at L_A | R2 at L_B | R2 at L_2h | R1 (in-fold blocks) | R3 | ruled route's largest size (MC SE) | ruled route's smallest power |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | R3_boot | DR-3 | 0.598 (not OK) | 0.598 (not OK) | 0.687 (not OK) | 0.699 (not OK) | 0.567 (not OK) | 0.567 (0.008) | 0.900 |
| 2 | R3_boot | DR-3 | 0.603 (not OK) | 0.603 (not OK) | 0.695 (not OK) | 0.704 (not OK) | 0.566 (not OK) | 0.566 (0.008) | 0.898 |
| 3 | R3_boot | DR-3 | 0.605 (not OK) | 0.605 (not OK) | 0.692 (not OK) | 0.703 (not OK) | 0.567 (not OK) | 0.567 (0.008) | 0.893 |
| 5 | R3_boot | DR-3 | 0.611 (not OK) | 0.611 (not OK) | 0.687 (not OK) | 0.698 (not OK) | 0.570 (not OK) | 0.570 (0.008) | 0.901 |
| 10 | R3_boot | DR-3 | 0.606 (not OK) | 0.606 (not OK) | 0.659 (not OK) | 0.687 (not OK) | 0.561 (not OK) | 0.561 (0.008) | 0.902 |
| 21 | R2_L_B | DR-3 | 0.601 (not OK) | 0.533 (not OK) | 0.612 (not OK) | 0.651 (not OK) | 0.547 (not OK) | 0.533 (0.008) | 0.897 |
| 42 | R2_L_B | DR-3 | 0.553 (not OK) | 0.418 (not OK) | 0.553 (not OK) | 0.626 (not OK) | 0.552 (not OK) | 0.418 (0.008) | 0.867 |
| 63 | R2_L_B | DR-3 | 0.515 (not OK) | 0.379 (not OK) | 0.515 (not OK) | 0.585 (not OK) | 0.566 (not OK) | 0.379 (0.008) | 0.867 |

## Table 3. The Clark-West statistic beside U2: the route per horizon by the decision rules

Largest size over designs and readouts per route; '(not OK)' marks a route not SIZE-OK on every cell.

| h | ruled route | rule | R2 at L_A | R2 at L_B | R2 at L_2h | R1 (in-fold blocks) | R3 | ruled route's largest size (MC SE) | ruled route's smallest power |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | R1_nob | DR-3 | 0.069 (not OK) | 0.069 (not OK) | 0.067 (not OK) | 0.066 (not OK) | 0.087 (not OK) | 0.066 (0.004) | 0.883 |
| 2 | R1_nob | DR-3 | 0.070 (not OK) | 0.070 (not OK) | 0.081 (not OK) | 0.068 (not OK) | 0.090 (not OK) | 0.068 (0.004) | 0.874 |
| 3 | R2_L_A | DR-3 | 0.068 (not OK) | 0.068 (not OK) | 0.084 (not OK) | 0.069 (not OK) | 0.090 (not OK) | 0.068 (0.004) | 0.873 |
| 5 | R1_nob | DR-3 | 0.072 (not OK) | 0.072 (not OK) | 0.089 (not OK) | 0.064 (not OK) | 0.096 (not OK) | 0.064 (0.004) | 0.877 |
| 10 | R1_nob | DR-3 | 0.070 (not OK) | 0.070 (not OK) | 0.085 (not OK) | 0.062 (not OK) | 0.095 (not OK) | 0.062 (0.004) | 0.875 |
| 21 | R1_nob | DR-2 | 0.075 (not OK) | 0.066 (not OK) | 0.077 (not OK) | 0.056 | 0.099 (not OK) | 0.056 (0.004) | 0.848 |
| 42 | R1_nob | DR-2 | 0.073 (not OK) | 0.066 (not OK) | 0.073 (not OK) | 0.051 | 0.109 (not OK) | 0.051 (0.003) | 0.832 |
| 63 | R1_nob | DR-2 | 0.076 (not OK) | 0.063 (not OK) | 0.076 (not OK) | 0.049 | 0.126 (not OK) | 0.049 (0.005) | 0.828 |

## Table 1c. Post hoc (DR-8): Bartlett weights at b near 0.5 and at b = 1 with fixed-b critical values, admitted by PR-1.2e but not named by the decision rules (never selected)

Largest size over designs and readouts; critical values from Kiefer and Vogelsang's Table I (KV: 2.781 at b 0.5, 3.764 at b 1) and from this line's simulated table at T 1,280 (sim: 2.767, 3.793).

| series | h | b 0.5, KV | b 0.5, sim | b 1, KV | b 1, sim | b 1, KV: smallest power |
| --- | --- | --- | --- | --- | --- | --- |
| forecast level (n) | 1 | 0.044 | 0.045 | 0.049 | 0.048 | 0.840 |
| forecast level (n) | 2 | 0.049 | 0.050 | 0.051 | 0.049 | 0.839 |
| forecast level (n) | 3 | 0.048 | 0.049 | 0.050 | 0.050 | 0.838 |
| forecast level (n) | 5 | 0.047 | 0.048 | 0.050 | 0.048 | 0.846 |
| forecast level (n) | 10 | 0.050 | 0.051 | 0.052 | 0.051 | 0.843 |
| forecast level (n) | 21 | 0.051 | 0.051 | 0.051 | 0.051 | 0.827 |
| forecast level (n) | 42 | 0.055 | 0.057 | 0.058 (not OK) | 0.058 (not OK) | 0.809 |
| forecast level (n) | 63 | 0.062 (not OK) | 0.062 (not OK) | 0.063 (not OK) | 0.061 (not OK) | 0.811 |
| method level (centered d) | 1 | 0.107 (not OK) | 0.111 (not OK) | 0.094 (not OK) | 0.093 (not OK) | 0.837 |
| method level (centered d) | 2 | 0.115 (not OK) | 0.117 (not OK) | 0.103 (not OK) | 0.101 (not OK) | 0.836 |
| method level (centered d) | 3 | 0.117 (not OK) | 0.119 (not OK) | 0.109 (not OK) | 0.108 (not OK) | 0.838 |
| method level (centered d) | 5 | 0.127 (not OK) | 0.129 (not OK) | 0.114 (not OK) | 0.113 (not OK) | 0.841 |
| method level (centered d) | 10 | 0.128 (not OK) | 0.129 (not OK) | 0.119 (not OK) | 0.116 (not OK) | 0.838 |
| method level (centered d) | 21 | 0.128 (not OK) | 0.129 (not OK) | 0.116 (not OK) | 0.115 (not OK) | 0.836 |
| method level (centered d) | 42 | 0.135 (not OK) | 0.136 (not OK) | 0.110 (not OK) | 0.107 (not OK) | 0.827 |
| method level (centered d) | 63 | 0.143 (not OK) | 0.145 (not OK) | 0.124 (not OK) | 0.121 (not OK) | 0.827 |
| Clark-West (f) | 1 | 0.043 | 0.043 | 0.046 | 0.044 | 0.803 |
| Clark-West (f) | 2 | 0.044 | 0.044 | 0.047 | 0.046 | 0.801 |
| Clark-West (f) | 3 | 0.047 | 0.047 | 0.047 | 0.046 | 0.797 |
| Clark-West (f) | 5 | 0.042 | 0.043 | 0.045 | 0.045 | 0.803 |
| Clark-West (f) | 10 | 0.045 | 0.046 | 0.046 | 0.046 | 0.792 |
| Clark-West (f) | 21 | 0.046 | 0.047 | 0.048 | 0.047 | 0.788 |
| Clark-West (f) | 42 | 0.048 | 0.049 | 0.049 | 0.047 | 0.786 |
| Clark-West (f) | 63 | 0.054 | 0.054 | 0.056 | 0.054 | 0.788 |

## Table 2. The study's lags and the inadmissible comparators at the forecast level (the n series; largest size over designs and readouts)

| h | harness lag 7, normal | lag 15, normal | lag h, normal | L_A, normal | HLN rectangular (negative estimates not rejected) | harness lag, dm_t > 2.0 | lag 15, dm_t > 2.0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.064 | 0.069 | 0.062 | 0.080 | 0.062 | 0.033 | 0.035 |
| 2 | 0.070 | 0.074 | 0.079 | 0.082 | 0.058 | 0.035 | 0.038 |
| 3 | 0.075 | 0.074 | 0.086 | 0.083 | 0.059 | 0.038 | 0.037 |
| 5 | 0.087 | 0.081 | 0.091 | 0.083 | 0.063 | 0.045 | 0.040 |
| 10 | 0.121 | 0.090 | 0.107 | 0.086 | 0.064 | 0.072 | 0.047 |
| 21 | 0.199 | 0.131 | 0.110 | 0.095 | 0.069 | 0.141 | 0.075 |
| 42 | 0.283 | 0.203 | 0.117 | 0.104 | 0.077 | 0.233 | 0.141 |
| 63 | 0.324 | 0.235 | 0.117 | 0.108 | 0.081 | 0.279 | 0.179 |

## Table 4. Per design: the forecast level's ruled route (n), and the same route at the method level (centered d)

| design | readout | h | T | ruled route | size, forecast level (Monte Carlo SE) | power at the local alternative | size, method level | duplicated A and B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t1_lb64 | light | 1 | 1265 | R2_L_2h | 0.061 (0.004) | 0.974 | 0.660 | yes |
| t1_lb64 | light | 2 | 1265 | R1_nob | 0.060 (0.004) | 0.978 | 0.662 | yes |
| t1_lb64 | light | 3 | 1265 | R1_nob | 0.056 (0.004) | 0.981 | 0.651 | yes |
| t1_lb64 | light | 5 | 1265 | R1_nob | 0.056 (0.004) | 0.980 | 0.642 | yes |
| t1_lb64 | light | 10 | 1260 | R1_nob | 0.059 (0.004) | 0.980 | 0.604 | yes |
| t1_lb64 | light | 21 | 1249 | R1_nob | 0.053 (0.004) | 0.981 | 0.577 | yes |
| t1_lb64 | light | 42 | 1228 | R1_nob | 0.048 (0.003) | 0.974 | 0.565 | yes |
| t1_lb64 | light | 63 | 1207 | R1_nob | 0.046 (0.003) | 0.970 | 0.547 | yes |
| t1_lb64 | heavy | 1 | 1265 | R2_L_2h | 0.056 (0.004) | 0.966 | 0.137 | yes |
| t1_lb64 | heavy | 2 | 1265 | R1_nob | 0.054 (0.004) | 0.968 | 0.133 | yes |
| t1_lb64 | heavy | 3 | 1265 | R1_nob | 0.055 (0.004) | 0.969 | 0.128 | yes |
| t1_lb64 | heavy | 5 | 1265 | R1_nob | 0.052 (0.004) | 0.971 | 0.114 | yes |
| t1_lb64 | heavy | 10 | 1260 | R1_nob | 0.054 (0.004) | 0.976 | 0.118 | yes |
| t1_lb64 | heavy | 21 | 1249 | R1_nob | 0.050 (0.003) | 0.974 | 0.122 | yes |
| t1_lb64 | heavy | 42 | 1228 | R1_nob | 0.048 (0.003) | 0.961 | 0.113 | yes |
| t1_lb64 | heavy | 63 | 1207 | R1_nob | 0.043 (0.003) | 0.967 | 0.107 | yes |
| t1_lb32 | light | 1 | 1295 | R2_L_2h | 0.049 (0.003) | 0.930 | 0.687 | yes |
| t1_lb32 | light | 2 | 1294 | R1_nob | 0.052 (0.004) | 0.926 | 0.704 | yes |
| t1_lb32 | light | 3 | 1293 | R1_nob | 0.049 (0.003) | 0.933 | 0.703 | yes |
| t1_lb32 | light | 5 | 1291 | R1_nob | 0.049 (0.003) | 0.941 | 0.698 | yes |
| t1_lb32 | light | 10 | 1286 | R1_nob | 0.047 (0.003) | 0.938 | 0.687 | yes |
| t1_lb32 | light | 21 | 1275 | R1_nob | 0.050 (0.003) | 0.941 | 0.651 | yes |
| t1_lb32 | light | 42 | 1254 | R1_nob | 0.044 (0.003) | 0.935 | 0.626 | yes |
| t1_lb32 | light | 63 | 1233 | R1_nob | 0.042 (0.003) | 0.934 | 0.585 | yes |
| t1_lb32 | heavy | 1 | 1295 | R2_L_2h | 0.042 (0.003) | 0.956 | 0.132 | yes |
| t1_lb32 | heavy | 2 | 1294 | R1_nob | 0.043 (0.003) | 0.948 | 0.140 | yes |
| t1_lb32 | heavy | 3 | 1293 | R1_nob | 0.045 (0.003) | 0.954 | 0.135 | yes |
| t1_lb32 | heavy | 5 | 1291 | R1_nob | 0.044 (0.003) | 0.950 | 0.131 | yes |
| t1_lb32 | heavy | 10 | 1286 | R1_nob | 0.038 (0.003) | 0.949 | 0.128 | yes |
| t1_lb32 | heavy | 21 | 1275 | R1_nob | 0.042 (0.003) | 0.956 | 0.131 | yes |
| t1_lb32 | heavy | 42 | 1254 | R1_nob | 0.041 (0.003) | 0.944 | 0.138 | yes |
| t1_lb32 | heavy | 63 | 1233 | R1_nob | 0.041 (0.003) | 0.949 | 0.148 | yes |
| t5_lb64 | light | 1 | 1265 | R2_L_2h | 0.042 (0.003) | 0.917 | 0.345 | yes |
| t5_lb64 | light | 2 | 1265 | R1_nob | 0.044 (0.003) | 0.906 | 0.352 | yes |
| t5_lb64 | light | 3 | 1265 | R1_nob | 0.043 (0.003) | 0.905 | 0.359 | yes |
| t5_lb64 | light | 5 | 1265 | R1_nob | 0.044 (0.003) | 0.908 | 0.355 | yes |
| t5_lb64 | light | 10 | 1260 | R1_nob | 0.047 (0.003) | 0.903 | 0.354 | yes |
| t5_lb64 | light | 21 | 1249 | R1_nob | 0.044 (0.003) | 0.905 | 0.348 | yes |
| t5_lb64 | light | 42 | 1228 | R1_nob | 0.038 (0.003) | 0.921 | 0.321 | yes |
| t5_lb64 | light | 63 | 1207 | R1_nob | 0.043 (0.003) | 0.927 | 0.298 | yes |
| t5_lb64 | heavy | 1 | 1265 | R2_L_2h | 0.043 (0.003) | 0.925 | 0.064 | yes |
| t5_lb64 | heavy | 2 | 1265 | R1_nob | 0.045 (0.003) | 0.913 | 0.070 | yes |
| t5_lb64 | heavy | 3 | 1265 | R1_nob | 0.037 (0.003) | 0.908 | 0.069 | yes |
| t5_lb64 | heavy | 5 | 1265 | R1_nob | 0.038 (0.003) | 0.904 | 0.066 | yes |
| t5_lb64 | heavy | 10 | 1260 | R1_nob | 0.039 (0.003) | 0.899 | 0.070 | yes |
| t5_lb64 | heavy | 21 | 1249 | R1_nob | 0.045 (0.003) | 0.906 | 0.075 | yes |
| t5_lb64 | heavy | 42 | 1228 | R1_nob | 0.040 (0.003) | 0.906 | 0.078 | yes |
| t5_lb64 | heavy | 63 | 1207 | R1_nob | 0.041 (0.003) | 0.902 | 0.073 | yes |
| t20_lb64 | light | 1 | 1265 | R2_L_2h | 0.041 (0.004) | 0.897 | 0.265 | yes |
| t20_lb64 | light | 2 | 1265 | R1_nob | 0.049 (0.005) | 0.880 | 0.284 | yes |
| t20_lb64 | light | 3 | 1265 | R1_nob | 0.046 (0.005) | 0.883 | 0.285 | yes |
| t20_lb64 | light | 5 | 1265 | R1_nob | 0.050 (0.005) | 0.893 | 0.280 | yes |
| t20_lb64 | light | 10 | 1260 | R1_nob | 0.047 (0.005) | 0.887 | 0.291 | yes |
| t20_lb64 | light | 21 | 1249 | R1_nob | 0.043 (0.005) | 0.864 | 0.277 | yes |
| t20_lb64 | light | 42 | 1228 | R1_nob | 0.037 (0.004) | 0.832 | 0.235 | yes |
| t20_lb64 | light | 63 | 1207 | R1_nob | 0.036 (0.004) | 0.817 | 0.213 | yes |
| t20_lb64 | heavy | 1 | 1265 | R2_L_2h | 0.041 (0.004) | 0.918 | 0.071 | yes |
| t20_lb64 | heavy | 2 | 1265 | R1_nob | 0.043 (0.005) | 0.905 | 0.070 | yes |
| t20_lb64 | heavy | 3 | 1265 | R1_nob | 0.042 (0.004) | 0.904 | 0.071 | yes |
| t20_lb64 | heavy | 5 | 1265 | R1_nob | 0.043 (0.005) | 0.914 | 0.069 | yes |
| t20_lb64 | heavy | 10 | 1260 | R1_nob | 0.048 (0.005) | 0.912 | 0.070 | yes |
| t20_lb64 | heavy | 21 | 1249 | R1_nob | 0.042 (0.004) | 0.884 | 0.073 | yes |
| t20_lb64 | heavy | 42 | 1228 | R1_nob | 0.045 (0.005) | 0.846 | 0.067 | yes |
| t20_lb64 | heavy | 63 | 1207 | R1_nob | 0.041 (0.004) | 0.830 | 0.063 | yes |

## Table 5. U1 on PR-1.3's statistic: the block t test at the gross no-skill boundary (size) and net of c = 5 bp, on the in-fold blocks and on the line's first geometry

| h | in-fold blocks: largest size | smallest size | net of 5 bp, largest | first geometry: largest size | net of 5 bp, largest |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.242 | 0.069 | 0.142 | 0.242 | 0.142 |
| 2 | 0.252 | 0.067 | 0.190 | 0.246 | 0.192 |
| 3 | 0.263 | 0.071 | 0.215 | 0.264 | 0.214 |
| 5 | 0.274 | 0.070 | 0.241 | 0.268 | 0.242 |
| 10 | 0.280 | 0.066 | 0.259 | 0.282 | 0.262 |
| 21 | 0.288 | 0.071 | 0.278 | 0.281 | 0.274 |
| 42 | 0.276 | 0.068 | 0.269 | 0.282 | 0.277 |
| 63 | 0.267 | 0.063 | 0.263 | 0.292 | 0.287 |

## Table 5b. U1's demeaning rules at the gross no-skill boundary, in-fold blocks, both readouts, runs A and B pooled (post hoc, DR-8): the eval block's own mean (PR-1.3) / none / the mean of the fold's later blocks / the same with each fold's last block left out of the score (the proposal, P1)

| design | readout | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t1_lb64 | light | 0.083 / 0.054 / 0.048 / 0.051 | 0.085 / 0.054 / 0.050 / 0.054 | 0.082 / 0.051 / 0.047 / 0.049 | 0.081 / 0.052 / 0.043 / 0.050 | 0.083 / 0.055 / 0.040 / 0.049 | 0.077 / 0.052 / 0.034 / 0.046 | 0.075 / 0.050 / 0.026 / 0.042 | 0.074 / 0.048 / 0.030 / 0.055 |
| t1_lb64 | heavy | 0.069 / 0.050 / 0.053 / 0.056 | 0.073 / 0.053 / 0.052 / 0.052 | 0.083 / 0.058 / 0.052 / 0.057 | 0.075 / 0.054 / 0.052 / 0.059 | 0.075 / 0.055 / 0.048 / 0.055 | 0.072 / 0.050 / 0.042 / 0.052 | 0.069 / 0.049 / 0.037 / 0.051 | 0.070 / 0.051 / 0.038 / 0.049 |
| t1_lb32 | light | 0.082 / 0.044 / 0.048 / 0.049 | 0.080 / 0.043 / 0.048 / 0.052 | 0.081 / 0.044 / 0.044 / 0.049 | 0.082 / 0.046 / 0.044 / 0.051 | 0.085 / 0.051 / 0.038 / 0.044 | 0.080 / 0.049 / 0.032 / 0.043 | 0.085 / 0.052 / 0.033 / 0.052 | 0.085 / 0.052 / 0.040 / 0.051 |
| t1_lb32 | heavy | 0.069 / 0.048 / 0.048 / 0.050 | 0.067 / 0.047 / 0.043 / 0.044 | 0.071 / 0.046 / 0.047 / 0.050 | 0.070 / 0.046 / 0.043 / 0.049 | 0.066 / 0.046 / 0.039 / 0.043 | 0.071 / 0.047 / 0.038 / 0.045 | 0.068 / 0.049 / 0.038 / 0.051 | 0.063 / 0.050 / 0.036 / 0.048 |
| t5_lb64 | light | 0.153 / 0.050 / 0.043 / 0.047 | 0.158 / 0.051 / 0.045 / 0.048 | 0.155 / 0.052 / 0.046 / 0.051 | 0.151 / 0.048 / 0.043 / 0.046 | 0.150 / 0.044 / 0.038 / 0.049 | 0.159 / 0.047 / 0.036 / 0.045 | 0.158 / 0.045 / 0.033 / 0.046 | 0.145 / 0.046 / 0.030 / 0.044 |
| t5_lb64 | heavy | 0.129 / 0.054 / 0.046 / 0.048 | 0.136 / 0.051 / 0.048 / 0.051 | 0.122 / 0.050 / 0.046 / 0.048 | 0.134 / 0.052 / 0.047 / 0.051 | 0.126 / 0.052 / 0.048 / 0.055 | 0.125 / 0.049 / 0.039 / 0.052 | 0.123 / 0.049 / 0.035 / 0.050 | 0.124 / 0.047 / 0.034 / 0.049 |
| t20_lb64 | light | 0.242 / 0.051 / 0.052 / 0.053 | 0.252 / 0.054 / 0.059 / 0.060 | 0.263 / 0.047 / 0.052 / 0.056 | 0.274 / 0.052 / 0.052 / 0.062 | 0.280 / 0.051 / 0.046 / 0.054 | 0.288 / 0.042 / 0.037 / 0.053 | 0.276 / 0.043 / 0.037 / 0.059 | 0.267 / 0.048 / 0.034 / 0.052 |
| t20_lb64 | heavy | 0.204 / 0.052 / 0.054 / 0.057 | 0.214 / 0.054 / 0.049 / 0.049 | 0.219 / 0.047 / 0.051 / 0.051 | 0.234 / 0.056 / 0.049 / 0.056 | 0.234 / 0.053 / 0.045 / 0.056 | 0.245 / 0.048 / 0.036 / 0.047 | 0.237 / 0.050 / 0.040 / 0.054 | 0.228 / 0.049 / 0.036 / 0.054 |

## Table 5c. U1's checks (post hoc, DR-8), same four rules in the same order: a drift of 0.0004 a day added to every block return with the readout's positions held as made (larger of the two readouts), a constant long position under that drift, and a no-skill reversal position (minus the sign of the trailing h-session return) at zero drift

| check | design | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| drift, readout positions | t1_lb64 | 0.083 / 0.059 / 0.053 / 0.056 | 0.085 / 0.060 / 0.052 / 0.054 | 0.083 / 0.061 / 0.052 / 0.057 | 0.081 / 0.059 / 0.052 / 0.059 | 0.083 / 0.060 / 0.048 / 0.055 | 0.077 / 0.054 / 0.041 / 0.052 | 0.075 / 0.056 / 0.038 / 0.051 | 0.074 / 0.057 / 0.037 / 0.055 |
| drift, readout positions | t1_lb32 | 0.082 / 0.054 / 0.048 / 0.050 | 0.080 / 0.051 / 0.048 / 0.052 | 0.081 / 0.051 / 0.047 / 0.050 | 0.082 / 0.051 / 0.044 / 0.051 | 0.085 / 0.054 / 0.039 / 0.044 | 0.080 / 0.056 / 0.039 / 0.045 | 0.085 / 0.057 / 0.038 / 0.052 | 0.085 / 0.055 / 0.040 / 0.051 |
| drift, readout positions | t5_lb64 | 0.153 / 0.061 / 0.046 / 0.048 | 0.158 / 0.056 / 0.048 / 0.051 | 0.155 / 0.060 / 0.047 / 0.051 | 0.151 / 0.057 / 0.047 / 0.051 | 0.150 / 0.064 / 0.048 / 0.055 | 0.159 / 0.057 / 0.037 / 0.052 | 0.158 / 0.056 / 0.034 / 0.050 | 0.145 / 0.049 / 0.035 / 0.049 |
| drift, readout positions | t20_lb64 | 0.242 / 0.073 / 0.054 / 0.057 | 0.252 / 0.069 / 0.059 / 0.060 | 0.263 / 0.067 / 0.052 / 0.056 | 0.274 / 0.070 / 0.053 / 0.062 | 0.280 / 0.067 / 0.046 / 0.056 | 0.288 / 0.061 / 0.037 / 0.053 | 0.276 / 0.062 / 0.040 / 0.059 | 0.267 / 0.067 / 0.034 / 0.054 |
| drift, constant long | t1_lb64 | 0.000 / 0.207 / 0.050 / 0.054 | 0.000 / 0.208 / 0.045 / 0.051 | 0.000 / 0.207 / 0.042 / 0.052 | 0.000 / 0.206 / 0.037 / 0.052 | 0.000 / 0.207 / 0.035 / 0.053 | 0.000 / 0.208 / 0.025 / 0.054 | 0.000 / 0.206 / 0.013 / 0.055 | 0.000 / 0.203 / 0.009 / 0.055 |
| drift, constant long | t1_lb32 | 0.000 / 0.206 / 0.042 / 0.045 | 0.000 / 0.210 / 0.042 / 0.050 | 0.000 / 0.207 / 0.041 / 0.051 | 0.000 / 0.208 / 0.040 / 0.052 | 0.000 / 0.202 / 0.027 / 0.051 | 0.000 / 0.204 / 0.018 / 0.047 | 0.000 / 0.199 / 0.012 / 0.049 | 0.000 / 0.194 / 0.007 / 0.046 |
| drift, constant long | t5_lb64 | 0.000 / 0.281 / 0.042 / 0.043 | 0.000 / 0.282 / 0.042 / 0.047 | 0.000 / 0.283 / 0.039 / 0.049 | 0.000 / 0.277 / 0.035 / 0.050 | 0.000 / 0.277 / 0.027 / 0.049 | 0.000 / 0.276 / 0.019 / 0.051 | 0.000 / 0.270 / 0.010 / 0.044 | 0.000 / 0.262 / 0.010 / 0.046 |
| drift, constant long | t20_lb64 | 0.000 / 0.314 / 0.042 / 0.046 | 0.000 / 0.308 / 0.042 / 0.049 | 0.000 / 0.309 / 0.037 / 0.045 | 0.000 / 0.310 / 0.037 / 0.049 | 0.000 / 0.310 / 0.029 / 0.046 | 0.000 / 0.298 / 0.025 / 0.045 | 0.000 / 0.301 / 0.021 / 0.061 | 0.000 / 0.297 / 0.017 / 0.065 |
| reversal, zero drift | t1_lb64 | 0.072 / 0.061 / 0.060 / 0.060 | 0.064 / 0.049 / 0.052 / 0.053 | 0.079 / 0.059 / 0.055 / 0.057 | 0.078 / 0.052 / 0.052 / 0.053 | 0.091 / 0.052 / 0.053 / 0.053 | 0.100 / 0.044 / 0.045 / 0.044 | 0.136 / 0.045 / 0.044 / 0.040 | 0.157 / 0.048 / 0.046 / 0.049 |
| reversal, zero drift | t1_lb32 | 0.060 / 0.048 / 0.054 / 0.052 | 0.058 / 0.045 / 0.044 / 0.044 | 0.063 / 0.043 / 0.049 / 0.047 | 0.074 / 0.045 / 0.044 / 0.045 | 0.089 / 0.050 / 0.051 / 0.053 | 0.112 / 0.047 / 0.046 / 0.048 | 0.141 / 0.047 / 0.048 / 0.050 | 0.157 / 0.049 / 0.043 / 0.050 |
| reversal, zero drift | t5_lb64 | 0.065 / 0.047 / 0.046 / 0.047 | 0.085 / 0.053 / 0.052 / 0.052 | 0.101 / 0.052 / 0.056 / 0.056 | 0.106 / 0.049 / 0.052 / 0.052 | 0.132 / 0.045 / 0.046 / 0.046 | 0.201 / 0.048 / 0.050 / 0.046 | 0.290 / 0.049 / 0.054 / 0.053 | 0.366 / 0.052 / 0.055 / 0.055 |
| reversal, zero drift | t20_lb64 | 0.071 / 0.046 / 0.046 / 0.047 | 0.101 / 0.050 / 0.048 / 0.048 | 0.123 / 0.051 / 0.052 / 0.051 | 0.129 / 0.043 / 0.048 / 0.040 | 0.191 / 0.043 / 0.043 / 0.039 | 0.293 / 0.045 / 0.042 / 0.040 | 0.493 / 0.046 / 0.053 / 0.050 | 0.581 / 0.044 / 0.042 / 0.045 |

## Table 6. U3: non-inferiority claimed at the noise-corrected boundary (size) and at a corrected ratio of 1 (power); GARCH(1,1)-t design, one ticker

| h | R3 with the true floor | R3 with M1's floor | R3 with M2's floor | R3 power, true floor | PR-1.3's raw ratio as first written | R2 at L_A (beside) | R1, in-fold blocks (beside) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.056 | 0.065 | 0.057 | 0.051 | 0.308 | 0.042 | 0.050 |
| 2 | 0.069 | 0.078 | 0.071 | 0.076 | 0.179 | 0.051 | 0.058 |
| 3 | 0.071 | 0.076 | 0.075 | 0.072 | 0.141 | 0.052 | 0.054 |
| 5 | 0.064 | 0.077 | 0.069 | 0.084 | 0.108 | 0.043 | 0.047 |
| 10 | 0.069 | 0.075 | 0.075 | 0.077 | 0.099 | 0.044 | 0.043 |
| 21 | 0.060 | 0.066 | 0.066 | 0.079 | 0.075 | 0.038 | 0.035 |
| 42 | 0.086 | 0.094 | 0.093 | 0.112 | 0.102 | 0.047 | 0.043 |
| 63 | 0.101 | 0.108 | 0.108 | 0.112 | 0.116 | 0.046 | 0.045 |

## Table 7. The proxy's noise floor: true value and the two estimators (bias, root mean squared error), per ticker

| DGP | h | true F_h | M1 bias | M1 RMSE | M2 bias | M2 RMSE |
| --- | --- | --- | --- | --- | --- | --- |
| garch | 1 | 1.5683 | -0.0729 | 0.2564 | -0.0023 | 0.0676 |
| garch | 2 | 0.8371 | -0.0773 | 0.2261 | -0.0232 | 0.0616 |
| garch | 3 | 0.6056 | -0.0788 | 0.2053 | -0.0352 | 0.0581 |
| garch | 5 | 0.4223 | -0.0825 | 0.1817 | -0.0519 | 0.0650 |
| garch | 10 | 0.2808 | -0.0868 | 0.1538 | -0.0726 | 0.0783 |
| garch | 21 | 0.1980 | -0.0878 | 0.1313 | -0.0852 | 0.0876 |
| garch | 42 | 0.1495 | -0.0834 | 0.1125 | -0.0874 | 0.0884 |
| garch | 63 | 0.1268 | -0.0768 | 0.1009 | -0.0821 | 0.0828 |
| sv | 1 | 1.5677 | 0.0467 | 0.2931 | 0.1466 | 0.1776 |
| sv | 2 | 0.8151 | 0.0469 | 0.2567 | 0.1250 | 0.1516 |
| sv | 3 | 0.5701 | 0.0469 | 0.2322 | 0.1096 | 0.1358 |
| sv | 5 | 0.3702 | 0.0456 | 0.2026 | 0.0920 | 0.1146 |
| sv | 10 | 0.2094 | 0.0426 | 0.1644 | 0.0707 | 0.0897 |
| sv | 21 | 0.1143 | 0.0385 | 0.1312 | 0.0518 | 0.0670 |
| sv | 42 | 0.0646 | 0.0329 | 0.1046 | 0.0364 | 0.0494 |
| sv | 63 | 0.0460 | 0.0304 | 0.0921 | 0.0296 | 0.0412 |

DR-9's choice: m2 (largest RMSE of F_1 over the two DGPs and both runs: {"m1": 0.2997, "m2": 0.1782}).

## Table 8. The model confidence set: the first equivalence test's rejection rate with four models of equal expected loss, read by DR-1 at each set's own level (bound 0.1134 at alpha_MCS 0.10, 0.0597 at 0.05, N 2,000)

| h | at alpha_MCS 0.10 (MC SE) | SIZE-OK at 0.10 | at 0.05 | SIZE-OK at 0.05 |
| --- | --- | --- | --- | --- |
| 1 | 0.093 (0.006) | yes | 0.047 | yes |
| 2 | 0.109 (0.007) | yes | 0.054 | yes |
| 3 | 0.122 (0.007) | no | 0.066 | no |
| 5 | 0.138 (0.008) | no | 0.067 | no |
| 10 | 0.144 (0.008) | no | 0.075 | no |
| 21 | 0.165 (0.008) | no | 0.085 | no |
| 42 | 0.194 (0.009) | no | 0.115 | no |
| 63 | 0.216 (0.009) | no | 0.126 | no |

## Table 9. E7: Cochran's Q across the five eval blocks under homogeneity (chi-square, 4 df, 5%)

| design | h | HC1 size | Bartlett size |
| --- | --- | --- | --- |
| t1_lb64 | 1 | 0.070 | 0.189 |
| t1_lb64 | 2 | 0.067 | 0.188 |
| t1_lb64 | 3 | 0.068 | 0.180 |
| t1_lb64 | 5 | 0.066 | 0.180 |
| t1_lb32 | 1 | 0.064 | 0.180 |
| t1_lb32 | 2 | 0.070 | 0.177 |
| t1_lb32 | 3 | 0.064 | 0.174 |
| t1_lb32 | 5 | 0.057 | 0.168 |

## Table 10. For the Overtoad, P1 (U1's test): size at the gross no-skill boundary per readout and horizon, largest / smallest over the four designs (runs A and B pooled, in-fold blocks)

| option | readout | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1, PR-1.3's statistic (as pre-registered) | light | 0.242 / 0.082 | 0.252 / 0.080 | 0.263 / 0.081 | 0.274 / 0.081 | 0.280 / 0.083 | 0.288 / 0.077 | 0.276 / 0.075 | 0.267 / 0.074 |
| 1, PR-1.3's statistic (as pre-registered) | heavy | 0.204 / 0.069 | 0.214 / 0.067 | 0.219 / 0.071 | 0.234 / 0.070 | 0.234 / 0.066 | 0.245 / 0.071 | 0.237 / 0.068 | 0.228 / 0.063 |
| 2, the proposal (later-block mean, last block left out) | light | 0.053 / 0.047 | 0.060 / 0.048 | 0.056 / 0.049 | 0.062 / 0.046 | 0.054 / 0.044 | 0.053 / 0.043 | 0.059 / 0.042 | 0.055 / 0.044 |
| 2, the proposal (later-block mean, last block left out) | heavy | 0.057 / 0.048 | 0.052 / 0.044 | 0.057 / 0.048 | 0.059 / 0.049 | 0.056 / 0.043 | 0.052 / 0.045 | 0.054 / 0.050 | 0.054 / 0.048 |
| (for reference) later-block mean, last block scored | light | 0.052 / 0.043 | 0.059 / 0.045 | 0.052 / 0.044 | 0.052 / 0.043 | 0.046 / 0.038 | 0.037 / 0.032 | 0.037 / 0.026 | 0.040 / 0.030 |
| (for reference) later-block mean, last block scored | heavy | 0.054 / 0.046 | 0.052 / 0.043 | 0.052 / 0.046 | 0.052 / 0.043 | 0.048 / 0.039 | 0.042 / 0.036 | 0.040 / 0.035 | 0.038 / 0.034 |

## Table 11. For the Overtoad, P2 (U2's null): size per readout and horizon, largest over the four designs (runs A and B pooled)

| option and route | readout | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1, forecast level: the ruled route per h | light | 0.061 | 0.060 | 0.056 | 0.056 | 0.059 | 0.053 | 0.048 | 0.046 |
| 1, forecast level: the ruled route per h | heavy | 0.056 | 0.054 | 0.055 | 0.052 | 0.054 | 0.050 | 0.048 | 0.043 |
| 2, method level: Bartlett at b = 1, critical value 3.764 (post hoc) | light | 0.094 | 0.103 | 0.109 | 0.114 | 0.119 | 0.116 | 0.110 | 0.124 |
| 2, method level: Bartlett at b = 1, critical value 3.764 (post hoc) | heavy | 0.074 | 0.070 | 0.076 | 0.072 | 0.069 | 0.070 | 0.074 | 0.084 |
| 2, method level: the route the decision rules select | light | 0.567 | 0.566 | 0.567 | 0.570 | 0.561 | 0.533 | 0.418 | 0.379 |
| 2, method level: the route the decision rules select | heavy | 0.156 | 0.161 | 0.168 | 0.173 | 0.182 | 0.154 | 0.139 | 0.132 |

Routes per h in Table 11: option 1, h 1 R2_L_2h; h 2 R1_nob; h 3 R1_nob; h 5 R1_nob; h 10 R1_nob; h 21 R1_nob; h 42 R1_nob; h 63 R1_nob; option 2's decision-rule route, h 1 R3_boot; h 2 R3_boot; h 3 R3_boot; h 5 R3_boot; h 10 R3_boot; h 21 R2_L_B; h 42 R2_L_B; h 63 R2_L_B.
