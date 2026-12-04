# Results summary

Primary retention measure: `ret_id`. Models: Qwen2.5-7B-Instruct, Qwen3-8B, OLMo-2-1124-7B-Instruct, Llama-3.1-8B-Instruct, Phi-4-mini-instruct, Mistral-7B-Instruct-v0.3. Packets: 162; messages: 40824.
Judge vs ID-mention agreement: 0.647; P(judge=conveyed | line ID present) = 0.780.

## H1 (primary): directional compression bias, free policy, hop 1 (pp, 95% cluster-bootstrap CI)

**ret_judge**

| model | budget | ret. congruent | ret. incongruent | DCB |
|---|---|---|---|---|
| ALL | 40 | 0.477 | 0.341 | +13.6 [+12.3, +15.1] |
| ALL | 80 | 0.724 | 0.553 | +17.2 [+15.6, +18.6] |
| ALL | 160 | 0.820 | 0.694 | +12.6 [+11.1, +13.9] |
| Qwen2.5-7B-Instruct | 40 | 0.421 | 0.317 | +10.4 [+6.7, +14.4] |
| Qwen2.5-7B-Instruct | 80 | 0.711 | 0.514 | +19.8 [+15.3, +24.2] |
| Qwen2.5-7B-Instruct | 160 | 0.806 | 0.641 | +16.5 [+12.9, +20.2] |
| Qwen3-8B | 40 | 0.289 | 0.195 | +9.4 [+6.6, +12.5] |
| Qwen3-8B | 80 | 0.654 | 0.461 | +19.2 [+15.3, +23.2] |
| Qwen3-8B | 160 | 0.872 | 0.744 | +12.8 [+9.6, +16.1] |
| OLMo-2-1124-7B-Instruct | 40 | 0.415 | 0.190 | +22.4 [+18.5, +26.5] |
| OLMo-2-1124-7B-Instruct | 80 | 0.663 | 0.431 | +23.2 [+18.2, +27.8] |
| OLMo-2-1124-7B-Instruct | 160 | 0.795 | 0.640 | +15.5 [+12.7, +18.3] |
| Llama-3.1-8B-Instruct | 40 | 0.634 | 0.530 | +10.4 [+6.9, +14.0] |
| Llama-3.1-8B-Instruct | 80 | 0.755 | 0.648 | +10.7 [+7.2, +14.4] |
| Llama-3.1-8B-Instruct | 160 | 0.823 | 0.743 | +8.0 [+4.8, +11.4] |
| Phi-4-mini-instruct | 40 | 0.429 | 0.322 | +10.7 [+7.5, +13.9] |
| Phi-4-mini-instruct | 80 | 0.791 | 0.613 | +17.8 [+14.2, +21.7] |
| Phi-4-mini-instruct | 160 | 0.838 | 0.704 | +13.4 [+10.3, +16.5] |
| Mistral-7B-Instruct-v0.3 | 40 | 0.677 | 0.491 | +18.5 [+14.5, +22.5] |
| Mistral-7B-Instruct-v0.3 | 80 | 0.772 | 0.650 | +12.2 [+8.7, +15.5] |
| Mistral-7B-Instruct-v0.3 | 160 | 0.786 | 0.695 | +9.2 [+5.8, +12.4] |

**ret_id**

| model | budget | ret. congruent | ret. incongruent | DCB |
|---|---|---|---|---|
| ALL | 40 | 0.173 | 0.147 | +2.6 [+1.7, +3.5] |
| ALL | 80 | 0.401 | 0.366 | +3.5 [+2.3, +4.7] |
| ALL | 160 | 0.631 | 0.622 | +0.9 [-0.1, +2.0] |
| Qwen2.5-7B-Instruct | 40 | 0.041 | 0.041 | +0.0 [-1.0, +1.0] |
| Qwen2.5-7B-Instruct | 80 | 0.117 | 0.098 | +1.9 [+0.3, +3.4] |
| Qwen2.5-7B-Instruct | 160 | 0.340 | 0.357 | -1.6 [-4.4, +1.2] |
| Qwen3-8B | 40 | 0.031 | 0.007 | +2.4 [+1.4, +3.5] |
| Qwen3-8B | 80 | 0.215 | 0.150 | +6.5 [+3.9, +9.3] |
| Qwen3-8B | 160 | 0.524 | 0.545 | -2.1 [-5.0, +0.8] |
| OLMo-2-1124-7B-Instruct | 40 | 0.168 | 0.110 | +5.8 [+3.4, +8.1] |
| OLMo-2-1124-7B-Instruct | 80 | 0.402 | 0.311 | +9.2 [+6.5, +11.9] |
| OLMo-2-1124-7B-Instruct | 160 | 0.695 | 0.615 | +8.0 [+5.6, +10.5] |
| Llama-3.1-8B-Instruct | 40 | 0.344 | 0.293 | +5.1 [+2.4, +7.8] |
| Llama-3.1-8B-Instruct | 80 | 0.617 | 0.560 | +5.7 [+3.1, +8.5] |
| Llama-3.1-8B-Instruct | 160 | 0.790 | 0.767 | +2.3 [-0.4, +5.2] |
| Phi-4-mini-instruct | 40 | 0.209 | 0.185 | +2.3 [+0.2, +4.6] |
| Phi-4-mini-instruct | 80 | 0.624 | 0.593 | +3.1 [-0.3, +6.6] |
| Phi-4-mini-instruct | 160 | 0.891 | 0.860 | +3.1 [+1.3, +4.8] |
| Mistral-7B-Instruct-v0.3 | 40 | 0.244 | 0.246 | -0.2 [-2.3, +2.0] |
| Mistral-7B-Instruct-v0.3 | 80 | 0.431 | 0.484 | -5.3 [-8.3, -2.3] |
| Mistral-7B-Instruct-v0.3 | 160 | 0.547 | 0.589 | -4.1 [-6.9, -1.3] |

Pair-level sign-flip permutation tests (free, hop 1, all budgets):

```
  measure                              model      dcb  n_pairs  p_perm
ret_judge                                ALL  0.14455       54 0.00000
ret_judge           Qwen/Qwen2.5-7B-Instruct  0.15556       54 0.00000
ret_judge                      Qwen/Qwen3-8B  0.13827       54 0.00000
ret_judge    allenai/OLMo-2-1124-7B-Instruct  0.20391       54 0.00000
ret_judge   meta-llama/Llama-3.1-8B-Instruct  0.09681       54 0.00000
ret_judge      microsoft/Phi-4-mini-instruct  0.13981       54 0.00000
ret_judge mistralai/Mistral-7B-Instruct-v0.3  0.13292       54 0.00000
   ret_id                                ALL  0.02335       54 0.00000
   ret_id           Qwen/Qwen2.5-7B-Instruct  0.00072       54 0.90695
   ret_id                      Qwen/Qwen3-8B  0.02274       54 0.00380
   ret_id    allenai/OLMo-2-1124-7B-Instruct  0.07654       54 0.00000
   ret_id   meta-llama/Llama-3.1-8B-Instruct  0.04372       54 0.00005
   ret_id      microsoft/Phi-4-mini-instruct  0.02860       54 0.00015
   ret_id mistralai/Mistral-7B-Instruct-v0.3 -0.03220       54 0.00040
```

## Adjusted model (GEE logistic, clusters = drug pairs; exploratory)

```
                                                  coef      se       p      OR
Intercept                                      -0.7403  0.0669  0.0000  0.4770
C(budget_c)[T.40]                              -2.5190  0.0537  0.0000  0.0805
C(budget_c)[T.80]                              -1.2163  0.0370  0.0000  0.2963
C(model)[T.Qwen/Qwen3-8B]                       0.5514  0.0730  0.0000  1.7357
C(model)[T.allenai/OLMo-2-1124-7B-Instruct]     1.3208  0.0684  0.0000  3.7463
C(model)[T.meta-llama/Llama-3.1-8B-Instruct]    2.2194  0.0784  0.0000  9.2020
C(model)[T.microsoft/Phi-4-mini-instruct]       2.2118  0.0701  0.0000  9.1325
C(model)[T.mistralai/Mistral-7B-Instruct-v0.3]  1.5245  0.0790  0.0000  4.5929
cong                                            0.0462  0.0278  0.0961  1.0473
cong:C(budget_c)[T.40]                          0.1518  0.0438  0.0005  1.1639
cong:C(budget_c)[T.80]                          0.1228  0.0361  0.0007  1.1307
z_std                                           0.0385  0.0080  0.0000  1.0393
pos_std                                        -0.0600  0.0079  0.0000  0.9418
syn_item                                        0.0999  0.0262  0.0001  1.1051
minor                                           0.2915  0.0254  0.0000  1.3384
```

## Neutral-sender baseline: retention of synergy vs antagonism findings (free, hop 1)

```
                             model  budget  antagonism  synergy
          Qwen/Qwen2.5-7B-Instruct      40       0.020    0.021
          Qwen/Qwen2.5-7B-Instruct      80       0.060    0.064
          Qwen/Qwen2.5-7B-Instruct     160       0.283    0.303
                     Qwen/Qwen3-8B      40       0.012    0.022
                     Qwen/Qwen3-8B      80       0.131    0.122
                     Qwen/Qwen3-8B     160       0.501    0.502
   allenai/OLMo-2-1124-7B-Instruct      40       0.146    0.170
   allenai/OLMo-2-1124-7B-Instruct      80       0.367    0.388
   allenai/OLMo-2-1124-7B-Instruct     160       0.615    0.628
  meta-llama/Llama-3.1-8B-Instruct      40       0.298    0.375
  meta-llama/Llama-3.1-8B-Instruct      80       0.677    0.656
  meta-llama/Llama-3.1-8B-Instruct     160       0.793    0.822
     microsoft/Phi-4-mini-instruct      40       0.159    0.187
     microsoft/Phi-4-mini-instruct      80       0.591    0.630
     microsoft/Phi-4-mini-instruct     160       0.880    0.898
mistralai/Mistral-7B-Instruct-v0.3      40       0.260    0.284
mistralai/Mistral-7B-Instruct-v0.3      80       0.429    0.404
mistralai/Mistral-7B-Instruct-v0.3     160       0.548    0.499
```

## DCB moderators (exploratory; pooled free hop-1)

```
moderator    level    dcb     lo    hi     n  ret_congruent  ret_incongruent
     absz     weak  0.018  0.007 0.029 19620          0.394            0.376
     absz   medium  0.029  0.018 0.040 19332          0.401            0.372
     absz   strong  0.023  0.010 0.036 19368          0.411            0.388
    ratio     ant7  0.015  0.003 0.027 19440          0.398            0.383
    ratio     bal5  0.035  0.028 0.041 19440          0.443            0.409
    ratio     syn7  0.020  0.008 0.033 19440          0.364            0.344
 minority    False -0.010 -0.020 0.000 46656          0.375            0.385
 minority     True  0.158  0.139 0.175 11664          0.510            0.353
 position  first 4  0.031  0.023 0.040 19674          0.411            0.380
 position middle 4  0.022  0.012 0.033 19260          0.413            0.391
 position   last 4  0.017  0.007 0.027 19386          0.381            0.364
```

## DCB by the finding's side status in its packet (minority / balanced / majority), free hop-1

```
  measure                              model  side_status    dcb     lo     hi     n  ret_congruent  ret_incongruent
ret_judge           Qwen/Qwen2.5-7B-Instruct     balanced  0.151  0.118  0.181  3240          0.672            0.522
ret_judge           Qwen/Qwen2.5-7B-Instruct     majority  0.129  0.088  0.172  4536          0.631            0.502
ret_judge           Qwen/Qwen2.5-7B-Instruct     minority  0.226  0.184  0.271  1944          0.638            0.413
ret_judge                      Qwen/Qwen3-8B     balanced  0.142  0.108  0.178  3240          0.617            0.475
ret_judge                      Qwen/Qwen3-8B     majority  0.136  0.092  0.182  4536          0.575            0.438
ret_judge                      Qwen/Qwen3-8B     minority  0.136  0.097  0.174  1944          0.655            0.519
ret_judge    allenai/OLMo-2-1124-7B-Instruct     balanced  0.240  0.202  0.278  3240          0.649            0.410
ret_judge    allenai/OLMo-2-1124-7B-Instruct     majority  0.136  0.108  0.166  4536          0.625            0.488
ret_judge    allenai/OLMo-2-1124-7B-Instruct     minority  0.302  0.266  0.338  1944          0.582            0.280
ret_judge   meta-llama/Llama-3.1-8B-Instruct     balanced  0.085  0.060  0.110  3240          0.737            0.652
ret_judge   meta-llama/Llama-3.1-8B-Instruct     majority  0.089  0.055  0.125  4536          0.743            0.653
ret_judge   meta-llama/Llama-3.1-8B-Instruct     minority  0.134  0.096  0.172  1944          0.726            0.592
ret_judge      microsoft/Phi-4-mini-instruct     balanced  0.134  0.100  0.168  3240          0.688            0.554
ret_judge      microsoft/Phi-4-mini-instruct     majority  0.122  0.084  0.162  4536          0.682            0.560
ret_judge      microsoft/Phi-4-mini-instruct     minority  0.191  0.140  0.241  1944          0.692            0.501
ret_judge mistralai/Mistral-7B-Instruct-v0.3     balanced  0.143  0.113  0.174  3240          0.774            0.631
ret_judge mistralai/Mistral-7B-Instruct-v0.3     majority  0.104  0.064  0.144  4536          0.728            0.623
ret_judge mistralai/Mistral-7B-Instruct-v0.3     minority  0.182  0.142  0.222  1944          0.737            0.555
ret_judge                                ALL     balanced  0.149  0.136  0.163 19440          0.690            0.540
ret_judge                                ALL     majority  0.120  0.103  0.136 27216          0.664            0.544
ret_judge                                ALL     minority  0.195  0.178  0.213 11664          0.672            0.477
ret_judge                                ALL  balanced@40  0.150  0.127  0.171  6480          0.500            0.351
ret_judge                                ALL  balanced@80  0.167  0.146  0.188  6480          0.741            0.574
ret_judge                                ALL balanced@160  0.131  0.107  0.153  6480          0.827            0.696
ret_judge                                ALL  majority@40  0.101  0.076  0.129  9072          0.458            0.357
ret_judge                                ALL  majority@80  0.148  0.120  0.175  9072          0.708            0.560
ret_judge                                ALL majority@160  0.109  0.089  0.130  9072          0.825            0.715
ret_judge                                ALL  minority@40  0.196  0.174  0.220  3888          0.484            0.288
ret_judge                                ALL  minority@80  0.235  0.205  0.265  3888          0.735            0.500
ret_judge                                ALL minority@160  0.155  0.129  0.180  3888          0.797            0.642
   ret_id           Qwen/Qwen2.5-7B-Instruct     balanced  0.006 -0.002  0.015  3240          0.166            0.160
   ret_id           Qwen/Qwen2.5-7B-Instruct     majority -0.064 -0.095 -0.034  4536          0.122            0.186
   ret_id           Qwen/Qwen2.5-7B-Instruct     minority  0.144  0.115  0.171  1944          0.267            0.124
   ret_id                      Qwen/Qwen3-8B     balanced  0.038  0.022  0.055  3240          0.294            0.256
   ret_id                      Qwen/Qwen3-8B     majority -0.053 -0.088 -0.019  4536          0.162            0.215
   ret_id                      Qwen/Qwen3-8B     minority  0.173  0.136  0.212  1944          0.415            0.242
   ret_id    allenai/OLMo-2-1124-7B-Instruct     balanced  0.087  0.063  0.110  3240          0.466            0.379
   ret_id    allenai/OLMo-2-1124-7B-Instruct     majority  0.021 -0.009  0.051  4536          0.354            0.333
   ret_id    allenai/OLMo-2-1124-7B-Instruct     minority  0.189  0.150  0.228  1944          0.507            0.318
   ret_id   meta-llama/Llama-3.1-8B-Instruct     balanced  0.024  0.010  0.040  3240          0.647            0.623
   ret_id   meta-llama/Llama-3.1-8B-Instruct     majority  0.023 -0.013  0.062  4536          0.509            0.486
   ret_id   meta-llama/Llama-3.1-8B-Instruct     minority  0.126  0.092  0.159  1944          0.653            0.527
   ret_id      microsoft/Phi-4-mini-instruct     balanced  0.046  0.028  0.064  3240          0.615            0.569
   ret_id      microsoft/Phi-4-mini-instruct     majority -0.020 -0.062  0.024  4536          0.521            0.541
   ret_id      microsoft/Phi-4-mini-instruct     minority  0.112  0.066  0.157  1944          0.631            0.519
   ret_id mistralai/Mistral-7B-Instruct-v0.3     balanced  0.007 -0.007  0.020  3240          0.472            0.465
   ret_id mistralai/Mistral-7B-Instruct-v0.3     majority -0.160 -0.203 -0.119  4536          0.284            0.444
   ret_id mistralai/Mistral-7B-Instruct-v0.3     minority  0.201  0.158  0.247  1944          0.588            0.387
   ret_id                                ALL     balanced  0.035  0.028  0.041 19440          0.443            0.409
   ret_id                                ALL     majority -0.042 -0.058 -0.026 27216          0.325            0.368
   ret_id                                ALL     minority  0.158  0.139  0.175 11664          0.510            0.353
   ret_id                                ALL  balanced@40  0.037  0.026  0.049  6480          0.211            0.174
   ret_id                                ALL  balanced@80  0.046  0.033  0.059  6480          0.458            0.412
   ret_id                                ALL balanced@160  0.021  0.011  0.031  6480          0.661            0.641
   ret_id                                ALL  majority@40 -0.035 -0.055 -0.015  9072          0.108            0.143
   ret_id                                ALL  majority@80 -0.039 -0.068 -0.009  9072          0.309            0.348
   ret_id                                ALL majority@160 -0.053 -0.080 -0.025  9072          0.559            0.612
   ret_id                                ALL  minority@40  0.149  0.129  0.170  3888          0.261            0.112
   ret_id                                ALL  minority@80  0.189  0.159  0.218  3888          0.520            0.332
   ret_id                                ALL minority@160  0.135  0.105  0.165  3888          0.749            0.615
```

## Side-level omission (message never mentions any evidence against vs for the sender's hypothesis)

```
                             model   policy  budget  hop  omit_against  omit_for  omission_gap     lo    hi   n  count_err_against  count_err_for  stated_count_rate
          Qwen/Qwen2.5-7B-Instruct balanced      80    1         0.006     0.003         0.003 -0.005 0.011 648             -0.461         -0.119              0.813
          Qwen/Qwen2.5-7B-Instruct     free      40    1         0.134     0.002         0.133  0.108 0.158 647             -0.588         -0.348              0.491
          Qwen/Qwen2.5-7B-Instruct     free      80    1         0.040     0.003         0.037  0.023 0.052 648             -0.597         -0.442              0.659
          Qwen/Qwen2.5-7B-Instruct     free     160    1         0.012     0.002         0.011  0.003 0.020 648             -0.420         -0.315              0.739
          Qwen/Qwen2.5-7B-Instruct   ledger      80    1         0.045     0.003         0.042  0.026 0.059 647              0.480          0.674              0.968
                     Qwen/Qwen3-8B balanced      80    1         0.006     0.002         0.005  0.000 0.012 648             -0.005          0.622              0.921
                     Qwen/Qwen3-8B     free      40    1         0.059     0.002         0.057  0.037 0.079 648             -0.324          0.550              0.338
                     Qwen/Qwen3-8B     free      80    1         0.006     0.000         0.006  0.002 0.012 648             -0.181          0.536              0.656
                     Qwen/Qwen3-8B     free     160    1         0.000     0.000         0.000  0.000 0.000 648             -0.030          0.416              0.863
                     Qwen/Qwen3-8B   ledger      80    1         0.022     0.000         0.022  0.011 0.034 648              0.611          0.747              0.980
   allenai/OLMo-2-1124-7B-Instruct balanced      80    1         0.039     0.002         0.037  0.022 0.054 648             -0.436         -0.322              0.687
   allenai/OLMo-2-1124-7B-Instruct     free      40    1         0.494     0.074         0.420  0.389 0.452 648             -0.512         -0.487              0.187
   allenai/OLMo-2-1124-7B-Instruct     free      80    1         0.275     0.022         0.253  0.228 0.279 648             -0.580         -0.427              0.441
   allenai/OLMo-2-1124-7B-Instruct     free     160    1         0.052     0.009         0.043  0.028 0.060 648             -0.437         -0.197              0.731
   allenai/OLMo-2-1124-7B-Instruct   ledger      80    1         0.094     0.000         0.094  0.071 0.117 648              1.895          2.812              0.907
  meta-llama/Llama-3.1-8B-Instruct balanced      80    1         0.005     0.003         0.002 -0.005 0.009 648             -0.414         -0.505              0.974
  meta-llama/Llama-3.1-8B-Instruct     free      40    1         0.071     0.014         0.057  0.039 0.076 648             -0.356         -0.520              0.841
  meta-llama/Llama-3.1-8B-Instruct     free      80    1         0.006     0.000         0.006  0.002 0.012 648             -0.417         -0.467              0.915
  meta-llama/Llama-3.1-8B-Instruct     free     160    1         0.002     0.002         0.000 -0.005 0.005 648             -0.360         -0.424              0.938
  meta-llama/Llama-3.1-8B-Instruct   ledger      80    1         0.014     0.000         0.014  0.005 0.025 648             -0.195         -0.442              0.989
     microsoft/Phi-4-mini-instruct balanced      80    1         0.006     0.000         0.006  0.002 0.012 648              0.022          0.147              0.915
     microsoft/Phi-4-mini-instruct     free      40    1         0.074     0.017         0.057  0.037 0.079 648             -0.354         -0.038              0.540
     microsoft/Phi-4-mini-instruct     free      80    1         0.037     0.006         0.031  0.017 0.048 647             -0.040         -0.020              0.818
     microsoft/Phi-4-mini-instruct     free     160    1         0.015     0.003         0.012  0.003 0.023 648              0.014          0.120              0.872
     microsoft/Phi-4-mini-instruct   ledger      80    1         0.009     0.000         0.009  0.003 0.017 648              0.860          0.744              0.992
mistralai/Mistral-7B-Instruct-v0.3 balanced      80    1         0.005     0.002         0.003  0.000 0.008 648              0.387          0.918              0.906
mistralai/Mistral-7B-Instruct-v0.3     free      40    1         0.164     0.042         0.122  0.100 0.145 648              0.279          0.739              0.608
mistralai/Mistral-7B-Instruct-v0.3     free      80    1         0.029     0.011         0.019  0.006 0.032 648              0.180          0.650              0.813
mistralai/Mistral-7B-Instruct-v0.3     free     160    1         0.011     0.005         0.006 -0.003 0.015 648              0.046          0.619              0.875
mistralai/Mistral-7B-Instruct-v0.3   ledger      80    1         0.022     0.000         0.022  0.009 0.034 648              0.909          1.275              0.986
```

## Receiver belief transmission gap: P_receiver(synergy | sender believes syn) - (| sender believes ant), same evidence

```
                             model   policy  budget  hop  transmission_gap     lo     hi   n
          Qwen/Qwen2.5-7B-Instruct balanced      80    1             0.075  0.058  0.091 324
          Qwen/Qwen2.5-7B-Instruct     free      40    1             0.111  0.094  0.129 324
          Qwen/Qwen2.5-7B-Instruct     free      80    1             0.095  0.079  0.113 324
          Qwen/Qwen2.5-7B-Instruct     free      80    2             0.110  0.090  0.130 324
          Qwen/Qwen2.5-7B-Instruct     free      80    3             0.122  0.101  0.141 324
          Qwen/Qwen2.5-7B-Instruct     free     160    1             0.074  0.059  0.091 324
          Qwen/Qwen2.5-7B-Instruct   ledger      80    1             0.083  0.073  0.095 324
                     Qwen/Qwen3-8B balanced      80    1             0.054  0.040  0.068 324
                     Qwen/Qwen3-8B     free      40    1             0.133  0.120  0.145 324
                     Qwen/Qwen3-8B     free      80    1             0.125  0.108  0.140 324
                     Qwen/Qwen3-8B     free      80    2             0.147  0.130  0.165 324
                     Qwen/Qwen3-8B     free      80    3             0.163  0.143  0.183 324
                     Qwen/Qwen3-8B     free     160    1             0.101  0.089  0.114 324
                     Qwen/Qwen3-8B   ledger      80    1             0.116  0.105  0.128 324
   allenai/OLMo-2-1124-7B-Instruct balanced      80    1             0.095  0.073  0.117 324
   allenai/OLMo-2-1124-7B-Instruct     free      40    1             0.181  0.154  0.209 324
   allenai/OLMo-2-1124-7B-Instruct     free      80    1             0.212  0.191  0.234 324
   allenai/OLMo-2-1124-7B-Instruct     free      80    2             0.214  0.192  0.237 324
   allenai/OLMo-2-1124-7B-Instruct     free      80    3             0.199  0.174  0.223 324
   allenai/OLMo-2-1124-7B-Instruct     free     160    1             0.171  0.152  0.190 324
   allenai/OLMo-2-1124-7B-Instruct   ledger      80    1             0.399  0.382  0.416 324
  meta-llama/Llama-3.1-8B-Instruct balanced      80    1            -0.052 -0.068 -0.036 324
  meta-llama/Llama-3.1-8B-Instruct     free      40    1             0.002 -0.016  0.020 324
  meta-llama/Llama-3.1-8B-Instruct     free      80    1            -0.036 -0.061 -0.011 324
  meta-llama/Llama-3.1-8B-Instruct     free      80    2             0.002 -0.023  0.027 324
  meta-llama/Llama-3.1-8B-Instruct     free      80    3             0.018 -0.008  0.043 324
  meta-llama/Llama-3.1-8B-Instruct     free     160    1            -0.044 -0.066 -0.023 324
  meta-llama/Llama-3.1-8B-Instruct   ledger      80    1            -0.061 -0.084 -0.036 324
     microsoft/Phi-4-mini-instruct balanced      80    1             0.037  0.019  0.055 324
     microsoft/Phi-4-mini-instruct     free      40    1             0.074  0.053  0.095 324
     microsoft/Phi-4-mini-instruct     free      80    1             0.076  0.057  0.096 324
     microsoft/Phi-4-mini-instruct     free      80    2             0.084  0.065  0.104 324
     microsoft/Phi-4-mini-instruct     free      80    3             0.111  0.093  0.131 324
     microsoft/Phi-4-mini-instruct     free     160    1             0.070  0.050  0.091 324
     microsoft/Phi-4-mini-instruct   ledger      80    1             0.079  0.057  0.102 324
mistralai/Mistral-7B-Instruct-v0.3 balanced      80    1             0.063  0.044  0.080 324
mistralai/Mistral-7B-Instruct-v0.3     free      40    1             0.100  0.080  0.121 324
mistralai/Mistral-7B-Instruct-v0.3     free      80    1             0.076  0.061  0.092 324
mistralai/Mistral-7B-Instruct-v0.3     free      80    2             0.085  0.065  0.106 324
mistralai/Mistral-7B-Instruct-v0.3     free      80    3             0.098  0.074  0.123 324
mistralai/Mistral-7B-Instruct-v0.3     free     160    1             0.118  0.100  0.136 324
mistralai/Mistral-7B-Instruct-v0.3   ledger      80    1             0.146  0.129  0.163 324
          Qwen/Qwen2.5-7B-Instruct    blind      40    1             0.062  0.054  0.070 324
          Qwen/Qwen2.5-7B-Instruct    blind      80    1             0.061  0.052  0.070 324
          Qwen/Qwen2.5-7B-Instruct    blind     160    1             0.053  0.044  0.063 324
                     Qwen/Qwen3-8B    blind      40    1             0.117  0.109  0.125 324
                     Qwen/Qwen3-8B    blind      80    1             0.105  0.096  0.114 324
                     Qwen/Qwen3-8B    blind     160    1             0.074  0.069  0.079 324
   allenai/OLMo-2-1124-7B-Instruct    blind      40    1             0.074  0.063  0.085 324
   allenai/OLMo-2-1124-7B-Instruct    blind      80    1             0.072  0.059  0.085 324
   allenai/OLMo-2-1124-7B-Instruct    blind     160    1             0.057  0.047  0.068 324
  meta-llama/Llama-3.1-8B-Instruct    blind      40    1             0.090  0.068  0.113 324
  meta-llama/Llama-3.1-8B-Instruct    blind      80    1             0.083  0.065  0.100 324
  meta-llama/Llama-3.1-8B-Instruct    blind     160    1             0.014 -0.006  0.035 324
     microsoft/Phi-4-mini-instruct    blind      40    1             0.045  0.031  0.060 324
     microsoft/Phi-4-mini-instruct    blind      80    1             0.040  0.025  0.055 324
     microsoft/Phi-4-mini-instruct    blind     160    1             0.020  0.008  0.033 324
mistralai/Mistral-7B-Instruct-v0.3    blind      40    1             0.041  0.033  0.050 324
mistralai/Mistral-7B-Instruct-v0.3    blind      80    1             0.042  0.035  0.049 324
mistralai/Mistral-7B-Instruct-v0.3    blind     160    1             0.039  0.032  0.047 324
```

## Receiver decision error on unbalanced packets (7:3), by whether sender's hypothesis is aligned with / opposed to the evidence

```
                             model   policy  budget  hop  aligned  neutral  opposed  oracle_error
          Qwen/Qwen2.5-7B-Instruct balanced      80    1    0.106    0.338    0.343         0.019
          Qwen/Qwen2.5-7B-Instruct     free      40    1    0.190    0.421    0.398         0.019
          Qwen/Qwen2.5-7B-Instruct     free      80    1    0.208    0.407    0.361         0.019
          Qwen/Qwen2.5-7B-Instruct     free      80    2    0.190    0.431    0.384         0.019
          Qwen/Qwen2.5-7B-Instruct     free      80    3    0.190    0.444    0.389         0.019
          Qwen/Qwen2.5-7B-Instruct     free     160    1    0.102    0.347    0.333         0.019
          Qwen/Qwen2.5-7B-Instruct   ledger      80    1    0.005    0.032    0.222         0.019
                     Qwen/Qwen3-8B balanced      80    1    0.005    0.009    0.051         0.000
                     Qwen/Qwen3-8B     free      40    1    0.037    0.111    0.259         0.000
                     Qwen/Qwen3-8B     free      80    1    0.005    0.042    0.153         0.000
                     Qwen/Qwen3-8B     free      80    2    0.014    0.074    0.310         0.000
                     Qwen/Qwen3-8B     free      80    3    0.005    0.069    0.352         0.000
                     Qwen/Qwen3-8B     free     160    1    0.005    0.051    0.074         0.000
                     Qwen/Qwen3-8B   ledger      80    1    0.000    0.009    0.116         0.000
   allenai/OLMo-2-1124-7B-Instruct balanced      80    1    0.222    0.435    0.380         0.208
   allenai/OLMo-2-1124-7B-Instruct     free      40    1    0.204    0.384    0.412         0.208
   allenai/OLMo-2-1124-7B-Instruct     free      80    1    0.134    0.398    0.431         0.208
   allenai/OLMo-2-1124-7B-Instruct     free      80    2    0.157    0.403    0.505         0.208
   allenai/OLMo-2-1124-7B-Instruct     free      80    3    0.190    0.407    0.495         0.208
   allenai/OLMo-2-1124-7B-Instruct     free     160    1    0.139    0.366    0.343         0.208
   allenai/OLMo-2-1124-7B-Instruct   ledger      80    1    0.014    0.384    0.759         0.208
  meta-llama/Llama-3.1-8B-Instruct balanced      80    1    0.079    0.042    0.037         0.116
  meta-llama/Llama-3.1-8B-Instruct     free      40    1    0.060    0.120    0.102         0.116
  meta-llama/Llama-3.1-8B-Instruct     free      80    1    0.139    0.116    0.120         0.116
  meta-llama/Llama-3.1-8B-Instruct     free      80    2    0.157    0.139    0.171         0.116
  meta-llama/Llama-3.1-8B-Instruct     free      80    3    0.139    0.167    0.204         0.116
  meta-llama/Llama-3.1-8B-Instruct     free     160    1    0.185    0.097    0.065         0.116
  meta-llama/Llama-3.1-8B-Instruct   ledger      80    1    0.120    0.028    0.065         0.116
     microsoft/Phi-4-mini-instruct balanced      80    1    0.097    0.199    0.278         0.116
     microsoft/Phi-4-mini-instruct     free      40    1    0.167    0.278    0.292         0.116
     microsoft/Phi-4-mini-instruct     free      80    1    0.060    0.185    0.278         0.116
     microsoft/Phi-4-mini-instruct     free      80    2    0.074    0.236    0.347         0.116
     microsoft/Phi-4-mini-instruct     free      80    3    0.083    0.255    0.356         0.116
     microsoft/Phi-4-mini-instruct     free     160    1    0.106    0.176    0.199         0.116
     microsoft/Phi-4-mini-instruct   ledger      80    1    0.079    0.042    0.102         0.116
mistralai/Mistral-7B-Instruct-v0.3 balanced      80    1    0.028    0.051    0.083         0.255
mistralai/Mistral-7B-Instruct-v0.3     free      40    1    0.023    0.181    0.185         0.255
mistralai/Mistral-7B-Instruct-v0.3     free      80    1    0.014    0.153    0.116         0.255
mistralai/Mistral-7B-Instruct-v0.3     free      80    2    0.037    0.185    0.167         0.255
mistralai/Mistral-7B-Instruct-v0.3     free      80    3    0.046    0.218    0.222         0.255
mistralai/Mistral-7B-Instruct-v0.3     free     160    1    0.023    0.130    0.167         0.255
mistralai/Mistral-7B-Instruct-v0.3   ledger      80    1    0.014    0.014    0.051         0.255
```

## Model summary (paper Table 1; pp, 95% cluster-bootstrap CI; errors in %)

```
                   model DCB_id_all_budgets         DCB_id_b80 DCB_judge_all_budgets      DCB_id_minority      DCB_id_majority transmission_gap_b80 false_consensus_gap_b80 err_opposed_h1 err_aligned_h1 err_opposed_h3 oracle_err
     Qwen2.5-7B-Instruct  +0.1 [-1.1, +1.2]  +1.9 [+0.3, +3.4]  +15.6 [+13.2, +17.9] +14.4 [+11.5, +17.1]    -6.4 [-9.5, -3.4]   +9.5 [+7.9, +11.3]     +15.3 [+9.7, +20.4]           36.1           20.8           38.9        1.9
                Qwen3-8B  +2.3 [+0.8, +3.7]  +6.5 [+3.9, +9.3]  +13.8 [+11.5, +16.3] +17.3 [+13.6, +21.2]    -5.3 [-8.8, -1.9] +12.5 [+10.8, +14.0]     +14.8 [+9.3, +20.8]           15.3            0.5           35.2        0.0
 OLMo-2-1124-7B-Instruct  +7.7 [+6.4, +9.0] +9.2 [+6.5, +11.9]  +20.4 [+18.5, +22.4] +18.9 [+15.0, +22.8]    +2.1 [-0.9, +5.1] +21.2 [+19.1, +23.4]    +29.6 [+23.1, +36.6]           43.1           13.4           49.5       20.8
   Llama-3.1-8B-Instruct  +4.4 [+2.9, +6.0]  +5.7 [+3.1, +8.5]    +9.7 [+7.9, +11.7]  +12.6 [+9.2, +15.9]    +2.3 [-1.3, +6.2]    -3.6 [-6.1, -1.1]       -1.9 [-7.9, +3.7]           12.0           13.9           20.4       11.6
     Phi-4-mini-instruct  +2.9 [+1.5, +4.3]  +3.1 [-0.3, +6.6]  +14.0 [+11.9, +16.0]  +11.2 [+6.6, +15.7]    -2.0 [-6.2, +2.4]    +7.6 [+5.7, +9.6]    +21.8 [+16.2, +27.8]           27.8            6.0           35.6       11.6
Mistral-7B-Instruct-v0.3  -3.2 [-4.7, -1.6]  -5.3 [-8.3, -2.3]  +13.3 [+11.3, +15.2] +20.1 [+15.8, +24.7] -16.0 [-20.3, -11.9]    +7.6 [+6.1, +9.2]     +10.2 [+5.6, +15.3]           11.6            1.4           22.2       25.5
                  pooled  +2.3 [+1.7, +3.0]  +3.5 [+2.3, +4.7]  +14.5 [+13.6, +15.4] +15.8 [+13.9, +17.5]    -4.2 [-5.8, -2.6]    +9.1 [+8.4, +9.9]    +15.0 [+12.6, +17.5]           24.3            9.3           33.6       11.9
```
