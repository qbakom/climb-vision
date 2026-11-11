# Mapa boardu MoonBoard 2016 (produkt M)

`board/moonboard2016.json` to jeden plik opisujący układ **MoonBoard 2016**: Original School Holds #1–40,
Hold Set A #50–99 i Hold Set B #100–149, razem 140 chwytów. Korzystają z niego oceniarka (cechy chwytów)
i część wideo (dopasowanie pozycji dłoni do chwytu po homografii).
Wersja mapy: `map_version` = 1.0.0. Plik generuje `uv run python -m climbvision.board_build` z plików w `board/sources/`.
Liczby w tym README policzono z samego JSON-a.

## Układ współrzędnych i geometria

* **Identyfikator chwytu** = pozycja na siatce MoonBoard: kolumna A–K i rząd 1–18, np. `F5`. Tego samego
  identyfikatora używają aplikacja MoonBoard, nasze dane tras i `Route` w `predict()`.
* **Współrzędne w cm** (`wall_cm`) leżą na płaszczyźnie ściany według oficjalnego szablonu Moon [S3].
  Początek układu to lewy dolny róg najniższego panelu głównego, czyli górna krawędź kickboardu. Oś x biegnie w prawo
  (A→K), oś y w górę wzdłuż płyty, widok od frontu.
  * kolumny: `x = 20 + 20·c` cm (c = 0 dla A … 10 dla K), A leży 20 cm od lewej krawędzi;
  * rzędy: co 20 cm w obrębie panelu 122 cm. Między rzędami 6–7 i 12–13 jest **22 cm** („legacy setup”, [S3, S4]).
    Pełne listy są w `geometry.col_x_cm` i `geometry.row_y_cm`.
* Kąt 40° [S2, S4]. Moon pozwala dziś zamontować setup 2016 także na 25° [S2]. Dane tras nie mają pola kąta;
  zakładamy 40°, bo to kąt, dla którego te trasy powstawały.
* Szerokość płyty 244 cm, 3 panele po 122 cm, kickboard 37 cm [S3, S4]. Dioda LED problemu świeci 10 cm pod
  śrubą chwytu [S3, S4]. Przydaje się jako punkt kontrolny na wideo.
* Rząd 1 jest w setupie 2016 pusty. Najniższe chwyty to `G2` (#81) i `J2` (#58) [S1].
  `board.xy_cm("A1")` zwraca jednak współrzędne pustej pozycji, potrzebne np. jako narożnik do homografii.

## Pola chwytu i ich pochodzenie

Każdy atrybut ma `prov`: `source` (wprost ze źródła), `derived` (wzór na danych źródłowych), `machine`
(etykieta cudzego modelu, niska pewność) albo `manual` (anotacja zespołu; w wersji 1.0.0 puste).

| pole | znaczenie | prov / źródło |
|---|---|---|
| `id`, `grid.col`, `grid.col_index`, `grid.row` | pozycja na siatce | source [S1] |
| `grid.boardsesh_hold_id` | `(row−1)·11 + col + 1`, numeracja Boardsesh/CruxCoach | derived [S14] |
| `wall_cm.x`, `wall_cm.y` | środek śruby chwytu w cm | derived [S3] |
| `hold_set` | zestaw (`OS`/`A`/`B`) i numer chwytu z karty ustawienia: 40 / 50 / 50 | source [S1]; kopia maszynowa [S9] zgodna 140/140 |
| `orientation` | kierunek strzałki na chwycie po montażu (N, NE, …, NW) i `rot_cw_deg`. Rozkład: N 52, NW 28, NE 21, E 9, SE 8, SW 8, S 8, W 6 | source [S1, S9] |
| `gradenet` | oceny ekspertów GradeNet. 6 ocen kierunkowych `left, leftupper, up, rightupper, right, down` i ocena dla lewej/prawej ręki `lh, rh`, skala 0–9, **wyżej = łatwiej** | source [S10] |
| `hold_type` | typ: edge 103, pocket 16, pinch 15, sloper 5, jug 1 (+ `second`) | **machine** [S15], pewność 0,30–0,70 (średnio 0,47) |
| `usable_side_facing` | strona, w którą zwrócona jest użyteczna powierzchnia, w układzie planszy (`deg`: 0 = w górę, 90 = w prawo, 180 = w dół, 270 = w lewo). Rozkład: up 72, up-left 33, up-right 16, right 12, left 3, down 1, all_round 3 | **machine** [S15], pewność 0,25–0,65 (średnio 0,41) |
| `manual` | miejsce na anotację zespołu (typ, kierunek, anotator) | manual (puste) |

Ważne zastrzeżenia:
* **Typ i kierunek nie mają zweryfikowanego źródła.** Jedyne dostępne etykiety dla każdego chwytu pochodzą od modelu wizyjnego
  CruxCoach. Leżą w niezmergowanym draft PR #69, a autorzy piszą: „No label is checked against a reference set yet” [S15].
  W mapie są, bo pozwalają już teraz zmierzyć hipotezę opiekuna (`results/hypothesis/`). Wynik trzeba traktować
  jako wstępny, dopóki zespół nie zrobi anotacji ręcznej.
* Znaczenie 6 cyfr GradeNet pochodzi z nagłówka pierwszej wersji tabeli (commit `ffe6b2e32285`: `Left, LeftUpper, Up,
  RightUpper, Right, Down`) i ze wzoru BetaMove, w którym wyższa wartość oznacza łatwiejszy chwyt. Sama praca tego nie definiuje.
  Odczytanie cyfr jako „strony, w którą zwrócona jest użyteczna powierzchnia” to wniosek, nie fakt ze źródła.
  Plik GradeNet ma też 141. pozycję `F18`, której nie ma w setupie 2016 [S1]. Mapa ją pomija.
* Związek strzałki (`orientation`) z użyteczną stroną chwytu nie jest udokumentowany.
* 10 stopni na kickboardzie (należą do Original School Holds [S7]) nie ma w mapie, bo karta [S1] nie podaje ich pozycji.

## Jak używać

```python
from climbvision.board import load_board

b = load_board()                      # board/moonboard2016.json
h = b.hold("F5")                      # Hold(id, col, row, x_cm, y_cm, hold_set, hold_number, orientation_deg,
                                      #      hold_type, facing_deg, attrs={gn_left ... gn_rh})
b.xy_cm("F5")                         # (120.0, 90.0)
b.ids, b.index["F5"]                  # stała kolejność chwytów (używana przez modele)
b.nearest_hold(118.0, 95.0, max_dist_cm=10)   # -> ("F5", 5.39); (None, d), gdy najbliższy chwyt jest dalej niż 10 cm
```

* **Oceniarka:** `climbvision.features.hold_attribute_table(board)` buduje macierz 140 × 21 atrybutów: typ, kierunek,
  oceny GradeNet, orientacja, zestaw. Funkcja `direction_pair_features` liczy pary kolejnych chwytów ciągniętych w tę samą
  albo przeciwną stronę. To pomiar hipotezy opiekuna.
* **Wideo:** wyznacz homografię obraz → ściana z ≥ 4 punktów o znanych `xy_cm`, np. narożników `A1`, `K1`, `A18`, `K18`.
  Robi to `climbvision.video.contacts.estimate_homography`. Pozycję dłoni z modelu pozy przelicz na cm i dopasuj
  `nearest_hold`, co robi `detect_contacts`.
* **Zmiana mapy:** edytuj pliki w `board/sources/` (albo pola `manual`) i przebuduj mapę `board_build`. Kolejność chwytów
  (`b.ids`) zapisuje się razem z modelem, a `predict()` odmawia pracy, gdy mapa nie pasuje do modelu.

## Proponowana anotacja ręczna (typ i kierunek)

Etykiety maszynowe trzeba zastąpić ręcznymi. Propozycja (czasy to szacunek, niezweryfikowane):
dwie osoby wspinające się, niezależnie i bez podglądu etykiet CruxCoach, oznaczają wszystkie 140 chwytów.
Etykiety: `grip_type` (crimp_edge / sloper / pinch / pocket / jug), `usable_dir` (8 kierunków albo `all`), `size` (S/M/L), `confidence` (1–3).
Materiał: obrazy chwytów z repozytorium GradeNet, karta [S1] i, jeśli to możliwe, zdjęcia prawdziwej ściany.
Dla każdego pola liczą kappę Cohena, a trzecia osoba rozstrzyga spory. Wynik trafia do pól `manual` i do `board/sources/`.

## Źródła

| ID | źródło |
|---|---|
| S1 | MoonBoard hold setups 2016, karta ustawienia chwytów: https://www.holdsmarket.com/moonboard-holdsetups_2016.pdf |
| S2 | Moon Climbing FAQ „Using your MoonBoard”: https://moonclimbing.com/using-your-moonboard |
| S3 | Standard MoonBoard Template Guide METRIC v2: https://moonclimbing.com/media/moonboard-pdf/Standard_Moonboard_Template_Guide_METRIC-v2.pdf |
| S4 | Moon Climbing „How to build your MoonBoard”: https://moonclimbing.com/build-your-moonboard |
| S7 | Strony produktów Moon (Original School Holds, Set A, Set B): https://moonclimbing.com/school-holds-set-a.html |
| S9 | andrew-houghton/moon-board-climbing, `hold_positions_2016.csv` (MIT), skopiowany jako `board/sources/holdsetup_2016_andrew-houghton.csv`: https://github.com/andrew-houghton/moon-board-climbing |
| S10 | GradeNet / MoonBoardRNN (Apache-2.0), `raw_data/HoldFeature2016*`: https://github.com/jrchang612/MoonBoardRNN |
| S14 | boardsesh (Apache-2.0), numeracja pól i przynależność do zestawów: https://github.com/boardsesh/boardsesh |
| S15 | CruxCoach, etykiety typów chwytów (draft PR #69), wycinek layoutu 2016 w `board/sources/cruxcoach_moonboard2016_hold_types.json`: https://github.com/CruxCoach/CruxCoach/pull/69 |

Atrybucja wymagana przez licencję: „Hold types by CruxCoach (https://github.com/CruxCoach/CruxCoach), CC BY 4.0”.
