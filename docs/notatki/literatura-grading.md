> Notatki robocze z researchu (2026-11-11), skopiowane do repo jako źródło dowodów. Ścieżki `/srv/root/...`, `board-map-sources/`, `board-map-work/`, `zrodla/` itp. odnoszą się do maszyny, na której powstały; skrypty są w `docs/notatki/skrypty/`.

# Literatura: predykcja wyceny problemów MoonBoard — punkty odniesienia (produkt A) i wnioski do „next steps” (produkt D)

Stan: 2026-11-11. Zakres: PointGrade, Dharma & Fushimi, GradeNet oraz cytowane baseline'y (PR23, DSS17, Tai/moonGen, Grant 2023, Stapel 2023).

Konwencje
- Każda liczba ma źródło: URL (+ strona/tabela/sekcja) albo ścieżkę lokalną (`plik:linia`, komórka notebooka).
- **UNVERIFIED** = nie udało się potwierdzić w źródle pierwotnym.
- **[obl. własne]** = policzone przez nas z plików lokalnych. Skrypty: `/srv/root/cv-scratch/research/skrypty/`. Pickle GradeNet czyta `safe_inspect.py` z whitelistą klas numpy, bez wykonywania kodu z pliku.
- **[repo]** = fakt z kodu albo danych autorów, nie z tekstu pracy.
- Kopie źródeł (PDF, tekst, notebooki, klony repo, zrzuty rysunków): `/srv/root/cv-scratch/research/zrodla/<praca>/`.
- „s.” = strona PDF lub strona artykułu.

---

## 1. PointGrade — Stotz et al. (Columbia, Brown), arXiv:2609.17770v1, 15 IX 2026

Źródła: https://arxiv.org/abs/2609.17770 oraz lokalnie `/srv/root/climb-vision-lit/2609.17770.pdf` i `/srv/root/climb-vision-lit/pointgrade.txt`. Licencja arXiv: CC BY-NC-SA 4.0 (https://arxiv.org/html/2609.17770).

**(a) Dane**
- Tablica: „2016 MoonBoard set/layout” (s.3). Na s.1: „11x18 grid” i „the board's 139 holds”. Ablacja z s.4 używa geometrii „hold #1 of the Original School Holds set”. Kąt ściany: nie podano.
- Problemy: „taken from Chang and Duh [DC21], who extracted them from the official MoonBoard app and filtered them to remove 'low quality' submissions” (s.3). GradeNet sam opisuje scrape strony www, nie aplikacji (§3a).
- N: „20157 training, 2442 evaluation and 2497 test problems” (s.3), razem 25 096.
- Skany 3D (zrobione przez autorów):
  - kupili wszystkie chwyty układu 2016 i zeskanowali je skanerem Creality Raptor Pro (tryb blue laser) na talerzu obrotowym;
  - skany z kilku orientacji połączono w jeden;
  - mesh ma 100k–300k ścianek i został ręcznie zorientowany;
  - decymacja QSLIM (gpytoolbox) do 10 000 trójkątów (s.3, Fig. 2).
- Data skanowania: UNVERIFIED (nie podano).

**(b) Filtry**: przejęte z GradeNet. Opis na s.3: BetaMove „first filters out problems with zero attempts and problems mislabeled as the highest difficulty”. Własnych filtrów ani deduplikacji nie opisano.

**(c) Split**: split GradeNet o licznościach jak wyżej (s.3). Metodę i seed opisuje §3c. Czy ID są identyczne z plikami GradeNet: UNVERIFIED. Zgadzają się liczności, a praca deklaruje „building on the official implementations released by GradeNet” (s.3).

**(d) Etykiety**: V-scale, „an integer from 0 to 9, corresponding to the grades V4 to V13” (s.3), czyli 10 klas.

**(e) Modele** (s.3)
- Gałąź 1: BetaMove → GradeNet → wektor 20-D.
- Gałąź 2: meshe chwytów danego problemu → 1024 punkty → PointNet++ → wektor 1024-D.
- Głowica: konkatenacja → MLP 1044→512→256→10 (ReLU+Dropout), predykcja przez argmax.
- Trening w 3 etapach: GradeNet z weighted CE, potem PointNet++ z CE, na końcu MLP z CE. Optymalizator Adam, GPU RTX A6000 (s.3–4).
- Baseline'y uruchomiono z implementacji PR23 i DC21 (s.3).

**(f) Wyniki** — Table 1 (s.2). Test = split testowy GradeNet (2 497 problemów).

| Metoda | Train acc | Eval acc | Test acc | Test ±1 | Test F1 |
|---|---|---|---|---|---|
| GradeNet (re-run) | 49.06% | 48.61% | 47.78% | 86.98% | 0.2347 |
| PointNet++ | 51.91% | 51.21% | 50.86% | 84.18% | 0.1877 |
| 2DCNN | 60.00% | 49.92% | 48.14% | 86.38% | 0.2406 |
| Linear Regression | 36.36% | 34.64% | 37.20% | 83.46% | 0.1453 |
| Linear SVR | 39.91% | 38.66% | 40.33% | 82.90% | 0.1526 |
| RBF SVR | 62.92% | 49.55% | 48.70% | 87.71% | 0.2153 |
| Decision Tree Regressor | 95.41% | 41.32% | 41.33% | 77.21% | 0.2251 |
| XGBoost Regressor | 49.45% | 43.41% | 44.65% | 85.70% | 0.2016 |
| Ours (Concurrently Trained) | 52.38% | 52.75% | 51.41% | 84.45% | 0.1903 |
| Ours (No Hold Geometry) | 51.58% | 52.83% | 52.42% | 84.96% | 0.1900 |
| **Ours** | 55.48% | 55.46% | **54.18%** | **88.01%** | **0.2750** |

- Rozkład wyników Ours: 54.18% trafień, 33.83% „off by one”, 11.99% większych błędów (s.4, Fig. 5).
- Fig. 3 (s.4): problemy V4 przewidziano jako V4 w 75%, jako V5 w 23%, jako V6 w 0.5%. Pozostałe wiersze są tylko jako słupki, bez liczb.
- Na s.3 GradeNet ma „46.7% test set accuracy” (liczba z pracy GradeNet). Re-run w Table 1 daje 47.78%.
- MAE nie jest raportowane. Rodzaj uśrednienia F1 (macro/weighted) nie jest podany, więc UNVERIFIED. Wyników tylko na benchmarkach brak.

**(g) Kod i dane**
- W PDF ani na stronach abs/HTML arXiv nie ma linku do kodu ani do skanów.
- Na https://cs.columbia.edu/~silviasellan/ i https://gatc.cs.columbia.edu/ nie ma wpisu PointGrade (sprawdzone 2026-11-11, render w Playwright). WebSearch nie znalazł repozytorium.
- Wniosek: czy skany 3D i kod są publiczne — **UNVERIFIED (nie znaleziono)**.

---

## 2. Dharma & Fushimi 2026 — „Meta-learning-Based Integration of Set Encoder Outputs for MoonBoard Difficulty Estimation”, *Machine Learning* 115:147

Metadane: Tokyo University of Technology. Received 31 I 2026, Accepted 26 V 2026, Published 11 VI 2026 (s.1). Special Issue on Discovery Science 2025 (wg strony Springer). DOI 10.1007/s10994-026-07089-9.

**Dostęp i źródła**
- Strona https://link.springer.com/article/10.1007/s10994-026-07089-9:
  - zapytanie curl zwraca stronę „Client Challenge” (zapis: `/srv/root/climb-vision-lit/dharma-article.html`);
  - WebFetch i headless Chromium (zwykłe przeglądanie) pokazują podgląd „This is a preview of subscription content”;
  - sekcja Rights: „Springer Nature or its licensor … holds exclusive rights”;
  - s.1 PDF: „© The Author(s), under exclusive licence to Springer Science+Business Media LLC”;
  - wniosek: **praca nie jest Open Access**.
- Publicznie widoczne są abstrakt, referencje oraz strony rysunków `/figures/1..4` z podpisami. Zapis: `/srv/root/cv-scratch/research/zrodla/dharma-springer/` (`extract.json`, `figures.json`, `fig1-4.png`).
- Preprintu na arXiv ani ResearchGate nie znalazł WebSearch (2026-11-11).
- **Pełny tekst** pochodzi z PDF wgranego przez użytkownika w tej sesji: md5 `e275e7c9dbbf73a62866c90670d2ce7c`, kopia `/srv/root/climb-vision-lit/dharma-fushimi-2026.pdf`. Plik ma 24 strony artykułu i stronę „Terms and Conditions … Springer Nature” ze wzmianką o ResearchGate. Nie pobierałem go sam. Tekst wyciągnięty pdftotext: `zrodla/dharma-springer/dharma-fushimi-2026.layout.txt`.
- **Kod i dane**: https://github.com/fuppo27/patr2025. Repo jest publiczne, ma jeden commit `1947ec9b84c4e084e734e557a4ee77383585916d` (2026-05-09, „all files are included”) i nie ma pliku LICENSE. Klon: `zrodla/patr2025/`.
- Osobna notatka innego agenta: `/srv/root/cv-scratch/research/literatura-dharma.md` (jej treści nie weryfikowałem).

**(a) Dane**
- Tablica: „MoonBoard 2024 layout, which consists of an 18 × 11 grid of holds” (s.5). Współrzędne x∈{0..10}, y∈{0..17} (s.7). Zestawy chwytów i kąt ściany: nie podano, więc UNVERIFIED.
- Źródło: „derived from the MoonBoard 2024 problem database, which originally contained 10,388 problems” (s.10, Sect. 4.1). Abstrakt mówi o „a curated MoonBoard 2024 dataset”. Sposób pozyskania (scrape, API, aplikacja), wykonawca i data: nie podano, więc UNVERIFIED.
- Table 3 „after data cleaning” (s.10): V4 3246, V5 3104, V6 1367, V7 826, V8 1050, V9 485, V10 310, razem 10 388. Liczba „originally” jest więc równa liczbie po czyszczeniu. Kroków czyszczenia nie opisano.
- [repo] Pliki JSON-lines w `data/` [obl. własne, `skrypty/patr_data_stats.py`]:

| plik | N | benchmark=True | klasy |
|---|---|---|---|
| cleaned_moonboard2024.json | 17 309 | 261 | V4–V10 |
| cleaned_moonboard2024_rated.json | 10 389 | 243 | V4–V10 |
| cleaned_moonboard2024_grouped.json (ładowany w `main.py:203`) | 10 388 | 243 | V4–V10, rozkład = Table 3 |
| cleaned_moonboard2024_filtered_ds.json | 10 308 | 243 | V4–V10 |
| cleaned_moonboard2024_filtered_sf.json | 10 229 | 241 | V4–V10 |

- [repo] Pola rekordu: `problem_name`, `grade` (V), `holds` (pozycje A1–K18), `benchmark`. Pliki rated, grouped i filtered_* mają dodatkowo `constraint`="any_marked_holds" i `rated`=True. Pola z liczbą powtórzeń brak.
- [repo] W pliku grouped 5 367 z 10 388 list `holds` zawiera powtórzoną pozycję. Znaczenie powtórzeń: UNVERIFIED.
- Cechy chwytów, nadane ręcznie (s.10–11):
  - trudność w skali 1–10 i typ chwytu: jug, crimp, pinch, sloper, undercling, pocket, foothold („T = 7”);
  - „annotated collaboratively by the authors and two experienced climbers … based on a shared guideline … Disagreements were resolved through discussion”;
  - na s.5: „given based on physical texture, shape, and ergonomic characteristics observed from the on-board inspection”.
- [repo] `data/hold_difficulty.txt` [obl. własne]:
  - 198 pozycji, trudność od 1 do 10 (rozkład 1:2, 2:3, 3:21, 4:32, 5:40, 6:28, 7:31, 8:21, 9:18, 10:2);
  - 10 etykiet typu (foothold, jug, under, pinch, crimp, sloper, pocket, sidepull, gaston, undercling), co nie zgadza się z T = 7 w tekście.

**(b) Filtry**
- Minimalna liczba powtórzeń: nie podano, więc UNVERIFIED. W danych [repo] takiego pola nie ma.
- Benchmarki nie są wydzielane: „we use the full dataset … accepting that the labels contain noise” (s.21, Sect. 6.3).
- Etykietą jest pole `grade` [repo `main.py:194`]. User grade nie występuje w danych.
- Deduplikacji nie opisano. [repo] W pliku grouped jest 147 grup identycznych (po posortowaniu) list chwytów, obejmujących 296 rekordów [obl. własne].
- Znaczenie plików rated/grouped/filtered_* i reguł „curated/cleaning”: UNVERIFIED.

**(c) Split**
- s.10: „80% and 20% stratified split … The validation split served both as a development set for monitoring training behaviour and as the final evaluation set. No separate test set was constructed”.
- s.12: „25 independent stratified train/validation splits … We report the mean and standard deviation across the 25 splits”.
- [repo] `split_data.py`: `train_test_split(test_size=0.2, stratify=grade, random_state=42+i)` dla i=0..24. Pliku indeksów (`result/split_indices.json`) nie ma w repo. Można go odtworzyć z seedów, ale zgodność z runami z pracy jest UNVERIFIED.

**(d) Etykiety**
- V4–V10, czyli 7 klas (s.5, s.10, macierz w Fig. 4). Klas nie łączono.
- [repo] Mapa V4..V11 → 0..7 (`main.py:88-89`), ale w danych występuje 7 klas.
- Ordinal: 6 progów P(V4)…P(V9). Opis z Table 5: „accuracy of the binary threshold decision separating grades below and above Vk”.

**(e) Modele**
- Wejście na chwyt: ID (embedding), trudność/10, multi-hot typu, współrzędne (x/10, y/17) (s.6–7).
- Fuzja cech (s.7): Concat x_i=[e(h_i)‖d_i‖t_i‖p_i] albo Additive (suma projekcji z uczonymi wagami skalarnymi).
- Baseline'y ST i DS dostają tylko ID chwytu (s.11).
- SetTransformer: stos ISAB, potem PMA z S=1 (s.8). D_emb=64, D_hidden=128, 16 inducing points (s.11). Liczby głów attention praca nie podaje; w kodzie jest 4 (`models/classifier.py:21`). [repo] 2×ISAB z LayerNorm (`classifier.py:28-36`).
- DeepSet: współdzielona transformacja i pooling (s.11). [repo] φ = Linear 64→128→128→128 (ReLU), mean pooling, ρ = Linear-ReLU-Linear (`classifier.py:63-92`).
- Trening: 20 epok, Adam, lr 1e-4, batch 16, bez early stopping i bez schedulera (s.11). Klasyfikacja: weighted CE z wagami „inverse class frequency” (s.10). [repo] `compute_class_weight('balanced')` (`main.py:267`).
- Ordinal:
  - praca: „cumulative logits … cumulative logistic loss. This objective enforces monotonicity across thresholds” (s.10);
  - [repo] głowica `OrdinalHead` = Linear(D, K−1) + sigmoid (`models/modules_modified.py`), strata BCE na celach 1[y>k], predykcja = liczba progów z p>0.5 (`models/utils_ordinal.py`);
  - w kodzie nie ma jawnego wymuszenia monotoniczności.
- Ensemble:
  - metoda główna to stacking z meta-modelem uczonym out-of-fold, K=5 (s.8–9, s.11);
  - „Neural stacking” to lekki meta-model na wewnętrznych reprezentacjach ST, w dwóch osobnych wariantach: mean-pooled i PMA (s.9);
  - [repo] meta-model = `nn.Linear` na [logity + stany enkodera], 5 epok, lr 1e-3 (`train_models.py:52-53, 588-611`);
  - metody porównawcze: soft voting (jako „Bagging”), ważone głosowanie w stylu AdaBoost, stacking GBM i XGBoost na konkatenacji logitów (s.11–12); [repo] XGBoost: n_estimators=300, lr=0.05, max_depth=4 (`main.py:1211`);
  - grupy modeli: ST, DS, All.

**(f) Wyniki** — zbiór walidacyjny, średnia ± SD z 25 splitów. MAE i F1 w pracy nie występują.

Table 4 (s.13), klasyfikacja; wartości dla ±1 podano bez SD:

| Model | Overall strict | Overall ±1 |
|---|---|---|
| SetTransformer (Baseline) | 42.73 ± 1.46 | 79.17 |
| SetTransformer (Additive) | 44.33 ± 1.57 | 79.65 |
| SetTransformer (Concat) | 43.84 ± 1.56 | 79.44 |
| DeepSet (Baseline) | 42.04 ± 1.80 | 80.29 |
| DeepSet (Additive) | 42.26 ± 1.38 | 79.69 |
| DeepSet (Concat) | 42.24 ± 1.43 | 80.29 |
| Soft Voting (All / ST / DS) | 46.26 ± 1.13 / 46.33 ± 1.16 / 42.43 ± 1.22 | 82.66 / 82.07 / 80.56 |
| AdaBoost (All / ST / DS) | 46.28 ± 1.23 / 46.29 ± 1.15 / 42.36 ± 1.18 | 81.11 / 81.72 / 81.80 |
| Neural Stacking (All) | 47.02 ± 1.23 | 83.07 |
| Neural Stacking (ST PMA) | 47.50 ± 0.62 | 83.03 |
| Neural Stacking (ST Mean) | 47.94 ± 0.73 | **83.10** |
| Neural Stacking (DS) | 44.22 ± 0.82 | 82.59 |
| GBM Stacking (All / ST / DS) | 48.06 ± 0.91 / 47.36 ± 0.91 / 46.09 ± 0.71 | 82.49 / 82.76 / 80.62 |
| XGBoost Stacking (All) | **48.07 ± 0.85** | 82.55 |
| XGBoost Stacking (ST / DS) | 47.50 ± 0.87 / 46.71 ± 0.69 | 82.75 / 81.08 |

Dokładność per klasa dla wybranych modeli (Table 4, s.13):

| Model | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|---|---|---|---|---|---|---|---|
| ST (Baseline) | 68.55±3.30 | 36.50±4.80 | 27.74±6.48 | 27.05±4.87 | 26.82±5.21 | 24.62±5.45 | 25.10±7.65 |
| DS (Baseline) | 67.40±6.52 | 35.36±3.97 | 30.95±4.80 | 17.38±6.86 | 27.71±7.01 | 21.73±12.21 | 38.65±11.21 |
| Neural Stacking (ST Mean) | 70.37±1.31 | 55.05±1.89 | 25.34±3.21 | 16.17±2.14 | 34.72±2.54 | 18.39±3.12 | 17.29±4.36 |
| XGBoost Stacking (All) | 70.69±1.40 | 54.81±1.89 | 24.42±2.60 | 17.16±2.15 | 35.71±3.03 | 19.22±3.29 | 17.35±4.09 |

Table 5 (s.14), regresja porządkowa:
- Średnia dokładność po progach dla wszystkich modeli:
  - ST Baseline / Additive / Concat: 87.08 / 87.81 / 87.63;
  - DS Baseline / Additive / Concat: 86.94 / 86.80 / 86.94;
  - Soft Voting All / ST / DS: 88.23 / **88.61** / 86.91;
  - AdaBoost All / ST / DS: 88.36 / 88.60 / 86.90;
  - Neural Stacking All / ST PMA / ST Mean / DS: 88.41 / 88.00 / 88.06 / 86.34;
  - GBM All / ST / DS: 88.09 / 88.07 / 86.83;
  - XGBoost All / ST / DS: 88.04 / 87.97 / 86.48.
- Wartości per próg P(V4)…P(V9) dla wybranych modeli:
  - ST Baseline: 81.62±0.64, 81.43±0.71, 83.88±0.64, 86.73±0.70, 92.16±0.53, 96.65±0.18;
  - DS Baseline: 79.60±0.89, 80.55±0.66, 84.20±0.51, 87.53±0.57, 92.76±0.25, 97.01±0.03;
  - Soft Voting (ST): 82.96±0.77, 83.72±0.68, 86.45±0.65, 88.45±0.50, 93.09±0.38, 96.99±0.10.

Pozostałe wyniki:
- Korelacja wektorów błędów: ST baseline vs additive 0.56, vs concat 0.53; dla DS 0.93 i 0.94 (s.16).
- Najlepszy model wg strict to XGBoost stacking (All) (s.18).
- Fig. 4 (s.18), przekątna macierzy pomyłek znormalizowanej wierszami: V4 0.71, V5 0.55, V6 0.24, V7 0.17, V8 0.36, V9 0.19, V10 0.17.
- Table 1 (s.4) pracy przytacza wyniki innych prac (strict/±1):

  | Praca | Model | Wersja MB | Strict | ±1 |
  |---|---|---|---|---|
  | Dobles | CNN | 2016 | 34.00 | brak |
  | Duh & Chang | RNN | 2016 | 46.70 | 84.70 |
  | Grant | Transformer | 2017 | 48.80 | 85.30 |
  | Tai | GCN | 2016 | 21.90 | 56.30 |

- Wyników tylko na benchmarkach brak. Ewaluacji na MB2016 brak: „we do not directly evaluate training and testing on earlier MoonBoard configurations, such as MoonBoard 2016” (s.20).

**Pozostaje UNVERIFIED** (brak w pełnym tekście):
- pochodzenie i data danych;
- kroki „data cleaning”;
- zestawy chwytów i kąt ściany;
- minimalna liczba powtórzeń;
- liczba głów attention i seedy splitów (te znamy tylko z kodu);
- MAE, F1 oraz SD dla ±1.

---

## 3. GradeNet — Duh & Chang (Stanford), arXiv:2102.01788v1 (2 II 2021) + repo MoonBoardRNN

Źródła:
- artykuł: https://arxiv.org/abs/2102.01788, lokalnie `zrodla/gradenet-arxiv/2102.01788v1.pdf`;
- raport CS230 Spring 2020: http://cs230.stanford.edu/projects_spring_2020/reports/38850664.pdf (ma te same liczby w Table 2);
- repo: https://github.com/jrchang612/MoonBoardRNN @ `f25af6dd163c247e8bc150e612ac232618502031`, licencja Apache-2.0. Pobrane pliki w `zrodla/moonboardrnn/`, dane w `/srv/root/cv-scratch/dl-moonrnn/`, historia gita w `zrodla/moonboardrnn-history.git`.

**(a) Dane**
- Tablica: w tekście tylko „18 rows and 11 columns” (s.1). Wersja 2016 wynika z nazw plików repo (`moonGen_scrape_2016_final`, `HoldFeature2016*`, `moonboard2016Background.jpg`) oraz z opisu w Grant et al. 2023 (s.5–6) i PointGrade (s.3). Zestawy chwytów i kąt ściany: nie podano.
- Źródło: „MoonBoard's official website hosts a database … We scraped 30634 MoonBoard problems using a modified Selenium scraping script based on gestalt-howard's Github project moonGen” (s.3, Sect. 3).
- Data: surowe dane weszły do repo commitem `fc77baf` „add scraped raw data” z 2020-04-23 (git log). Scrape jest więc nie późniejszy niż 2020-04-23; dokładna data UNVERIFIED.
- Rozmiar:
  - plik `moonGen_scrape_2016_final` ma 30 642 rekordy [obl. własne];
  - 8 kluczy odpadło w Step1 z błędem (wynik komórki 7 w `preprocessing_Step1_data_preprocessing_v2.ipynb`); wszystkie mają więcej niż 2 chwyty startowe lub końcowe [obl. własne];
  - 30 642 − 8 = 30 634, czyli liczba z pracy;
  - po filtrach zostaje 25 096 = 20 157 + 2 442 + 2 497 (s.3).
- Pola rekordu: url, start/mid/end, grade (Font), user_grade, is_benchmark, repeats, problem_type, is_master, setter.
- Rozkład `grade` w surowym pliku [obl. własne]: 6B 9, 6B+ 10 153, 6C 3 836, 6C+ 4 617, 7A 4 045, 7A+ 3 074, 7B 1 551, 7B+ 1 622, 7C 1 061, 7C+ 389, 8A 181, 8A+ 51, 8B 29, 8B+ 24.
- Inne liczności surowego pliku [obl. własne]:
  - `user_grade` jest dla 8 972 rekordów;
  - `is_benchmark` = True: 367;
  - repeats = 0: 5 525; repeats ≥ 1: 25 117; repeats ≥ 5: 13 526;
  - `is_master` = False we wszystkich rekordach;
  - `problem_type` = 'Crimp' w 52 rekordach, None w pozostałych.

**(b) Filtry** (s.3, zweryfikowane w kodzie)
1. Konwersja Font → V z łączeniem klas: 6B/6B+→V4, 6C/6C+→V5, 7B/7B+→V8; mapa w `get_grade_map`, `preprocessing_helper.py:69-88`.
2. Usunięcie wszystkich V14 (24 problemy) „because many of them are clearly mislabeled with very easy moves”.
3. Usunięcie problemów znalezionych w analizie błędów: 1 z błędnymi chwytami startowymi i 6 z „unrealistically large numbers of holds”. W kodzie to `fail_list` z 31 kluczy (Step3, komórka 7) = 24×8B+ oraz 7 innych [obl. własne].
4. Usunięcie problemów bez powtórzeń, czyli minimum repeats ≥ 1 (Step3, komórki 20–23).

Dodatkowo:
- Benchmarki nie są ani filtrowane, ani osobno traktowane. W splitach jest ich 290 w train, 44 w dev i 33 w test, czyli wszystkie 367 [obl. własne].
- Etykietą jest pole `grade`, nie `user_grade`: zgodność z mapą Font→V wynosi 100% we wszystkich 3 splitach [obl. własne]. Funkcja `gradeTransFromFontToV` (uśrednianie grade i user_grade, `preprocessing_helper.py:749-787`) istnieje, ale etykiety w plikach splitu nie mają z nią związku.
- Zgodność `user_grade` z etykietą tam, gdzie user_grade jest [obl. własne]: train 6 571/7 201, dev 798/875, test 816/886.
- Deduplikacji nie było:
  - w surowym pliku jest 60 grup identycznych zestawów chwytów (127 problemów);
  - 5 problemów testowych ma zestaw chwytów identyczny z problemem treningowym [obl. własne].

**(c) Split** (`preprocessing_Step3_partition_train_test_set_v2.ipynb`)
- Wejście: 30 603 problemy po `fail_list` (komórki 12, 15).
- `np.random.seed(0)`, losowa permutacja, podział 24 603 train / 3 000 dev / 3 000 test (komórki 15–18). Bez stratyfikacji.
- Następnie z każdego zbioru usunięto problemy z repeats = 0. Wynik: 20 157 / 2 442 / 2 497 (komórki 20–23). Liczności zgadzają się z plikami [obl. własne].
- Klucze się nie pokrywają między zbiorami. Wszystkie 25 117 problemów z repeats ≥ 1 są rozliczone: 25 096 jest w splitach, 21 w kluczach usuniętych (7 w Step1, 14 w `fail_list`) [obl. własne].
- Pliki są publiczne i zawierają ID problemów: `preprocessing/{training,dev,test}_seq_n_12_rmrp0` (pickle z polami `X` (n,12,22), `Y`, `keys`, `tmax`; X znormalizowane przez `model_helper.normalization`).
- Rozkład w teście [obl. własne]: V4 855, V5 726, V6 334, V7 207, V8 269, V9 72, V10 21, V11 11, V12 1, V13 1.

**(d) Etykiety**: V-scale V4–V13, 10 klas (s.3; `model/model_helper.py:207-209`). Łączenie klas Font opisuje punkt (b)1.

**(e) Model**
- BetaMove: beam search z beam = 8. Parametry dostrojono na 20 problemach dev; zgodność z ekspertem 19/20 (95%) na 20 problemach testowych (s.2).
- Wejście: do 12 ruchów, każdy opisany 22 cechami (`preprocessing_helper.py:720-736`):
  - pozycja celu (x, y) i ręka;
  - hold score celu, ręki pozostającej i ręki ruszającej się;
  - wektory dx/dy;
  - 7 regionów stóp (FootPlacement);
  - MoveSuccessRate.
  Opis w pracy: App. A2, s.5.
- Architektura (`GradeNet.ipynb`, komórka 6):
  - Masking → LSTM(20, return_sequences) → Dense 100-80-75-50-20-10 (ReLU);
  - gałąź pomocnicza: Flatten → softmax(10);
  - gałąź główna: LSTM(20) → LSTM(20) → Dense 15 → Dense 15 → softmax(10).
- Strata: suma dwóch sparse CE. Optymalizator Adam, batch 256.
- Trening (komórki 9–10):
  - 100 epok z class_weight {0:1, 1:1, 2:2, 3:2, 4:1, 5:4, 6:2, 7:4, 8:8, 9:8};
  - potem 100 epok z {0:1, 1:1, 2:2, 3:4, 4:1, 5:4, 6:8, 7:8, 8:8, 9:8};
  - seed numpy i tf = 0.
  - Praca to potwierdza: „weights were adjusted after training for 100 epochs … 200 epochs” (App. A2, s.5).

**(f) Wyniki**

Table 2 (s.3):

| | HLP | GradeNet train | GradeNet dev | GradeNet test | Naive RNN dev | Ref[1] CNN | Ref[2] Graph NN | Ref[3] MLP |
|---|---|---|---|---|---|---|---|---|
| Accuracy | 45.0% | 64.3% | 47.5% | **46.7%** | 34.7% | 34.0% | Not reported | 35.6% |
| ±1 accuracy | 87.5% | 91.3% | 84.8% | **84.7%** | Not evaluated | Not reported | Not reported | 74.5% |
| F1 | – | 0.506 | 0.242 | **0.255** | 0.165 | Not reported | 0.310 | Not reported |
| AUC | – | 0.898 | 0.764 | 0.773 | Not evaluated | Not reported | 0.73 | Not reported |

Notebook `model/GradeNet.ipynb` (wagi `GradeNet.h5`), w kolejności train / dev / test:
- macro-F1 (`average='macro'`, komórki 23–25): 0.5057 / 0.2415 / 0.2546;
- exact (komórki 27–29): 0.6427 / 0.4746 / 0.4666;
- ±1: 0.9129 / 0.8485 / 0.8474;
- **MAE w klasach V** (komórka 33): 0.4650 / 0.7330 / 0.7405;
- KL: 0.863 / 1.350 / 1.392;
- AUC macro OvR (komórka 36): 0.9422 / 0.8626 / 0.8702.
- AUC w notebooku różni się od Table 2 (0.898 / 0.764 / 0.773); źródło rozbieżności UNVERIFIED.

Per klasa na teście (komórka 35; P/R/F1, n):

| Klasa | P | R | F1 | n |
|---|---|---|---|---|
| V4 | .676 | .726 | .700 | 855 |
| V5 | .464 | .405 | .432 | 726 |
| V6 | .252 | .353 | .294 | 334 |
| V7 | .188 | .145 | .164 | 207 |
| V8 | .380 | .294 | .331 | 269 |
| V9 | .209 | .194 | .201 | 72 |
| V10 | .308 | .381 | .340 | 21 |
| V11 | .077 | .091 | .083 | 11 |
| V12 | 0 | 0 | 0 | 1 |
| V13 | 0 | 0 | 0 | 1 |

Weighted F1 na teście = 0.4630.

Inne wyniki z pracy:
- HLP (Table A.1, s.5): 3 ekspertów oceniało 40 problemów bez wspinania się:

  | Oceniający | Exact | ±1 |
  |---|---|---|
  | Ekspert 1 | 47.6% | 82.5% |
  | Ekspert 1, druga próba | 30% | 77.5% |
  | Ekspert 2 | 42.5% | 87.5% |
  | Ekspert 3 | 45% | 87.5% |
  | „Estimated HLP” | 45.0% | 87.5% |

- Table 1 (s.2) przytacza wcześniejsze prace: CNN [DSS17] 34%; GCN+text AUC 0.73 [Tai]; Kempen 64% (tylko easy vs hard); Houghton: LSTM 29.9%, MLP 35.6%, RF 16.5%.
- Wyników tylko na benchmarkach brak.

**(g) Kod i dane**
- Repo zawiera surowy scrape, cechy chwytów, pliki splitu, notebooki i wagi `GradeNet.h5`. Licencja Apache-2.0 (GitHub API).
- Demo: https://jrchang612.github.io/MoonBoardRNN/website/ (s.2).
- Zgłoszone problemy:
  - issue #3: notebook Step1 nie działa w obecnej postaci;
  - issues #5–#8: błędy w kodzie BetaMove i brak kodu generującego `successScoreSequence`;
  - https://github.com/jrchang612/MoonBoardRNN/issues.

### 3.1 „6 hand features” — `raw_data/HoldFeature2016.xlsx` oraz `HoldFeature2016LeftHand.csv` / `RightHand.csv`

Pliki leżą lokalnie w `/srv/root/cv-scratch/dl-moonrnn/` [obl. własne]:
- `HoldFeature2016.xlsx`: arkusz „HoldFeature2016”, kolumny `X_coord`, `Y_coord`, `Difficulties`. Ma 141 pozycji, a `Difficulties` to 6-cyfrowy kod z cyframi 0–9.
- `HoldFeature2016LeftHand.csv` i `RightHand.csv`: te same kolumny, ale `Difficulties` to jedna cyfra 0–9. Każdy ma 140 pozycji. Xlsx ma dodatkowo pozycję (5,17), czyli F18.
- Historia w gicie: xlsx od 2020-04-26 (`eaf340f` „add preprocessing code”), pliki LH/RH od 2020-05-15 (`b9ecf81` „add left and right hand features”).

Co mówią źródła (cytaty):
1. README repo: „This folder contains the hold difficulty scores evaluated by climbing experts (`\raw_data\HoldFeature2016LeftHand.csv`, `\raw_data\HoldFeature2016RightHand.csv`, `\raw_data\HoldFeature2016.xlsx`)”.
2. Praca, s.2 (Sect. 2): „each move's success score can be parameterized by the relative distance between holds and the difficulty scale of each hold”. App. A2, s.5: wektor 22-D zawiera „the difficulty scales of all three holds (f2, f3, f4)”.
3. Praca, s.4 (Acknowledgement): „The authors acknowledged the help from Zhi-Xuan Jian for evaluating the difficulties to grab holds and providing the estimate of human-level performance.”
4. Kod `preprocessing_helper.py`:
   - l.117: „(6 hold features, x, y, is_start, is_end)”;
   - l.160 i 175: `x_vectors[0:6, i] = feature_dict[(x, y)] # 6 hand features`; `feature_dict` pochodzi z xlsx (Step1, komórka 4);
   - l.392 i 396: odczyt LH/RH z komentarzem `#Chiang's evaluation`;
   - l.393–397: zakomentowany wzór `# Duh's evaluation` na 6 cyfrach h0..h5:
     - LH: `max((h0 + 2*h1 + h2 + h5)**1.2, (h2/2 + h3 + h4)) / hyperparameter[1]`;
     - RH: `max((h2 + 2*h3 + h4 + h5)**1.2, (h0 + h1 + h2/2)) / hyperparameter[1]`.
5. `Step2_BetaMove.ipynb`, komórka 1: wejście „[(six hand feature) X, Y, isStart, isFinish]” oraz „Table for each hold's right/left hand difficulty”.
6. Issue #4 (https://github.com/jrchang612/MoonBoardRNN/issues/4):
   - 2023-09-10 pytanie o źródło danych;
   - jrchang612, 2023-09-11: „There is no source citation for that. Yi-Shiou Duh, one of the authors of the paper, developed that.”;
   - pytanie o znaczenie 6 wartości (2023-09-11) i ponaglenie (2023-09-25) zostały bez odpowiedzi;
   - w forku Beakerboy/BetaMove issue #2 „Formalize hand difficulty and features” również nie ma definicji.

Ustalenia:
- **Znaczenie poszczególnych 6 cyfr nie jest nigdzie opisane**: ani w pracy, ani w raporcie CS230, README, kodzie czy issues. Status: UNVERIFIED. Nie wiadomo, czy cyfry oznaczają kierunki, czy typy chwytu.
- Pośrednia wskazówka (hipoteza, UNVERIFIED):
  - wzór `Duh's evaluation` jest lustrzany między LH i RH;
  - LH waży cyfry 1–3 i 6, RH cyfry 3–5 i 6; cyfra 3 występuje w obu, a cyfra 6 jest dodawana dla obu rąk;
  - pasuje to do kodowania 5 kierunków lub stron od lewej do prawej plus składnika niezależnego od ręki, ale autorzy tego nie potwierdzają;
  - [obl. własne] korelacja kolejnych cyfr z LH: 0.29, 0.36, 0.40, 0.15, 0.03, 0.09; z RH: 0.12, 0.03, 0.45, 0.47, 0.22, 0.09;
  - [obl. własne] wzór Duh vs wartości z CSV: r = 0.51 dla LH i 0.59 dla RH.
- Zakresy [obl. własne]:
  - cyfra 1: 0–6;
  - cyfra 2: 0–8;
  - cyfra 3: 0–9;
  - cyfra 4: 0–9;
  - cyfra 5: 0–6;
  - cyfra 6: 0–3, przy czym 120/141 wartości to 0;
  - LH i RH: 0–9;
  - LH = RH dla 77/140 pozycji.
- Kierunek skali LH/RH (wniosek z kodu): większa wartość oznacza łatwiejszy chwyt dla danej ręki. Kod nazywa te wartości „difficulty”, ale używa ich jak wskaźnika łatwości:
  - wartości są mnożone w „success rate” (`overallSuccessRate`, l.417–444);
  - docstring mówi „MoveSuccessRate: estimation of how easy of this move” (l.591);
  - beam search zachowuje 8 największych wyników (l.553);
  - próg zasięgu to `hyperparameter[0] ×` iloczyn wartości obu rąk (l.320, 526).
- Kto przypisał wartości — źródła są niespójne:
  - README: „climbing experts”;
  - Acknowledgement: Zhi-Xuan Jian;
  - kod: LH/RH to „Chiang's evaluation”, wzór 6-cyfrowy to „Duh's evaluation”;
  - issue #4: „Yi-Shiou Duh … developed that”.
  Czy „Chiang” to Zhi-Xuan Jian: UNVERIFIED.
- Użycie w GradeNet: 22-wymiarowe wejście zawiera tylko wartości LH/RH (TargetHoldScore, RemainingHoldScore, MovingHoldScore; `preprocessing_helper.py:615, 630, 644, 728, 730, 733`). Kod 6-cyfrowy trafia do `x_vectors[0:6]` w Step1, ale nie do wejścia GradeNet. Wniosek z kodu: „f2, f3, f4” z App. A2 to właśnie te trzy wartości.

---

## 4. Inne baseline'y cytowane w tych pracach

### 4.1 Petashvili & Rodda 2023 [PR23] — „Board-to-Board: Evaluating Moonboard Grade Prediction Generalization”, arXiv:2311.12419v1 (Univ. of Adelaide)

Źródła: https://arxiv.org/abs/2311.12419 (lokalnie `zrodla/pr23-arxiv/`). Repo: https://github.com/a1773620/Moonboard-Grade-Prediction @ `d4b3c82b0e1959bfe1493f0f8c7962197c1afe64` (lokalnie `zrodla/pr23-github/`).

- **(a) Dane**
  - Tablice MoonBoard 2016, 2017 i 2019, „scraped from the Moonboard API” (Sect. VI). Data pobrania nie jest podana, więc UNVERIFIED.
  - Table I:

    | Edycja | Chwyty | Trasy | Benchmarki |
    |---|---|---|---|
    | 2016 | 142 | 28 568 | 545 |
    | 2017 | 198 | 24 083 | 336 |
    | 2019 | 198 | 11 375 | 383 |

  - Liczby tras w Table I są już po filtrze. Zgadza się to z notebookiem: `(28023, 545, 28568)` (`deep.ipynb`, komórka 27).
- **(b) Filtry**
  - „we select only routes with 5 or more ascents”; w kodzie `df['repeats'] >= 5` (`classical.ipynb`, komórka 2).
  - Etykieta: w pracy „consensus grade of all of its ascents”, w kodzie pole `grade` (`classical.ipynb`, komórki 3 i 14).
  - Deduplikacji nie opisano.
- **(c) Split**
  - Test to wszystkie benchmarki, trening to pozostałe trasy (Sect. VI; `classical.ipynb`, komórka 21).
  - Early stopping liczono na zbiorze testowym: „Early Stopping once the network had not improved on the test set in 20 epochs, with the best weights restored” (Sect. VII-B). W kodzie `validation_data=(X_test, y_test)` (`deep.ipynb`, komórka 36).
  - ID nie są publiczne: pliku `problems MoonBoard 2016 .json` nie ma w repo.
- **(d) Etykiety**: skala Font, 14 indeksów od 6B do 8B+ (`classical.ipynb`, komórka 3). Zadanie traktowane jako regresja z MSE, a MAE i RMSE są liczone w stopniach Font.
- **(e) Modele**
  - klasyczne: LR, LR+L2, SVR (liniowy), RBF SVR, DTR, XGBR;
  - sieci: DNN, 2DCNN, LSTM, DNN+2DCNN;
  - modele obrazowe: ResNet50, MaxViT;
  - wejście: one-hot 18×11.
- **(f) Wyniki** (2016, test = 545 benchmarków)
  - `classical.ipynb`, komórka 25 (test MAE/RMSE):

    | Model | MAE | RMSE |
    |---|---|---|
    | LR | 1.380 | 1.768 |
    | LR+L2 | 1.381 | 1.770 |
    | SVR | 1.577 | 2.049 |
    | SVR poly5 | 1.574 | 2.158 |
    | SVR poly10 | 2.368 | 3.102 |
    | RBF SVR | 0.985 | 1.287 |
    | DTR | 1.445 | 2.027 |
    | XGBR | 1.093 | 1.427 |

  - Tekst pracy: RBF SVR „0.98 MAE … 1.28 RMSE”; modele liniowe na zbiorze treningowym „1.03 and 1.40 MAE and RMSE” (Sect. VII-A).
  - 2DCNN: „0.86 MAE and 1.12 RMSE”, „accuracy and within 1 grade accuracy … 42% and 84%” (Sect. VII-B).
  - Rozbieżności wokół 2DCNN:
    - abstrakt na stronie arXiv podaje „0.87 MAE”, a abstrakt w PDF „0.86 MAE”;
    - ostatni zapisany run w `deep.ipynb` (komórka 38) ma MAE 0.877 i RMSE 1.128, a raport klasyfikacji pokazuje micro avg 0.37 (komórka 44);
    - obliczenia dające 42%/84% w repo nie widać, więc UNVERIFIED.
  - Generalizacja (trening na 2 edycjach, test na trzeciej): LSTM „2.35 MAE and 2.93 RMSE” (Sect. IX).
  - Modele obrazowe: ResNet50 1.84 MAE / 2.30 RMSE; z cross-entropy 2.25 / 3.04 (Sect. VIII).
  - Wartości z wykresów Fig. 6, 7, 11 i 12 nie mają etykiet liczbowych, więc UNVERIFIED.
- **(g) Kod i dane**: kod publiczny, bez pliku LICENSE. Danych w repo nie ma.

### 4.2 Dobles, Sarmiento, Satterthwaite 2017 (Stanford CS229) [DSS17]

Źródło: https://cs229.stanford.edu/proj2017/final-reports/5232206.pdf (lokalnie `zrodla/dss17-cs229/`). Adres cytowany przez PointGrade („…/proj2017/finalreports/5232206.pdf”) zwraca 404.

- **(a) Dane**
  - Scrape z moonboard.com; „n = 142 holds”, siatka 18×11; „13,871 entries” w chwili scrape'u; 42% tras ma ocenę społeczności (Sect. 3).
  - Wersji tablicy raport nie podaje; Table 1 w Dharma & Fushimi (s.4) przypisuje „2016”.
  - Data scrape'u nie jest podana (raport z XII 2017).
- **(b) Filtry**: nie opisano żadnych.
- **(c) Split**: losowy 11 095 / 1 388 / 1 388, „under the restriction that all three sets had the same distribution of difficulty grades” (Sect. 3). Seed i ID nie są podane.
- **(d) Etykiety**: Font od 6B+ do 8B+, 13 klas (Sect. 1 i 3).
- **(e) Modele**
  - Bernoulli Naive Bayes, regresja softmax;
  - CNN z wyjściem typu ordinal regression (Sect. 4.2):
    - warstwa konwolucyjna: 4 filtry 11×7 i jeden filtr 1×1;
    - warstwy ukryte 5(18×11) i 50 z aktywacją sigmoid;
    - wyjście: p(y≤j) = s(b_j − wᵀx);
  - ważenie przykładów z a = 0.125 (Sect. 5).
- **(f) Wyniki**
  - Table 1 (walidacja):

    | Model | Accuracy | MAE | KL |
    |---|---|---|---|
    | User Ratings | 93.4% | 0.12 | 0.0071 |
    | Naive Bayes | 34.0% | 1.73 | 0.41 |
    | Softmax | 36.5% | 1.37 | 0.078 |
    | CNN | 34.0% | 1.40 | 0.020 |

  - Test (CNN): 31.8%, MAE 1.45, KL 0.015 (Sect. 5).
  - ±1 i F1 nie są raportowane.
- **(g) Kod i dane**: nie podano, więc UNVERIFIED.

### 4.3 Tai, Wu, Hinojosa 2020 (Stanford CS230, Winter 2020) — repo moonGen

Źródła: https://github.com/gestalt-howard/moonGen @ `5d73ff0ab71dbee73c352000405a689724ab3719` (brak pliku LICENSE). Raport `deliverables/final_report.pdf` i poster lokalnie w `zrodla/moongen/`.

- **(a) Dane**
  - MoonBoard 2016, „MoonBoard 2016 has exactly 140 holds”.
  - Własny scraper Selenium z moonboard.com; 13 589 problemów (Sect. 3).
  - Data nie jest podana (raport z III 2020).
- **(b) Filtry**
  - Filtra powtórzeń nie opisano.
  - Próbkowanie wyrównujące: „sampled / upsampled 2,000 problems from each difficulty category” (Sect. 3).
- **(c) Split**
  - Po próbkowaniu podział 80/20 train-test (test 4 400), potem trening jeszcze raz 80/20 (dev 3 520, train 14 080) (Sect. 3).
  - Upsampling wykonano przed podziałem. Z tego opisu wynika, że kopie tych samych problemów mogą trafić do train i test; w kodzie tego nie sprawdzałem (UNVERIFIED).
  - Repo nie zawiera danych: drzewo commitu `5d73ff0` ma tylko kod, raporty i scraper.
- **(d) Etykiety**: V4–V14, 11 klas.
- **(e) Modele**: LogReg, SVM, RF, GB, MLP, sieci Dense oraz GCN/Text-GCN (macierze sąsiedztwa PMI, Win-PMI, binarne; 2 lub 4 kroki).
- **(f) Wyniki** — Table 1 (s.4), średni F1 i AUC:

  | Model | Avg F1 | AUC |
  |---|---|---|
  | LogReg | 0.23 | 0.70 |
  | SVM | 0.29 | 0.66 |
  | RF | 0.28 | 0.67 |
  | GB | 0.27 | 0.62 |
  | MLP | 0.22 | 0.66 |
  | Dense Shallow MH | 0.26 | 0.67 |
  | Dense Deep MH | 0.22 | 0.65 |
  | GCN (S) 2S MH PMI | 0.29 | 0.73 |
  | **GCN (L) 4S MH PMI** | **0.31** | **0.73** |

  - Accuracy nie ma ani w tabeli, ani na posterze.
  - Wartości 21.9% (acc) i 56.3% (±1) przypisywane Tai et al. przez Grant 2023 (Sect. 2) i Dharma & Fushimi (Table 1) nie występują w raporcie ani na posterze. Ich źródło jest UNVERIFIED.
- **(g) Kod**: publiczny. Danych w repo brak.

### 4.4 Grant et al. 2023 — „Transforming MoonBoard Climbing Route Classification” (MICS 2023, MSOE); cytowane przez Dharma & Fushimi

Źródło: https://micsymposium.org/mics2023/wp-content/uploads/2023/03/MICS_2023_paper_8788.pdf (lokalnie `zrodla/grant-mics2023/`).

- **(a) Dane**: MoonBoard 2017. Skąd pochodzą dane i kiedy je zebrano: UNVERIFIED (praca mówi tylko o bazie z aplikacji MoonBoard). Sekwencja wejściowa zawiera token kąta ściany (Sect. 3.1).
- **(b) Filtry** (Sect. 4)
  - usunięto trasy bez powtórzeń;
  - usunięto V11–V14;
  - usunięto wszystkie trasy 6B+ jako domyślną wycenę (Sect. 4.1);
  - benchmarki nadpróbkowano, a niskie wyceny podpróbkowano.
- **(c) Split**: 21 695 problemów podzielono na 17 356 / 2 169 / 2 170 przed próbkowaniem. Seed i ID nie są podane.
- **(d) Etykiety**: V4–V10, czyli 7 klas; V4 nie zawiera już 6B+.
- **(e) Model**: encoder Transformer — 3 warstwy, d_model 128, dff 736, 8 głów, dropout 0.2 (Table 1).
- **(f) Wyniki** (Table 2, s.5): acc 48.8%, ±1 85.3%, ±2 97.2%, F1 0.362, AUC 0.875.
- **(g) Kod**: nie podano.

### 4.5 Stapel 2023 — MSc, University of Twente; cytowane przez PR23 i Dharma & Fushimi

Źródło: https://essay.utwente.nl/fileshare/file/94487/Stapel_MA_EEMCS.pdf (lokalnie `zrodla/stapel-2023/`).

- **(a) Dane**: MoonBoard 2016 przy 40° (Sect. 5.1); 30 641 tras „after removing duplicates and routes with illegal moves” (Sect. 6). Źródło danych: UNVERIFIED.
- **(b) Filtry**: deduplikacja tak. Minimalna liczba powtórzeń nie jest opisana (UNVERIFIED).
- **(c) Split**: 75/25 train/test (Sect. 5.1). Seed i ID nie są podane.
- **(d) Etykiety**: V-scale z progami porządkowymi P(>V4)…P(>V13) (Table 2), czyli 11 klas V4–V14.
- **(e) Model**
  - „beta finder” oparty na LoOP;
  - według PR23 (Sect. III) wymagał ręcznego opisania 250 tras;
  - według Dharma & Fushimi (s.2) dało to 1 524 ruchy referencyjne;
  - na każdy próg osobny klasyfikator binarny, potem kombinator.
- **(f) Wyniki**
  - Table 3 (s.14): najlepszy HGBC (vertical, All, skip 0) 46.5%; Dummy 28.3%.
  - Tekst (Sect. 6) przypisuje 46.5% modelowi „GBC” (w tabeli to HGBC) i podaje „one-off accuracy … 80.6%”. PR23 cytuje tę wartość jako 80.1%.
  - Ludzie w badaniu użytkowników trafiali wycenę benchmarków w 32.1% (exact) i 60.7% (one-off) (Sect. 7.4.4).
- **(g) Kod**: nie podano.

### 4.6 O'Mara & Mahmud 2025

*Frontiers in Sports and Active Living* 6:1512010 (https://www.frontiersin.org/articles/10.3389/fspor.2024.1512010/full). To przegląd 22 prac bez własnych eksperymentów; cytują go PointGrade i Dharma & Fushimi. Nie jest to baseline.

---

## 5. Tabela porównawcza

| Praca | Tablica / zestaw | Źródło danych | N po filtrach | Min. repeats | Split | Klasy | Exact acc | ±1 acc | F1 | MAE |
|---|---|---|---|---|---|---|---|---|---|---|
| PointGrade 2026 („Ours”) | MB2016, 139 holds; kąt UNVERIFIED | dane GradeNet (scrape moonboard.com, ≤2020-04-23) | 25 096 | ≥1 | split GradeNet 20 157/2 442/2 497 | 10 (V4–V13) | 54.18% test (T1 s.2) | 88.01% | 0.2750 (uśrednienie UNVERIFIED) | UNVERIFIED (brak) |
| Dharma & Fushimi 2026 (XGBoost Stacking All) | MB2024; zestaw i kąt UNVERIFIED | „MoonBoard 2024 problem database” (sposób UNVERIFIED) | 10 388 | UNVERIFIED | 25× stratyfikowany 80/20 train/val, bez testu | 7 (V4–V10) | 48.07 ± 0.85% val (T4 s.13) | 82.55% (max 83.10%, NS ST Mean) | UNVERIFIED (brak) | UNVERIFIED (brak) |
| GradeNet 2021 | MB2016 (z nazw plików); kąt UNVERIFIED | scrape moonboard.com (Selenium/moonGen) | 25 096 | ≥1 | losowy seed 0, bez stratyfikacji, 20 157/2 442/2 497 | 10 (V4–V13) | 46.7% test (T2 s.3) | 84.7% | 0.255 macro | 0.7405 (notebook, kom. 33) |
| PR23 2023 (2DCNN) | MB2016 (142 holds) + 2017, 2019 | „Moonboard API” | 28 568 (2016) | ≥5 | train = nie-benchmarki 28 023, test = 545 benchmarków | Font, 14 indeksów (regresja) | 42% | 84% (±1 w stopniach Font) | UNVERIFIED | 0.86 w stopniach Font (abstrakt arXiv: 0.87) |
| DSS17 (CNN ordinal) | MB, wersja nie podana, 142 holds | scrape moonboard.com | 13 871 | brak | losowy stratyfikowany 11 095/1 388/1 388 | Font 13 | 31.8% test (34.0% val) | UNVERIFIED | UNVERIFIED | 1.45 test (1.40 val), Font |
| Tai et al. 2020 (GCN L 4S MH PMI) | MB2016, 140 holds | scrape moonboard.com (Selenium) | 13 589 (22 000 po próbkowaniu) | brak | 80/20 i 80/20: 14 080/3 520/4 400 | 11 (V4–V14) | UNVERIFIED (21.9% cytowane, źródła nie znaleziono) | UNVERIFIED (56.3% cytowane) | 0.31 avg (T1 s.4) | UNVERIFIED |
| Grant et al. 2023 | MB2017 | UNVERIFIED | 21 695 | ≥1 | 17 356/2 169/2 170 | 7 (V4–V10, bez 6B+) | 48.8% | 85.3% | 0.362 | UNVERIFIED |
| Stapel 2023 (HGBC) | MB2016 @40° | UNVERIFIED | 30 641 | UNVERIFIED | 75/25 | 11 (V4–V14) | 46.5% | 80.6% (tekst; PR23 cytuje 80.1%) | UNVERIFIED | UNVERIFIED |
| HLP (GradeNet, App. A1) | MB2016 | 3 ekspertów × 40 problemów | 40 | – | – | 10 | 45.0% | 87.5% | – | – |
| Zawsze V4 na teście GradeNet [obl. własne] | MB2016 | `test_seq_n_12_rmrp0` | 2 497 | ≥1 | – | 10 | 34.24% | 63.32% | 0.0510 macro | 1.470 |

---

## 6. Co z tego wynika dla naszego protokołu (same fakty)

1. **Wprost porównywalne z ewaluacją na teście GradeNet** (`test_seq_n_12_rmrp0`: 2 497 problemów, 10 klas V4–V13, etykieta = `grade` po `get_grade_map`, repeats ≥ 1) są:
   - kolumna „Test set” z Table 2 GradeNet: 46.7% / 84.7% / F1 0.255 / AUC 0.773;
   - notebook GradeNet: MAE 0.7405, macro-F1 0.2546, exact 0.4666;
   - cała Table 1 PointGrade, która deklaruje ten sam split (s.3), np. GradeNet re-run 47.78% / 86.98%, 2DCNN 48.14% / 86.38%, RBF SVR 48.70% / 87.71%, Ours 54.18% / 88.01%.
2. „GradeNet” to dwie różne liczby: 46.7% w oryginalnej pracy (Table 2, s.3) i 47.78% w re-runie PointGrade (Table 1, s.2). Przy porównaniu trzeba podać, o którą chodzi.
3. **Bez ponownego uruchomienia nie da się porównać**:

   | Praca | Co uniemożliwia porównanie |
   |---|---|
   | PR23 | skala Font; ≥5 powtórzeń; test = 545 benchmarków z innego scrape'u; MAE i ±1 w stopniach Font; early stopping na teście |
   | DSS17 | Font 13 klas; 13 871 tras; główne liczby z walidacji |
   | Tai | upsampling przed podziałem; 11 klas; brak accuracy |
   | Grant | MB2017; bez 6B+; 7 klas |
   | Stapel | 11 klas; split 75/25; brak informacji o filtrze powtórzeń |
   | Dharma & Fushimi | MB2024; 7 klas; wynik = średnia walidacji z 25×80/20, bez testu |

4. **Definicje metryk do odtworzenia** (GradeNet):
   - exact = argmax == y;
   - ±1 = |ŷ − y| ≤ 1 w klasach V (`model_helper.py:158`);
   - F1 = sklearn `average='macro'` (`GradeNet.ipynb`, komórki 23–25);
   - MAE w klasach V (komórka 33);
   - AUC = macro OvR (komórka 36).
   PointGrade nie podaje definicji F1 (UNVERIFIED).
5. **Trywialne baseline'y** [obl. własne]:
   - na teście GradeNet: zawsze V4 daje 34.24% exact, 63.32% ±1, MAE 1.470 i macro-F1 0.0510; zawsze V5 daje 29.07% / 76.69% / MAE 1.155;
   - na danych Dharma & Fushimi (rozkład z Table 3): zawsze V4 daje 31.25% / 61.13%; zawsze V5 daje 29.88% / 74.29%;
   - reguła większościowa per próg ordinal daje P(V4)…P(V9) = 68.75 / 61.13 / 74.29 / 82.24 / 92.35 / 97.02%, średnio 79.30%. Dla porównania najlepsza średnia w Table 5 to 88.61%, a DS przy P(V9) osiąga 97.01–97.02%.
6. **Klasy rzadkie w teście GradeNet**: V12 i V13 mają po 1 problemie, V11 ma 11 [obl. własne]. GradeNet ma dla V12 i V13 F1 = 0 (komórka 35), a każda z tych klas waży w macro-F1 jak każda inna.
7. **Benchmarki w splicie GradeNet**: 33 w teście, 44 w dev, 290 w train [obl. własne]. Wynik „tylko benchmarki” na tym splicie miałby n = 33; w literaturze takiego wyniku nie ma.
8. **Split da się odtworzyć bit w bit**:
   - pliki zawierają ID (`keys`);
   - łańcuch liczności się zamyka: 30 642 → −8 (Step1: >2 chwyty start/end) = 30 634 (liczba z pracy) → −31 (24×V14 + 7 z analizy błędów) = 30 603 → seed 0: 24 603/3 000/3 000 → −repeats 0 → 20 157/2 442/2 497 [obl. własne + notebooki Step1 i Step3].
9. **Duplikaty**: 5 problemów testowych ma zestaw chwytów identyczny z problemem treningowym; w całym scrape'ie jest 60 grup duplikatów (127 problemów) [obl. własne]. GradeNet nie deduplikował danych.
10. **Etykieta i szum**:
    - GradeNet używa pola `grade`, nie `user_grade`; `user_grade` ma 8 972 z 30 642 rekordów; w teście `user_grade` pokrywa się z etykietą w 816/886 przypadkach [obl. własne];
    - punkty odniesienia dla pułapu ludzkiego: HLP GradeNet 45.0% / 87.5% (40 problemów bez wspinania, App. A1, s.5); DSS17 „User Ratings” vs setter 93.4% (Table 1, oceniający wspinali się); ludzie u Stapla 32.1% / 60.7% na benchmarkach.
11. **Cechy chwytów jako cechy eksperckie**:
    - GradeNet wykorzystuje w wejściu 22-D tylko LH/RH (0–9, większa wartość = łatwiejszy chwyt wg kodu); semantyka 6-cyfrowego kodu jest nieudokumentowana (§3.1);
    - Dharma & Fushimi: dodanie trudności, typu i współrzędnych do pojedynczego modelu daje ST 42.73 → 44.33 (Additive) / 43.84 (Concat), a DS 42.04 → 42.26 / 42.24 (Table 4, s.13);
    - PointGrade: ablacja bez geometrii daje 52.42% wobec 54.18% (Table 1, s.2).
12. **Dostępność zasobów**:
    - kod i split GradeNet: publiczne, Apache-2.0;
    - kod i dane MB2024 Dharma & Fushimi: publiczne, ale bez licencji i tylko klasy V4–V10;
    - kod PR23: publiczny, bez licencji i bez danych;
    - skany i kod PointGrade: nie znaleziono.
