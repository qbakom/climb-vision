# Drabinka modeli — walidacja (repeats >= 5, n=1717); trening: repeats >= 2 (n=14988)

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
