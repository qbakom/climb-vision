# Analiza błędów — model deepset-coral, walidacja (repeats >= 5, n=1717)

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
