> Notatki robocze z researchu (2026-11-11), skopiowane do repo jako źródło dowodów. Ścieżki `/srv/root/...`, `board-map-sources/`, `board-map-work/`, `zrodla/` itp. odnoszą się do maszyny, na której powstały; skrypty są w `docs/notatki/skrypty/`.

# Literatura: Dharma & Fushimi (2026), „Meta-learning-Based Integration of Set Encoder Outputs for MoonBoard Difficulty Estimation”

## Metadane i konwencje

- **Pełny opis:** Patrick Dharma, Takayasu Fushimi (School of Computer Science, Tokyo University of Technology). *Machine Learning* 115, 147 (2026). DOI: [10.1007/s10994-026-07089-9](https://doi.org/10.1007/s10994-026-07089-9). Received 31 January 2026 / Revised 26 May 2026 / Accepted 26 May 2026 / Published online 11 June 2026 (s. 1).
- **Źródło:** `/srv/root/climb-vision-lit/dharma-fushimi-2026.pdf` (25 stron PDF = 24 strony artykułu + 1 strona warunków Springer) oraz tekst `/srv/root/climb-vision-lit/dharma-fushimi.txt`. Tabele 1–5 i Fig. 2–4 sprawdziłem na wyrenderowanych stronach PDF (wartości, pogrubienia, liczby w macierzy pomyłek).
- **„s. N”** = numer strony artykułu („Page N of 24”), równy stronie N pliku PDF.
- Bez znacznika = fakt z tekstu pracy.
- **[repo]** = fakt z repozytorium autorów https://github.com/fuppo27/patr2025 (commit `1947ec9b`, 2026-05-09, sprawdzone 2026-11-11). To NIE jest treść pracy; lokalizacja podana jako `plik:linia`.
- **[obl. własne]** = nasze obliczenie z liczb w pracy albo w repo. Praca tych liczb nie podaje.
- „nie podano w pracy” = tekst pracy nie zawiera tej informacji.

---

## (a) Dataset

**Tablica i układ**
- Board: MoonBoard 2024 layout, „which consists of an 18 × 11 grid of holds” (Sect. 3, s. 5).
- Współrzędne: x_raw ∈ {0,…,10}, y_raw ∈ {0,…,17} (Sect. 3.1 pkt 4, s. 7).
- H = „the total number of distinct holds in the MoonBoard layout” (Sect. 3.1 pkt 1, s. 6). Wartość liczbowa H: nie podano w pracy. [repo] `data/hold_difficulty.txt` ma 198 wpisów A1–K18, czyli jeden na każdą pozycję siatki 18 × 11. `main.py:82-85` mapuje „A1”…„K18” na indeksy 0…197.
- **Hold sets** (nazwy zestawów chwytów, ich liczba): nie podano w pracy. [repo] W danych nie ma pola hold set.
- **Kąt ściany (wall angle):** nie podano w pracy. [repo] W rekordach nie ma pola kąta. Pola rekordu to `problem_name`, `grade`, `holds`, `benchmark`, `constraint` i `rated`.

**Pozyskanie danych**
- „The dataset used in this study is derived from the MoonBoard 2024 problem database” (Sect. 4.1, s. 10). Abstrakt mówi o „a curated MoonBoard 2024 dataset” (s. 1).
- Metoda (scrape / app / API), data pobrania i od kogo pochodzą dane: nie podano w pracy. [repo] README też nie opisuje pochodzenia danych.

**Liczba problemów i kroki filtrowania**
- „which originally contained 10,388 problems” (Sect. 4.1, s. 10). Tabela 3 („Distribution of problems by grade after data cleaning”) ma Total = 10,388 (s. 10). W pracy liczba „przed” jest więc równa liczbie „po czyszczeniu”.
- Kroki czyszczenia i liczby po każdym kroku: nie podano w pracy.
- [repo] Katalog `data/` zawiera pliki JSON Lines:

| Plik [repo] | Rekordów | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|---|---|---|---|---|---|---|---|---|
| `cleaned_moonboard2024.json` | 17,309 | 4101 | 5160 | 2345 | 1867 | 2373 | 884 | 579 |
| `cleaned_moonboard2024_grouped.json` (ładowany przez `main.py:203`) | 10,388 | 3246 | 3104 | 1367 | 826 | 1050 | 485 | 310 |
| `cleaned_moonboard2024_rated.json` | 10,389 | 3254 | 3110 | 1369 | 823 | 1041 | 482 | 310 |
| `cleaned_moonboard2024_filtered_ds.json` | 10,308 | 3244 | 3091 | 1357 | 819 | 1025 | 471 | 301 |
| `cleaned_moonboard2024_filtered_sf.json` | 10,229 | 3242 | 3078 | 1356 | 815 | 997 | 453 | 288 |

  Rozkład w pliku `grouped` jest identyczny z Tabelą 3. Wynika z tego, że w repo istnieje wcześniejszy zbiór 17,309 problemów, a „originally contained 10,388” w pracy to już stan po filtracji. Ani praca, ani README nie wyjaśniają, jakimi kryteriami przechodzi się z 17,309 do 10,388, ani co znaczą sufiksy „grouped/rated/filtered_ds/filtered_sf”. Plik `grouped` stanowi 60.02% pełnego pliku [obl. własne].

**Filtry jakości**
- Minimalna liczba repeats/ascents: nie podano w pracy.
- Oceny użytkowników (user ratings): nie podano w pracy. [repo] W pliku `grouped` `rated` = true dla 10,386 z 10,388 rekordów, a 2 rekordy nie mają tego pola. Znaczenie pola nie jest opisane.
- [repo] W pliku `grouped` `constraint` = `"any_marked_holds"` dla 10,386 rekordów (2 rekordy bez pola). Znaczenie pola nie jest opisane.
- Benchmarki: autorzy celowo **nie** ograniczają danych do benchmarków. Cytat: „In this study, we use the full dataset to capture a broader distribution of climbing problems, accepting that the labels contain noise” (Sect. 6.3, s. 21). Jako powód podają, że filtrowanie do benchmarków „significantly reduces the available data size” (s. 21). Liczba benchmarków w danych: nie podano w pracy. [repo] `benchmark` = true dla 243 z 10,388 rekordów (2.34% [obl. własne]; V4 23, V5 52, V6 32, V7 24, V8 46, V9 41, V10 25). W pliku 17,309 takich rekordów jest 261.
- Deduplikacja: nie podano w pracy. Praca twierdzi: „Each problem defines a unique climbing route” (Sect. 4.1, s. 10). [repo, obl. własne] W pliku `grouped` jest 101 powtórzonych `problem_name` i 241 powtórzonych zestawów chwytów (porównanych jako zbiory). 5,367 rekordów (51.67%) ma w liście `holds` tę samą pozycję więcej niż raz, np. pierwszy rekord zawiera I10 i K5 dwukrotnie. Długość listy wynosi 4–33 (średnio 9.57), a liczba unikalnych pozycji 3–17 (średnio 8.75).
- Zakres ocen: V4–V10 (Sect. 3, s. 5; Sect. 4.1, s. 10; Tabela 3, s. 10). Czy problemy spoza tego zakresu usunięto: nie podano w pracy. [repo] `main.py:89` mapuje V4…V11 (8 etykiet), ale dane zawierają tylko V4–V10. Liczba klas w kodzie to `len(np.unique(targets))` (`main.py:334`), czyli 7.

**Łączenie klas i skala ocen**
- Łączenie klas (class merging): nie podano w pracy.
- Praca używa wyłącznie skali V. W jakiej skali oceny zapisano w źródle i czy je przeliczano: nie podano w pracy. [repo] W danych oceny są już zapisane jako napisy „V4”…„V10”.

**Finalna lista klas i rozkład: Tabela 3 (s. 10), „Distribution of problems by grade after data cleaning”**

| Grade | V4 | V5 | V6 | V7 | V8 | V9 | V10 | Total |
|---|---|---|---|---|---|---|---|---|
| Number of problems | 3246 | 3104 | 1367 | 826 | 1050 | 485 | 310 | 10,388 |
| udział [obl. własne] | 31.25% | 29.88% | 13.16% | 7.95% | 10.11% | 4.67% | 2.98% | 100% |

**Ręczna adnotacja chwytów (część datasetu)**
- „each hold in the 2024 MoonBoard layout was manually annotated” (Sect. 4.1, s. 10).
- Hold Difficulty: „a numerical score (1–10) indicating the relative difficulty of using the hold, based on its size, shape, orientation, and typical usability in climbing movements” (s. 10).
- Hold Type: „jug, crimp, pinch, sloper, undercling, pocket, or foothold … the total number of hold types is fixed to T = 7” (s. 10). W Sect. 3 (s. 5) wymieniono sześć typów, bez foothold.
- Adnotacje wykonali „collaboratively by the authors and two experienced climbers” według wspólnych wytycznych (edge depth, surface friction, grip direction). Niezgodności rozstrzygano w dyskusji. Autorzy przyznają, że adnotacje „inevitably involve some subjectivity” (s. 10–11).
- [repo] `hold_difficulty.txt` (198 chwytów) zawiera **10** różnych etykiet typów: pinch 55, crimp 40, jug 33, foothold 31, sloper 27, undercling 10, sidepull 9, under 7, pocket 5, gaston 1. 18 chwytów ma więcej niż jeden typ. Rozkład trudności: 1:2, 2:3, 3:21, 4:32, 5:40, 6:28, 7:31, 8:21, 9:18, 10:2 [obl. własne]. Kod buduje słownik typów z tego pliku (`main.py:113-118`) i ustawia `type_vec_dim = len(type_to_idx)` (`main.py:336`). W kodzie T = 10, a w pracy T = 7 (s. 10). To **rozbieżność** między pracą a kodem.

---

## (b) Split

- **Metoda:** „divided into training and validation subsets using an 80% and 20% stratified split”. Stratyfikacja zachowuje rozkład ocen (Sect. 4.1, s. 10).
- **Brak test setu:** „The validation split served both as a development set for monitoring training behaviour and as the final evaluation set. No separate test set was constructed, and no further subdivision of the training data was performed.” (Sect. 4.1, s. 10).
- **Powtórzenia:** „25 independent stratified train/validation splits”, raportowane jako mean ± SD (Sect. 5, s. 12; podpisy Fig. 2–4, s. 15 i 18).
- **Random seed:** nie podano w pracy. [repo] `split_data.py:43-50` używa `train_test_split(test_size=0.2, stratify=targets, random_state=base_seed + i)` z `base_seed = 42` (`split_data.py:18`), czyli seedów 42…66. README podaje komendę `python split_data.py --num-splits 25 --test-size 0.2 --base-seed 42`.
- **Cross-validation:** CV nie służy do ewaluacji. Jedyne k-fold to 5-fold out-of-fold wewnątrz części treningowej, do uczenia meta-modelu stackingu (Sect. 3.3, s. 8; „K = 5”, Sect. 4.2, s. 11). [repo] `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` (`train_models.py:532`, domyślne `--meta-kfolds 5` i `--meta-seed 42`, `train_models.py:54-65`).
- **Shuffling:** przemieszany jest tylko train, „the validation subset remained unshuffled” (Sect. 4.2, s. 11).
- **Czy udostępniono ID problemów i pliki splitów:** nie podano w pracy. [repo] Repo nie zawiera plików splitów (brak katalogu `result/`, więc brak `split_indices.json`). Rekordy nie mają też numerycznego ID, tylko `problem_name`. Splity da się odtworzyć skryptem i seedami 42…66 pod warunkiem, że kolejność rekordów w `cleaned_moonboard2024_grouped.json` jest taka sama.

---

## (c) Reprezentacja wejścia

Atrybuty jednego chwytu (Sect. 3, s. 5; Sect. 3.1, s. 6–7):
1. **Hold ID:** indeks h_i ∈ {1,…,H} trafia do learnable embedding, D_emb = 64 (s. 6–7, s. 11).
2. **Difficulty:** d_i = d_raw / 10, gdzie d_raw ∈ {1,…,10}, więc d_i ∈ (0, 1] (s. 6).
3. **Type:** wektor multi-hot t_i ∈ {0,1}^T, T = 7 (s. 7, s. 10). W repo T = 10, patrz (a).
4. **Coordinates:** x_i = x_raw / 10, y_i = y_raw / 17, czyli p_i ∈ [0,1]² (s. 7).

Fuzja cech (Sect. 3.1, s. 7; wymiary w Sect. 4.2, s. 11):
- **Concatenation:** x_i = [e_concat(h_i) ‖ d_i ‖ t_i ‖ p_i], D_in = D_emb + 1 + T + 2. Daje to 74 przy T = 7 [obl. własne] i 77 przy T = 10 z kodu [repo + obl. własne; `models/classifier.py:111`].
- **Additive weighted:** x_i = w_id·e_add(h_i) + w_diff·f_diff(d_i) + w_type·f_type(t_i) + w_pos·f_pos(p_i), gdzie wagi to learnable scalars. D_in = D_emb = 64.
- **Baseline:** „only the hold ID information is used as input, without incorporating additional hold attributes such as difficulty, type, or coordinates” (Sect. 4.3, s. 11; także Sect. 5.2, s. 16).
- Problem = zbiór X = {x_1,…,x_N}, gdzie N to zmienna liczba chwytów (s. 7).

Pozostałe pytania:
- **Inne cechy pozycyjne** (positional encodings, odległości między chwytami): nie podano w pracy. Jedyna informacja pozycyjna to znormalizowane (x, y).
- **Role chwytów start/middle/top:** w opisie danych pojawia się „a set of holds (start, intermediate, and finish)” (Sect. 4.1, s. 10), ale lista cech wejściowych (Sect. 3.1, s. 6–7) nie zawiera roli. Kodowanie roli: nie podano w pracy. [repo] Rekordy nie mają pola roli, tylko listę pozycji `holds`. `MoonBoardDataset.__getitem__` zwraca wyłącznie `indices`, `difficulty`, `type` i `xy` (`main.py:163-194`).
- **Atrybuty chwytów:** tylko difficulty (1–10) i type (multi-hot), obie z ręcznej adnotacji. Orientation nie jest osobną cechą: pojawia się wyłącznie jako czynnik brany pod uwagę przy ocenie difficulty (s. 10) i jako „grip direction” w wytycznych (s. 10). Praca nie rozróżnia użycia chwytu ręką i nogą, co sama wskazuje jako ograniczenie (s. 16).
- **Augmentacja danych** (np. odbicie lustrzane): nie podano w pracy.

---

## (d) Modele

### SetTransformer (proponowany enkoder)
- Architektura: „stacked Induced Set Attention Blocks (ISAB), followed by Pooling by Multihead Attention (PMA)”. Podstawową jednostką jest MAB (Sect. 3.2, s. 8; Fig. 1, s. 8).
- Inducing points: „fixed to 16 for all experiments” (s. 11). D_hidden = 128 (s. 11). D_emb = 64 (s. 11).
- PMA z jednym seed vector, S = 1 (s. 8).
- Liczba warstw ISAB: nie podano w pracy. [repo] 2 × ISAB (`models/classifier.py:28-31`).
- Liczba heads: nie podano w pracy. [repo] `num_heads=4` (`models/classifier.py:21`).
- LayerNorm: nie podano w pracy. [repo] `ln=True` w ISAB i PMA.
- Dropout: nie podano w pracy. [repo] W `models/classifier.py` i `models/ordinal.py` nie ma warstw Dropout.
- Wyjście klasyfikacji: softmax (Sect. 3.4, s. 9). [repo] PMA → Flatten → `Linear(128, C)`.

### DeepSet (główny baseline architektoniczny)
- Opis: „Each hold feature is independently transformed by a shared function, and the resulting representations are aggregated using a pooling operation” (Sect. 4.3, s. 11).
- Typ poolingu, liczba warstw, wymiary: nie podano w pracy. [repo] embedding 64 → MLP `Linear 64→128, ReLU, 128→128, ReLU, 128→128` → **mean pooling** → `Linear 128→128, ReLU, 128→C` (`models/classifier.py:63-92`).

### Trening (oba enkodery)
- „trained for 20 epochs using the Adam optimizer with a learning rate of 1 × 10^-4 and a batch size of 16” (Sect. 4.2, s. 11).
- „no early stopping or learning rate scheduling was applied, and all models were trained to completion” (s. 11).
- Seedy inicjalizacji, sprzęt, czas treningu: nie podano w pracy.

### Klasyfikacja a regresja porządkowa
- **Klasyfikacja:** softmax + weighted cross-entropy L_cls = −(1/J) Σ_j w_{y_j} log p(y_j | X_j). Wagi „computed from inverse class frequency” (Sect. 3.4, s. 9–10). [repo] `compute_class_weight(class_weight="balanced")` (`train_models.py:146-150`).
- **Ordinal:** „the model predicts cumulative logits corresponding to ordered grade thresholds and is trained using a cumulative logistic loss. This objective enforces monotonicity across thresholds” (Sect. 3.4, s. 10). Ta sama funkcja nazywa się też „cumulative logit loss” (s. 6) i „ordinal logistic loss” (s. 8). Obie formulacje dzielą enkoder i różnią się tylko głowicą i stratą (s. 10). Tabela 5 raportuje 6 progów, P(V4)…P(V9) (s. 14).
- **Konkretna metoda ordinal** (CORAL / CORN / cumulative link / proportional odds): nie podano w pracy. Praca nie podaje ani nazwy metody, ani wzoru straty.
- [repo] `OrdinalHead` to `nn.Linear(in_dim, num_classes − 1)` + sigmoid (`models/modules_modified.py:74-84`). Strata to `binary_cross_entropy_with_logits` względem celów 1[y > k] (`models/utils_ordinal.py:5-14`). Etykieta to liczba progów z p > 0.5 (`models/utils_ordinal.py:17-19`). W modelu ST ordinal przed głowicą jest dodatkowo `Linear(128,128)+ReLU` (`models/ordinal.py:49-55`).
- *Interpretacja własna:* każdy próg ma w kodzie osobny wektor wag. Nie ma współdzielonych wag jak w CORAL ani uporządkowanych progów jak w proportional odds, więc jest to K−1 niezależnych wyjść binarnych na wspólnym enkoderze. W kodzie nie widać mechanizmu, który gwarantowałby monotoniczność deklarowaną na s. 10.

### Ensemble i stacking
- **Członkowie ensemble:** „multiple architectural variants of the same encoder (baseline, additive fusion, and concatenation-based fusion)” (Sect. 3, s. 6). Grupy to ST, DS i All (stopka Tabeli 4, s. 13). Liczba modeli bazowych M nie jest podana wprost. Z opisu wynikają 3 warianty na enkoder, czyli 6 w grupie „All” [interpretacja własna].
- **Rola metod:** stacking jest metodą główną. Bagging i boosting służą tylko do porównania i „are not part of the proposed framework” (Sect. 3.3, s. 8).
- **Out-of-fold:** część treningowa jest dzielona na K foldów. Modele bazowe uczą się na K−1 foldach i generują wyjścia dla foldu odłożonego. Meta-model dostaje z = [z(1); …; z(M)] i zwraca ŷ = g(z) (s. 8–9). K = 5 (s. 11). Gotowy ensemble jest oceniany na validation, którego nie użyto do uczenia ani modeli bazowych, ani meta-modelu (s. 9).
- **Neural stacking:** wejściem są reprezentacje wewnętrzne z modeli SetTransformer: (i) mean-pooled z(m) = (1/N) Σ x̃_i, (ii) PMA-pooled z(m) = PMA(X̃(m)), obie liczone z wyjść ISAB. Warianty „are evaluated independently and are not combined within a single meta model” (s. 9).
  - Meta-model to „a lightweight neural meta model” (s. 9). Architektura, liczba epok i lr: nie podano w pracy.
  - Co trafia na wejście wariantów Neural Stacking (DS) i (All): nie podano w pracy. Opis dotyczy wyłącznie reprezentacji z SetTransformer.
  - [repo] Meta-model to pojedyncza warstwa `nn.Linear(in_dim, out_dim)` (`train_models.py:588-611`), trenowana Adamem przez 5 epok z lr 1e-3 (`train_models.py:52-53`) **nieważoną** `cross_entropy` (`train_models.py:607`). Dla każdej grupy (ST, DS, All) `stacking_ensemble` dostaje `logits+internal`, czyli logity i mean-pooled reprezentację członków (`train_models.py:853-866`). Tylko dla grupy ST jest dodatkowy wariant `logits+pma_internal` (`train_models.py:872-884`). Kod dokleja więc do reprezentacji wewnętrznej także logity, czego praca nie wspomina. Modele drzewiaste dostają same logity (`train_models.py:632, 642`), zgodnie z pracą.
- **„Bagging”:** „implemented as soft voting over independently trained base models, where predicted class probabilities are averaged” (Sect. 4.3, s. 11). Bootstrap nie jest wspomniany.
- **Boosting:** procedura „AdaBoost-style”, w której wagi modeli zależą od ich wyników treningowych. Agregacja przy inferencji jest taka sama jak w soft voting (s. 11). [repo] `--boosting-num-stages 5`, `--boosting-weak-epochs 3` (`train_models.py:50-51`).
- **GBM / XGBoost stacking:** modele bazowe są „trained independently and frozen”. Ich logity są konkatenowane i stanowią „the sole input to the tree-based meta-learner”. Reprezentacje wewnętrzne nie są używane (s. 11–12). Hiperparametry: nie podano w pracy. [repo] GBM to sklearn `GradientBoostingClassifier(random_state=42)` (`models/ensemble.py:568-593`, `train_models.py:632-634`). XGBoost to `XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4)` (`train_models.py:644`). Repo zawiera też ensemble LightGBM, geometric mean, median i trimmed mean, których praca nie raportuje (`train_models.py:20-40`).
- **Ensemble dla wersji ordinal:** te same rodziny metod (Tabela 5). Jak soft voting łączy prawdopodobieństwa skumulowane: nie podano w pracy. [repo] Ważona suma prawdopodobieństw skumulowanych członków (`models/ordinal.py:295-398`).

### Porównywane baseline'y
- DeepSet (baseline architektoniczny) w wariantach baseline / additive / concat, oba sformułowania (s. 11).
- Soft voting, AdaBoost-style, GBM i XGBoost stacking (s. 11–12).
- Na własnych danych autorzy **nie** odtwarzają GradeNet, modelu Granta ani modelu Stapela. Porównanie z tymi pracami opiera się tylko na liczbach z literatury (Tabele 1–2, Sect. 6.1, s. 20).
- Baseline'y trywialne (klasa większościowa): nie podano w pracy.

---

## (e) Metryki i wszystkie wyniki liczbowe

**Raportowane metryki**
- Overall strict accuracy, „used as the primary evaluation metric in this study” (Sect. 5.6, s. 17–18).
- Overall ±1 grade accuracy (Sect. 5, s. 12). Autorzy uzasadniają ją szumem ocen MoonBoard, cytując O’Mara & Mahmud 2025 (s. 12).
- Grade-wise strict accuracy „for each V grade” (s. 12). [obl. własne] To jest recall per klasa: średnia z kolumn V4–V10 ważona udziałami z Tabeli 3 odtwarza „Overall strict” z dokładnością ≤ 0.01 pp we wszystkich 22 wierszach Tabeli 4.
- Cumulative threshold accuracy P(Vk) i jej średnia „Average”, tylko dla modeli ordinal (Tabela 5, s. 14).
- Mean row-normalized confusion matrix (Fig. 4, s. 18).
- Korelacja wektorów błędów (y_true − y_pred) (Sect. 5.2, s. 16).

**Czego praca nie podaje (nie podano w pracy):** MAE, macro-F1, weighted F1, QWK (ani innych kappa), strict i ±1 accuracy dla modeli ordinal, wyników na samych benchmarkach, testów istotności statystycznej, baseline'u klasy większościowej. SD nie ma przy kolumnie „Overall ±1” (Tab. 4) ani przy „Average” (Tab. 5).

### Tabela 4 (s. 13): „Classification accuracy (%, mean ± SD) on the validation set”

| Model | V4 | V5 | V6 | V7 | V8 | V9 | V10 | Overall strict | Overall ±1 |
|---|---|---|---|---|---|---|---|---|---|
| SetTransformer (Baseline) | 68.55 ± 3.30 | 36.50 ± 4.80 | 27.74 ± 6.48 | 27.05 ± 4.87 | 26.82 ± 5.21 | 24.62 ± 5.45 | 25.10 ± 7.65 | 42.73 ± 1.46 | 79.17 |
| SetTransformer (Additive) | 69.24 ± 6.57 | 41.95 ± 7.30 | 27.90 ± 7.43 | 25.89 ± 8.93 | 23.33 ± 5.21 | 26.93 ± 8.91 | 27.48 ± 8.94 | 44.33 ± 1.57 | 79.65 |
| SetTransformer (Concat) | 69.46 ± 5.43 | 39.73 ± 5.19 | 27.15 ± 5.40 | 25.65 ± 4.50 | 26.63 ± 4.72 | 25.15 ± 6.09 | 26.58 ± 6.75 | 43.84 ± 1.56 | 79.44 |
| DeepSet (Baseline) | 67.40 ± 6.52 | 35.36 ± 3.97 | 30.95 ± 4.80 | 17.38 ± 6.86 | 27.71 ± 7.01 | 21.73 ± 12.21 | 38.65 ± 11.21 | 42.04 ± 1.80 | 80.29 |
| DeepSet (Additive) | 66.06 ± 5.05 | 37.67 ± 4.47 | 30.72 ± 5.97 | 17.55 ± 9.18 | 29.64 ± 9.36 | 17.24 ± 13.23 | 37.55 ± 12.54 | 42.26 ± 1.38 | 79.69 |
| DeepSet (Concat) | 66.71 ± 4.66 | 37.43 ± 5.38 | 30.54 ± 7.29 | 17.96 ± 10.66 | 26.55 ± 10.08 | 18.85 ± 10.72 | 40.39 ± 11.20 | 42.24 ± 1.43 | 80.29 |
| Soft Voting (All) | 71.90 ± 2.48 | 42.20 ± 3.30 | 30.19 ± 3.82 | 25.14 ± 4.79 | 29.39 ± 4.02 | 26.85 ± 5.13 | 33.29 ± 5.33 | 46.26 ± 1.13 | 82.66 |
| Soft Voting (ST) | 72.17 ± 3.20 | 43.16 ± 4.50 | 28.54 ± 5.02 | 27.47 ± 5.34 | 28.08 ± 3.81 | 27.22 ± 5.34 | 28.32 ± 6.11 | 46.33 ± 1.16 | 82.07 |
| Soft Voting (DS) | 67.44 ± 3.45 | 36.99 ± 3.06 | 31.23 ± 4.18 | 17.02 ± 7.05 | 27.70 ± 6.96 | 18.60 ± 8.05 | 39.35 ± 9.27 | 42.43 ± 1.22 | 80.56 |
| AdaBoost (All) | 72.11 ± 2.62 | 42.42 ± 3.49 | 29.33 ± 3.96 | 25.99 ± 5.01 | 28.99 ± 3.96 | 27.13 ± 5.22 | 31.94 ± 5.91 | 46.28 ± 1.23 | 81.11 |
| AdaBoost (ST) | 72.14 ± 3.19 | 42.90 ± 4.35 | 28.47 ± 4.84 | 27.71 ± 4.93 | 28.46 ± 3.85 | 27.05 ± 5.26 | 28.45 ± 6.14 | 46.29 ± 1.15 | 81.72 |
| AdaBoost (DS) | 67.36 ± 3.45 | 37.09 ± 3.12 | 30.69 ± 4.01 | 17.92 ± 6.56 | 26.96 ± 6.24 | 18.38 ± 8.09 | 39.69 ± 9.58 | 42.36 ± 1.18 | 81.80 |
| Neural Stacking (All) | 70.58 ± 3.37 | 45.22 ± 4.07 | 31.11 ± 4.98 | 27.18 ± 5.24 | 33.01 ± 4.05 | 24.70 ± 5.54 | 24.06 ± 5.01 | 47.02 ± 1.23 | **83.07** |
| Neural Stacking (ST PMA) | 70.11 ± 1.40 | 53.56 ± 1.45 | 25.28 ± 2.44 | 16.68 ± 2.15 | 34.63 ± 2.86 | 19.75 ± 3.99 | 17.42 ± 4.37 | 47.50 ± 0.62 | **83.03** |
| Neural Stacking (ST Mean) | 70.37 ± 1.31 | 55.05 ± 1.89 | 25.34 ± 3.21 | 16.17 ± 2.14 | 34.72 ± 2.54 | 18.39 ± 3.12 | 17.29 ± 4.36 | **47.94 ± 0.73** | **83.10** |
| Neural Stacking (DS) | 68.28 ± 1.65 | 52.25 ± 2.07 | 15.47 ± 1.68 | 9.14 ± 2.42 | 32.50 ± 2.65 | 15.94 ± 4.77 | 16.33 ± 3.84 | 44.22 ± 0.82 | 82.59 |
| GBM Stacking (All) | 70.55 ± 1.57 | 54.96 ± 1.89 | 24.00 ± 2.51 | 17.53 ± 2.49 | 35.66 ± 3.48 | 19.63 ± 3.72 | 17.55 ± 4.69 | **48.06 ± 0.91** | 82.49 |
| GBM Stacking (ST) | 69.92 ± 1.52 | 53.00 ± 2.02 | 24.01 ± 2.95 | 17.67 ± 2.45 | 35.81 ± 3.42 | 20.74 ± 3.99 | 17.61 ± 4.27 | 47.36 ± 0.91 | 82.76 |
| GBM Stacking (DS) | 69.53 ± 1.44 | 57.78 ± 1.78 | 12.14 ± 2.45 | 6.94 ± 2.22 | 36.23 ± 3.34 | 15.64 ± 4.14 | 18.82 ± 5.64 | 46.09 ± 0.71 | 80.62 |
| XGBoost Stacking (All) | 70.69 ± 1.40 | 54.81 ± 1.89 | 24.42 ± 2.60 | 17.16 ± 2.15 | 35.71 ± 3.03 | 19.22 ± 3.29 | 17.35 ± 4.09 | **48.07 ± 0.85** | 82.55 |
| XGBoost Stacking (ST) | 70.32 ± 1.55 | 52.86 ± 1.50 | 24.28 ± 2.76 | 17.84 ± 2.67 | 36.00 ± 3.06 | 20.41 ± 3.29 | 17.87 ± 4.11 | 47.50 ± 0.87 | 82.75 |
| XGBoost Stacking (DS) | 70.06 ± 1.55 | 59.74 ± 2.28 | 11.24 ± 2.32 | 4.82 ± 1.94 | 39.52 ± 3.26 | 11.25 ± 4.09 | 19.83 ± 5.00 | 46.71 ± 0.69 | 81.08 |

*Stopka oryginału:* „Bold values indicate the top three results in the Overall Strict and Overall ±1 columns”; „ST SetTransformer group, DS DeepSet group, All an ensemble of both SetTransformer- and DeepSet-based variants”.

Wnioski z tekstu do Tabeli 4:
- XGBoost Stacking (All) ma najwyższy overall strict, 48.07 (Sect. 5.6, s. 18).
- Neural Stacking (ST Mean) ma najwyższy ±1, 83.10 (Sect. 5.5, s. 17).
- Różnice między ST i DS są „relatively small and often comparable to the standard deviation across splits” (Sect. 5.1, s. 16).
- [obl. własne, odczyt Tabeli 4] Na ±1 pojedyncze DeepSety (80.29 / 79.69 / 80.29) wypadają nie gorzej niż pojedyncze SetTransformery (79.17 / 79.65 / 79.44).

**Średnia z kolumn per-grade (balanced accuracy / macro-recall) [obl. własne z Tabeli 4]**

| Model | średnia V4–V10 | Overall strict (Tab. 4) |
|---|---|---|
| SetTransformer (Baseline) | 33.77 | 42.73 |
| SetTransformer (Additive) | 34.67 | 44.33 |
| SetTransformer (Concat) | 34.34 | 43.84 |
| DeepSet (Baseline) | 34.17 | 42.04 |
| DeepSet (Additive) | 33.78 | 42.26 |
| DeepSet (Concat) | 34.06 | 42.24 |
| Soft Voting (All) | **36.99** (najwyższa) | 46.26 |
| Soft Voting (ST) | 36.42 | 46.33 |
| Soft Voting (DS) | 34.05 | 42.43 |
| AdaBoost (All) | 36.84 | 46.28 |
| AdaBoost (ST) | 36.45 | 46.29 |
| AdaBoost (DS) | 34.01 | 42.36 |
| Neural Stacking (All) | 36.55 | 47.02 |
| Neural Stacking (ST PMA) | 33.92 | 47.50 |
| Neural Stacking (ST Mean) | 33.90 | 47.94 |
| Neural Stacking (DS) | 29.99 (najniższa) | 44.22 |
| GBM Stacking (All) | 34.27 | 48.06 |
| GBM Stacking (ST) | 34.11 | 47.36 |
| GBM Stacking (DS) | 31.01 | 46.09 |
| XGBoost Stacking (All) | 34.19 | 48.07 |
| XGBoost Stacking (ST) | 34.23 | 47.50 |
| XGBoost Stacking (DS) | 30.92 | 46.71 |

Stacking podnosi overall strict głównie przez lepsze wyniki na V5, kosztem rzadkich klas. Przykład: przejście od SetTransformer (Baseline) do Neural Stacking (ST Mean) daje V5 36.50 → 55.05, V7 27.05 → 16.17 i V10 25.10 → 17.29 (Tab. 4), a średnia per-grade praktycznie się nie zmienia: 33.77 → 33.90.

### Tabela 5 (s. 14): „Cumulative threshold accuracy (%, mean ± SD) of ordinal regression models on the validation set”

| Model | P(V4) | P(V5) | P(V6) | P(V7) | P(V8) | P(V9) | Average |
|---|---|---|---|---|---|---|---|
| SetTransformer (Baseline) | 81.62 ± 0.64 | 81.43 ± 0.71 | 83.88 ± 0.64 | 86.73 ± 0.70 | 92.16 ± 0.53 | 96.65 ± 0.18 | 87.08 |
| SetTransformer (Additive) | 82.22 ± 0.69 | 82.24 ± 0.89 | 85.30 ± 0.64 | 87.72 ± 0.60 | 92.55 ± 0.44 | 96.85 ± 0.24 | 87.81 |
| SetTransformer (Concat) | 81.85 ± 0.75 | 82.25 ± 0.62 | 84.83 ± 0.72 | 87.41 ± 0.76 | 92.62 ± 0.57 | 96.79 ± 0.21 | 87.63 |
| DeepSet (Baseline) | 79.60 ± 0.89 | 80.55 ± 0.66 | 84.20 ± 0.51 | 87.53 ± 0.57 | 92.76 ± 0.25 | 97.01 ± 0.03 | 86.94 |
| DeepSet (Additive) | 79.50 ± 1.04 | 80.06 ± 0.37 | 84.04 ± 0.62 | 87.43 ± 0.54 | 92.77 ± 0.40 | 97.01 ± 0.02 | 86.80 |
| DeepSet (Concat) | 79.58 ± 0.96 | 80.57 ± 0.61 | 84.20 ± 0.56 | 87.54 ± 0.45 | 92.73 ± 0.28 | 97.02 ± 0.02 | 86.94 |
| Soft Voting (All) | 82.00 ± 0.80 | 82.92 ± 0.42 | 85.93 ± 0.73 | 88.55 ± 0.65 | 92.97 ± 0.35 | 97.00 ± 0.04 | 88.23 |
| Soft Voting (ST) | 82.96 ± 0.77 | 83.72 ± 0.68 | 86.45 ± 0.65 | 88.45 ± 0.50 | 93.09 ± 0.38 | 96.99 ± 0.10 | **88.61** |
| Soft Voting (DS) | 79.52 ± 1.10 | 80.35 ± 0.56 | 84.18 ± 0.53 | 87.52 ± 0.56 | 92.88 ± 0.32 | 97.02 ± 0.00 | 86.91 |
| AdaBoost (All) | 82.25 ± 0.88 | 83.23 ± 0.57 | 86.12 ± 0.83 | 88.48 ± 0.62 | 93.05 ± 0.29 | 97.02 ± 0.05 | 88.36 |
| AdaBoost (ST) | 82.76 ± 0.72 | 83.75 ± 0.74 | 86.60 ± 0.67 | 88.35 ± 0.52 | 93.17 ± 0.40 | 96.98 ± 0.10 | **88.60** |
| AdaBoost (DS) | 79.57 ± 1.18 | 80.31 ± 0.63 | 84.23 ± 0.46 | 87.42 ± 0.61 | 92.87 ± 0.34 | 97.02 ± 0.00 | 86.90 |
| Neural Stacking (All) | 82.79 ± 0.71 | 83.37 ± 0.75 | 86.10 ± 0.64 | 88.05 ± 0.72 | 93.14 ± 0.37 | 97.01 ± 0.12 | **88.41** |
| Neural Stacking (ST PMA) | 82.14 ± 0.65 | 83.01 ± 0.47 | 85.58 ± 0.45 | 87.77 ± 0.51 | 92.69 ± 0.46 | 96.82 ± 0.17 | 88.00 |
| Neural Stacking (ST Mean) | 82.73 ± 0.74 | 83.01 ± 0.67 | 85.46 ± 0.55 | 87.71 ± 0.46 | 92.64 ± 0.56 | 96.82 ± 0.15 | 88.06 |
| Neural Stacking (DS) | 79.11 ± 0.70 | 80.04 ± 0.54 | 83.96 ± 0.66 | 86.65 ± 0.63 | 91.96 ± 0.22 | 96.32 ± 0.21 | 86.34 |
| GBM Stacking (All) | 82.82 ± 0.61 | 83.01 ± 0.45 | 85.75 ± 0.50 | 87.73 ± 0.41 | 92.51 ± 0.42 | 96.74 ± 0.15 | 88.09 |
| GBM Stacking (ST) | 82.49 ± 0.54 | 83.16 ± 0.43 | 85.66 ± 0.54 | 87.80 ± 0.38 | 92.58 ± 0.46 | 96.72 ± 0.18 | 88.07 |
| GBM Stacking (DS) | 80.00 ± 0.68 | 80.40 ± 0.67 | 84.38 ± 0.28 | 87.03 ± 0.50 | 92.49 ± 0.42 | 96.68 ± 0.21 | 86.83 |
| XGBoost Stacking (All) | 82.62 ± 0.69 | 83.12 ± 0.74 | 85.49 ± 0.65 | 87.63 ± 0.50 | 92.61 ± 0.45 | 96.76 ± 0.22 | 88.04 |
| XGBoost Stacking (ST) | 82.18 ± 0.81 | 83.01 ± 0.53 | 85.64 ± 0.61 | 87.63 ± 0.49 | 92.55 ± 0.48 | 96.82 ± 0.15 | 87.97 |
| XGBoost Stacking (DS) | 78.93 ± 0.85 | 80.29 ± 1.04 | 84.04 ± 0.30 | 86.86 ± 0.62 | 92.18 ± 0.44 | 96.57 ± 0.09 | 86.48 |

*Stopka oryginału:* „Each column P(Vk) denotes the accuracy of the binary threshold decision separating grades below and above Vk”; „Bold values indicate the top three results in the Average column”; „ST SetTransformer group, DS DeepSet group, All ensemble of both SetTransformer- and DeepSet-based variants”.

- Komentarz autorów: wyniki „do not reveal a clear dominance of a single method” (Sect. 5.7, s. 19). Threshold accuracy jest „generally higher than grade-wise strict accuracy” (s. 19).
- [repo] P(Vk) to trafność decyzji binarnej „y > Vk” przy progu 0.5 (`models/utils_ordinal.py:5-8, 22-28`).

### Fig. 2 i Fig. 3 (s. 15)
To wizualizacje Tabel 4 i 5 z tymi samymi liczbami.
- Fig. 2: overall strict z error barami SD (posortowane) oraz overall ±1.
- Fig. 3: średnia threshold accuracy oraz krzywe P(V4)…P(V9) pokolorowane według grupy enkodera.

### Fig. 4 (s. 18): macierz pomyłek
Podpis: „Mean row-normalized confusion matrix of the XGBoost stacking model using all base models on the validation set over 25 stratified train/validation splits”. Tytuł na wykresie: „Mean Confusion Matrix (25 runs): xgboost_ensemble_all”. Wartości przepisane z renderu strony; wiersze = actual, kolumny = predicted.

| actual \ predicted | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|---|---|---|---|---|---|---|---|
| V4 | **0.71** | 0.25 | 0.03 | 0.01 | 0.01 | 0.00 | 0.00 |
| V5 | 0.25 | **0.55** | 0.12 | 0.04 | 0.04 | 0.01 | 0.00 |
| V6 | 0.06 | 0.43 | **0.24** | 0.11 | 0.14 | 0.02 | 0.01 |
| V7 | 0.02 | 0.30 | 0.23 | **0.17** | 0.23 | 0.05 | 0.01 |
| V8 | 0.01 | 0.18 | 0.19 | 0.13 | **0.36** | 0.09 | 0.04 |
| V9 | 0.01 | 0.11 | 0.13 | 0.11 | 0.38 | **0.19** | 0.07 |
| V10 | 0.01 | 0.08 | 0.09 | 0.10 | 0.36 | 0.19 | **0.17** |

(Pogrubienie przekątnej dodałem sam. Przekątna zgadza się z wierszem XGBoost Stacking (All) w Tabeli 4.)

- Opis autorów: V4 i V5 są rozpoznawane lepiej, a „prediction accuracy decreases for under-represented grades, particularly V7, V9, and V10”. „Most misclassifications occur between neighboring or nearby grades”. V9 i V10 „are often predicted as V8” (s. 18).
- Odczyt macierzy: V6 jest częściej przewidywane jako V5 (0.43) niż jako V6 (0.24).
- [obl. własne z zaokrąglonych wartości Fig. 4, przybliżenie] ±1 per klasa: V4 0.96, V5 0.92, V6 0.78, V7 0.63, V8 0.58, V9 0.64, V10 0.36. Średnia ważona udziałami klas daje 82.69% (Tab. 4: 82.55). Przybliżone MAE ≈ 0.80 stopnia V (praca nie podaje MAE). Oczekiwany błąd bezwzględny per klasa: od 0.38 (V4) do 2.03 (V10).

### Inne liczby z tekstu
- Korelacja wektorów błędów dla SetTransformer: baseline vs additive 0.56, baseline vs concat 0.53. Dla DeepSet: 0.93 i 0.94 (Sect. 5.2, s. 16).

### Kontekst: baseline'y trywialne [obl. własne z Tabeli 3; praca ich nie podaje]
Splity są stratyfikowane, więc udziały klas w validation są w przybliżeniu takie jak w Tabeli 3.

| Metryka | Trywialny predyktor | Wynik trywialny | Najlepszy wynik w pracy |
|---|---|---|---|
| strict | zawsze V4 | 31.25% | 48.07 (XGBoost Stacking (All), Tab. 4) |
| ±1 | zawsze V5 | 74.29% | 83.10 (Neural Stacking (ST Mean), Tab. 4) |
| P(V4) | zawsze „> V4” | 68.75% | 82.96 (Soft Voting (ST), Tab. 5) |
| P(V5) | zawsze „≤ V5” | 61.13% | 83.75 (AdaBoost (ST), Tab. 5) |
| P(V6) | zawsze „≤ V6” | 74.29% | 86.60 (AdaBoost (ST), Tab. 5) |
| P(V7) | zawsze „≤ V7” | 82.24% | 88.55 (Soft Voting (All), Tab. 5) |
| P(V8) | zawsze „≤ V8” | 92.35% | 93.17 (AdaBoost (ST), Tab. 5) |
| P(V9) | zawsze „≤ V9” | 97.02% | 97.02 (DeepSet (Concat), Soft Voting (DS), AdaBoost (All), AdaBoost (DS), Tab. 5) |

- Przy P(V9) żaden model nie przekracza poziomu trywialnego.
- Przy P(V8) trzy modele są poniżej poziomu trywialnego: SetTransformer (Baseline) 92.16, Neural Stacking (DS) 91.96 i XGBoost Stacking (DS) 92.18.
- Wysokie wartości przy górnych progach (i w kolumnie „Average”) wynikają więc w dużej mierze z niezbalansowania klas.

---

## (f) Porównanie z wcześniejszymi pracami

### Tabela 1 (s. 4): „Summary of related MoonBoard grade prediction studies”

| Author | Model | MB version | Val strict (%) | Val ± 1 grade (%) |
|---|---|---|---|---|
| Dobles et al. (2017) | CNN | 2016 | 34.00 | Not reported |
| Duh and Chang (2021) | RNN | 2016 | 46.70 | 84.70 |
| Grant et al. (2023) | Transformer | 2017 | 48.80 | 85.30 |
| Tai et al. (2020) | GCN | 2016 | 21.90 | 56.30 |

### Tabela 2 (s. 4): „Ordinal threshold results reported by Stapel (2023)”

| Model | P(V4) | P(V5) | P(V6) | P(V7) | P(V8) | P(V9) | P(V10) | P(V11) | P(V12) | P(V13) |
|---|---|---|---|---|---|---|---|---|---|---|
| HGBC | 76.10 | 75.90 | 80.50 | 86.90 | 95.40 | 98.10 | 99.30 | 99.70 | 99.80 | 99.90 |

*Stopka:* „HGBC Histogram-based Gradient Boosting Classification Tree”.

### Liczby z tekstu (Sect. 1–2)
- **Dobles et al. (2017):** Naive Bayes, softmax regression i CNN na binarnej macierzy 18 × 11. Około 34% strict accuracy (Sect. 2.1, s. 3).
- **Tai et al. (2020):** GCN z cechami tekstowymi, AUC około 0.73 (s. 3).
- **Kempen (2018):** podejście statystyczne rozróżniające tylko easy i hard, około 64% accuracy (s. 3).
- **Duh & Chang (2021), GradeNet** (RNN + preprocessing BetaMove): tekst podaje „47.5% strict accuracy and 84.8% ±1 accuracy” (s. 4). To **rozbieżność** z Tabelą 1 na tej samej stronie (46.70 / 84.70).
- **Stapel (2023):** sekwencje BetaMove, LoOP i ordinal regression (s. 4). Ręcznie oznaczył 250 dróg, co dało 1524 ruchy (Sect. 1, s. 2).
- **Grant et al. (2023):** Transformer na uporządkowanych sekwencjach tokenów (pozycja chwytu, użycie stopni, board angle). 48.8% strict i 85.3% ±1, „slightly surpassing GradeNet” (s. 4).
- **DeepRouteSet (Duh & Chang 2021), generowanie dróg:** 80% wygenerowanych dróg oceniono jako „decent” lub „high-quality”. Dla wcześniejszych modeli było to 20%, a dla prawdziwych benchmarków MoonBoard około 60% (Sect. 2.2, s. 5).
- **PointGrade:** praca go nie cytuje (0 wystąpień w tekście).
- **O’Mara & Mahmud (2025):** cytowani jako źródło tezy o szumie ocen „even among benchmark problems” (s. 12).

### Wniosek autorów i zastrzeżenie
- Wniosek: „our proposed SetTransformer-based approach, particularly when combined with Neural Stacking, achieves validation accuracy that is comparable to previously reported methods” (Sect. 6.1, s. 20).
- Zastrzeżenie: „these studies were conducted on different MoonBoard versions and under varying experimental protocols. Accordingly, the comparison is intended to be indicative rather than strictly quantitative.” (s. 20).
- Ich najlepsze liczby to strict 48.07 i ±1 83.10 (Tab. 4) przy MB 2024. Liczby z Tabeli 1 dotyczą MB 2016 i 2017.

---

## (g) Dostępność kodu i danych

- **Data Availability (s. 23):** „The Python codes and raw datasets used and analyzed during the current study will be available at https://github.com/fuppo27/patr2025.”
- **Code Availability (s. 23):** to samo zdanie.

**Sprawdzenie linku (2026-11-11):**
- Strona repo i GitHub API zwracają HTTP 200. Repo jest publiczne, utworzone 2026-04-29.
- Ma jeden commit `1947ec9b` („all files are included”, 2026-05-09), czyli sprzed akceptacji pracy.
- Język: Python. Brak opisu, 0 stars i 0 forks.
- **Brak licencji** (GitHub API: `license: null`). Formalnie nie udzielono żadnych praw do ponownego użycia kodu ani danych.

**Zawartość repo:**
- `README.md`: środowisko (Python 3.9+/3.10+, torch, numpy, pandas, scikit-learn, openpyxl, matplotlib, seaborn; opcjonalnie xgboost i lightgbm) oraz workflow: split → train → inference → confusion matrices.
- `main.py`: dataset, mapowania i pętle treningowe. Hiperparametry w `main.py:203-207`: plik `cleaned_moonboard2024_grouped.json`, `embed_dim = 64`, `batch_size = 16`, `lr = 1e-4`, `epochs = 20`.
- `split_data.py`: 25 stratyfikowanych splitów 80/20, seedy 42+i.
- `train_models.py`: modele bazowe i ensemble dla każdego splitu, OOF K = 5.
- `run_inference.py`: dla każdego splitu strict, ±1, wyniki per klasa i per próg ordinal, mean/std.
- `confusion_matrix.py`.
- `models/`: `classifier.py`, `ordinal.py`, `ensemble.py`, `modules.py`, `modules_modified.py`, `utils_ordinal.py`.
- `data/`: 5 wariantów datasetu w formacie JSON Lines (patrz (a)) oraz `hold_difficulty.txt` (198 chwytów: trudność 1–10 i typy).
- **Brakuje** katalogu `result/`: nie ma checkpointów, plików splitów ani surowych wyników. Liczb z Tabel 4–5 nie da się sprawdzić bez ponownego treningu (25 splitów × wszystkie modele).
- Pochodzenie danych (jak i kiedy je pobrano) nie jest opisane.

**Rozbieżności praca ↔ repo:**
1. T = 7 typów w pracy (s. 10), a 10 etykiet typów w kodzie i danych.
2. W pracy „originally contained 10,388 problems” (s. 10), a w repo jest wcześniejszy plik z 17,309 problemami.
3. Wejściem neural stacking są według pracy reprezentacje wewnętrzne (s. 9), a w kodzie logity razem z reprezentacją wewnętrzną.
4. Praca deklaruje monotoniczność ordinal (s. 10), a głowica w kodzie jej nie wymusza.
5. Repo zawiera ensemble (LightGBM, median, trimmed mean, geometric mean), których praca nie raportuje.

---

## (h) Ograniczenia wskazane przez autorów

1. Różnice między ST i DS są małe i porównywalne z SD między splitami. Nie są „statistically decisive” i trzeba je interpretować ostrożnie (Sect. 5.1, s. 16; także Sect. 5.8, s. 19 i Sect. 7, s. 22).
2. Cechy chwytów dają pojedynczym modelom tylko „marginal improvements” (Sect. 5.2, s. 16).
3. Trudność chwytu to jeden skalar, który nie rozróżnia kontekstu użycia, np. „hand vs. foot” (s. 16).
4. Ręczne atrybuty chwytów są przypisane do jednej konfiguracji ściany i mogą się nie przenosić. Przez to ewaluacja na MoonBoard 2016 jest „non-trivial”, bo tam „the corresponding hold-level attributes are not available in the same form” (s. 16). Zastosowanie na innej ścianie wymaga spójnie oznaczonych atrybutów (Sect. 3, s. 6; s. 17).
5. Adnotacje „inevitably involve some subjectivity” (Sect. 4.1, s. 11).
6. Eksperymenty prowadzono tylko na MoonBoard 2024. Autorzy nie trenowali ani nie testowali modeli na MoonBoard 2016, więc twierdzenia o generalizacji między ścianami „should be interpreted with caution” (Sect. 6.1, s. 20).
7. Porównanie z innymi pracami jest tylko orientacyjne, bo różnią się wersje ściany i protokoły (s. 20).
8. Na wyniki mogą wpływać „dataset characteristics, grading noise, and ensemble or stacking effects”. Wynik nie dowodzi, że sekwencje ruchów są nieinformatywne (s. 20).
9. Szum w etykietach: oceny są „inherently noisy”, zwłaszcza dla problemów nie-benchmarkowych. Autorzy użyli pełnego zbioru, a odporność modeli na szum etykiet „requires further investigation” (Sect. 6.3, s. 21).
10. Sąsiednie stopnie nakładają się na siebie, więc zadanie jest z natury niejednoznaczne (s. 21).
11. Niezbalansowanie klas: rzadkie, wysokie stopnie trudniej przewidzieć, a V9 i V10 są często klasyfikowane jako V8 (Sect. 5.1, s. 16; Sect. 5.6, s. 18).
12. W wersji ordinal żadna metoda wyraźnie nie dominuje i zyski są skromne. Mocniejsze twierdzenia o odporności wymagałyby dalszej ewaluacji (Sect. 5.7, s. 19; Sect. 6.2, s. 20–21).
13. Bardziej elastyczne ensemble (GBM, XGBoost) dają tylko marginalne zyski (Sect. 5.4, s. 17).

**Future work** (Sect. 7, s. 22–23): informacja o wspinaczu, generalizacja między ścianami przy spójnie oznaczonych atrybutach, interpretowalność (perturbation-based hold importance, leave-one-hold-out attribution), bardziej ustrukturyzowany meta-learning, generowanie dróg (model generatywny albo problem odwrotny).

**Uwagi własne (autorzy nie wymieniają ich jako ograniczeń):**
- Nie ma osobnego test setu: validation służy jednocześnie do developmentu i do końcowej ewaluacji (s. 10).
- Praca nie podaje seedów (są tylko w repo).
- Praca nie podaje baseline'ów trywialnych. P(V9) nie przekracza 97.02% w żadnym modelu [obl. własne].
- Rozbieżność wyników GradeNet: 47.5/84.8 w tekście i 46.70/84.70 w Tabeli 1 (s. 4).
- Cel (4) zapowiada „outlier detection” (s. 3), ale w pracy nie ma wyników detekcji outlierów.
- „Bagging” w pracy to soft voting bez bootstrapu (s. 11).
- Na s. 12 tree-based stacking „differ[s] from neural stacking only in the choice of meta-learner”, ale wejścia się różnią: logity w tree-based (s. 11–12), reprezentacje wewnętrzne w neural (s. 9).
- Zysk strict ze stackingu bierze się głównie z V5, kosztem rzadkich klas (Tab. 4). [repo] Meta-model jest trenowany nieważoną CE (`train_models.py:607`).
- W danych są duplikaty i powtórzone pozycje chwytów [repo, obl. własne].
- Brak licencji w repo.

---

## Co bierzemy do naszego MVP

- **Problem jako zbiór chwytów + enkoder zbiorów.** Ten pomysł bierzemy wprost. Na start wystarczy hold ID embedding (64) + znormalizowane (x, y).
  - Wcześniejsze prace na MB 2016 też używały siatki 18 × 11 (Sect. 2.1, s. 3; Tab. 1).
  - Jako pierwszy baseline nadaje się DeepSet z mean pooling [repo: `models/classifier.py:63-92`]. Drugi krok to SetTransformer: 2 × ISAB, 16 inducing points, 4 heads [repo], PMA z S = 1, D_hidden = 128 (s. 8, s. 11).
  - W ich danych pojedyncze enkodery wypadają praktycznie tak samo: strict 42.73 (ST) vs 42.04 (DS), ±1 79.17 vs 80.29 (Tab. 4). Prosty DeepSet jest więc uczciwym punktem odniesienia.
- **Strata.** Weighted cross-entropy z wagami inverse class frequency (s. 10) bierzemy wprost.
  - Wersję ordinal można dodać, ale ich głowica w kodzie (K−1 niezależnych sigmoid, [repo] `models/modules_modified.py:74-84`) nie gwarantuje monotoniczności.
  - Monotoniczność z konstrukcji dają np. CORAL i CORN (to fakt o tych metodach, nie z pracy).
  - Ich wersja ordinal nie raportuje strict ani ±1 (Tab. 5), więc nie mamy liczbowego argumentu, że ordinal pomaga w trafności co do stopnia.
- **Ręcznych cech chwytów (difficulty, type) nie robimy w MVP.**
  - Dały tylko około 1–1.6 pp strict dla ST: 42.73 → 43.84 (concat) i 44.33 (additive) (Tab. 4; s. 16).
  - Wymagają ręcznej adnotacji każdego chwytu, a ich adnotacje dotyczą MB 2024 i nie przenoszą się na MB 2016 (s. 16).
- **Stacking nie jest priorytetem; najwyżej soft voting kilku modeli.**
  - Stacking podnosi strict o około 5 pp (42.73 → 47.94/48.07, Tab. 4), ale robi to przesuwając predykcje w stronę V5. Średnia per-grade praktycznie się nie zmienia: 33.77 → 33.90 [obl. własne].
  - Najwyższą średnią per-grade ma prosty Soft Voting (All): 36.99 [obl. własne].
- **Protokół i metryki: bierzemy wielokrotne stratyfikowane splity raportowane jako mean ± SD (25 × 80/20, s. 10, s. 12)** oraz strict, ±1, accuracy per stopień i macierz pomyłek (Tab. 4, Fig. 4). Dodajemy to, czego u nich brakuje:
  - osobny test set (u nich validation = dev + test, s. 10),
  - baseline klasy większościowej (u nich byłoby to 31.25% strict i 74.29% ±1 [obl. własne]),
  - MAE, macro-F1 / balanced accuracy oraz QWK.
- **Ich liczby nie są wprost porównywalne z naszymi (MB 2016):**
  - inna ściana i chwyty (MB 2024, 198 pozycji, własne adnotacje; s. 5, s. 10),
  - inna skala klas: 7 klas V4–V10, w których V4+V5 to 61.13% danych [obl. własne z Tab. 3]. Nasz zakres i łączenie klas będą inne, a od tego zależą wszystkie trywialne baseline'y,
  - inne filtry: brak progu repeats, benchmarki to tylko 2.34% danych [repo], nieopisane przejście 17,309 → 10,388 [repo], duplikaty [repo],
  - inny protokół: brak test setu (s. 10).
- **Nie porównujemy threshold accuracy (Tab. 5) ze strict ani z Tabelą 2 Stapela.**
  - Ta metryka zależy od rozkładu klas: przy P(V9) poziom trywialny to 97.02%, którego żaden ich model nie przekracza [obl. własne].
  - Stapel pracował na innych danych i miał progi aż do P(V13) (Tab. 2).
- **Punkt odniesienia dla MB 2016 trzeba brać z innych prac.** Ta praca sama nie testuje MB 2016 (s. 16, s. 20). Bliższe są liczby z Tabeli 1, np. Duh & Chang 46.70 / 84.70 (choć w tekście 47.5 / 84.8, s. 4), z ich własnymi protokołami.
  - Repo autorów (kod + dane) można czytać i z nim się porównywać.
  - Brak licencji oznacza, że kopiowanie ich kodu lub danych do naszego projektu wymagałoby zgody autorów.
