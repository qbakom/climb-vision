# Końcowy pomiar na zbiorze testowym (jednorazowy)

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
