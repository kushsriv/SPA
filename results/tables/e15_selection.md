# E15: selection quality vs the brute-force optimum (real node states, FedCAST-v3 runs)

Exact selection problems from real node states. Ratio = excess removed by the method's K records / excess removed by the best K records (1.0 = optimal). 'opt' = share of instances where the method is optimal (ratio > 0.999). Nodes with more than 14 pending records give a random 14-record sub-problem (the rest stay unsent); every method is computed on the same instance.

| Setting | K | instances | greedy-value | opt | seq-greedy | opt | FedCAST-v4 | opt | FedCAST-v3 | opt | top-k | opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SynDrift | 1 | 600 | 1.000 | 100% | 1.000 | 100% | 1.000 | 100% | 0.997 | 97% | 0.423 | 38% |
| SynDrift | 2 | 600 | 0.985 | 86% | 0.996 | 99% | 0.996 | 99% | 0.982 | 81% | 0.511 | 18% |
| SynDrift | 4 | 600 | 0.975 | 63% | 0.995 | 98% | 0.995 | 98% | 0.965 | 55% | 0.557 | 5% |
| Pen-Digits (evolving) | 1 | 580 | 1.000 | 100% | 1.000 | 100% | 1.000 | 100% | 1.000 | 98% | -0.277 | 30% |
| Pen-Digits (evolving) | 2 | 576 | 0.967 | 81% | 0.997 | 99% | 0.997 | 99% | 0.955 | 80% | -0.067 | 13% |
| Pen-Digits (evolving) | 4 | 565 | 0.942 | 48% | 0.989 | 92% | 0.989 | 92% | 0.864 | 43% | 0.136 | 4% |
| NSL-KDD (evolving) | 1 | 518 | 1.000 | 100% | 1.000 | 100% | 1.000 | 100% | 0.998 | 98% | -1.116 | 38% |
| NSL-KDD (evolving) | 2 | 511 | 0.974 | 83% | 0.991 | 98% | 0.991 | 98% | 0.969 | 80% | -0.682 | 20% |
| NSL-KDD (evolving) | 4 | 500 | 0.963 | 58% | 0.989 | 96% | 0.989 | 96% | 0.725 | 47% | -0.475 | 6% |
| Gas (natural) | 1 | 562 | 1.000 | 100% | 1.000 | 100% | 1.000 | 100% | 1.000 | 99% | 0.378 | 41% |
| Gas (natural) | 2 | 557 | 0.981 | 84% | 0.999 | 100% | 0.999 | 100% | 0.983 | 83% | 0.464 | 20% |
| Gas (natural) | 4 | 554 | 0.973 | 60% | 0.997 | 97% | 0.997 | 97% | 0.968 | 56% | 0.523 | 7% |
| CoverType (natural) | 1 | 600 | 1.000 | 100% | 1.000 | 100% | 1.000 | 100% | 1.000 | 99% | -7.610 | 38% |
| CoverType (natural) | 2 | 600 | 0.984 | 86% | 0.997 | 99% | 0.991 | 99% | 0.787 | 85% | -5.881 | 17% |
| CoverType (natural) | 4 | 598 | 0.975 | 68% | 0.994 | 98% | 0.977 | 97% | -4.140 | 59% | -5.309 | 8% |
| Intel Lab (natural) | 1 | 598 | 1.000 | 100% | 1.000 | 100% | 1.000 | 100% | 1.000 | 99% | 0.304 | 43% |
| Intel Lab (natural) | 2 | 597 | 0.978 | 84% | 0.997 | 99% | 0.997 | 99% | 0.978 | 83% | 0.481 | 26% |
| Intel Lab (natural) | 4 | 595 | 0.966 | 57% | 0.994 | 98% | 0.994 | 98% | 0.942 | 54% | 0.596 | 9% |

**All settings**

| K | instances | greedy-value | seq-greedy | FedCAST-v4 | FedCAST-v3 | top-k |
|---|---|---|---|---|---|---|
| 1 | 3458 | 1.000 (100% opt) | 1.000 (100% opt) | 1.000 (100% opt) | 0.999 (98% opt) | -1.347 (38% opt) |
| 2 | 3441 | 0.978 (84% opt) | 0.996 (99% opt) | 0.995 (99% opt) | 0.941 (82% opt) | -0.890 (19% opt) |
| 4 | 3412 | 0.966 (59% opt) | 0.993 (97% opt) | 0.990 (96% opt) | 0.015 (53% opt) | -0.691 (7% opt) |

Worst instance: greedy-value -0.261, seq-greedy 0.082, fedcast-v4 -9.177, fedcast-v3 -2356.199, top-k -3075.852

Share of instances where the method makes the server *worse* (ratio < 0): greedy-value 0.0%, seq-greedy 0.0%, fedcast-v4 0.0%, fedcast-v3 0.7%, top-k 19.1%
