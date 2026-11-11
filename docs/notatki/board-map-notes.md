> Notatki robocze z researchu (2026-11-11), skopiowane do repo jako źródło dowodów. Ścieżki `/srv/root/...`, `board-map-sources/`, `board-map-work/`, `zrodla/` itp. odnoszą się do maszyny, na której powstały; skrypty są w `docs/notatki/skrypty/`.

# Mapa planszy MoonBoard 2016 (produkt M): notatki źródłowe

Stan na 2026-11-11. Pliki: dane pobrane i pochodne są w `board-map-sources/`, skrypty i pliki pośrednie w `board-map-work/` (oba w `/srv/root/cv-scratch/research/`).
Oznaczenia: [Sx] to ID źródła z §1. „wyprowadzone” = policzone podanym wzorem z wartości źródłowych. „UNVERIFIED” = brak potwierdzenia w źródle.
Pobrane pliki czytałem wyłącznie przez `python3 -I`. Pickli nie rozpakowywałem: liczenie pozycji w scrape to statyczny skan opkodów (`pickletools.genops`).

## 0. Skrót
- **Siatka T-nutów:** kolumny A–K co 200 mm. A leży 200 mm od lewej krawędzi, K 240 mm od prawej. Rzędy są co 200 mm w obrębie panelu 1220 mm (6 rzędów na panel, pierwszy 100 mm nad dolną krawędzią, ostatni 120 mm pod górną), więc między rzędami 6–7 i 12–13 jest **220 mm** [S3 s.1–2, S4, S6 s.11].
- **Wymiary:** szerokość 2440 mm, 3 panele główne 2440×1220 mm, kicker 370 mm, kąt 40°. Według FAQ setup 2016 można dziś zamontować także na 25° [S2, S3, S4, S5].
- **Setup 2016 = 140 chwytów:** Original School Holds #1–40, Hold Set A #50–99, Hold Set B #100–149. Każdy ma pole siatki i jedną z 8 orientacji kompasowych [S1 s.2]. Cztery niezależne zbiory maszynowe dają te same 140 pozycji: CSV z S9 (zgodny też numer i orientacja), LH/RH GradeNet z S10, mapa zestawów z S14 (zgodny też zestaw) i obraz z S15.
- **Kod 6-cyfrowy GradeNet** (`Difficulties`) to oceny kierunkowe w kolejności `Left, LeftUpper, Up, RightUpper, Right, Down`. Źródło: nagłówek pierwszej wersji tej samej tabeli, commit `ffe6b2e32285` [S10].
- **Typ chwytu per chwyt:** brak źródła o zweryfikowanej jakości. Jedyne etykiety per chwyt są maszynowe (CruxCoach, draft PR) [S15]. Skanów 3D PointGrade nie opublikowano [S12].

## 1. Źródła

| ID | Źródło | URL | Kopia lokalna |
|---|---|---|---|
| S1 | „hold setups 2016”: PDF z logo Moon wygenerowany przez jsPDF (CreationDate 2018-03-07). s.1: render planszy 650×1000 px; s.2: lista „nr - pole - orientacja” w sekcjach Original School Holds / Hold Set A / Hold Set B. Hostuje Holdsmarket | https://www.holdsmarket.com/moonboard-holdsetups_2016.pdf | `board-map-sources/holdsmarket-holdsetups-2016/` (PDF + `.pdftotext.txt`) |
| S2 | Moon Climbing FAQ „Using your MoonBoard” | https://moonclimbing.com/using-your-moonboard | `board-map-work/moon-pages/using-your-moonboard.html` |
| S3 | Standard MoonBoard Template Guide METRIC: v1 (ModDate 2025-01-06) i v2 (ModDate 2026-07-06) | https://moonclimbing.com/media/moonboard-pdf/Standard_Moonboard_Template_Guide_METRIC.pdf , …/Standard_Moonboard_Template_Guide_METRIC-v2.pdf | `board-map-sources/moonclimbing-docs/` |
| S4 | Moon „How to build your MoonBoard” | https://moonclimbing.com/build-your-moonboard | `board-map-work/moon-pages/build-your-moonboard` |
| S5 | MoonBoard DIY Kit Build Guide: plik v2.3 (stopka „Version: 2.2, July, 2023”) oraz v2.1 („April, 2023”) | https://moonclimbing.com/media/moonboard-pdf/How-to-build-a-MoonBoard_v2.3.pdf , …_v2.1.pdf | `board-map-sources/moonclimbing-docs/` (v2.3), `board-map-work/moon-docs/` (v2.1) |
| S6 | „How to build the Moon School Room Board”, dokument Moon (mirror) | https://chalkr.de/media/moon-climbing/bauanleitung-moon-climbing-moon-board.pdf | `board-map-sources/moonclimbing-docs/` |
| S7 | Strony produktów Moon: Original School Holds, School Holds Set A, Set B | https://moonclimbing.com/original-school-holds.html , https://moonclimbing.com/school-holds-set-a.html , https://moonclimbing.com/school-holds-set-b.html | `board-map-work/moon-pages/` |
| S8 | MoonBoard LED System V4 (100 LED), instrukcja montażu | https://moonclimbing.com/media/moonboard-pdf/MB_LED_Installation_V4_100_LED_Nov_2024_updated.pdf | `board-map-work/moon-docs/` |
| S9 | andrew-houghton/moon-board-climbing @ `ae149586` (MIT) | https://github.com/andrew-houghton/moon-board-climbing | `board-map-sources/andrew-houghton-ae14958/` |
| S10 | jrchang612/MoonBoardRNN @ `f25af6dd` (Apache-2.0) oraz commity z historii `ffe6b2e32285`, `eaf340f04978`, `7c476e9abfc4`, `b9ecf81c3a8f` | https://github.com/jrchang612/MoonBoardRNN | `board-map-sources/moonboardrnn-f25af6d/`, `…/moonboardrnn-ffe6b2e/`, `/srv/root/cv-scratch/dl-moonrnn/` |
| S11 | Duh, Chang: BetaMove/GradeNet, arXiv 2102.01788 | https://arxiv.org/abs/2102.01788 | `board-map-work/papers/gradenet-2102.01788.pdf` |
| S12 | Stotz i in.: PointGrade, arXiv 2609.17770v1 | https://arxiv.org/abs/2609.17770 | `/srv/root/climb-vision-lit/2609.17770.pdf` |
| S13 | Petashvili, Rodda: Board-to-Board, arXiv 2311.12419 | https://arxiv.org/abs/2311.12419 | `board-map-work/papers/b2b-2311.12419.pdf` |
| S14 | boardsesh/boardsesh @ `76b62823` (Apache-2.0) | https://github.com/boardsesh/boardsesh | `board-map-sources/boardsesh-76b6282/` |
| S15 | CruxCoach: fork `cruxcoach-agent`, gałąź `feat/hold-types` @ `41cef57e`. PR #69 (open, draft, niezmergowany, 2026-11-06), issue #63. Według README tej gałęzi etykiety są na CC BY 4.0, kod na GPL-3.0 | https://github.com/CruxCoach/CruxCoach/pull/69 , https://github.com/CruxCoach/CruxCoach/issues/63 | `board-map-sources/cruxcoach-agent-41cef57/` |
| S16 | Maschek, Schedl: The Way Up, arXiv 2505.12854v1 | https://arxiv.org/abs/2505.12854 | `/srv/root/climb-vision-lit/2505.12854v1.pdf` |
| S17 | Nasze dane: `moonGen_scrape_2016_final` (z S10) | — | `/srv/root/cv-scratch/dl-moonrnn/moonGen_scrape_2016_final` |

## 2. Geometria fizyczna

| Parametr | Wartość | Źródło |
|---|---|---|
| Kąt | 40° przewieszenia (od pionu). FAQ: „The 2016, 2017, 2019 and 2024 setups can be installed on a choice of either the 25´ or the more challenging 40´ board angle” | S2, S4, S5 (rysunek na stronie „Page 1”), S6 s.4 („40º”) |
| Szerokość | 2440 mm | S3, S5 |
| Panele główne (szablon self-build) | 3 × 2440×1220 mm: LOWER (rzędy 1–6), MIDDLE (7–12), TOP (13–18) | S3 s.1–2 |
| Panele DIY kit | „Two kickboard panels and six square panels for the main body of the board”. Wymiar 6 × 1220×1220 mm jest wyprowadzony (UNVERIFIED) | S4 |
| Wymóg siatki | „it is essential that you space and drill the hold and LED holes exactly to the specifications outlined in our self-build instruction guide, otherwise you do not have a MoonBoard!” | S4 |
| Długość płyty po skosie | 3 × 1220 = 3660 mm (wyprowadzone). S6 podaje „BOARD LENGTH 3.63M” | S3, S6 s.3 |
| Kicker | 370 mm, pionowy (S6: „37CM”). Przy niskim suficie: „keep at least a 20cm kick-board” | S3, S4, S5, S6 |
| Wysokość / głębokość przy 40° | 3174 / 2353 mm (v2.3); 3150 / 2350 mm (v2.1, także S6: 3.15 m / 2.35 m) | S5, S6 s.3 |
| Wysokość / głębokość przy 25° | 3688 / 1547 mm (v2.3); 3700 / 1550 mm (v2.1) | S5 |
| Podpory | 4 szt. co 813 mm | S4, S5 |
| Siatka poziomo | A = 200 mm od lewej krawędzi, krok 200 mm, K = 2200 mm, od K do prawej krawędzi 240 mm | S3 s.1–2, S6 s.11 |
| Siatka pionowo | W panelu: pierwszy rząd 100 mm nad dolną krawędzią, krok 200 mm, ostatni rząd 120 mm pod górną krawędzią. Cytat: „The distance of 22cm between line 6 and 7 and lines 12 and 13 is a legacy setup from when the board was originally created.” | S3, S4, S6 s.11 |
| Opis siatki | „letters along the width of the board … from left to right we went A to K, and numbers going up the board … from bottom to top, 1 to 18” | S6 s.13 |
| T-nut | M10 (3/8″), otwór 13 mm, „Barrel length 10mm” | S4 |
| Otwory LED | ø13 mm, „TYP. T-NUT HOLE TO LED HOLE SPACING 100 mm” (LED pod T-nutem). W v2 szablonu LED rzędu 1 jest 80 mm pod T-nutem, 20 mm nad krawędzią | S3 v1/v2 |
| LED a chwyt | „the LED for hold B3 will be installed below the B3 t-nut” | S4 |
| T-nuty kickera | 2 rzędy po 5 szt.: x = 400, 800, 1200, 1600, 2000 mm (ostatni odcinek do prawej krawędzi: 440 mm). Rzędy 100 mm i 100 + 200 = 300 mm nad dolną krawędzią kickera | S3 s.1 |

**Wzór (siatka → płaszczyzna ściany, mm).** Początek układu to lewy dolny róg panelu LOWER (= górna krawędź kickera). Oś x w prawo, oś y w górę wzdłuż płyty, widok od frontu. Indeks kolumny c = 0..10 (A..K, czyli nasze `x`), rząd r = 1..18 (nasze `y` + 1).
- `x_mm = 200 + 200·c`
- `y_mm = 1220·floor((r−1)/6) + 100 + 200·((r−1) mod 6)`

| r | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y_mm | 100 | 300 | 500 | 700 | 900 | 1100 | 1320 | 1520 | 1720 | 1920 | 2120 | 2320 | 2540 | 2740 | 2940 | 3140 | 3340 | 3540 |

| kol. | A | B | C | D | E | F | G | H | I | J | K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| x_mm | 200 | 400 | 600 | 800 | 1000 | 1200 | 1400 | 1600 | 1800 | 2000 | 2200 |

- **Przejście do 3D (wyprowadzone, α = kąt od pionu, grubość sklejki pominięta):** X = x, wysokość Z = 370 + y·cos α, wysunięcie od lica kickera D = y·sin α. Przykład dla α = 40°: A18 (200, 3540) daje Z ≈ 3081.8 mm i D ≈ 2275.5 mm.
- **Kontrola spójności (wyprowadzone):** dla L = 3660 mm: 370 + 3660·cos 40° = 3173.7 i 3660·sin 40° = 2352.6, zgodnie z 3174 / 2353 [S5 v2.3]. Dla 25°: 3687.1 / 1546.8, zgodnie z 3688 / 1547 [S5 v2.3]. Starsze 3.15 m [S6] odpowiada L ≈ 3630 mm (3150.7 mm).
- **Grafika planszy nie jest metryczna.** Render [S1 s.1] i grafika aplikacji mają równy krok 50 px dla wszystkich 18 rzędów (`grid-template-rows: repeat(18, 50px)` w `layout.css` [S9]; `STANDARD_MOONBOARD_GEOMETRY`: marginesy 10%/5%/6%/4% obrazu 650×1000 [S14]), więc przerw 220 mm na grafice nie widać. Do homografii trzeba używać współrzędnych z S3.
- **Punkty kalibracyjne na wideo:** LED-y świecą 100 mm pod T-nutami chwytów problemu [S3, S4]. Według S16 (s.6, inny typ ściany) homografia z 4 narożników daje średni błąd 1.51 px, a z 350 otworów na śruby 1.20 px.
- **Rząd 1 jest pusty w setupie 2016.** Najniższe chwyty to G2 (#81) i J2 (#58) [S1].

## 3. Układ chwytów 2016

**Liczba chwytów**

| Źródło | Wartość |
|---|---|
| S1 s.2 | 140 = 40 (Original School Holds #1–40) + 50 (Hold Set A #50–99) + 50 (Hold Set B #100–149). Brak numerów 41–49 |
| S7 | OS: „40 bolt-on polyurethane hand holds”, „10 bolt-on polyurethane foot holds”. Set A i Set B: „A set of 50 hand holds.” |
| S10 `scraping/scrape_hold_positions.ipynb` @ eaf340f | „There are a total of 140 holds on MoonBoard 2016 configuration.” Notebook scrapował stronę hold setups na moonboard.com (z logowaniem): numer, orientację, pozycję i obraz |
| S12 s.1 | „the board’s 139 holds”. Rozbieżność z 140 niewyjaśniona (UNVERIFIED) |
| S13 s.3, Tab. I | 2016: „Holds” 142, routes 28568, benchmarks 545. Rozbieżność niewyjaśniona (UNVERIFIED) |
| S17, skan statyczny | 30 642 problemy, **141 różnych pozycji** = 140 pozycji z S1 + A6. A6 występuje raz, w problemie https://moonboard.com/Problems/View/304387/blade-runner, który ma 3 chwyty startowe. GradeNet odrzuca takie problemy (`assert(n_start <= 2)`, `preprocessing_helper.py` l.148). Czy to ten sam problem co „1 problem has mislabeled start holds” [S11 s.3]: UNVERIFIED. Skrypty: `docs/notatki/skrypty/mapa-boardu/static_pickle_positions.py`, `static_find_pos.py` |

**Mapa: numer chwytu i orientacja w każdym polu [S1 s.2]** (· = puste pole). OS = 1–40, A = 50–99, B = 100–149.

| row | A | B | C | D | E | F | G | H | I | J | K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 18 | 139 N | 99 SE | 39 N | 136 N | 91 N | · | 82 W | 28 N | 132 NE | · | 87 W |
| 17 | · | · | · | 51 N | · | · | 115 N | · | · | · | · |
| 16 | 5 NW | 71 NW | 143 N | 14 N | 106 NW | 96 S | 16 N | 100 N | 69 NE | 117 E | 104 N |
| 15 | 98 N | 101 N | 31 NW | 126 NW | 66 NW | 18 N | 112 NW | 20 NE | 108 NW | · | · |
| 14 | 123 NW | · | 50 N | 93 N | 127 E | 62 NW | 137 E | 34 W | 124 NW | 2 NW | 144 NE |
| 13 | 26 N | 77 NW | 138 NW | 24 N | 59 N | 105 NW | 90 N | 149 SW | 63 E | 103 N | 37 N |
| 12 | 68 E | 142 SE | 21 N | 75 N | 110 NE | 54 E | 55 NE | 114 NW | 36 SW | 102 NE | 11 N |
| 11 | 12 SE | 56 NW | 94 W | 119 SW | 72 N | 118 NE | 27 E | 73 W | 70 N | 25 N | 84 NW |
| 10 | 9 SW | 148 SE | 79 NE | 33 NW | 64 NW | 65 NE | 145 NE | 140 NE | 120 N | 57 NE | 15 S |
| 9 | 133 NW | 78 NE | 8 W | 52 NE | 116 NE | 40 N | 128 NE | 32 E | 109 SE | 61 SE | 121 N |
| 8 | · | 67 N | 135 NW | 4 N | 122 N | 17 N | 88 N | 131 NE | 10 N | 76 N | 30 N |
| 7 | · | 13 S | 38 N | 146 S | 74 S | 53 NW | 19 SW | 1 SE | 107 NE | 113 N | 3 N |
| 6 | · | 147 NW | 95 S | 22 N | 129 NW | 6 E | 134 SW | · | 60 NE | 92 S | 7 N |
| 5 | 85 N | · | 125 N | 97 NW | · | 89 N | · | 111 NW | 35 N | 130 NW | 86 N |
| 4 | · | 29 SW | · | · | · | · | 141 N | · | 83 NE | · | · |
| 3 | · | 80 SW | · | 23 S | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | 81 N | · | · | 58 SE | · |
| 1 | · | · | · | · | · | · | · | · | · | · | · |

- **Rozkład orientacji:** N 52, NW 28, NE 21, E 9, SE 8, SW 8, S 8, W 6 [S1; `docs/notatki/skrypty/mapa-boardu/compare_layout.py`].
- **Orientacja według Moon:** „Each hold can be fixed in 8 different compass directions: N, NE, E, SE, S, SW, W, NW. Each hold has an arrow indicator which must be pointing in the direction indicated.” [S4]. Każdy chwyt ma „number and orientation marks” [S7].
- **Kąt obrotu:** `hold.css` [S9/S10] definiuje `rot_N` 0°, `rot_NE` 45°, …, `rot_NW` 315° (CSS `rotate`, zgodnie z ruchem wskazówek zegara, widok od frontu). Sprawdziłem to wizualnie: obrazy h87 (W), h99 (SE), h132 (NE) i h2 (NW) obrócone w tej konwencji pokrywają się z renderem S1 s.1, a nieobrócone nie (`board-map-work/orient-check/sheet.png`, `sheet_unrot.png`, skrypt `docs/notatki/skrypty/mapa-boardu/orient_check.py`). Wniosek: obrazy `h{n}.png` przedstawiają chwyt w orientacji N, a N to kierunek „w górę planszy” w renderze. Związek strzałki na fizycznym chwycie z tym obrazem: UNVERIFIED.
- **Kolory:** Set A: „50 white holds”, Set B: „50 black holds” [S7]. Strona OS nie podaje koloru. Na renderze S1 s.1 i w `h1.png`/`h6.png` chwyty OS są żółte (UNVERIFIED w tekście).
- **Chwyty na kickerze:** OS zawiera „the required 10 standard MoonBoard Footholds” [S7], a kicker ma 10 T-nutów [S3]. Według FAQ: „All kick-board footholds are placed slopey side facing up.” oraz „All kickboard footholds are allowed (unless specified).” [S2]. Lista S1 nie zawiera ich pozycji. Założenie, że stopnie siedzą na 10 T-nutach kickera: UNVERIFIED.
- **Ten sam zestaw chwytów w innym setupie leży gdzie indziej:** „the 2016 setup features Original, School Set A and School Set B holds. The 2019 setup features those same holds (in a different location)” [S2].

**Kontrola krzyżowa pozycji i przynależności do zestawu (skrypty w `docs/notatki/skrypty/mapa-boardu/`)**

| Kopia | Wynik względem S1 |
|---|---|
| `hold_positions_2016.csv` [S9], identyczny w [S10] | 140/140 rekordów, 0 różnic (nr, pole, orientacja) |
| `MOONBOARD_CELL_SETS[2]` [S14], z próbkowania alfy grafik zestawów | 140 komórek (50/50/40), 0 niezgodności zestawu |
| `board_images/moonboard_2016.json` [S15] | 140 komórek `occupied`, te same pozycje |
| GradeNet LH/RH CSV [S10] | 140 pozycji, te same |
| GradeNet `HoldFeature2016.xlsx` [S10] | 141 pozycji: dodatkowe F18 (kod `125210`), którego nie ma w setupie 2016 |

**Pliki maszynowe w `board-map-sources/`**

| Plik | Struktura |
|---|---|
| `andrew-houghton-ae14958/website-moon__moon__layouts__hold_positions_2016.csv` | 140 wierszy bez nagłówka: `hold_no,grid,orientation` (np. `1,H7,SE`) |
| `…/website-moon__moon__layouts__holds_2016.js` | `var holds_2016 = [...]`: 198 elementów (rzędy 18→1, kolumny A→K). Każdy to `null` albo `["h139.png","A18","rot_N"]`. Generowany przez `divs.py` z CSV |
| `…/hold_positions_2017.csv`, `holds_2017.js` | Masters 2017: numery 1–201 i w01–w32. Nie dotyczy setupu 2016 |
| `…/website-moon__moon__css__layout.css` (+ `moonboardrnn-f25af6d/website__moon__css__hold.css`) | Render 650×1000 px: `padding-top: 61px`, `margin-left: 68px`, komórki 50 px, klasy `rot_*` |
| `moonboardrnn-f25af6d/` | Kopia strony z S9 (te same CSV i JS). `climbs/2016.js` to 65 problemów wygenerowanych przez DeepRouteSet, nie layout |
| `moonboardrnn-ffe6b2e/raw_data__HoldFeature2016.csv` | Pierwsza wersja tabeli cech: `X_coord`(A–K), `Y_coord`(1–18), `Left,LeftUpper,Up,RightUpper,Right,Down`, 141 wierszy |
| `derived/gradenet_HoldFeature2016_xlsx_as_csv.csv` | xlsx przepisany do CSV: `X_coord`(0–10), `Y_coord`(0–17), `Difficulties` (6 cyfr), 141 wierszy |
| `derived/moonboard2016_holds_sourced.csv` | 140 wierszy, kolumny: `hold_no, hold_set, grid, col, row, x_idx, y_idx, boardsesh_hold_id, orientation, rot_cw_deg, panel, x_mm, y_mm, gn_dir6, gn_left…gn_down, gn_lh, gn_rh, img_moonboardrnn`. Wyprowadzone z S1, S3 i S10 skryptem `docs/notatki/skrypty/mapa-boardu/build_derived_csv.py` |
| `boardsesh-76b6282/…moonboard-config.ts` | `MOONBOARD_LAYOUTS` (MoonBoard 2016 = id 2), `MOONBOARD_SETS` (2: Hold Set A, 3: Hold Set B, 4: Original School Holds), `holdId = (row−1)·11 + colIndex + 1`, grafika 650×1000 |
| `…/generated__moonboard-cell-sets.ts` | `MOONBOARD_CELL_SETS[layoutId][holdId] = setId` |
| `…/board-art-geometry…/moonboard/2-1.cjs` | Obrysy 2D chwytów z grafiki aplikacji, w jednostkach promienia komórki („140/198 traced”) |
| `cruxcoach-agent-41cef57/…hold_types__moonboard.json` | Format `cruxcoach-hold-types-v1`, 1022 rekordy (7 layoutów, layout 2 = 140). Pola: `placement, layoutId, setId, type, second, size, direction, footOnly, confidence{type,direction,size}, source, footprintCm, review` |
| `cruxcoach-agent-41cef57/…board_images__moonboard_2016.json` | 198 komórek: `holdId`, znormalizowane `x`,`y` w obrazie aplikacji, `occupied` |

- **Obrazy pojedynczych chwytów [S10]:** `website/moon/img/holds/h{n}.png`, czyli h1–h40 i h50–h201 (192 pliki) plus hw01–hw32 (drewniane, 2017). Każdy ma 90×90 px, widok z góry, orientację N. Numer w nazwie pliku to numer chwytu (`assert(h.replace('h', '') == h_number)` w notebooku scrapującym). Ich pochodzenie z moonboard.com wynika z tego notebooka; prawa autorskie należą prawdopodobnie do Moon (UNVERIFIED). Nadają się do identyfikacji chwytów, nie do oceny głębokości chwytu.
- **Konwencje współrzędnych:**

| Konwencja | Zakres |
|---|---|
| nasze dane (moonGen, GradeNet) | `x` 0..10 = A..K, `y` 0..17 = rzędy 1..18 |
| boardsesh / CruxCoach | `holdId`/`placement` = (row−1)·11 + col + 1, czyli 1..198 [S14] |
| notebook scrapujący [S10] | `coord_position = [18 − row, col]` (konwencja numpy) |

## 4. Typ chwytu i kierunek: co jest publicznie dostępne

| Źródło | Co daje | Per chwyt? | Status |
|---|---|---|---|
| Moon [S7] | Tylko opis zestawu. OS: „these unforgiving crimps and pinches”. A/B: „different shapes and sizes” | nie | oficjalne |
| Opis Set B „finger pockets, pinches, and crimps” | pojawił się tylko w wynikach wyszukiwarki; strona UK go nie zawiera, strona US zwróciła HTTP 429 | nie | UNVERIFIED |
| GradeNet [S10, S11] | 6 ocen kierunkowych i ocena LH/RH, 0–9 | tak (140) | ocena ekspercka, ręczna (§4.1) |
| CruxCoach [S15] | `type` (jug/edge/sloper/pinch/pocket/volume/foot chip), `direction` (8 kroków lub `all_round`), `footprintCm` | tak (140 dla layoutu 2) | maszynowe. Issue #63: „Each hold is cut out of the board images and a vision model labels it in batches.” PR #69: „No label is checked against a reference set yet” |
| PointGrade [S12 s.3] | Siatki 3D wszystkich chwytów 2016 (Creality Raptor Pro, 100k–300k ścianek, decymacja do 10 000 trójkątów, „manually oriented to match the hold’s orientation in the official MoonBoard layout”) | tak | **nieopublikowane**: strona arXiv nie ma Comments ani linków do kodu i danych, PDF też nie (sprawdzone 2026-11-11), wyszukiwanie repozytorium bez wyniku |
| Board-to-Board [S13] | Obrazy chwytów, pozycje i orientacje zebrane z moonboard.com do generowania obrazów problemów | — | brak typów |
| Modele 3D (Thingiverse, Printables, Sketchfab) | Nie znaleziono skanów chwytów setupu 2016 | — | wynik wyszukiwania |

- **Statystyki CruxCoach dla layoutu 2** (`docs/notatki/skrypty/mapa-boardu/cruxcoach_analyze.py`): typy edge 103, pocket 16, pinch 15, sloper 5, jug 1. Kierunki: up 72, up-left 33, up-right 16, right 12, all_round 3, left 3, down 1. `confidence.type` 0.3–0.7 (średnio 0.472), `confidence.direction` 0.25–0.65 (średnio 0.408). Flagi review: „direction uncertain” 53, „type uncertain” 14. Konwencja kierunku (README): „the direction the usable side faces”.

### 4.1 Dekodowanie cech eksperckich GradeNet
- **`HoldFeature2016.xlsx`:** arkusz `HoldFeature2016`, zakres `A1:C142`, kolumny `X_coord`, `Y_coord`, `Difficulties`. Kody zaczynające się od 0 są zapisane jako shared strings (85 komórek), pozostałe jako liczby (56). Plik czytałem przez `zipfile`, `sheet1.xml` i `sharedStrings.xml` (skrypt `docs/notatki/skrypty/mapa-boardu/read_xlsx.py`).
- **Znaczenie cyfr.** Pierwsza wersja tabeli (`raw_data/HoldFeature2016.csv` @ `ffe6b2e32285`, 2020-04-26, commit „add folders and hold features”) ma nagłówek `X_coord,Y_coord,Left,LeftUpper,Up,RightUpper,Right,Down`. Wszystkie wspólne pozycje mają kody identyczne z xlsx (0 różnic). Wyjątek: wczesny plik ma literówkę C3 zamiast D3 (kod `001000`). Oba pliki zawierają F18. Przykład: `A,18,0,3,4,7,3,0` odpowiada `0,17,034730`.
- **Opis w notebooku BetaMove** (`moonboardSequenceSimulator.ipynb` @ `7c476e9abfc4`): „Table for each hold's directional dificulty” oraz „The holds used the format [(six hand feature) X, Y, isStart, isFinish]”.
- **Formuła z notebooka** (w finalnym `preprocessing_helper.py` l.394 i l.397 zakomentowana jako „Duh's evaluation”):
  - LH: `max((hold[0] + 2*hold[1] + hold[2] + hold[5])**1.2, (hold[2]/2 + hold[3] + hold[4]))`
  - RH: `max((hold[2] + 2*hold[3] + hold[4] + hold[5])**1.2, (hold[0] + hold[1] + hold[2]/2))`
  - Wartość działa jako „success rate”: wyniki są mnożone, a beam search (`heapq.nlargest`) wybiera największy. **Wyższa wartość = chwyt łatwiejszy w użyciu**, mimo nazwy „difficulty”.
- **Gdzie cechy są używane:** `Step1_data_preprocessing_v2.ipynb` wczytuje xlsx do `feature_dict`. `classify_and_reorganize_data` wpisuje je w wiersze 0–5 wektora chwytu („6 hold features, x, y, is_start, is_end”, `preprocessing_helper.py` l.117 i l.175).
- **Pliki LH/RH** (`b9ecf81c3a8f`, 2020-05-16, commit „add left and right hand features”): jedna cyfra 0–9 na chwyt i rękę, 140 pozycji. Używa ich finalny BetaMove (`return LeftHandfeature_dict[...] #Chiang's evaluation`, l.392). W 22-wymiarowym wektorze ruchu trafiają na indeksy 3, 6 i 11 (`TargetHoldScore`, `RemainingHoldScore`, `MovingHoldScore`, l.728–733), co odpowiada „f2, f3, f4” w S11 s.5. README S10: „hold difficulty scores evaluated by climbing experts”. Podziękowania w S11 s.4: „Zhi-Xuan Jian for evaluating the difficulties to grab holds”.
- **Semantyka kierunków (wniosek, UNVERIFIED).** Najprawdopodobniej kierunek oznacza stronę, w którą zwrócona jest użyteczna powierzchnia chwytu, czyli tę samą konwencję co w S15. Przemawia za tym formuła:
  - Left i LeftUpper liczą się dla lewej ręki (tułów na prawo i niżej); Right i RightUpper dla prawej.
  - Down (podchwyt) i Up liczą się dla obu rąk.
  - Drugi człon `max()` to użycie przeciwną ręką (gaston), bez wykładnika 1.2.
  - Źródło nie definiuje tego wprost.
- **Statystyki na 140 pozycjach** (`docs/notatki/skrypty/mapa-boardu/compare_features.py`, `orientation_vs_gradenet.py`, wynik `board-map-work/gradenet_features_joined.csv`):

| cyfra | min–max | średnia | zer |
|---|---|---|---|
| Left | 0–6 | 0.71 | 83 |
| LeftUpper | 0–8 | 2.28 | 32 |
| Up | 0–9 | 2.95 | 6 |
| RightUpper | 0–9 | 2.19 | 31 |
| Right | 0–6 | 0.64 | 87 |
| Down | 0–3 | 0.24 | 119 |

  - Kierunek dominujący (argmax): Up 60, LeftUpper 32, RightUpper 26, remis 16, Down 3, Right 2, Left 1.
  - LH i RH: zakres 0–9. LH = RH w 77 chwytach, LH > RH w 36, RH > LH w 27.
  - corr((Left + LeftUpper) − (Right + RightUpper), LH − RH) = 0.578.
  - corr(LeftUpper, LH) = 0.36 i corr(LeftUpper, RH) = 0.03; corr(RightUpper, RH) = 0.47 i corr(RightUpper, LH) = 0.15.
  - Orientacja a asymetria: NW (n = 28): średnio LH − RH = +1.54, (L+LU) − (R+RU) = +4.18. NE (n = 21): −0.76 i −4.29. N (n = 52): +0.04 i −0.23. E/SE/SW/W (n = 6–9) bez spójnego znaku.
  - Średnie LH/RH według zestawu: OS 3.00/2.83, A 5.08/4.96, B 4.74/4.32.

## 5. Ręczna anotacja i atrybuty wyprowadzalne automatycznie

**Co można wyprowadzić już teraz, bez anotacji:**
- Pozycja w mm (§2), zestaw i kolor (kolor OS: UNVERIFIED), kąt obrotu `rot_cw_deg`, `boardsesh_hold_id`.
- Kierunkowa użyteczność w układzie planszy: 6 cyfr GradeNet. Kierunek dominujący = argmax.
- Proxy kierunku chwytu bocznego (side-pull): znak LH − RH oraz znak (L+LU) − (R+RU). Dodatkowo orientacja NW/NE jako słabszy sygnał (statystyki w §4.1).
- Proxy „jakości” chwytu: LH, RH, max z 6 cyfr. OS ma średnio niższe wartości niż A i B.
- Statystyki użycia chwytu (start/środek/top, zależność od stopnia trudności) z S17 (nie liczone tutaj).
- Przybliżony obrys chwytu (UNVERIFIED). Obrazy `h{n}.png` są wstawiane bez skalowania w siatkę 50 px [S9]. Jeśli render jest w skali, 1 px ≈ 4 mm (200 mm / 50 px). Wtedy bbox(alfa > 80) daje: h1 13×19 px ≈ 52×76 mm, h50 21×20 px ≈ 84×80 mm, h139 42×33 px ≈ 168×132 mm. CruxCoach podaje inne wartości: #1 9.1×6.2 cm, #50 10.2×8.2 cm, #139 15.6×10.5 cm.

**Czego źródła nie dają (do anotacji):** typ chwytu, kierunek użytecznej powierzchni zweryfikowany względem strzałki i obrazu, głębokość, liczba palców w dziurce.

**Proponowana procedura** (organizacja i czasy to propozycja; czasy są szacunkiem własnym, UNVERIFIED):
1. **Kto:** dwie osoby z zespołu wspinające się (najlepiej znające MoonBoard) oraz trzecia osoba rozstrzygająca spory.
2. **Materiał:**
   - `h{n}.png` do identyfikacji (orientacja N);
   - render S1 s.1, żeby widzieć chwyty w kontekście;
   - jeśli jest dostęp do fizycznej ściany 2016: dla każdego chwytu 2 zdjęcia (na wprost i z dołu pod ok. 45°). Skalę daje siatka 200 mm.
   - Etykiety CruxCoach wolno pokazać dopiero po rundzie ślepej.
3. **Etykiety:** wszystkie kierunki zapisywane w układzie planszy (N = w górę, 8 kroków), z przeliczeniem na układ chwytu przez `rot_cw_deg`.

| pole | wartości |
|---|---|
| `grip_type` | `crimp_edge`, `sloper`, `pinch`, `pocket`, `jug` |
| `second_type` | opcjonalne, te same wartości |
| `usable_dir` | N, NE, E, SE, S, SW, W, NW, `all` |
| `size` | S, M, L |
| `pocket_fingers` | 1–4 |
| `confidence` | 1–3 |

   - Podchwyt i chwyt boczny wynikają z `usable_dir` (S = podchwyt, E/W = boczny). Gaston to sposób użycia ręką, nie cecha chwytu.
4. **Przebieg:**
   1. Kalibracja na 10 chwytach według pisemnej instrukcji z przykładami (ok. 30 min).
   2. Dwie niezależne ślepe anotacje wszystkich 140 chwytów (z obrazów ok. 1 h na osobę, ze zdjęciami ściany ok. 2–3 h).
   3. Policzenie kappa Cohena dla każdego pola.
   4. Rozstrzygnięcie sporów (ok. 1 h).
   5. Kontrola zgodności `usable_dir` z argmax GradeNet i znakiem LH − RH; niezgodne chwyty idą do ponownego przeglądu.
   6. Zapis z `prov: "manual"`, ID anotatora i datą.
5. **Łącznie:** ok. 4–6 osobogodzin z samych obrazów, ok. 8–10 osobogodzin ze zdjęciami ściany (UNVERIFIED).

## 6. Proponowana struktura `board/moonboard2016.json`

**Zasady:**
- Każdy atrybut to obiekt `{"v": …, "prov": …, "src": [...]}`.
- `prov` przyjmuje wartości: `source` (wprost ze źródła), `derived` (deterministyczny wzór na wartościach `source`), `manual` (anotacja zespołu), `machine` (etykieta modelu, np. CruxCoach).
- Jednostki: mm i stopnie. `null` = brak danych.

| Pole | Typ | Jednostka | prov | Uwagi |
|---|---|---|---|---|
| `board.id`, `board.name` | string | — | — | |
| `board.sources` | map ID → URL | — | — | ID jak w §1 |
| `geometry.frame` | string | — | — | opis układu z §2 |
| `geometry.wall_angle_deg` | number + `allowed` [number] | ° | source | 40; dozwolone 25 i 40 [S2] |
| `geometry.panel_width_mm`, `panel_height_mm`, `n_main_panels`, `kicker_height_mm` | number | mm | source | |
| `geometry.grid.col_x_mm` [11], `row_y_mm` [18] | number[] | mm | source | wzór z §2 |
| `geometry.led_offset_y_mm` | number | mm | source | −100; dla rzędu 1: −80 (S3 v2) |
| `geometry.kicker_tnuts_mm` | [[x, h]] | mm | source | h liczone od dołu kickera |
| `holds[].hold_no` | int | — | source | S1 |
| `holds[].set` | enum `OS`/`A`/`B` | — | source | |
| `holds[].colour` | string | — | source / UNVERIFIED | |
| `holds[].grid` | string, np. "H7" | — | source | |
| `holds[].x_idx`, `y_idx` | int | — | derived | konwencja naszych danych |
| `holds[].boardsesh_id` | int | — | derived | S14 |
| `holds[].orientation` | enum 8 | — | source | |
| `holds[].rot_cw_deg` | int | ° | derived | S9 |
| `holds[].xy_mm` | [x, y] | mm | derived | S3 |
| `holds[].gradenet.dir6` | obiekt 6 × int 0–9 | — | source | S10 |
| `holds[].gradenet.lh`, `.rh` | int 0–9 | — | source | S10 |
| `holds[].grip_type`, `usable_dir`, `size`, `footprint_mm` | enum / [w, h] | — / mm | manual | |
| `holds[].machine.cruxcoach` | obiekt | — | machine | tylko jako podpowiedź, licencja CC BY 4.0 z atrybucją (S15) |

Przykład (wyłącznie wartości ze źródeł albo wyprowadzone wzorem; pola `manual` puste):

```json
{
  "board": {
    "id": "moonboard2016",
    "name": "MoonBoard 2016 setup (Original School Holds + Hold Set A + Hold Set B)",
    "units": {"length": "mm", "angle": "deg"},
    "sources": {
      "S1": "https://www.holdsmarket.com/moonboard-holdsetups_2016.pdf",
      "S2": "https://moonclimbing.com/using-your-moonboard",
      "S3": "https://moonclimbing.com/media/moonboard-pdf/Standard_Moonboard_Template_Guide_METRIC-v2.pdf",
      "S4": "https://moonclimbing.com/build-your-moonboard",
      "S7": "https://moonclimbing.com/school-holds-set-a.html",
      "S9": "https://github.com/andrew-houghton/moon-board-climbing/tree/ae149586099f4e0a0ee3664404f6493f19f6ad61",
      "S10": "https://github.com/jrchang612/MoonBoardRNN/tree/f25af6dd163c247e8bc150e612ac232618502031",
      "S14": "https://github.com/boardsesh/boardsesh/tree/76b62823ff62de80d7a35b1020b870e134af0d8d",
      "S15": "https://github.com/cruxcoach-agent/CruxCoach/tree/41cef57ef03c5a1826683bacb1ce64d9d4cfd4cd"
    }
  },
  "geometry": {
    "frame": "origin = bottom-left corner of LOWER main panel (top edge of kicker); x right, y up along the slope; front view",
    "wall_angle_deg": {"v": 40, "allowed": [25, 40], "prov": "source", "src": ["S2", "S4"]},
    "panel_width_mm": {"v": 2440, "prov": "source", "src": ["S3"]},
    "panel_height_mm": {"v": 1220, "prov": "source", "src": ["S3"]},
    "n_main_panels": {"v": 3, "prov": "source", "src": ["S3"]},
    "kicker_height_mm": {"v": 370, "prov": "source", "src": ["S3", "S4"]},
    "grid": {
      "col_x_mm": {"v": [200, 400, 600, 800, 1000, 1200, 1400, 1600, 1800, 2000, 2200], "prov": "source", "src": ["S3"]},
      "row_y_mm": {"v": [100, 300, 500, 700, 900, 1100, 1320, 1520, 1720, 1920, 2120, 2320, 2540, 2740, 2940, 3140, 3340, 3540], "prov": "source", "src": ["S3", "S4"]}
    },
    "led_offset_y_mm": {"v": -100, "row1_v": -80, "prov": "source", "src": ["S3"]},
    "kicker_tnuts_mm": {"v": [[400, 100], [800, 100], [1200, 100], [1600, 100], [2000, 100], [400, 300], [800, 300], [1200, 300], [1600, 300], [2000, 300]], "prov": "source", "src": ["S3"]}
  },
  "holds": [
    {
      "hold_no": {"v": 1, "prov": "source", "src": ["S1"]},
      "set": {"v": "OS", "prov": "source", "src": ["S1"]},
      "colour": {"v": null, "prov": "source", "src": ["S7"], "note": "yellow on render S1 p.1 - UNVERIFIED in text"},
      "grid": {"v": "H7", "prov": "source", "src": ["S1"]},
      "x_idx": {"v": 7, "prov": "derived"}, "y_idx": {"v": 6, "prov": "derived"},
      "boardsesh_id": {"v": 74, "prov": "derived", "src": ["S14"]},
      "orientation": {"v": "SE", "prov": "source", "src": ["S1"]},
      "rot_cw_deg": {"v": 135, "prov": "derived", "src": ["S9"]},
      "xy_mm": {"v": [1600, 1320], "prov": "derived", "src": ["S3"]},
      "gradenet": {"dir6": {"Left": 1, "LeftUpper": 0, "Up": 0, "RightUpper": 0, "Right": 0, "Down": 1}, "lh": 1, "rh": 1, "prov": "source", "src": ["S10"]},
      "grip_type": {"v": null, "prov": "manual"}, "usable_dir": {"v": null, "prov": "manual"}, "footprint_mm": {"v": null, "prov": "manual"},
      "machine": {"cruxcoach": {"type": "edge", "direction": "up-right", "conf_type": 0.45, "conf_direction": 0.35, "footprint_cm": [9.1, 6.2], "prov": "machine", "src": ["S15"]}}
    },
    {
      "hold_no": {"v": 50, "prov": "source", "src": ["S1"]},
      "set": {"v": "A", "prov": "source", "src": ["S1"]},
      "colour": {"v": "white", "prov": "source", "src": ["S7"]},
      "grid": {"v": "C14", "prov": "source", "src": ["S1"]},
      "x_idx": {"v": 2, "prov": "derived"}, "y_idx": {"v": 13, "prov": "derived"},
      "boardsesh_id": {"v": 146, "prov": "derived", "src": ["S14"]},
      "orientation": {"v": "N", "prov": "source", "src": ["S1"]},
      "rot_cw_deg": {"v": 0, "prov": "derived", "src": ["S9"]},
      "xy_mm": {"v": [600, 2740], "prov": "derived", "src": ["S3"]},
      "gradenet": {"dir6": {"Left": 1, "LeftUpper": 1, "Up": 4, "RightUpper": 2, "Right": 1, "Down": 0}, "lh": 3, "rh": 3, "prov": "source", "src": ["S10"]},
      "grip_type": {"v": null, "prov": "manual"}, "usable_dir": {"v": null, "prov": "manual"}, "footprint_mm": {"v": null, "prov": "manual"}
    },
    {
      "hold_no": {"v": 139, "prov": "source", "src": ["S1"]},
      "set": {"v": "B", "prov": "source", "src": ["S1"]},
      "colour": {"v": "black", "prov": "source", "src": ["S7"]},
      "grid": {"v": "A18", "prov": "source", "src": ["S1"]},
      "x_idx": {"v": 0, "prov": "derived"}, "y_idx": {"v": 17, "prov": "derived"},
      "boardsesh_id": {"v": 188, "prov": "derived", "src": ["S14"]},
      "orientation": {"v": "N", "prov": "source", "src": ["S1"]},
      "rot_cw_deg": {"v": 0, "prov": "derived", "src": ["S9"]},
      "xy_mm": {"v": [200, 3540], "prov": "derived", "src": ["S3"]},
      "gradenet": {"dir6": {"Left": 0, "LeftUpper": 3, "Up": 4, "RightUpper": 7, "Right": 3, "Down": 0}, "lh": 5, "rh": 5, "prov": "source", "src": ["S10"]},
      "grip_type": {"v": null, "prov": "manual"}, "usable_dir": {"v": null, "prov": "manual"}, "footprint_mm": {"v": null, "prov": "manual"}
    }
  ]
}
```

- **Rozbieżność do rozstrzygnięcia przy anotacji:** dla #1 GradeNet daje Left = 1 i Down = 1, a CruxCoach `direction` = `up-right`.

## 7. UNVERIFIED i otwarte punkty
- Kąt w naszych danych: scrape S17 (2019/2020) nie ma pola kąta. Przyjęte 40° jest założeniem zadania, skoro setup 2016 jest dziś dostępny też na 25° [S2].
- Czy panele DIY kit („six square panels”) mają otwory dokładnie według S3. Szablon S3 dotyczy self-buildu; S4 wymaga zgodności siatki.
- Liczba 139 w S12 i 142 w S13 wobec 140 w S1.
- Kolor OS (żółty) potwierdzony tylko obrazami.
- Pozycje 10 stopni na kickerze w setupie 2016.
- Związek strzałki na chwycie z obrazem `h{n}.png` i z użyteczną stroną chwytu.
- Semantyka 6 cyfr GradeNet: znane są tylko nazwy kolumn i formuła, interpretacja w §4.1 jest wnioskiem.
- Skala obrazów `h{n}.png` (4 mm/px) i obrysy chwytów.
- Opis Set B „finger pockets, pinches, and crimps” (tylko snippet wyszukiwarki).
- Wysokość chwytów nad płaszczyzną (paralaksa przy homografii): brak danych.
