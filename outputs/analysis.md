# Analysis outputs

## Balance checks

```
               metric    control       free     diff   ci_low  ci_high  lift_pct      p
               tenure   256.5688   253.6172  -2.9516  -5.1614  -0.7419   -1.1504 0.0088
           pre_orders     3.4141     3.4076  -0.0065  -0.0648   0.0517   -0.1918 0.8257
              pre_gmv  1972.9106  1961.7794 -11.1312 -46.1879  23.9255   -0.5642 0.5337
sample_ratio_mismatch 20902.0000 21098.0000 196.0000      NaN      NaN       NaN 0.3389
        city_mix_chi2        NaN        NaN      NaN      NaN      NaN       NaN 0.4925
```

## Effects per assigned user

```
             metric  control     free     diff   ci_low  ci_high  lift_pct      p
          converted   0.2118   0.2153   0.0035  -0.0043   0.0114    1.6675 0.3773
       night_orders   0.6501   0.7467   0.0966   0.0670   0.1262   14.8550 0.0000
         day_orders   3.4213   3.4539   0.0326  -0.0260   0.0912    0.9537 0.2752
         all_orders   4.0714   4.2006   0.1292   0.0635   0.1949    3.1735 0.0001
       night_var_cm  40.2984  27.8211 -12.4774 -14.1554 -10.7993  -30.9625 0.0000
         all_var_cm 371.8357 364.3706  -7.4650 -13.7720  -1.1580   -2.0076 0.0203
net_cm_after_refund 362.1180 354.3653  -7.7527 -13.9341  -1.5713   -2.1409 0.0140
```

## Ratio metrics per night order

```
                metric  control     free     diff   ci_low  ci_high      p
   night_gmv_per_order 474.5427 475.5359   0.9932  -4.2067   6.1932 0.7081
night_var_cm_per_order  61.9853  37.2584 -24.7269 -25.8681 -23.5857 0.0000
    night_cm_per_order  -8.3149 -32.9137 -24.5987 -26.1694 -23.0280 0.0000
```

## CUPED night orders per user

```
            metric  control   free   diff  ci_low  ci_high  lift_pct   p
night_orders_cuped   0.6501 0.7467 0.0966   0.067   0.1262   14.8595 0.0
```

## Novelty by week

```
 week  control   free  lift_pct  lift_ci_low  lift_ci_high
    1   0.0794 0.1084   36.5735      28.0161       45.1309
    2   0.0789 0.1003   27.1882      18.8981       35.4783
    3   0.0851 0.0954   12.0466       4.2907       19.8024
    4   0.0790 0.0904   14.4234       6.4706       22.3763
    5   0.0801 0.0883   10.1906       2.3130       18.0682
    6   0.0815 0.0917   12.5093       4.6777       20.3409
    7   0.0819 0.0880    7.4668      -0.3733       15.3070
    8   0.0843 0.0842   -0.0289      -7.4975        7.4398
```

Lift slope: -4.26 points per week (p = 0.0022).

## Weekly night economics

```
      week  orders    var_cm        cm  per_store_night  cm_per_order
2026-09-28    3946 182792.60 -74807.40            35.23        -18.96
2026-10-05    3766 185692.85 -71907.15            33.62        -19.09
2026-10-12    3791 183980.95 -73619.05            33.85        -19.42
2026-10-19    3560 172792.23 -84807.77            31.79        -23.82
2026-10-26    3538 173670.74 -83929.25            31.59        -23.72
2026-11-02    3637 179756.68 -77843.32            32.47        -21.40
2026-11-09    3567 173420.38 -84179.62            31.85        -23.60
2026-11-16    3538 177180.14 -80419.86            31.59        -22.73
```

## Scenarios if rolled out to everyone

```
       policy  orders_per_store_night  var_cm_per_order  breakeven_orders  cm_per_order  monthly_cm_lakh
      control                   30.47             61.99             37.11        -13.49            -1.97
free_delivery                   35.00             37.26             61.73        -28.45            -4.78
```

## Store night economics

```
     city store_id  orders_per_night  cm_per_night
Bengaluru   SBEN00              44.9        -110.7
Bengaluru   SBEN01              46.2         -48.9
Bengaluru   SBEN02              44.5        -130.7
Bengaluru   SBEN03              44.1        -150.7
 Gurugram   SGUR00              22.7       -1196.2
 Gurugram   SGUR01              23.9       -1134.4
 Gurugram   SGUR02              23.4       -1162.3
 Gurugram   SGUR03              23.6       -1150.1
Hyderabad   SHYD00              22.5       -1204.0
Hyderabad   SHYD01              22.6       -1201.4
Hyderabad   SHYD02              22.1       -1221.4
Hyderabad   SHYD03              23.2       -1171.0
   Mumbai   SMUM00              38.7        -413.4
   Mumbai   SMUM01              40.1        -344.7
   Mumbai   SMUM02              41.3        -289.9
   Mumbai   SMUM03              40.1        -347.3
```

## Adjusted effects (tenure, prior orders, city)

```
      metric  adjusted_diff   ci_low  ci_high      p
night_orders         0.0968   0.0672   0.1265 0.0000
   converted         0.0036  -0.0043   0.0114 0.3736
  all_var_cm        -7.1197 -12.2933  -1.9461 0.0070
```

## City options (assumes no demand lost when stores close)

```
     city  night_stores  orders_per_store  cm_per_order  monthly_cm_lakh
Bengaluru             4             42.44          7.64             0.39
Bengaluru             3             56.59         21.18             1.08
Bengaluru             2             84.88         34.73             1.77
 Gurugram             4             21.39        -46.43            -1.19
 Gurugram             3             28.53        -19.55            -0.50
 Gurugram             2             42.79          7.33             0.19
Hyderabad             4             21.58        -43.29            -1.12
Hyderabad             3             28.78        -16.65            -0.43
Hyderabad             2             43.17          9.99             0.26
   Mumbai             4             36.48         -1.11            -0.05
   Mumbai             3             48.64         14.65             0.64
   Mumbai             2             72.97         30.41             1.33
```

## Habit diff-in-diff (8 weeks before vs after)

```
      adopter  users  pre_day  post_day  change
night adopter   8968    3.454     3.439  -0.015
  non-adopter  33032    3.399     3.437   0.038
```

## Forecast night orders by week

```
 week  forecast
    1    3436.0
    2    3384.0
    3    3332.0
    4    3281.0
```

Holdout MAPE 4.6% (seasonal-naive baseline 3.9%).