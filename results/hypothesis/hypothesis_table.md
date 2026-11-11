# Hipoteza opiekuna: czy cechy chwytów (typ, kierunek) poprawiają wynik?

Walidacja: repeats >= 5, n=1717. Dostępne atrybuty w mapie boardu: cechy eksperckie ['gn_down', 'gn_left', 'gn_leftupper', 'gn_lh', 'gn_rh', 'gn_right', 'gn_rightupper', 'gn_up'], kierunek=True, typ=True.

| porównanie | A | B | exact A → B | ±1 A → B | MAE A → B | ΔMAE (B−A), 95% CI | p(B nie lepszy) |
|---|---|---|---|---|---|---|---|
| best model +/- hold attributes | deepset-coral | deepset+attr-coral | 52.0% → 51.3% | 82.9% → 81.7% | 0.705 → 0.735 | +0.030 [+0.010, +0.049] | 0.998 |
| coordinates only (no hold identity) +/- hold attributes | deepset[no-id]-coral | deepset[no-id]+attr-coral | 50.0% → 52.8% | 81.7% → 82.3% | 0.764 → 0.707 | -0.056 [-0.089, -0.024] | 0.000 |
| boosting +/- hold-attribute aggregates and same-direction pair counts | hgb[onehot+geom] | hgb[onehot+geom+attr] | 52.3% → 52.3% | 78.2% → 76.9% | 0.822 → 0.831 | +0.009 [-0.031, +0.051] | 0.673 |
| boosting: geometry only +/- hold attributes (no hold identity) | hgb[geom] | hgb[geom+attr] | 48.2% → 52.2% | 69.2% → 75.9% | 1.138 → 0.854 | -0.284 [-0.338, -0.224] | 0.000 |
