# Która grupa cech chwytów niesie sygnał? (tylko walidacja)

Model sondujący: hgb (klasyfikacja), trening repeats >= 2, walidacja repeats >= 5 (n=1717). Analiza nie wpływa na wybór modelu ani na regułę przyjęcia cech.

| tożsamość chwytu w modelu | dodana grupa cech | exact A → B | ±1 A → B | MAE A → B | ΔMAE (B−A), 95% CI | p(B nie lepszy) |
|---|---|---|---|---|---|---|
| nie (tylko geometria) | typ + kierunek chwytu (CruxCoach, etykiety maszynowe) i pary kierunków z nich | 48.2% → 47.9% | 69.2% → 71.1% | 1.138 → 1.089 | -0.049 [-0.097, -0.002] | 0.022 |
| nie (tylko geometria) | cechy eksperckie GradeNet (użyteczność w 6 kierunkach, LH/RH) i pary kierunków z nich | 48.2% → 50.9% | 69.2% → 75.8% | 1.138 → 0.885 | -0.253 [-0.307, -0.196] | 0.000 |
| nie (tylko geometria) | montaż: oficjalna orientacja + zestaw chwytów | 48.2% → 47.9% | 69.2% → 71.6% | 1.138 → 1.040 | -0.098 [-0.150, -0.045] | 0.000 |
| nie (tylko geometria) | tylko pary kolejnych chwytów ciągnących w tę samą / przeciwną stronę | 48.2% → 47.6% | 69.2% → 70.9% | 1.138 → 1.062 | -0.076 [-0.119, -0.034] | 0.001 |
| nie (tylko geometria) | wszystkie grupy razem | 48.2% → 52.2% | 69.2% → 75.9% | 1.138 → 0.854 | -0.284 [-0.338, -0.224] | 0.000 |
| tak (one-hot) | typ + kierunek chwytu (CruxCoach, etykiety maszynowe) i pary kierunków z nich | 52.3% → 52.0% | 78.2% → 77.2% | 0.822 → 0.849 | +0.027 [-0.006, +0.059] | 0.953 |
