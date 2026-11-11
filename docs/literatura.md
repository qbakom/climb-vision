# Literatura i źródła danych: ClimbVision (oceniarka MoonBoard 2016)

Stan: 2026-11-11. Dowody (cytaty, ścieżki, skrypty) są w notatkach z researchu: [`docs/notatki/`](notatki/) (`literatura-grading.md`, `literatura-dharma.md`, `data-sources.md`, `wayup-notes.md`), skrypty w [`docs/notatki/skrypty/`](notatki/skrypty/). Ścieżki `/srv/root/...` w notatkach wskazują maszynę, na której powstały.

**Oznaczenia**
- [PG T1 s.2] = liczba **opublikowana** (T = tabela, s. = strona PDF, § = sekcja).
- [repo] = fakt z kodu lub danych autorów, nie z tekstu pracy.
- **[OW-E]** = **obliczenie własne z pliku etykiet** (researcher). Dane: pliki splitu GradeNet `preprocessing/{training,dev,test}_seq_n_12_rmrp0` (MoonBoardRNN @`f25af6d`; pobiera je `climbvision-pipeline --stages download`) oraz surowy `raw_data/moonGen_scrape_2016_final`. Skrypty: `docs/notatki/skrypty/literatura/safe_inspect.py`, `docs/notatki/skrypty/zrodla-danych/{splits_y,inspect_gradenet_raw}.py`.
- **[OW]** = inne obliczenie własne researchera; plik jest przy liczbie albo w notatce.
- „nie podano” = źródło tego nie podaje. **UNVERIFIED** = nie potwierdzono w źródle pierwotnym.

## 1. Po co ten dokument

Zbiera fakty z prac o automatycznej wycenie problemów MoonBoard, z którymi porównujemy oceniarkę (produkt A), oraz źródła danych i pracę The Way Up (wideo, produkt B).
Każda liczba ma źródło; dokument nie ocenia tematu projektu.

## 2. Prace

### 2.1 PointGrade: Stotz i in. 2026, arXiv:2609.17770v1 [PG]

- **Dane:** „2016 MoonBoard set/layout”, „11x18 grid”, „139 holds” [PG s.1, s.3]. Kąt i data: nie podano.
  - Problemy są „taken from Chang and Duh [DC21], who extracted them from the official MoonBoard app and filtered them to remove ‘low quality’ submissions” [PG s.3]. Sam GradeNet opisuje scrape strony www.
  - Autorzy wykonali własne skany 3D wszystkich chwytów układu 2016 [PG s.3].
- **Filtry:** przejęte z GradeNet [PG s.3]. Własnych filtrów ani deduplikacji nie opisano.
- **Podział:** „20157 training, 2442 evaluation and 2497 test problems” [PG s.3], czyli liczności GradeNet. Stratyfikacja i seed: nie podano. Zgodność ID z plikami GradeNet: UNVERIFIED.
- **Etykiety:** „an integer from 0 to 9, corresponding to the grades V4 to V13” [PG s.3], czyli 10 klas.
- **Modele:** BetaMove → GradeNet (20-D) + PointNet++ na meshach chwytów (1024-D) → MLP 1044→512→256→10. Baseline'y pochodzą z implementacji PR23 i GradeNet [PG s.3–4].
- **Wyniki** [PG T1 s.2], test 2 497, exact / ±1 / F1:
  - Ours: **54.18% / 88.01% / 0.2750**;
  - Ours (No Hold Geometry): 52.42 / 84.96 / 0.1900;
  - GradeNet (re-run): 47.78 / 86.98 / 0.2347;
  - 2DCNN: 48.14 / 86.38 / 0.2406;
  - RBF SVR: 48.70 / 87.71 / 0.2153;
  - XGBoost Regressor: 44.65 / 85.70 / 0.2016.

  MAE: nie podano. Rodzaj F1: nie podano (UNVERIFIED).
- **Kod i dane:** brak linku; nie znaleziono ich (2026-11-11), więc UNVERIFIED. Tekst pracy: CC BY-NC-SA 4.0.

### 2.2 Dharma & Fushimi 2026, *Machine Learning* 115:147 [DF]

- **Dane:** „MoonBoard 2024 layout … 18 × 11 grid of holds” [DF §3 s.5]. Zestawy chwytów i kąt: nie podano.
  - „derived from the MoonBoard 2024 problem database, which originally contained 10,388 problems” [DF §4.1 s.10]. Sposób i data pozyskania: nie podano (UNVERIFIED).
  - Każdy chwyt ma ręcznie nadane atrybuty: trudność 1–10 i typ (T = 7) [DF s.10].
  - [repo] Plik `cleaned_moonboard2024.json` ma 17 309 rekordów, a używany `…_grouped.json` 10 388 (= T3) [OW: `skrypty/patr_data_stats.py`]. Przejścia między nimi nie opisano.
- **Filtry:**
  - Minimalna liczba przejść: nie podano; w danych nie ma takiego pola [repo].
  - Benchmarków nie wydzielono: „we use the full dataset … accepting that the labels contain noise” [DF §6.3 s.21].
  - Deduplikacji nie opisano. [repo] 147 grup identycznych list chwytów obejmuje 296 rekordów [OW].
- **Podział:** stratyfikowany 80/20. „The validation split served both as a development set … and as the final evaluation set. No separate test set was constructed” [DF §4.1 s.10].
  - 25 splitów, wyniki jako mean ± SD [DF §5 s.12].
  - Seed: nie podano; [repo] `random_state=42+i`, i = 0…24.
  - Plików splitu ani numerycznych ID nie udostępniono.
- **Etykiety:** V4–V10, 7 klas: 3246 / 3104 / 1367 / 826 / 1050 / 485 / 310 [DF T3 s.10].
- **Modele** [DF s.6–12]:
  - SetTransformer (ISAB + PMA) i DeepSet.
  - Wejście: ID chwytu (Baseline) albo ID + trudność + typ + (x, y).
  - Weighted CE oraz wersja ordinal.
  - Ensemble: soft voting, AdaBoost-style, stacking neural / GBM / XGBoost.
  - 20 epok, bez early stopping.
- **Wyniki** [DF T4 s.13], walidacja, mean ± SD, strict / ±1:
  - XGBoost Stacking (All): **48.07 ± 0.85** / 82.55;
  - Neural Stacking (ST Mean): 47.94 ± 0.73 / **83.10**;
  - SetTransformer (Baseline): 42.73 ± 1.46 / 79.17;
  - DeepSet (Baseline): 42.04 ± 1.80 / 80.29.

  Ordinal: najwyższa średnia trafność progów to 88.61 [DF T5 s.14]. MAE, F1 i SD dla ±1: nie podano.
- **Kod i dane:** https://github.com/fuppo27/patr2025 (commit `1947ec9b`, 2026-05-09), bez pliku LICENSE. Artykuł nie jest Open Access.

### 2.3 GradeNet: Duh & Chang 2021, arXiv:2102.01788v1 [GN]

- **Dane:** „18 rows and 11 columns” [GN s.1]. Że to MB2016, wynika z nazw plików [repo]. Zestawy chwytów i kąt: nie podano.
  - „We scraped 30634 MoonBoard problems using a modified Selenium scraping script based on gestalt-howard’s Github project moonGen” ze strony „MoonBoard’s official website” [GN §3 s.3].
  - Scraper logował się na konto moonboard.com. Znaczniki czasu w danych wskazują 2020-04-22/23 [OW: `inspect_gradenet_raw.py`]; odczyt jako .NET ticks: UNVERIFIED.
  - Plik ma 30 642 rekordy; Step1 odrzuca 8, co daje 30 634 [OW-E].
- **Filtry** [GN §3 s.3]:
  - Font → V z łączeniem: 6B/6B+ → V4, 6C/6C+ → V5, 7B/7B+ → V8.
  - Usunięto: V14 (24 problemy), 1 problem z błędnym startem, 6 z „unrealistically large numbers of holds” oraz problemy bez powtórzeń (zostaje repeats ≥ 1).
  - Benchmarków nie wydzielono. Etykietą jest `grade`, nie `user_grade`. Deduplikacji nie było [OW-E].
- **Podział:** losowy, `np.random.seed(0)`, bez stratyfikacji, wykonany przed filtrem repeats. Wynik: 20 157 / 2 442 / 2 497 [GN s.3; OW-E, §4a]. ID są publiczne (pole `keys`) [repo].
- **Etykiety:** V4–V13, 10 klas [GN s.3]. Test: V4 855, V5 726, V6 334, V7 207, V8 269, V9 72, V10 21, V11 11, V12 1, V13 1 [OW-E].
- **Model:** BetaMove (beam search, beam = 8) daje do 12 ruchów × 22 cechy, które trafiają do LSTM + Dense z ważoną CE [GN s.2, App. A2 s.5].
- **Wyniki** [GN T2 s.3]:
  - test: **46.7% / 84.7% / F1 0.255** (AUC 0.773);
  - dev: 47.5 / 84.8 / 0.242;
  - HLP (3 ekspertów, 40 problemów, bez wspinania): 45.0 / 87.5 [GN App. A1 s.5].

  [repo] W `GradeNet.ipynb` F1 to sklearn `average='macro'` (test 0.2546), a MAE na teście w klasach V wynosi 0.7405.
- **Kod i dane:** https://github.com/jrchang612/MoonBoardRNN @`f25af6d`, Apache-2.0. Repo zawiera kod, scrape, cechy chwytów, splity i wagi. Licencja nie wspomina o danych. Step1 nie działa w obecnej postaci (issue #3).

### 2.4 Petashvili & Rodda 2023, arXiv:2311.12419v1 [PR23]

- **Dane:** MB2016, 2017 i 2019, „scraped from the Moonboard API” [PR23 §VI s.3]. Data: nie podano. Dla 2016: 142 chwyty, 28 568 tras, 545 benchmarków [T I s.3], liczone po filtrze ≥ 5 ([repo] `deep.ipynb` kom. 2 i 27).
- **Filtry:** „we select only routes with 5 or more ascents”. Etykieta: „consensus grade of all of its ascents” [§VI s.3].
- **Podział:** test = 545 benchmarków, trening = reszta [§VI s.3].
  - Walidacji nie ma: „Early Stopping once the network had not improved on the test set in 20 epochs, with the best weights restored” [§VII-B s.5].
  - Danych ani ID nie udostępniono.
- **Etykiety:** skala Font, 14 indeksów (6B…8B+), regresja. MAE liczone w stopniach Font [repo].
- **Modele:** LR, SVR, RBF SVR, DTR, XGBR, DNN, 2DCNN, LSTM (wejście one-hot 18×11) oraz ResNet50 i MaxViT na obrazach [§VII–VIII].
- **Wyniki** (test = benchmarki 2016):
  - 2DCNN: **0.86 MAE**, 1.12 RMSE, „accuracy and within 1 grade accuracy … 42% and 84%” [§VII-B s.5]. Abstrakt na arXiv podaje 0.87, ostatni run w repo 0.877, a obliczenia 42 / 84% w repo nie ma (UNVERIFIED).
  - RBF SVR: 0.98 MAE [§VII-A s.5].
  - Trening na 2 edycjach i test na trzeciej: 2.35 MAE [§IX].

  F1: nie podano.
- **Kod i dane:** https://github.com/a1773620/Moonboard-Grade-Prediction, bez pliku LICENSE i bez danych.

### 2.5 Krótko: DSS17 i moonGen

- **DSS17** (CS229 2017):
  - Dane: scrape moonboard.com, 142 chwyty, 13 871 tras; filtrów nie opisano. Wersja tablicy: nie podano (DF T1 s.4 przypisuje „2016”).
  - Podział: losowy 11 095 / 1 388 / 1 388 z zachowaniem rozkładu. Seed i ID: nie podano [DSS17 §3].
  - Etykiety i modele: Font 6B+…8B+, 13 klas; NB, softmax, CNN (ordinal).
  - Wyniki CNN: walidacja 34.0% / MAE 1.40 [T1 s.4], test 31.8% / MAE 1.45 [s.5].
  - ±1, F1 i kod: nie podano.
- **moonGen** (Tai i in., CS230 2020):
  - Dane: MB2016 (140 chwytów), scraper Selenium, 13 589 problemów.
  - Podział: „sampled / upsampled 2,000 problems from each difficulty category” przed podziałem 80/20 + 80/20, co daje 14 080 / 3 520 / 4 400 [Tai §3 s.2]. Kopie problemu mogą trafić do train i test; w kodzie nie sprawdzono (UNVERIFIED).
  - Etykiety: V4–V14, 11 klas.
  - Wyniki: najlepszy GCN ma avg F1 0.31 i AUC 0.73 [Tai T1 s.4]. Accuracy nie raportowano; cytowane w literaturze 21.9% / 56.3% są UNVERIFIED.
  - Kod: https://github.com/gestalt-howard/moonGen, bez pliku LICENSE i bez danych.

## 3. Tabela porównawcza

| praca | board / set | źródło danych | N po filtrach | min. przejść | podział | klasy | exact | ±1 | F1 | MAE |
|---|---|---|---|---|---|---|---|---|---|---|
| PointGrade [PG T1 s.2] | MB2016, 139 chwytów | dane GradeNet | 25 096 | ≥ 1 | split GradeNet (zgodność ID: UNVERIFIED) | 10 (V4–V13) | 54.18% | 88.01% | 0.2750 (rodzaj: UNVERIFIED) | nie podano |
| GradeNet [GN T2 s.3] | MB2016 [repo] | scrape moonboard.com, IV 2020 | 25 096 | ≥ 1 | losowy, seed 0, 20 157 / 2 442 / 2 497, ID publiczne | 10 (V4–V13) | 46.7% (re-run [PG]: 47.78%) | 84.7% (re-run: 86.98%) | 0.255 macro (re-run: 0.2347) | 0.7405 [repo] |
| Dharma & Fushimi, XGBoost Stacking (All) [DF T4 s.13] | MB2024 | „MoonBoard 2024 problem database” (sposób: nie podano) | 10 388 | nie podano | 25 × 80/20 stratyfikowany, bez testu | 7 (V4–V10) | 48.07 ± 0.85% (walidacja) | 82.55% (maks. 83.10%) | nie podano | nie podano |
| PR23, 2DCNN [PR23 §VII-B s.5] | MB2016, 142 chwyty | „Moonboard API” | 28 568 | ≥ 5 | test = 545 benchmarków; early stopping na teście | Font, 14 indeksów (regresja) | 42% (UNVERIFIED w repo) | 84% (w stopniach Font) | nie podano | 0.86 (w stopniach Font; abstrakt: 0.87) |
| DSS17, CNN [DSS17 T1 s.4, s.5] | MB (wersja: nie podano), 142 chwyty | scrape moonboard.com | 13 871 | brak | losowy z zachowaniem rozkładu, 11 095 / 1 388 / 1 388 | 13 (Font) | 31.8% test (34.0% val) | nie podano | nie podano | 1.45 test (Font) |
| moonGen, GCN [Tai T1 s.4] | MB2016, 140 chwytów | scrape moonboard.com | 13 589 | brak | upsampling, potem 80/20 i 80/20 | 11 (V4–V14) | nie podano (cytowane 21.9%: UNVERIFIED) | nie podano (cytowane 56.3%: UNVERIFIED) | 0.31 avg | nie podano |
| HLP [GN App. A1 s.5] | MB2016 | 3 ekspertów | 40 | – | – | 10 | 45.0% | 87.5% | – | – |
| zawsze V4 [OW-E] | MB2016 | test GradeNet | 2 497 | ≥ 1 | – | 10 | 34.24% | 63.32% | 0.0510 macro | 1.470 |
| zawsze V5 [OW-E] | MB2016 | test GradeNet | 2 497 | ≥ 1 | – | 10 | 29.07% | 76.69% | – | 1.155 |

- Wiersze PointGrade, GradeNet i „zawsze V…” dotyczą tego samego testu (2 497 problemów). Pozostałe prace używają innych danych i protokołów (§4c).
- **Nasze wyniki: [`results/literature/literature_table.md`](../results/literature/literature_table.md).**
- Liczba chwytów MB2016 w pracach: 139 [PG s.1], 140 [Tai §3], 142 [PR23 T I; DSS17 §3]. Skład układu opisuje `board/README.md`.

## 4. Co z tego wynika dla naszego protokołu

**(a) Ten sam podział co GradeNet i PointGrade**
- GN i PG korzystają z tego samego scrape'u MB2016 i podziału 20 157 / 2 442 / 2 497 (repeats ≥ 1, V4–V13, 10 klas) [GN s.3; PG s.3]. Pliki z ID są publiczne [repo]. Zgodność ID w PG: UNVERIFIED.
- Liczności da się odtworzyć krok po kroku [OW-E]:
  1. 30 642 rekordy;
  2. −8 w Step1 = 30 634 (liczba z GN);
  3. −31 (24 × V14 + 7 z analizy błędów) = 30 603;
  4. seed 0: 24 603 / 3 000 / 3 000;
  5. po usunięciu repeats = 0: 20 157 / 2 442 / 2 497.
- Etap `literature` (`src/climbvision/experiments/stages.py`) trenuje na części train tego podziału, ocenia na dev i test w klasach V4–V13 i zestawia wynik z wierszami z [PG T1].
  - **Nasze wyniki: `results/literature/literature_table.md`** (opis i zastrzeżenia: README § Wyniki).
  - Etap używa dokładnie tego podziału: 20 157 / 2 442 / 2 497 (`split_sizes` w `results/literature/gradenet_split.json`).
    12 tras podziału (10 train, 2 test) ma w surowym pliku powtórzony wpis chwytu; `prepare` je odrzuca, więc w tym
    eksperymencie scalamy powtórzenia (`extra_routes` w `data/processed/gradenet_split.json`).
  - Kontrola: nasz baseline klasy większościowej na tym teście daje 34.24% / 63.32% / F1 0.0510 / MAE 1.470, czyli
    dokładnie wartości [OW-E] z tabeli w § 3.
- „GradeNet” ma w literaturze dwie wersje wyniku: 46.7 / 84.7 (oryginał [GN T2 s.3]) i 47.78 / 86.98 (re-run [PG T1 s.2]); trzeba podawać, o którą chodzi. DF w tekście cytuje 47.5 / 84.8 [DF s.4], czyli kolumnę dev z [GN T2].

**(b) Przecieki w tym podziale** [OW-E]
- **Brak deduplikacji.** W surowym pliku jest 60 grup identycznych zestawów chwytów (127 problemów). 5 problemów testowych ma ten sam zestaw (start, środek, top) co jakiś problem treningowy.
  - Pipeline liczy oba warianty (`test_problems_whose_holds_also_form_a_train_problem` w
    `results/literature/gradenet_split.json`): 5 tras z tymi samymi rolami (jak wyżej) i 11 bez względu na role.
- **Podział:** losowy, bez stratyfikacji, wykonany przed filtrem repeats ≥ 1.
- **Benchmarki:** 290 w train, 44 w dev, 33 w teście. Wyniku tylko na benchmarkach (n = 33) żadna praca nie podaje.
- **Rzadkie klasy w teście:** V11 ma 11 problemów, V12 i V13 po 1. GradeNet ma dla V12 i V13 F1 = 0 [repo], a macro-F1 waży te klasy jak każdą inną.
- **Etykieta:** `grade`. W teście `user_grade` ma 886 problemów i w 816 z nich zgadza się z etykietą.

**(c) Dlaczego liczb DF i PR23 nie porównujemy wprost**

| praca | czym różni się protokół |
|---|---|
| DF | Inny board i chwyty (MB2024). 7 klas. Brak progu przejść. Benchmarki w danych. Nieopisane przejście 17 309 → 10 388 [repo]. Wynik to średnia z walidacji 25 × 80/20 bez osobnego testu, a walidacja służyła też do developmentu [DF s.10, s.12]. MB2016 nie oceniano [DF s.20]. Sami autorzy: „indicative rather than strictly quantitative” [DF s.20]. |
| PR23 | Skala Font i regresja, więc ±1 i MAE są w stopniach Font. Kilka stopni Font daje jedną klasę V (np. 7B, 7B+ → V8), dlatego ±1 Font ≠ ±1 V. Filtr ≥ 5 przejść. Test to 545 benchmarków z innego scrape'u. Zbiór testowy służył do early stopping [§VII-B s.5]. Danych i ID brak. |
| DSS17, moonGen | Inne skale (13 klas Font, 11 klas V). Główne liczby DSS17 są z walidacji. W moonGen upsampling zrobiono przed podziałem. |

Poziom trywialny zależy od rozkładu klas. Na teście GradeNet [OW-E] „zawsze V4” daje 34.24% exact, a „zawsze V5” 76.69% ±1. Przy rozkładzie DF T3 te same reguły dają 31.25% i 74.29% [OW, `literatura-dharma.md` §e].

**(d) Metryki, które raportujemy, i dlaczego** (definicje w `src/climbvision/metrics.py`)
- **exact:** podają ją GN, PG, DF i DSS17 (PR23 pobocznie); DF nazywa ją „primary evaluation metric” [DF §5.6 s.17–18].
- **±1** (|ŷ − y| ≤ 1): podają ją GN, PG, DF i PR23. GradeNet liczy ją w klasach V [repo]. My liczymy w Font i w V, a do porównania z literaturą używamy V.
- **MAE:** podają ją PR23 i DSS17 (w stopniach Font) oraz notebook GN (w klasach V); PG i DF jej nie podają. Pokazuje, jak daleko jest błąd, czego exact i ±1 nie mówią.
- **macro-F1** (sklearn `average='macro'`, jak w GN): klasy są niezbalansowane, bo V4 i V5 to razem 855 + 726 z 2 497 problemów testu. „Zawsze V4” ma 34.24% exact, ale macro-F1 tylko 0.0510 [OW-E].
- **macierz pomyłek:** pokazuje kierunek błędów. Np. u DF V6 częściej wychodzi jako V5 niż jako V6: 0.43 wobec 0.24 [DF Fig. 4 s.18].
- **benchmarki osobno:** ich wyceny są „highly agreed upon and verified by experts” [PR23 §VI s.3]. Pipeline ma osobne wycinki `val_benchmark` i `test_benchmark`; na teście GN n = 33.
- **baseline klasy większościowej** (`prior_majority`): GN, PG i DF go nie podają.

## 5. Źródła danych

| źródło | zakres | pochodzenie | licencja / warunki | status |
|---|---|---|---|---|
| MoonBoardRNN (GradeNet), `raw_data/moonGen_scrape_2016_final` @`f25af6d` | MB2016: 30 642 problemy, 25 117 z ≥ 1 przejściem [OW]. Pola `grade` (Font), `user_grade` (8 972), `is_benchmark` (367), `repeats` (stan z IV 2020). Brak gwiazdek, dat i kąta. | Scrape moonboard.com wykonany przez autorów GradeNet zmodyfikowanym scraperem moonGen (Selenium), na zalogowanym koncie, 2020-04-22/23 (wg znaczników czasu, §2.3) [OW, `data-sources.md` §1.5]. | Brak licencji danych. Apache-2.0 obejmuje kod. | **Wybrane.** Jedyny rozważany zbiór z publicznym podziałem z ID, na którym raportują GN i PG. Danych osobowych z pól `setter` (6 815 autorów [OW]) nie używamy. |
| Dharma & Fushimi, [fuppo27/patr2025](https://github.com/fuppo27/patr2025) | MB2024: 17 309 / 10 388 rekordów. Pola `problem_name`, `grade`, `holds`, `benchmark`. Brak przejść, kąta i dat. | Nieopisane. | Brak licencji. | Nie wybrane (inny układ chwytów). |
| Boardsesh, nocne snapshoty SQLite ([opis](https://github.com/marcodejongh/boardsesh/blob/main/docs/board-snapshots-dataset.md)) | MB2016 95 640, MB2024 43 217, Kilter 389 872 (2026-11-11). Pola `ascensionist_count`, `quality_average`, `benchmark_difficulty`, `angle`, `created_at`. | MoonBoard: REST API aplikacji iOS, import ręczny. | Brak licencji danych. LEGAL.md: „you are welcome to use them”, z atrybucją autorów. | Możliwe rozszerzenie. ID są inne niż na moonboard.com. |
| BoardLib v0.16.0 / Kilter | Boardy Aurora. Komenda `database` nie obsługuje MoonBoard. | Baza z APK, pobierana bez logowania. Kilter odszedł od Aurora w III 2026; baza obejmuje trasy do I 2026 i nie można jej synchronizować. | Regulamin Aurora zakazuje automatycznego dostępu szybszego niż człowiek i reverse engineeringu. | Nie używane. |
| Kaggle, Hugging Face, GitHub | Kaggle: brak zbiorów MoonBoard. HF `Bendang/moonboard_instruct` (instrukcje). GitHub m.in.: e-sr/moonboard (MB2016 25 907, 2019), scajanus (58 565, do II 2020). | Scrape'y strony lub API. | Licencje repozytoriów dotyczą kodu. | Nie używane. |

**Stanowisko Moon Climbing**
- **FAQ:** „Can i have access to the moonboard dataset? No - we do not share our user data. Please don't ask!” (https://moonclimbing.com/using-moonboard-app/, odczyt 2026-11-11).
- **robots.txt** (https://moonboard.com/robots.txt): `Content-Signal: search=yes,ai-train=no,use=reference` oraz „ANY RESTRICTIONS EXPRESSED VIA CONTENT SIGNALS ARE EXPRESS RESERVATIONS OF RIGHTS UNDER ARTICLE 4 OF THE EUROPEAN UNION DIRECTIVE 2019/790 …”.
- **Regulamin:** nie znaleziono regulaminu aplikacji ani warunków ponownego użycia danych tras (2026-11-11).
- **Interpretacja prawna NIE jest zweryfikowana:** czy projekt mieści się w wyjątku badawczym z art. 3 dyrektywy 2019/790 i w polskiej implementacji, jaki jest status danych z 2020 r., jak stosuje się RODO do pól `setter`. Trzeba to potwierdzić z opiekunem lub uczelnią.

## 6. The Way Up (dla produktu B)

- **Zbiór:** 22 wideo (11 sesji × 2 drogi), 10 wspinaczy, pionowa ściana 8.5 m, GoPro trzymane w ręce. Razem 1 546.52 s nagrań i 940 użyć chwytów [WU s.3–6, T2–T3]. Adnotacje są dla wersji 720×1280 / 25 FPS [WU s.4].
- **Licencja:** CC BY 4.0, Zenodo, DOI [10.5281/zenodo.15196866](https://doi.org/10.5281/zenodo.15196866) (rekord 15196867, `dataset.zip` 20 889 661 515 B). Kodu autorów nie znaleziono.
- **Format adnotacji** [WU s.5–6]:
  - `<route>_holdUsage.csv`: kolumny `"<limb> <holdId>"` (`lh`/`rh`/`lf`/`rf`, `w` = ściana), `startFrame`, `endFrame`, `framesOccluded` (zakresy z zasłonięciem ponad 50%);
  - `<route>_routeAnnotation.json`: bboxy chwytów i `isFoothold`;
  - `<route>_bolt_holes.json`: homografia.
- **Definicja użycia:** chwyt jest „in use when the climber intentionally touched it”. Start to chwycenie lub stanięcie, koniec to puszczenie lub zejście [WU s.5].
- **Próg:** kończyna musi nakładać się na bbox chwytu przez **≥ 0.5 s (12.5 klatki)**; próg dobrano empirycznie z zakresu 0–2 s [WU s.7].
- **Wyniki:**

  | model | accuracy, tIoU > 0 [T5 s.9] | ręce | stopy | accuracy, tIoU > 0.5 [T6 s.9] |
  |---|---|---|---|---|
  | ViTPose-L | 86.6% | 80.1% | 94.5% | 69.3% |
  | MediaPipe heavy | 83.5% | 76.6% | 91.9% | 68.2% |
  | YOLOv8-pose X | 75.3% | 73.9% | 76.8% | 62.8% |

- **Błąd homografii** [OW, `docs/notatki/skrypty/wayup/check_homography.out.txt`, `check_homography_fixed.out.txt`]:
  - W 20 z 21 plików `bolt_holes.json` z macierzą (wszystkich poza p1/green) dwa górne `img_coords` są zamienione względem `world_coords`.
  - Przez to rozrzut pozycji tego samego chwytu między nagraniami sięga 525 / 4 786 jednostek ściany (orange, X / Y).
  - Po zamianie punktów i przeliczeniu macierzy mediana rozrzutu spada do 1.3 / 2.9 (orange).
- **Szczegóły:** [docs/3-aspekty.md](3-aspekty.md), [docs/instrukcja-anotacji.md](instrukcja-anotacji.md); notatki: [`docs/notatki/wayup-notes.md`](notatki/wayup-notes.md).

## 7. Bibliografia

- **[PG]** B. Stotz, N. Wang, D. Nogina, C. Zhang, J. Yin, A. Huang, B. Yang, J. Li, J. Salzman, S. Feiner, S. Sellán. *PointGrade: Geometric Priors for Grading MoonBoard Problems.* arXiv:2609.17770v1, 2026. https://arxiv.org/abs/2609.17770
- **[DF]** P. Dharma, T. Fushimi. *Meta-learning-Based Integration of Set Encoder Outputs for MoonBoard Difficulty Estimation.* Machine Learning 115, 147 (2026). https://doi.org/10.1007/s10994-026-07089-9
- **[GN]** Y.-S. Duh, R. Chang. *Recurrent Neural Network for MoonBoard Climbing Route Classification and Generation.* arXiv:2102.01788v1, 2021. https://arxiv.org/abs/2102.01788; kod i dane: https://github.com/jrchang612/MoonBoardRNN (commit `f25af6dd163c247e8bc150e612ac232618502031`)
- **[PR23]** D. Petashvili, M. Rodda. *Board-to-Board: Evaluating Moonboard Grade Prediction Generalization.* arXiv:2311.12419v1, 2023. https://arxiv.org/abs/2311.12419
- **[DSS17]** A. Dobles, J. C. Sarmiento, P. Satterthwaite. *Machine Learning Methods for Climbing Route Classification.* Stanford CS229, 2017. https://cs229.stanford.edu/proj2017/final-reports/5232206.pdf
- **[Tai]** C.-H. Tai, A. Wu, R. Hinojosa. *Graph Neural Networks in Classifying Rock Climbing Difficulties.* Stanford CS230, 2020. https://github.com/gestalt-howard/moonGen (`deliverables/final_report.pdf`)
- **[WU]** A. Maschek, D. C. Schedl. *The Way Up: A Dataset for Hold Usage Detection in Sport Climbing.* arXiv:2505.12854v1, 2025 (CVsports @ CVPR 2025). https://arxiv.org/abs/2505.12854; dane: https://doi.org/10.5281/zenodo.15196866
- Moon Climbing FAQ: https://moonclimbing.com/using-moonboard-app/ · robots.txt: https://moonboard.com/robots.txt · Dyrektywa (UE) 2019/790: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790
- Boardsesh: https://github.com/marcodejongh/boardsesh (`docs/board-snapshots-dataset.md`, `LEGAL.md`) · BoardLib: https://github.com/lemeryfertitta/BoardLib
- PDF-ów prac nie kopiujemy do repo (prawa autorskie); linki powyżej prowadzą do arXiv i stron wydawców.
