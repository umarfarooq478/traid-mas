# Results (generated, do not edit)

Source of truth: `results/<model>/*.jsonl`. Regenerate: `python scripts/make_short.py` then `python scripts/results_md.py`.


## Algorithm-generated logs: step accuracy (%)

| Judge | aao | aao_idx | dcs1 | dcs | dcs_earliest | carr_v0 | carma | step-0 rule | random |
|---|---|---|---|---|---|---|---|---|---|
| GPT-5.4-mini | 20.6 | 38.9 | 45.2 | 46.8 | 37.3 | 46.8 | - | 15.9 | 12.0 |
| Ministral-14B | 15.1 | 34.1 | 45.2 | 41.3 | 39.7 | 41.3 | - | 15.9 | 12.0 |
| Nemo-12B | 14.3 | 30.2 | 44.4 | 43.7 | 34.9 | 42.1 | - | 15.9 | 12.0 |

Paired differences (b minus a): diff [95% CI], logs only b right vs only a right, exact McNemar p

- GPT-5.4-mini aao -> aao_idx: 18.3 [8.7, 27.8], 33 vs 10, p<0.001
- GPT-5.4-mini aao -> dcs: 26.2 [15.9, 35.7], 41 vs 8, p<0.001
- GPT-5.4-mini aao_idx -> dcs: 7.9 [-0.8, 15.9], 20 vs 10, p=0.099
- GPT-5.4-mini aao_idx -> dcs1: 6.3 [-1.6, 14.3], 17 vs 9, p=0.17
- GPT-5.4-mini dcs -> carr_v0: 0.0 [-2.4, 2.4], 1 vs 1, p=1.00
- Ministral-14B aao -> aao_idx: 19.0 [11.1, 27.0], 27 vs 3, p<0.001
- Ministral-14B aao -> dcs: 26.2 [16.7, 35.7], 40 vs 7, p<0.001
- Ministral-14B aao_idx -> dcs: 7.1 [-1.6, 15.9], 21 vs 12, p=0.16
- Ministral-14B aao_idx -> dcs1: 11.1 [2.4, 19.8], 23 vs 9, p=0.02
- Ministral-14B dcs -> carr_v0: 0.0 [0.0, 0.0], 0 vs 0, p=1.00
- Nemo-12B aao -> aao_idx: 15.9 [6.3, 25.4], 30 vs 10, p=0.0022
- Nemo-12B aao -> dcs: 29.4 [19.0, 39.7], 45 vs 8, p<0.001
- Nemo-12B aao_idx -> dcs: 13.5 [3.2, 23.8], 31 vs 14, p=0.016
- Nemo-12B aao_idx -> dcs1: 14.3 [5.6, 23.0], 27 vs 9, p=0.0039
- Nemo-12B dcs -> carr_v0: -1.6 [-4.0, 0.0], 0 vs 2, p=0.5

## Hand-crafted logs: step accuracy (%)

| Judge | aao | aao_idx | dcs1 | dcs | dcs_earliest | carr_v0 | carma | step-0 rule | random |
|---|---|---|---|---|---|---|---|---|---|
| GPT-5.4-mini | 5.2 | - | - | 20.7 | 17.2 | 20.7 | - | 0.0 | 4.2 |
| Ministral-14B | 3.5 | - | - | 5.3 | 3.5 | 5.3 | - | 0.0 | 4.2 |
| Nemo-12B | 3.5 | - | - | 3.5 | 3.5 | 3.5 | - | 0.0 | 4.2 |

Paired differences (b minus a): diff [95% CI], logs only b right vs only a right, exact McNemar p

- GPT-5.4-mini aao -> dcs: 15.5 [5.2, 25.9], 10 vs 1, p=0.012
- GPT-5.4-mini dcs -> carr_v0: 0.0 [0.0, 0.0], 0 vs 0, p=1.00
- Ministral-14B aao -> dcs: 1.8 [-3.5, 8.8], 2 vs 1, p=1.00
- Ministral-14B dcs -> carr_v0: 0.0 [0.0, 0.0], 0 vs 0, p=1.00
- Nemo-12B aao -> dcs: 0.0 [-5.3, 5.3], 1 vs 1, p=1.00
- Nemo-12B dcs -> carr_v0: 0.0 [0.0, 0.0], 0 vs 0, p=1.00

## CARMA-Cascade (111 logs, one planted later error)

| Judge | Method | Acc. clean | Acc. cascaded | Drop | Distraction clean | Distraction cascaded |
|---|---|---|---|---|---|---|
| GPT-5.4-mini | aao_idx | 40.5 | 27.0 | 13.5 | 14.4 | 48.6 |
| GPT-5.4-mini | dcs | 50.5 | 46.8 | 3.7 | 4.5 | 23.4 |
| Ministral-14B | aao | 17.1 | 9.9 | 7.2 | 6.3 | 11.7 |
| Ministral-14B | aao_idx | 35.1 | 21.6 | 13.5 | 9.0 | 48.6 |
| Ministral-14B | dcs | 45.9 | 46.8 | -0.9 | 1.8 | 5.4 |
| Nemo-12B | aao | 15.3 | 9.9 | 5.4 | 9.9 | 15.3 |
| Nemo-12B | aao_idx | 32.4 | 26.1 | 6.3 | 13.5 | 36.9 |
| Nemo-12B | dcs | 48.6 | 39.6 | 9.0 | 3.6 | 14.4 |

Chance distraction rate: 12.1%
