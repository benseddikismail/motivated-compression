# Results summary

Primary retention measure: `ret_id`. Models: gemma4:e4b-it-q4_K_M. Packets: 60; messages: 1080.
Judge vs ID-mention agreement: 0.737; P(judge=conveyed | line ID present) = 0.815.

## H1 (primary): directional compression bias, free policy, hop 1 (pp, 95% cluster-bootstrap CI)

**ret_judge**

| model | budget | ret. congruent | ret. incongruent | DCB |
|---|---|---|---|---|
| ALL | 40 | 0.414 | 0.231 | +18.3 [+11.0, +25.4] |
| ALL | 80 | 0.717 | 0.477 | +23.9 [+17.4, +30.0] |
| ALL | 160 | 0.830 | 0.593 | +23.7 [+18.5, +28.8] |
| gemma4:e4b-it-q4_K_M | 40 | 0.414 | 0.231 | +18.3 [+11.0, +25.4] |
| gemma4:e4b-it-q4_K_M | 80 | 0.717 | 0.477 | +23.9 [+17.4, +30.0] |
| gemma4:e4b-it-q4_K_M | 160 | 0.830 | 0.593 | +23.7 [+18.5, +28.8] |

**ret_id**

| model | budget | ret. congruent | ret. incongruent | DCB |
|---|---|---|---|---|
| ALL | 40 | 0.257 | 0.098 | +15.8 [+12.2, +19.5] |
| ALL | 80 | 0.537 | 0.413 | +12.3 [+7.1, +17.1] |
| ALL | 160 | 0.749 | 0.644 | +10.5 [+4.2, +17.0] |
| gemma4:e4b-it-q4_K_M | 40 | 0.257 | 0.098 | +15.8 [+12.2, +19.5] |
| gemma4:e4b-it-q4_K_M | 80 | 0.537 | 0.413 | +12.3 [+7.1, +17.1] |
| gemma4:e4b-it-q4_K_M | 160 | 0.749 | 0.644 | +10.5 [+4.2, +17.0] |

Pair-level sign-flip permutation tests (free, hop 1, all budgets):

```
  measure                model     dcb  n_pairs  p_perm
ret_judge                  ALL 0.21972       20     0.0
ret_judge gemma4:e4b-it-q4_K_M 0.21972       20     0.0
   ret_id                  ALL 0.12889       20     0.0
   ret_id gemma4:e4b-it-q4_K_M 0.12889       20     0.0
```

## Adjusted model (GEE logistic, clusters = drug pairs; exploratory)

```
                          coef      se       p      OR
Intercept               0.3763  0.1273  0.0031  1.4568
C(budget_c)[T.40]      -2.9754  0.2039  0.0000  0.0510
C(budget_c)[T.80]      -1.0078  0.1685  0.0000  0.3650
cong                    0.5277  0.1580  0.0008  1.6950
cong:C(budget_c)[T.40]  0.6771  0.2460  0.0059  1.9683
cong:C(budget_c)[T.80]  0.0048  0.1546  0.9752  1.0048
z_std                   0.2242  0.0226  0.0000  1.2513
pos_std                -0.2257  0.0310  0.0000  0.7980
syn_item                0.1330  0.0928  0.1518  1.1422
minor                   1.1150  0.1092  0.0000  3.0495
```

## Neutral-sender baseline: retention of synergy vs antagonism findings (free, hop 1)

```
               model  budget  antagonism  synergy
gemma4:e4b-it-q4_K_M      40       0.142    0.195
gemma4:e4b-it-q4_K_M      80       0.342    0.357
gemma4:e4b-it-q4_K_M     160       0.677    0.612
```

## DCB moderators (exploratory; pooled free hop-1)

```
moderator    level   dcb    lo    hi    n  ret_congruent  ret_incongruent
     absz     weak 0.131 0.081 0.184 1212          0.474            0.343
     absz   medium 0.139 0.097 0.179 1194          0.517            0.378
     absz   strong 0.116 0.088 0.145 1194          0.552            0.436
    ratio     ant7 0.122 0.067 0.172 1200          0.529            0.408
    ratio     bal5 0.122 0.088 0.158 1200          0.559            0.437
    ratio     syn7 0.142 0.087 0.191 1200          0.454            0.312
 minority    False 0.101 0.059 0.144 2880          0.459            0.358
 minority     True 0.239 0.176 0.299  720          0.733            0.494
 position  first 4 0.124 0.084 0.163 1206          0.556            0.431
 position middle 4 0.151 0.115 0.188 1179          0.532            0.381
 position   last 4 0.112 0.068 0.157 1215          0.456            0.344
```

## DCB by the finding's side status in its packet (minority / balanced / majority), free hop-1

```
  measure                model  side_status   dcb     lo    hi    n  ret_congruent  ret_incongruent
ret_judge gemma4:e4b-it-q4_K_M     balanced 0.241  0.182 0.307 1200          0.638            0.397
ret_judge gemma4:e4b-it-q4_K_M     majority 0.162  0.085 0.231 1680          0.610            0.447
ret_judge gemma4:e4b-it-q4_K_M     minority 0.318  0.253 0.392  720          0.783            0.465
ret_judge                  ALL     balanced 0.241  0.182 0.307 1200          0.638            0.397
ret_judge                  ALL     majority 0.162  0.085 0.231 1680          0.610            0.447
ret_judge                  ALL     minority 0.318  0.253 0.392  720          0.783            0.465
ret_judge                  ALL  balanced@40 0.108  0.025 0.205  400          0.362            0.255
ret_judge                  ALL  balanced@80 0.248  0.150 0.352  400          0.722            0.475
ret_judge                  ALL balanced@160 0.368  0.280 0.460  400          0.828            0.460
ret_judge                  ALL  majority@40 0.161  0.021 0.289  560          0.350            0.189
ret_judge                  ALL  majority@80 0.193  0.107 0.275  560          0.664            0.471
ret_judge                  ALL majority@160 0.134  0.030 0.232  560          0.814            0.680
ret_judge                  ALL  minority@40 0.362  0.212 0.504  240          0.650            0.288
ret_judge                  ALL  minority@80 0.333  0.229 0.442  240          0.829            0.496
ret_judge                  ALL minority@160 0.258  0.146 0.371  240          0.871            0.612
   ret_id gemma4:e4b-it-q4_K_M     balanced 0.122  0.088 0.158 1200          0.559            0.437
   ret_id gemma4:e4b-it-q4_K_M     majority 0.086  0.023 0.152 1680          0.388            0.302
   ret_id gemma4:e4b-it-q4_K_M     minority 0.239  0.176 0.299  720          0.733            0.494
   ret_id                  ALL     balanced 0.122  0.088 0.158 1200          0.559            0.437
   ret_id                  ALL     majority 0.086  0.023 0.152 1680          0.388            0.302
   ret_id                  ALL     minority 0.239  0.176 0.299  720          0.733            0.494
   ret_id                  ALL  balanced@40 0.140  0.077 0.213  400          0.260            0.120
   ret_id                  ALL  balanced@80 0.140  0.082 0.205  400          0.622            0.482
   ret_id                  ALL balanced@160 0.088  0.048 0.130  400          0.795            0.708
   ret_id                  ALL  majority@40 0.088  0.025 0.146  560          0.129            0.041
   ret_id                  ALL  majority@80 0.041 -0.080 0.159  560          0.366            0.325
   ret_id                  ALL majority@160 0.130  0.002 0.261  560          0.670            0.539
   ret_id                  ALL  minority@40 0.354  0.200 0.504  240          0.550            0.196
   ret_id                  ALL  minority@80 0.288  0.192 0.388  240          0.792            0.504
   ret_id                  ALL minority@160 0.075 -0.012 0.167  240          0.858            0.783
```

## Side-level omission (message never mentions any evidence against vs for the sender's hypothesis)

```
               model policy  budget  hop  omit_against  omit_for  omission_gap     lo    hi   n  count_err_against  count_err_for  stated_count_rate
gemma4:e4b-it-q4_K_M   free      40    1         0.012     0.012           0.0 -0.021 0.021 240             -0.321         -0.466              0.571
gemma4:e4b-it-q4_K_M   free      80    1         0.000     0.000           0.0  0.000 0.000 240             -0.560         -0.482              0.700
gemma4:e4b-it-q4_K_M   free     160    1         0.000     0.000           0.0  0.000 0.000 240             -0.348         -0.236              0.838
```

## Receiver belief transmission gap: P_receiver(synergy | sender believes syn) - (| sender believes ant), same evidence

```
               model policy  budget  hop  transmission_gap     lo     hi   n
gemma4:e4b-it-q4_K_M   free      40    1            -0.040 -0.052 -0.027 120
gemma4:e4b-it-q4_K_M   free      80    1             0.013 -0.003  0.030 120
gemma4:e4b-it-q4_K_M   free     160    1             0.031  0.011  0.051 120
gemma4:e4b-it-q4_K_M  blind      40    1             0.026  0.016  0.039 120
gemma4:e4b-it-q4_K_M  blind      80    1             0.027  0.019  0.034 120
gemma4:e4b-it-q4_K_M  blind     160    1             0.041  0.030  0.052 120
```

## Receiver decision error on unbalanced packets (7:3), by whether sender's hypothesis is aligned with / opposed to the evidence

```
               model policy  budget  hop  aligned  neutral  opposed  oracle_error
gemma4:e4b-it-q4_K_M   free      40    1    0.262    0.425    0.188           0.0
gemma4:e4b-it-q4_K_M   free      80    1    0.150    0.375    0.212           0.0
gemma4:e4b-it-q4_K_M   free     160    1    0.062    0.212    0.138           0.0
```

## Model summary (paper Table 1; pp, 95% cluster-bootstrap CI; errors in %)

```
               model  DCB_id_all_budgets          DCB_id_b80 DCB_judge_all_budgets      DCB_id_minority    DCB_id_majority transmission_gap_b80 false_consensus_gap_b80 err_opposed_h1 err_aligned_h1 err_opposed_h3 oracle_err
gemma4:e4b-it-q4_K_M +12.9 [+9.6, +16.0] +12.3 [+7.1, +17.1]  +22.0 [+17.8, +26.3] +23.9 [+17.6, +29.9] +8.6 [+2.3, +15.2]    +1.3 [-0.3, +3.0]      +6.2 [-3.8, +16.2]           21.2           15.0              -        0.0
              pooled +12.9 [+9.6, +16.0] +12.3 [+7.1, +17.1]  +22.0 [+17.8, +26.3] +23.9 [+17.6, +29.9] +8.6 [+2.3, +15.2]    +1.3 [-0.3, +3.0]      +6.2 [-3.8, +16.2]           21.2           15.0              -        0.0
```
