# Statistical Consulting Project - Complete English Presentation (Questions 1-9)

**Repository:** `jasurbekabdulhayev6-cyber/stat-consulting-final` (`main`)

---

## 1. Questions 1-4 Charts

### Question 1 - Market-Cap Rank Movement by Sector
![Question 1 - Market-Cap Rank Movement by Sector](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/Chart 1_reyting.png)

### Question 2 - Cumulative Return by Sector
![Question 2 - Cumulative Return by Sector](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/Chart 2_sektor_farqi.png)

### Question 3 - Cross-Sector Correlation (Sharp vs. Ordinary Days)
![Question 3 - Cross-Sector Correlation (Sharp vs. Ordinary Days)](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/Chart 3_korrelyatsiya.png)

### Question 4 - Trading Volume Spikes and Price Dynamics
![Question 4 - Trading Volume Spikes and Price Dynamics](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/Chart 4_hajm_narx.png)

---

## 2. Questions 5-9 Charts

### Question 5 - Market Capitalization Rankings
![Question 5 - Market Capitalization Rankings](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/chart_5_q5.png)

### Question 6 - Sector Return Dispersion
![Question 6 - Sector Return Dispersion](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/chart_6_q6.png)

### Question 7 - Cross-Asset / Sector Correlation Matrix
![Question 7 - Cross-Asset / Sector Correlation Matrix](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/chart_7_q7.png)

### Question 8 - High-Volume Spike Events (Top 95th Percentile)
![Question 8 - High-Volume Spike Events (Top 95th Percentile)](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/chart_8_q8.png)

### Question 9 - Return Distribution and Tail Behavior
![Question 9 - Return Distribution and Tail Behavior](https://raw.githubusercontent.com/jasurbekabdulhayev6-cyber/stat-consulting-final/main/outputs/chart_9_q9.png)

---

## 3. Executive Summary (Questions 5-9)

```text
EXECUTIVE SUMMARY — QUESTIONS 5 TO 9 (ENGLISH)

- Data source: Existing dataset (data/panel_q5_q9_sample.csv)
- Sample size: 2880 rows, 9 columns
- Question 5 (Market Capitalization): Average market cap is $109.12B, with top-ranked stocks driving overall valuation concentration.
- Question 6 (Sector Dispersion): "Healthcare" exhibits the highest daily return volatility (standard deviation).
- Question 7 (Correlations): Linear relationships across price, daily return, market cap, volume, ROE, and P/E are captured in the correlation matrix.
- Question 8 (Volume Spikes): The 95th percentile volume threshold (0) isolates high-activity surge events.
- Question 9 (Return Distribution): Mean daily return is -0.000299, with tail events reflecting market shocks and recovery dynamics.
```

---

## 4. Detailed Report (Questions 1-4)

```text
=== UNIFIED STATISTICAL REPORT: QUESTIONS 1-4 (WITH CI95 & DEFECT LOG) ===
Date range: 2024-03-27 -> 2026-09-02 | Total raw rows: 2403074
Extreme daily return rows filtered (< -90% or > +100%): 371

--- DEFECT LOG ---
               issue_type  affected_rows  share_pct
  missing_or_nonpos_close            294   0.012234
 missing_or_nonpos_mktcap             36   0.001498
unknown_or_missing_sector         822750  34.237398
    missing_or_neg_volume        2403074 100.000000

--- Q1: MARKET-CAP RANKING OVER 2.5 YEARS (TOP 30) ---
Retained in Top 30: 17 | Newcomers: 13 | Exited: 13 | Newcomer sectors: {'Electrical Equipment': 3, 'Banking': 2, 'Shipbuilding': 2, 'SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment': 1, 'Korean Equity Segment': 1, 'Electronics & ITKorean Equity Segment': 1, 'Korean Equity Segment': 1, 'Korean Equity Segment': 1, 'Unknown_Sector': 1}

[Top 30 at Start]
  code     name     sector  start_rank  start_mktcap
005930     Samsung Electronics  SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment         1.0     4763886.0
000660   SK Hynix  SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment         2.0     1319140.0
373220 LGEnergyKorean Equity Segment       Korean Equity Segment         3.0      957060.0
207940 Korean Equity SegmentBiotechnologyKorean Equity Segment         Pharmaceuticals         4.0      595015.0
005935    Samsung ElectronicsKorean Equity Segment  SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment         5.0      549688.0
005380      Hyundai Motor        Automobiles         6.0      516137.0
000270       Kia        Automobiles         7.0      456722.0
068270     Celltrion         Pharmaceuticals         8.0      401648.0
005490 POSCOKorean Equity Segment         Steel         9.0      361965.0
051910     LGChemicals         Chemicals        10.0      313430.0
035420    NAVER Korean Equity SegmentMediaKorean Equity Segment        11.0      307439.0
028260     Korean Equity Segment       Korean Equity Segment        12.0      292678.0
105560     KB Financial Group         Banking        13.0      278423.0
012330    Korean Equity Segment      AutomobilesKorean Equity Segment        14.0      247718.0
035720      Kakao Korean Equity SegmentMediaKorean Equity Segment        15.0      243944.0
003670   Korean Equity Segment         Chemicals        16.0      241685.0
032830     Korean Equity Segment       Korean Equity SegmentInsurance        17.0      188200.0
086790   Korean Equity SegmentFinancials & BankingKorean Equity Segment         Banking        18.0      172198.0
138040  Korean Equity SegmentFinancials & BankingKorean Equity Segment         Securities        19.0      163104.0
066570     LGElectronics & IT       Electronics & ITKorean Equity Segment        20.0      158738.0
000810     Korean Equity Segment       Korean Equity SegmentInsurance        21.0      145441.0
015760     Korean Equity Segment     Korean Equity SegmentUtilities        22.0      142195.0
034730       SK       Korean Equity Segment        23.0      135563.0
323410    KakaoKorean Equity Segment         Banking        24.0      134492.0
259960     Korean Equity Segment   Korean Equity SegmentEntertainment        25.0      124297.0
018260  Korean Equity Segment      IT Services        26.0      123727.0
033780     KT&G         Korean Equity Segment        27.0      122373.0
024110     Korean Equity SegmentBanking         Banking        28.0      117939.0
017670    SK Telecom    Korean Equity SegmentTelecommunicationsKorean Equity Segment        29.0      116201.0
096770  SKKorean Equity Segment      Korean Equity Segment        30.0      115553.0

[Top 30 at End]
  code        name         sector  end_rank  end_mktcap
005930        Samsung Electronics      SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment       1.0  14644928.0
000660      SK Hynix      SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment       2.0  11782842.0
005935       Samsung ElectronicsKorean Equity Segment      SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment       3.0   1488399.0
402340       SKKorean Equity Segment      SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment       4.0   1295494.0
009150        Korean Equity Segment        Electronics & ITKorean Equity Segment       5.0   1045712.0
373220    LGEnergyKorean Equity Segment           Korean Equity Segment       6.0    813150.0
005380         Hyundai Motor            Automobiles       7.0    773984.0
207940    Korean Equity SegmentBiotechnologyKorean Equity Segment             Pharmaceuticals       8.0    694827.0
028260        Korean Equity Segment           Korean Equity Segment       9.0    604885.0
105560        KB Financial Group             Banking      10.0    599777.0
032830        Korean Equity Segment           Korean Equity SegmentInsurance      11.0    588000.0
012450   Hanwha Aerospace        Korean Equity Segment      12.0    528525.0
055550        Shinhan Financial Group             Banking      13.0    518743.0
000270          Kia            Automobiles      14.0    485674.0
329180     HD Hyundai Heavy Industries             Shipbuilding      15.0    442936.0
006400       Korean Equity SegmentSDI           Korean Equity Segment      16.0    433550.0
068270        Celltrion             Pharmaceuticals      17.0    433366.0
034730          SK          Korean Equity Segment      18.0    395140.0
012330       Korean Equity Segment          AutomobilesKorean Equity Segment      19.0    373205.0
066570        LGElectronics & IT           Electronics & ITKorean Equity Segment      20.0    326584.0
035420       NAVER     Korean Equity SegmentMediaKorean Equity Segment      21.0    317840.0
010120 LS ELECTRIC           Electrical Equipment      22.0    293550.0
000810        Korean Equity Segment           Korean Equity SegmentInsurance      23.0    293334.0
005490    POSCOKorean Equity Segment             Steel      24.0    261497.0
298040       Korean Equity SegmentShipbuilding & Heavy Industry           Electrical Equipment      25.0    257824.0
267260    HDKorean Equity Segment           Electrical Equipment      26.0    256295.0
316140      Korean Equity SegmentFinancials & BankingKorean Equity Segment             Banking      27.0    254191.0
010130        Korean Equity Segment           Korean Equity Segment      28.0    253815.0
042660        Korean Equity Segment             Shipbuilding      29.0    251259.0
069500   KODEX 200 Unknown_Sector      30.0    241466.0

[Sector Ranking Moves (Mean |Rank Change| & CI95)]
        sector  n_firms  mean_abs_rank_move  abs_ci95_low  abs_ci95_high  mean_signed_rank_gain
      Korean Equity Segment        2         2319.500000   1326.760000    3312.240000           -2319.500000
          Korean Equity Segment        2         2007.000000   1309.240000    2704.760000           -2007.000000
          Korean Equity Segment        4         2002.250000    982.905091    3021.594909           -2002.250000
         Korean Equity Segment        4         1959.000000   1276.474733    2641.525267           -1959.000000
          Korean Equity Segment        2         1925.500000   1559.960000    2291.040000           -1925.500000
         Korean Equity Segment       10         1829.600000   1358.770974    2300.429026           -1829.600000
            Korean Equity Segment        9         1649.666667    949.491357    2349.841976           -1649.666667
          Korean Equity Segment        2         1633.500000   1236.600000    2030.400000           -1633.500000
      Korean Equity Segment        2         1601.000000    748.400000    2453.600000           -1601.000000
           Korean Equity Segment        5         1554.600000    670.865016    2438.334984           -1554.600000
          Korean Equity Segment       31         1548.193548   1179.075929    1917.311167           -1548.193548
           Korean Equity Segment       16         1520.250000   1075.687408    1964.812592           -1520.250000
    Korean Equity Segment        2         1439.000000    541.320000    2336.680000           -1439.000000
            Korean Equity Segment        7         1429.571429    695.369319    2163.773538           -1429.571429
            Korean Equity Segment        2         1266.500000    167.920000    2365.080000           -1266.500000
         AutomobilesKorean Equity Segment       73         1249.164384   1051.595421    1446.733346           -1243.794521
  Textiles,Korean Equity Segment,Korean Equity Segment,Korean Equity Segment       45         1247.022222    992.870544    1501.173901           -1247.022222
     Korean Equity Segment        9         1224.444444    679.069469    1769.819420           -1224.444444
     Korean Equity SegmentEntertainment        8         1149.250000    427.357308    1871.142692           -1149.250000
            Construction       39         1143.820513    800.005582    1487.635443           -1128.538462
            Korean Equity Segment       52         1140.461538    874.609064    1406.314013           -1137.230769
    Korean Equity Segment        3         1122.666667   -247.129052    2492.462385           -1122.666667
          Korean Equity Segment       26         1114.730769    863.122232    1366.339306           -1113.884615
            Pharmaceuticals       60         1067.650000    831.483567    1303.816433           -1057.716667
          TelecommunicationsKorean Equity Segment        2         1059.000000   -577.600000    2695.600000           -1059.000000
            Steel       36         1043.861111    805.760859    1281.961363           -1043.861111
     Korean Equity SegmentTransportationKorean Equity SegmentTransportation & Logistics       10         1020.400000    554.633704    1486.166296           -1020.400000
            Machinery       20          945.000000    637.752524    1252.247476            -936.100000
       Korean Equity SegmentTelecommunicationsKorean Equity Segment        3          887.333333   -830.283355    2604.950022            -887.333333
Unknown_Sector       21          876.666667    579.815059    1173.518274            -876.666667
           Korean Equity Segment        8          868.250000    256.853999    1479.646001            -868.250000
          Electronics & ITKorean Equity Segment        4          861.250000   -110.034447    1832.534447            -861.250000
       Korean Equity Segment        2          853.000000   -711.080000    2417.080000            -853.000000
     Korean Equity Segment        5          850.600000    268.041112    1433.158888            -850.600000
       Electronics & ITKorean Equity Segment       20          832.100000    421.729762    1242.470238            -799.400000
          Korean Equity SegmentInsurance       10          819.900000    -50.210278    1690.010278            -819.900000
            Chemicals       72          799.638889    644.124726     955.153052            -775.916667
         IT Services       13          740.615385    372.600648    1108.630121            -737.846154
          Korean Equity Segment       11          733.000000    141.815191    1324.184809            -715.363636
      Korean Equity Segment       12          710.166667    226.696238    1193.637096            -628.166667
            Securities       33          697.575758    369.334015    1025.817500            -675.272727
    Korean Equity Segment,Korean Equity Segment,Korean Equity Segment        6          688.166667    198.749940    1177.583394            -676.833333
       Korean Equity SegmentTransportation        5          668.000000    299.197992    1036.802008            -516.400000
           Korean Equity Segment        8          648.125000    109.413167    1186.836833            -606.375000
         Korean Equity Segment       12          573.916667    240.483238     907.350096            -571.250000
        Korean Equity SegmentUtilities       11          560.545455    322.025839     799.065070            -560.545455
          Electrical Equipment       13          558.000000    107.355221    1008.644779            -404.923077
           Korean Equity Segment       18          532.833333    329.093732     736.572934            -518.388889
           Automobiles        9          504.222222      3.210458    1005.233987            -504.222222
            Korean Equity Segment        3          488.000000   -147.313172    1123.313172            -488.000000
     Korean Equity Segment        7          438.857143    115.325533     762.388752            -346.285714
      Korean Equity Segment        5          438.200000   -152.481178    1028.881178            -438.200000
     SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment       16          428.437500     70.888740     785.986260            -402.312500
       Korean Equity Segment        7          426.857143    -33.708388     887.422673            -175.714286
           Korean Equity Segment        3          417.333333    246.643201     588.023466            -417.333333
          Korean Equity Segment       16          400.875000     60.146561     741.603439            -350.625000
     EnergyKorean Equity Segment        9          331.444444    -61.669283     724.558172            -293.666667
        Korean Equity SegmentUtilities        4          289.250000     95.273735     483.226265            -289.250000
      Korean Equity SegmentEntertainment        4          230.750000    -80.150913     541.650913            -230.750000
            Shipbuilding       11          187.363636    -71.456541     446.183814            -135.363636
          Korean Equity SegmentInsurance        3          186.000000   -124.679064     496.679064            -148.666667
    Korean Equity SegmentMediaKorean Equity Segment        3          175.666667   -124.873058     476.206391            -175.666667
            Banking       10           76.000000     -5.717872     157.717872             -52.200000

--- Q2: SECTOR RETURN GAP & DISPERSION ---
Early-half daily std (CI95): 0.010402 [0.009878, 0.010925]
Late-half daily std (CI95):  0.012798 [0.012185, 0.013410]
Change (Late - Early):       +0.002396

[Cumulative Return by Sector (%)]
        sector  cum_return_pct
          Electrical Equipment      185.129236
          Korean Equity SegmentInsurance      117.909461
          Korean Equity Segment      114.938329
            Securities       85.707862
       Korean Equity SegmentTransportation       77.652098
            Banking       70.819227
     Korean Equity SegmentTelecommunicationsKorean Equity Segment       69.585885
          Korean Equity SegmentInsurance       65.592179
            Shipbuilding       63.957288
         TransportationKorean Equity Segment       54.011552
      Korean Equity Segment       37.807572
Unknown_Sector       31.743433
          TelecommunicationsKorean Equity Segment       30.338709
            Construction       30.269537
        Korean Equity SegmentUtilities       29.192410
     SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment       27.707658
         Korean Equity Segment       17.784764
        Korean Equity SegmentUtilities       16.375514
            Machinery       15.509276
       Korean Equity Segment       14.586858
           Korean Equity Segment       10.136833
           Korean Equity Segment        9.047397
     EnergyKorean Equity Segment        7.952062
          Korean Equity Segment        6.654618
       Korean Equity Segment        6.332378
     Korean Equity Segment        6.140449
      Korean Equity Segment        4.706841
    Korean Equity Segment        3.513652
          OtherFinancials & Banking        1.793282
          Korean Equity Segment        1.628635
          Korean Equity Segment        0.164809
       Electronics & ITKorean Equity Segment       -0.629060
            Korean Equity Segment       -1.160013
      Korean Equity Segment       -2.891877
            Steel       -3.725978
            Chemicals       -7.200092
         AutomobilesKorean Equity Segment       -7.505815
           Automobiles       -8.043892
          Korean Equity Segment      -10.001287
     Korean Equity SegmentTransportationKorean Equity SegmentTransportation & Logistics      -10.102427
          Korean Equity Segment      -11.841273
     Korean Equity Segment      -11.896121
           Korean Equity Segment      -12.759329
        Korean Equity Segment      -12.964877
    Korean Equity Segment      -14.037635
         IT Services      -15.856374
    Korean Equity Segment      -17.238609
           Korean Equity Segment      -17.643190
            Korean Equity Segment      -18.343432
         Korean Equity Segment      -19.000042
           Korean Equity Segment      -19.827509
       Korean Equity SegmentTelecommunicationsKorean Equity Segment      -20.273980
    Korean Equity Segment      -21.878726
  Textiles,Korean Equity Segment,Korean Equity Segment,Korean Equity Segment      -22.388650
    Korean Equity Segment      -23.125347
            Pharmaceuticals      -23.891762
     Korean Equity Segment      -25.064449
          Korean Equity Segment      -27.472644
          Korean Equity Segment      -27.478639
    Korean Equity Segment,Korean Equity Segment,Korean Equity Segment      -27.722412
            Korean Equity Segment      -28.158676
      Korean Equity SegmentEntertainment      -28.462496
          Electronics & ITKorean Equity Segment      -29.758450
          Korean Equity Segment      -29.916170
    Korean Equity SegmentMediaKorean Equity Segment      -32.009406
         Software      -35.394833
            Korean Equity Segment      -36.392307
         Korean Equity Segment      -36.880661
           Korean Equity Segment      -37.137629
          Korean Equity Segment      -37.474271
      Korean Equity Segment      -40.382772
            Korean Equity Segment      -47.206630
     Korean Equity SegmentEntertainment      -51.054394

[Key Sectors Driving Dispersion (Leave-One-Out)]
        sector  var_drop_when_excluded  share_of_dispersion_pct
          Electrical Equipment            9.866847e-06                 2.905534
     SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment            7.003236e-06                 2.062274
        Korean Equity SegmentUtilities            6.949540e-06                 2.046462
       Korean Equity Segment            5.966023e-06                 1.756841
     EnergyKorean Equity Segment            4.883906e-06                 1.438185
            Shipbuilding            4.404605e-06                 1.297044
          Korean Equity SegmentInsurance            3.211988e-06                 0.945848
        Korean Equity Segment            3.209054e-06                 0.944984
          TelecommunicationsKorean Equity Segment            3.041339e-06                 0.895597
          Korean Equity Segment            2.798367e-06                 0.824048
            Securities            2.070566e-06                 0.609729
     Korean Equity SegmentTelecommunicationsKorean Equity Segment            1.586961e-06                 0.467319
            Korean Equity Segment            1.460143e-06                 0.429975
          Korean Equity Segment            1.143467e-06                 0.336722
          Korean Equity Segment            1.114927e-06                 0.328318
    Korean Equity Segment            1.076130e-06                 0.316893
            Machinery            9.508718e-07                 0.280007
    Korean Equity SegmentMediaKorean Equity Segment            8.508662e-07                 0.250558
           Automobiles            7.961959e-07                 0.234459
       Korean Equity SegmentTransportation            6.452356e-07                 0.190005
     Korean Equity Segment            5.479076e-07                 0.161345
       Electronics & ITKorean Equity Segment            5.263883e-07                 0.155008
           Korean Equity Segment            3.182800e-07                 0.093725
    Korean Equity Segment            1.848800e-07                 0.054442
    Korean Equity Segment            1.386756e-07                 0.040836
          Korean Equity SegmentInsurance            6.202239e-08                 0.018264
           Korean Equity Segment            2.818522e-08                 0.008300
           Korean Equity Segment           -7.964491e-09                -0.002345
           Korean Equity Segment           -9.810002e-08                -0.028888
         IT Services           -1.722782e-07                -0.050732
           Korean Equity Segment           -1.739574e-07                -0.051226
       Korean Equity SegmentTelecommunicationsKorean Equity Segment           -1.787172e-07                -0.052628
    Korean Equity Segment           -1.856881e-07                -0.054680
         Software           -2.764150e-07                -0.081397
          OtherFinancials & Banking           -2.854276e-07                -0.084051
            Banking           -5.478847e-07                -0.161338
          Korean Equity Segment           -6.214228e-07                -0.182993
    Korean Equity Segment           -6.967118e-07                -0.205164
            Construction           -7.027350e-07                -0.206937
      Korean Equity Segment           -7.967302e-07                -0.234617
          Korean Equity Segment           -8.316841e-07                -0.244910
            Korean Equity Segment           -8.345561e-07                -0.245755
     Korean Equity Segment           -9.208724e-07                -0.271173
      Korean Equity Segment           -9.322470e-07                -0.274523
            Korean Equity Segment           -9.679610e-07                -0.285040
      Korean Equity SegmentEntertainment           -1.015868e-06                -0.299147
            Pharmaceuticals           -1.063252e-06                -0.313100
          Korean Equity Segment           -1.159927e-06                -0.341569
      Korean Equity Segment           -1.163144e-06                -0.342516
     Korean Equity SegmentEntertainment           -1.234905e-06                -0.363648
         Korean Equity Segment           -1.379162e-06                -0.406128
         TransportationKorean Equity Segment           -1.387012e-06                -0.408440
    Korean Equity Segment,Korean Equity Segment,Korean Equity Segment           -1.423492e-06                -0.419182
       Korean Equity Segment           -1.468146e-06                -0.432332
          Korean Equity Segment           -1.544370e-06                -0.454777
         AutomobilesKorean Equity Segment           -1.561294e-06                -0.459761
          Electronics & ITKorean Equity Segment           -1.648300e-06                -0.485382
          Korean Equity Segment           -1.653346e-06                -0.486868
            Chemicals           -1.720169e-06                -0.506546
          Korean Equity Segment           -1.744968e-06                -0.513849
     Korean Equity SegmentTransportationKorean Equity SegmentTransportation & Logistics           -1.801987e-06                -0.530639
      Korean Equity Segment           -1.818795e-06                -0.535589
            Steel           -1.850140e-06                -0.544819
         Korean Equity Segment           -2.148577e-06                -0.632701
        Korean Equity SegmentUtilities           -2.255901e-06                -0.664305
         Korean Equity Segment           -2.365207e-06                -0.696493
  Textiles,Korean Equity Segment,Korean Equity Segment,Korean Equity Segment           -2.438494e-06                -0.718074
           Korean Equity Segment           -2.663405e-06                -0.784305
            Korean Equity Segment           -2.701566e-06                -0.795542
     Korean Equity Segment           -3.167222e-06                -0.932666
            Korean Equity Segment           -3.207146e-06                -0.944423
Unknown_Sector           -3.792573e-06                -1.116816
          Korean Equity Segment           -4.239847e-06                -1.248527

--- Q3: CROSS-SECTOR CORRELATION (SHARP MOVES VS ORDINARY DAYS) ---
Overall pairwise corr (CI95):  0.5669 [0.5615, 0.5723]
Sharp market move days (CI95): 0.8275 [0.8236, 0.8314] (n_pairs=2628)
Ordinary days corr (CI95):     0.3266 [0.3213, 0.3319] (n_pairs=2628)

[Top 30 Correlated Sector Pairs]
  sector_a   sector_b  correlation
     IT Services      Software     0.931497
      Korean Equity Segment    Electronics & ITKorean Equity Segment     0.925800
      Korean Equity Segment         Pharmaceuticals     0.925006
 Korean Equity Segment         Pharmaceuticals     0.924413
Korean Equity Segment    Electronics & ITKorean Equity Segment     0.923982
   Electronics & ITKorean Equity Segment        Korean Equity Segment     0.922778
      Korean Equity Segment         Chemicals     0.918868
 SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment    Electronics & ITKorean Equity Segment     0.909732
   Electronics & ITKorean Equity Segment         Chemicals     0.907765
Korean Equity Segment        Korean Equity Segment     0.905170
Korean Equity Segment         Pharmaceuticals     0.900738
 Korean Equity Segment       Korean Equity Segment     0.891092
 Korean Equity Segment Korean Equity Segment     0.889144
Korean Equity Segment  SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment     0.885914
     AutomobilesKorean Equity Segment         Chemicals     0.884880
     AutomobilesKorean Equity Segment    Electronics & ITKorean Equity Segment     0.881471
        Machinery      AutomobilesKorean Equity Segment     0.878849
        Machinery    Electronics & ITKorean Equity Segment     0.878589
Korean Equity Segment         Chemicals     0.878372
       Korean Equity Segment         Chemicals     0.874604
Korean Equity Segment       Korean Equity Segment     0.874472
      Korean Equity Segment        Korean Equity Segment     0.874108
     AutomobilesKorean Equity Segment        Korean Equity Segment     0.871996
        Machinery        Korean Equity Segment     0.871571
Korean Equity Segment      AutomobilesKorean Equity Segment     0.869893
Korean Equity Segment       Korean Equity Segment     0.865729
     IT Services    Electronics & ITKorean Equity Segment     0.856466
 SemiconductorsKorean Equity SegmentSemiconductorsKorean Equity Segment        Korean Equity Segment     0.856272
     IT Services      AutomobilesKorean Equity Segment     0.854917
     IT Services        Korean Equity Segment     0.854840

--- Q4: VOLUME SPIKE — LEAD VS FOLLOW (+5, +10, +20 DAYS & SENSITIVITY) ---
```

---

## 5. Detailed Report (Questions 5-9)

```text
STATISTICAL CONSULTING REPORT — QUESTIONS 5 TO 9 (FULL ENGLISH)

1. Overview and Data Foundation
This section presents empirical tables and charts for Questions 5 through 9 based on Existing dataset (data/panel_q5_q9_sample.csv) (2880 rows and 9 columns).

2. Question 5: Market Capitalization and Rankings
Average market capitalization was computed across tickers to identify the top 15 largest stocks (q5_top_market_cap.csv and chart_5_q5.png).

3. Question 6: Sector Return Dispersion
Daily return count, mean, and standard deviation were calculated per sector, highlighting "Healthcare" as the most volatile sector (q6_sector_dispersion.csv and chart_6_q6.png).

4. Question 7: Correlation Structure
Pairwise correlations among price, daily return, market cap, trading volume, ROE, and P/E ratio were computed and visualized (q7_correlation_matrix.csv and chart_7_q7.png).

5. Question 8: Trading Volume Spikes
High-volume anomalies above the 95th percentile (0) were extracted into q8_volume_spikes_top95.csv and visualized via log10 volume distribution (chart_8_q8.png).

6. Question 9: Return Distribution and Recovery Overview
Daily return distribution centers around -0.000299, illustrating dispersion and tail behavior across trading days (chart_9_q9.png).
```
