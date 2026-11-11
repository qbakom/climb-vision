# Wyniki ClimbVision MVP (generowane automatycznie przez `climbvision-pipeline`)

<!-- final/test_table.md -->
## Końcowy pomiar na zbiorze testowym (jednorazowy)

Trening: train+val, repeats >= 2 (n=17576). Test: repeats >= 5 (n=2019). Model końcowy: **deepset-coral**.
sha256(test_ids.txt) = `8ce253f7563569ded815ba0489d426f695b694710ec84b41e49e18a19bd007e3`; sha256(selection.json) = `d9a4853df16c2fc8d55b0c28a1359fd4ca0aa8574cf2d9b7c8077efe4423cf1d`.

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| prior_majority | 2019 | 44.7% | 60.1% | 1.646 | 0.056 | 44.7% | 71.4% |
| prior_median | 2019 | 15.4% | 71.4% | 1.540 | 0.024 | 26.7% | 82.3% |
| logreg[geom]-ordinal | 2019 | 38.7% | 70.4% | 1.125 | 0.143 | 46.6% | 82.7% |
| hgb[onehot+geom]-ordinal | 2019 | 51.0% | 83.7% | 0.701 | 0.239 | 58.6% | 93.0% |
| deepset-coral | 2019 | 51.9% | 84.0% | 0.678 | 0.260 | 59.7% | 93.2% |
| deepset+attr-coral | 2019 | 51.4% | 83.3% | 0.692 | 0.218 | 58.3% | 92.5% |

## test_benchmark (n=67)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| prior_majority | 67 | 10.4% | 22.4% | 3.731 | 0.019 | 10.4% | 34.3% |
| prior_median | 67 | 11.9% | 34.3% | 2.940 | 0.021 | 23.9% | 52.2% |
| logreg[geom]-ordinal | 67 | 20.9% | 49.3% | 1.791 | 0.161 | 29.9% | 61.2% |
| hgb[onehot+geom]-ordinal | 67 | 28.4% | 73.1% | 1.060 | 0.215 | 37.3% | 85.1% |
| deepset-coral | 67 | 23.9% | 62.7% | 1.194 | 0.180 | 32.8% | 77.6% |
| deepset+attr-coral | 67 | 31.3% | 70.1% | 1.045 | 0.241 | 41.8% | 80.6% |

## test_nonbenchmark (n=1952)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| prior_majority | 1952 | 45.9% | 61.4% | 1.574 | 0.057 | 45.9% | 72.7% |
| prior_median | 1952 | 15.5% | 72.7% | 1.492 | 0.024 | 26.8% | 83.4% |
| logreg[geom]-ordinal | 1952 | 39.3% | 71.2% | 1.102 | 0.141 | 47.1% | 83.4% |
| hgb[onehot+geom]-ordinal | 1952 | 51.8% | 84.0% | 0.689 | 0.240 | 59.4% | 93.2% |
| deepset-coral | 1952 | 52.9% | 84.7% | 0.660 | 0.274 | 60.7% | 93.8% |
| deepset+attr-coral | 1952 | 52.1% | 83.7% | 0.680 | 0.210 | 58.9% | 92.9% |

## test_r1 (n=3753)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| prior_majority | 3753 | 35.9% | 49.5% | 2.039 | 0.041 | 35.9% | 64.0% |
| prior_median | 3753 | 13.6% | 64.0% | 1.756 | 0.018 | 28.1% | 76.8% |
| logreg[geom]-ordinal | 3753 | 32.6% | 63.4% | 1.335 | 0.127 | 40.5% | 77.0% |
| hgb[onehot+geom]-ordinal | 3753 | 42.4% | 77.7% | 0.900 | 0.194 | 50.9% | 88.6% |
| deepset-coral | 3753 | 42.6% | 78.0% | 0.889 | 0.211 | 51.6% | 88.7% |
| deepset+attr-coral | 3753 | 42.8% | 77.7% | 0.886 | 0.189 | 51.1% | 88.3% |

## test_r10 (n=1235)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| prior_majority | 1235 | 48.2% | 64.5% | 1.513 | 0.065 | 48.2% | 74.7% |
| prior_median | 1235 | 16.3% | 74.7% | 1.476 | 0.028 | 26.6% | 83.7% |
| logreg[geom]-ordinal | 1235 | 41.9% | 73.6% | 1.049 | 0.164 | 49.1% | 84.0% |
| hgb[onehot+geom]-ordinal | 1235 | 54.7% | 85.3% | 0.644 | 0.256 | 61.6% | 93.2% |
| deepset-coral | 1235 | 54.6% | 84.5% | 0.645 | 0.234 | 61.2% | 93.4% |
| deepset+attr-coral | 1235 | 54.8% | 84.5% | 0.640 | 0.245 | 60.7% | 93.0% |

## test_r20 (n=594)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| prior_majority | 594 | 47.1% | 63.5% | 1.591 | 0.064 | 47.1% | 73.4% |
| prior_median | 594 | 16.3% | 73.4% | 1.534 | 0.028 | 26.3% | 81.8% |
| logreg[geom]-ordinal | 594 | 40.7% | 74.2% | 1.051 | 0.166 | 48.7% | 84.2% |
| hgb[onehot+geom]-ordinal | 594 | 53.7% | 84.5% | 0.655 | 0.251 | 61.3% | 92.6% |
| deepset-coral | 594 | 53.0% | 83.2% | 0.675 | 0.230 | 60.3% | 92.3% |
| deepset+attr-coral | 594 | 52.5% | 83.7% | 0.668 | 0.239 | 58.9% | 91.9% |


<!-- ladder/ladder_table.md -->
## Drabinka modeli — walidacja (repeats >= 5, n=1717); trening: repeats >= 2 (n=14988)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| 1 baseline: prior_majority | 1717 | 44.7% | 60.1% | 1.644 | 0.062 | 44.7% | 71.5% |
| 1 baseline: prior_median | 1717 | 15.4% | 71.5% | 1.538 | 0.027 | 26.7% | 82.4% |
| 2 cechy proste + LogReg: logreg[geom] | 1717 | 46.1% | 65.2% | 1.282 | 0.114 | 46.7% | 76.6% |
| 2 cechy proste + LogReg: logreg[geom]-ordinal | 1717 | 39.0% | 70.3% | 1.132 | 0.156 | 46.0% | 82.9% |
| 3 boosting: hgb[onehot+geom] | 1717 | 52.3% | 78.2% | 0.822 | 0.245 | 56.0% | 88.5% |
| 3 boosting: hgb[onehot+geom]-ordinal | 1717 | 51.8% | 82.4% | 0.725 | 0.276 | 60.0% | 91.5% |
| 4 zbiór chwytów: deepset-ce | 1717 | 51.8% | 77.4% | 0.823 | 0.227 | 56.1% | 88.4% |
| 4 zbiór chwytów: deepset-coral | 1717 | 52.0% | 82.9% | 0.705 | 0.267 | 59.9% | 92.2% |
| 4 zbiór chwytów: settransformer-ce | 1717 | 50.8% | 77.0% | 0.833 | 0.197 | 54.5% | 88.2% |
| 4 zbiór chwytów: settransformer-coral | 1717 | 50.4% | 81.0% | 0.755 | 0.205 | 57.5% | 91.1% |

## Benchmarki w walidacji (n=44)

| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|---|
| 1 baseline: prior_majority | 44 | 15.9% | 34.1% | 3.114 | 0.027 | 15.9% | 52.3% |
| 1 baseline: prior_median | 44 | 18.2% | 52.3% | 2.432 | 0.031 | 36.4% | 61.4% |
| 2 cechy proste + LogReg: logreg[geom] | 44 | 20.5% | 47.7% | 2.114 | 0.084 | 20.5% | 63.6% |
| 2 cechy proste + LogReg: logreg[geom]-ordinal | 44 | 11.4% | 47.7% | 1.955 | 0.072 | 25.0% | 61.4% |
| 3 boosting: hgb[onehot+geom] | 44 | 27.3% | 68.2% | 1.227 | 0.239 | 38.6% | 81.8% |
| 3 boosting: hgb[onehot+geom]-ordinal | 44 | 27.3% | 72.7% | 1.068 | 0.224 | 38.6% | 84.1% |
| 4 zbiór chwytów: deepset-ce | 44 | 20.5% | 63.6% | 1.364 | 0.162 | 27.3% | 75.0% |
| 4 zbiór chwytów: deepset-coral | 44 | 25.0% | 72.7% | 1.091 | 0.311 | 34.1% | 81.8% |
| 4 zbiór chwytów: settransformer-ce | 44 | 15.9% | 61.4% | 1.386 | 0.106 | 25.0% | 77.3% |
| 4 zbiór chwytów: settransformer-coral | 44 | 20.5% | 65.9% | 1.250 | 0.114 | 27.3% | 77.3% |


<!-- literature/literature_table.md -->
## Porównanie z literaturą na podziale GradeNet/PointGrade (V4–V13, 10 klas)

Podział: train 20157, dev 2442, test 2497 (pliki ze https://github.com/jrchang612/MoonBoardRNN/tree/master/preprocessing). W surowych danych 10 tras train, 0 dev i 2 test ma powtórzony wpis chwytu: scalamy powtórzenia, żeby ocenić model na dokładnie tym samym podziale. W teście 5 tras ma ten sam zestaw chwytów z tymi samymi rolami (start/środek/top) co jakaś trasa treningowa, a 11 ten sam zestaw chwytów bez względu na role. Eksperyment uruchamiamy po zamrożeniu wyboru modelu (results/selection.json), więc nie wpływa na ten wybór.

| metoda | test exact | test ±1 | test F1 (macro) | źródło |
|---|---|---|---|---|
| GradeNet (Duh & Chang 2021), as reported in PointGrade Table 1 | 47.8% | 87.0% | 0.2347 | arXiv:2609.17770, Tabela 1 |
| XGBoost Regressor (PointGrade Table 1) | 44.6% | 85.7% | 0.2016 | arXiv:2609.17770, Tabela 1 |
| PointGrade (Stotz et al. 2026), Table 1 'Ours' | 54.2% | 88.0% | 0.2750 | arXiv:2609.17770, Tabela 1 |
| PointGrade 'Ours (No Hold Geometry)', Table 1 | 52.4% | 85.0% | 0.1900 | arXiv:2609.17770, Tabela 1 |
| nasz: prior_majority | 34.2% | 63.3% | 0.0510 | results/literature/gradenet_split.json |
| nasz: hgb[onehot+geom] | 50.2% | 84.5% | 0.2277 | results/literature/gradenet_split.json |
| nasz: deepset-ce | 53.5% | 86.5% | 0.2266 | results/literature/gradenet_split.json |
| nasz: deepset-coral | 52.7% | 89.1% | 0.2578 | results/literature/gradenet_split.json |


<!-- hypothesis/hypothesis_table.md -->
## Hipoteza opiekuna: czy cechy chwytów (typ, kierunek) poprawiają wynik?

Walidacja: repeats >= 5, n=1717. Dostępne atrybuty w mapie boardu: cechy eksperckie ['gn_down', 'gn_left', 'gn_leftupper', 'gn_lh', 'gn_rh', 'gn_right', 'gn_rightupper', 'gn_up'], kierunek=True, typ=True.

| porównanie | A | B | exact A → B | ±1 A → B | MAE A → B | ΔMAE (B−A), 95% CI | p(B nie lepszy) |
|---|---|---|---|---|---|---|---|
| best model +/- hold attributes | deepset-coral | deepset+attr-coral | 52.0% → 51.3% | 82.9% → 81.7% | 0.705 → 0.735 | +0.030 [+0.010, +0.049] | 0.998 |
| coordinates only (no hold identity) +/- hold attributes | deepset[no-id]-coral | deepset[no-id]+attr-coral | 50.0% → 52.8% | 81.7% → 82.3% | 0.764 → 0.707 | -0.056 [-0.089, -0.024] | 0.000 |
| boosting +/- hold-attribute aggregates and same-direction pair counts | hgb[onehot+geom] | hgb[onehot+geom+attr] | 52.3% → 52.3% | 78.2% → 76.9% | 0.822 → 0.831 | +0.009 [-0.031, +0.051] | 0.673 |
| boosting: geometry only +/- hold attributes (no hold identity) | hgb[geom] | hgb[geom+attr] | 48.2% → 52.2% | 69.2% → 75.9% | 1.138 → 0.854 | -0.284 [-0.338, -0.224] | 0.000 |


<!-- hypothesis/attribute_groups_table.md -->
## Która grupa cech chwytów niesie sygnał? (tylko walidacja)

Model sondujący: hgb (klasyfikacja), trening repeats >= 2, walidacja repeats >= 5 (n=1717). Analiza nie wpływa na wybór modelu ani na regułę przyjęcia cech.

| tożsamość chwytu w modelu | dodana grupa cech | exact A → B | ±1 A → B | MAE A → B | ΔMAE (B−A), 95% CI | p(B nie lepszy) |
|---|---|---|---|---|---|---|
| nie (tylko geometria) | typ + kierunek chwytu (CruxCoach, etykiety maszynowe) i pary kierunków z nich | 48.2% → 47.9% | 69.2% → 71.1% | 1.138 → 1.089 | -0.049 [-0.097, -0.002] | 0.022 |
| nie (tylko geometria) | cechy eksperckie GradeNet (użyteczność w 6 kierunkach, LH/RH) i pary kierunków z nich | 48.2% → 50.9% | 69.2% → 75.8% | 1.138 → 0.885 | -0.253 [-0.307, -0.196] | 0.000 |
| nie (tylko geometria) | montaż: oficjalna orientacja + zestaw chwytów | 48.2% → 47.9% | 69.2% → 71.6% | 1.138 → 1.040 | -0.098 [-0.150, -0.045] | 0.000 |
| nie (tylko geometria) | tylko pary kolejnych chwytów ciągnących w tę samą / przeciwną stronę | 48.2% → 47.6% | 69.2% → 70.9% | 1.138 → 1.062 | -0.076 [-0.119, -0.034] | 0.001 |
| nie (tylko geometria) | wszystkie grupy razem | 48.2% → 52.2% | 69.2% → 75.9% | 1.138 → 0.854 | -0.284 [-0.338, -0.224] | 0.000 |
| tak (one-hot) | typ + kierunek chwytu (CruxCoach, etykiety maszynowe) i pary kierunków z nich | 52.3% → 52.0% | 78.2% → 77.2% | 0.822 → 0.849 | +0.027 [-0.006, +0.059] | 0.953 |


<!-- threshold/threshold_table.md -->
## Próg jakości (min. liczba przejść) — wyniki na walidacji

Model sondujący: hgb[onehot+geom] (classification). Reguła wyboru: t_train with the lowest Font MAE on val_r5 (tie: higher exact accuracy).
Wybrany próg dla treningu: **repeats >= 2**.

| trening: min. przejść | n trening | val >= 1: exact / ±1 / MAE (n=3190) | val >= 5: exact / ±1 / MAE (n=1717) | val >= 10: exact / ±1 / MAE (n=1046) | val >= 20: exact / ±1 / MAE (n=502) |
|---|---|---|---|---|---|
| 0 | 22042 | 43.7% / 70.3% / 1.053 | 50.9% / 75.8% / 0.878 | 55.2% / 77.2% / 0.833 | 51.6% / 76.3% / 0.882 |
| 1 | 18073 | 43.9% / 71.2% / 1.034 | 52.2% / 76.4% / 0.853 | 55.6% / 77.5% / 0.807 | 52.2% / 77.9% / 0.851 |
| 2 | 14988 | 43.0% / 71.3% / 1.041 | 52.3% / 78.2% / 0.822 | 56.6% / 79.5% / 0.763 | 52.8% / 79.1% / 0.813 |
| 3 | 12794 | 42.7% / 71.1% / 1.040 | 52.3% / 78.1% / 0.826 | 57.6% / 80.1% / 0.748 | 55.2% / 79.3% / 0.799 |
| 5 | 9727 | 42.8% / 70.7% / 1.047 | 51.7% / 77.2% / 0.844 | 57.1% / 79.9% / 0.750 | 54.8% / 79.1% / 0.793 |
| 10 | 5957 | 40.1% / 69.7% / 1.122 | 49.0% / 75.1% / 0.921 | 54.4% / 77.8% / 0.823 | 52.6% / 76.1% / 0.906 |
| 20 | 2854 | 37.3% / 67.7% / 1.210 | 45.7% / 74.2% / 0.999 | 52.2% / 77.5% / 0.888 | 51.4% / 77.3% / 0.938 |

## Szum etykiet: wycena autora vs wycena użytkowników (część treningowa)

| przejścia | n | n z user grade | user = autor | śr. |różnica| (stopnie Font) | benchmarki |
|---|---|---|---|---|---|
| 0–0 | 3969 | 0 | - | - | 0 |
| 1–1 | 3085 | 1 | 100.0% | 0.000 | 0 |
| 2–2 | 2194 | 1 | 100.0% | 0.000 | 0 |
| 3–4 | 3067 | 77 | 98.7% | 0.026 | 0 |
| 5–9 | 3770 | 1518 | 97.6% | 0.030 | 2 |
| 10–19 | 3103 | 2351 | 90.1% | 0.103 | 2 |
| 20–49 | 1781 | 1501 | 81.6% | 0.197 | 8 |
| 50–99 | 470 | 431 | 74.2% | 0.271 | 9 |
| >= 100 | 603 | 596 | 82.2% | 0.183 | 233 |


<!-- error_analysis/val_error_analysis.md -->
## Analiza błędów — model deepset-coral, walidacja (repeats >= 5, n=1717)

## Według prawdziwej wyceny

| wycena | n | exact | ±1 | MAE | średni błąd ze znakiem |
|---|---|---|---|---|---|
| 6B+ | 768 | 89.1% | 95.8% | 0.163 | +0.163 |
| 6C | 264 | 28.0% | 94.3% | 0.792 | -0.163 |
| 6C+ | 195 | 20.0% | 69.7% | 1.108 | -0.646 |
| 7A | 187 | 18.7% | 70.6% | 1.193 | -0.754 |
| 7A+ | 104 | 21.2% | 65.4% | 1.240 | -0.875 |
| 7B | 83 | 20.5% | 61.4% | 1.289 | -1.024 |
| 7B+ | 60 | 23.3% | 43.3% | 1.650 | -1.450 |
| 7C | 37 | 16.2% | 43.2% | 1.946 | -1.946 |
| 7C+ | 14 | 14.3% | 42.9% | 1.643 | -1.643 |
| 8A | 5 | 0.0% | 60.0% | 1.600 | -1.600 |

## Według liczby chwytów

| grupa | n | exact | ±1 | MAE | średni błąd ze znakiem |
|---|---|---|---|---|---|
| 3-4 | 11 | 18.2% | 63.6% | 1.182 | -0.273 |
| 5-6 | 402 | 37.3% | 74.9% | 0.953 | -0.386 |
| 7-8 | 834 | 50.6% | 83.6% | 0.716 | -0.335 |
| 9-10 | 334 | 63.5% | 89.2% | 0.509 | -0.269 |
| 11+ | 136 | 78.7% | 88.2% | 0.353 | -0.176 |

## Według liczby przejść

| grupa | n | exact | ±1 | MAE | średni błąd ze znakiem |
|---|---|---|---|---|---|
| 5-9 | 671 | 44.9% | 83.0% | 0.760 | -0.221 |
| 10-19 | 544 | 60.1% | 84.6% | 0.610 | -0.327 |
| 20-49 | 315 | 61.3% | 83.5% | 0.622 | -0.394 |
| 50-99 | 78 | 43.6% | 79.5% | 0.846 | -0.564 |
| 100+ | 109 | 34.9% | 74.3% | 0.982 | -0.523 |

## Benchmark

| grupa | n | exact | ±1 | MAE | średni błąd ze znakiem |
|---|---|---|---|---|---|
| False | 1673 | 52.7% | 83.1% | 0.695 | -0.323 |
| True | 44 | 25.0% | 72.7% | 1.091 | -0.227 |

## Liczba chwytów startowych

| grupa | n | exact | ±1 | MAE | średni błąd ze znakiem |
|---|---|---|---|---|---|
| 1 | 883 | 51.4% | 81.7% | 0.733 | -0.282 |
| 2 | 834 | 52.6% | 84.2% | 0.676 | -0.362 |

## Model a wycena społeczności (trasy z user grade i >= 20 przejść, n=444)

- model = wycena autora: 49.3%
- model = wycena użytkowników: 48.0%
- autor = użytkownicy: 77.7%
- MAE modelu względem autora / użytkowników: 0.797 / 0.959

## 25 największych błędów

| id | nazwa | prawda | model | przejścia | benchmark | chwyty |
|---|---|---|---|---|---|---|
| [305954](https://moonboard.com/Problems/View/305954/black-diamond) | black-diamond | 7B+ | 6C | 28 | False | S: F5 / M: G8;J8;F13;I14;E16 / T: I18 |
| [312660](https://moonboard.com/Problems/View/312660/ab) | ab | 7C | 6C+ | 23 | False | S: F5 / M: B4;F9;E10;F12;E16 / T: E18 |
| [302643](https://moonboard.com/Problems/View/302643/small-pinches-are-better) | small-pinches-are-better | 7C | 7A | 11 | False | S: K5 / M: J8;G9;F12;E14 / T: G18 |
| [301410](https://moonboard.com/Problems/View/301410/sexy-white-pimp-cars) | sexy-white-pimp-cars | 7B+ | 6C+ | 11 | False | S: D5;E6 / M: F9;E10;J10;G14;D17 / T: D18 |
| [29968](https://moonboard.com/Problems/View/29968/balla) | balla | 6B+ | 7A+ | 12 | False | S: B3 / M: D7;C10;G13;H16 / T: E18 |
| [29964](https://moonboard.com/Problems/View/29964/chiusa) | chiusa | 6B+ | 7A+ | 8 | False | S: I4 / M: G8;G9;B11;A15;D15 / T: B18 |
| [322131](https://moonboard.com/Problems/View/322131/elements-of-style) | elements-of-style | 7A | 7C | 5 | False | S: H5 / M: J5;D7;F11;A14 / T: D18 |
| [221567](https://moonboard.com/Problems/View/221567/molotov-cocktease) | molotov-cocktease | 7C | 7A | 41 | False | S: E6 / M: I7;G9;G14;K14 / T: I18 |
| [330646](https://moonboard.com/Problems/View/330646/squeeze-it) | squeeze-it | 7B+ | 6C+ | 11 | False | S: B3;A5 / M: D6;A9;F11;C13;I14;E16 / T: D18 |
| [312547](https://moonboard.com/Problems/View/312547/friko) | friko | 7A+ | 6B+ | 25 | False | S: B3 / M: E8;H10;E13;H14;E16 / T: I18 |
| [327583](https://moonboard.com/Problems/View/327583/nosobeslaspresas-6b) | nosobeslaspresas-6b | 6B+ | 7A+ | 11 | False | S: K5 / M: K8;C9;I10;I14;E16 / T: A18;D18 |
| [348923](https://moonboard.com/Problems/View/348923/davland) | davland | 7C | 7A | 5 | False | S: I4 / M: I7;K9;J10;J12;G13;I15;F16 / T: G18 |
| [132060](https://moonboard.com/Problems/View/132060/brosler-premiere) | brosler-premiere | 7C | 7A | 50 | False | S: K5 / M: E7;I8;I12;J12;I15;G17 / T: I18 |
| [169262](https://moonboard.com/Problems/View/169262/bound-by-tension) | bound-by-tension | 7C | 7A | 145 | False | S: B3;F5 / M: G9;K11;G15 / T: K18 |
| [273456](https://moonboard.com/Problems/View/273456/total-eclipse-of-my-ass) | total-eclipse-of-my-ass | 7B | 6C | 25 | False | S: I5 / M: F7;D9;D12;E15 / T: G18 |
| [70051](https://moonboard.com/Problems/View/70051/psyke-is-high) | psyke-is-high | 6C | 7B | 5 | False | S: B4;D6 / M: C9;D10;A13;D16 / T: C18 |
| [307498](https://moonboard.com/Problems/View/307498/double-black) | double-black | 7B+ | 6C+ | 13 | False | S: I4 / M: G8;J8;F13;I14;E16 / T: I18 |
| [306883](https://moonboard.com/Problems/View/306883/featherbagger) | featherbagger | 7B+ | 7A | 28 | False | S: F5 / M: C7;I10;F13;E16 / T: B18 |
| [298294](https://moonboard.com/Problems/View/298294/vegan-amazeballs) | vegan-amazeballs | 7A | 6B+ | 21 | False | S: J5;F6 / M: G2;G8;E10;F10;F14;E16 / T: E18 |
| [304074](https://moonboard.com/Problems/View/304074/strawberry-squid) | strawberry-squid | 7C | 7A+ | 11 | False | S: C5;D5 / M: F9;D11;F15 / T: D18 |
| [332306](https://moonboard.com/Problems/View/332306/furia-demoniaca) | furia-demoniaca | 7A | 6B+ | 12 | False | S: C6;D6 / M: D7;A9;D10;C13;E13;E15 / T: G18 |
| [309382](https://moonboard.com/Problems/View/309382/project-1) | project-1 | 7B+ | 7A | 5 | False | S: J2;H5 / M: H8;D9;G11;E14;H16 / T: G18 |
| [185624](https://moonboard.com/Problems/View/185624/spew-4) | spew-4 | 7A | 6B+ | 6 | False | S: I5 / M: E8;G8;G13;E15;E16 / T: C18 |
| [154808](https://moonboard.com/Problems/View/154808/3) | 3 | 7A | 6B+ | 101 | False | S: F5 / M: J8;I11;K11;G13;E14 / T: E18 |
| [171012](https://moonboard.com/Problems/View/171012/robert-paulson) | robert-paulson | 7C | 7A+ | 8 | False | S: A5;C5 / M: H9;B11;I12;G15 / T: K18 |

