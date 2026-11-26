# ClimbVision — MVP

Fundament projektu zespołowego ClimbVision (PW, 2026/27). Repozytorium zawiera:

* **A — oceniarka trudności tras** MoonBoard 2016: dane, zamrożony zbiór testowy, drabinkę modeli, ewaluację,
  zapisany model, funkcję `predict()` i CLI;
* **M — mapę boardu** `board/moonboard2016.json`, wspólną dla oceniarki i części wideo;
* **B — kontrakt części wideo**: 3 aspekty, instrukcję anotacji, JSON Schema z przykładem, skrypty walidacji
  i ewaluacji oraz bazowy detektor kontaktu dłoń–chwyt;
* **D — następne kroki** (`docs/nastepne-kroki.md`).

Dokumenty są po polsku, kod i komentarze po angielsku. Jak przeprowadzić kogoś przez projekt (plan spotkania, demo,
typowe pytania): [`docs/przewodnik.md`](docs/przewodnik.md).

<!-- RESULTS-START -->
## Wyniki

Liczby poniżej pochodzą z przebiegu `uv run climbvision-pipeline` na commicie `dd69d57` (ten sha zapisują
`results/selection.json`, `results/final/test_metrics.json` i `models/model_card.json`). Wszystkie tabele są w
[`results/summary.md`](results/summary.md), a dane maszynowe w [`results/metrics.json`](results/metrics.json).
**exact** = trafiona wycena, **±1** = błąd najwyżej o jeden stopień, **MAE** = średni błąd w stopniach skali Font
(13 stopni, 6B+ … 8B+), **V** = te same predykcje przeliczone na skalę V (kilka stopni Font daje jeden stopień V).

**Populacje.** Trenujemy na trasach z ≥ 2 przejściami (próg wybrany na walidacji, niżej), a oceniamy na trasach
z ≥ 5 przejściami, bo od tej liczby przejść pojawia się wycena użytkowników ([`data/README.md`](data/README.md) § 3).

### Jednorazowy pomiar na zbiorze testowym

Model wybraliśmy na walidacji i zapisaliśmy ten wybór w `results/selection.json` przed pomiarem. Do pomiaru każdy model
uczyliśmy od nowa na train+val (17 576 tras). Test (2 019 tras, w tym 67 benchmarków) zmierzyliśmy raz
([`results/final/test_table.md`](results/final/test_table.md), macierze pomyłek: `results/final/confusion_*.png`).

| model | exact | ±1 | MAE | macro-F1 | exact (V) | ±1 (V) |
|---|---|---|---|---|---|---|
| klasa większościowa (zawsze 6B+) | 44,7% | 60,1% | 1,646 | 0,056 | 44,7% | 71,4% |
| mediana rozkładu wycen | 15,4% | 71,4% | 1,540 | 0,024 | 26,7% | 82,3% |
| regresja logistyczna, 26 cech geometrycznych, porządkowa | 38,7% | 70,4% | 1,125 | 0,143 | 46,6% | 82,7% |
| boosting (one-hot chwytów + geometria), porządkowy | 51,0% | 83,7% | 0,701 | 0,239 | 58,6% | 93,0% |
| **DeepSet + CORAL (model końcowy)** | **51,9%** | **84,0%** | **0,678** | **0,260** | **59,7%** | **93,2%** |
| DeepSet + CORAL + atrybuty chwytów (hipoteza opiekuna) | 51,4% | 83,3% | 0,692 | 0,218 | 58,3% | 92,5% |
| *tylko benchmarki (n = 67): model końcowy* | 23,9% | 62,7% | 1,194 | 0,180 | 32,8% | 77,6% |
| *tylko benchmarki: boosting porządkowy* | 28,4% | 73,1% | 1,060 | 0,215 | 37,3% | 85,1% |
| *tylko benchmarki: DeepSet + CORAL + atrybuty* | 31,3% | 70,1% | 1,045 | 0,241 | 41,8% | 80,6% |

Benchmarki są dla wszystkich modeli wyraźnie trudniejsze niż reszta testu: MAE modelu końcowego to 1,194 na benchmarkach
i 0,660 na 1 952 pozostałych trasach. Na benchmarkach kolejność modeli jest inna niż na całym teście, ale przy
n = 67 jeden problem to 1,5 punktu procentowego, więc nie wyciągamy z tego wniosków.

### Walidacja: drabinka modeli, klasyfikacja a regresja porządkowa

Trening: 14 988 tras (część train, ≥ 2 przejścia), walidacja: 1 717 tras (≥ 5 przejść), wyniki exact / ±1 / MAE
([`results/ladder/ladder_table.md`](results/ladder/ladder_table.md)). Porządkowa: Frank & Hall dla regresji logistycznej
i boostingu, CORAL dla sieci na zbiorach chwytów.

| szczebel | rodzina modeli | klasyfikacja | regresja porządkowa |
|---|---|---|---|
| 1 | klasa większościowa / mediana | 44,7% / 60,1% / 1,644 | 15,4% / 71,5% / 1,538 (mediana) |
| 2 | regresja logistyczna, 26 cech geometrycznych | 46,1% / 65,2% / 1,282 | 39,0% / 70,3% / 1,132 |
| 3 | boosting: one-hot chwytów w 3 rolach + geometria | 52,3% / 78,2% / 0,822 | 51,8% / 82,4% / 0,725 |
| 4 | DeepSet (zbiór chwytów) | 51,8% / 77,4% / 0,823 | **52,0% / 82,9% / 0,705** |
| 4 | Set Transformer (zbiór chwytów) | 50,8% / 77,0% / 0,833 | 50,4% / 81,0% / 0,755 |

* Każdy szczebel poprawia poprzedni: MAE najlepszego wariantu szczebla to 1,538 → 1,132 → 0,725 → 0,705. Sieć na
  zbiorze chwytów wygrywa z boostingiem nieznacznie: o 0,020 na walidacji i o 0,023 na teście (0,678 wobec 0,701).
* Regresja porządkowa obniża MAE w każdej rodzinie, o 0,08–0,15 stopnia, i podnosi ±1 o 4–6 punktów procentowych.
  Trafienia dokładne zmieniają się o mniej niż 1 punkt; wyjątkiem jest regresja logistyczna (−7 punktów).
* Set Transformer nie wyprzedził prostszego DeepSetu. Żadnej sieci nie stroiliśmy: hiperparametry są stałe,
  zapisane w `src/climbvision/models/setnet.py`.
* Na 44 benchmarkach walidacji najlepszy jest boosting porządkowy: MAE 1,068, DeepSet + CORAL ma 1,091.

### Próg jakości (minimalna liczba przejść)

Ten sam boosting trenowaliśmy na trasach z ≥ T przejść, dla T = 0, 1, 2, 3, 5, 10 i 20. MAE na walidacji (≥ 5 przejść):
0,878 / 0,853 / **0,822** / 0,826 / 0,844 / 0,921 / 0,999. Wybraliśmy T = 2, czyli najmniejsze MAE. Progi od 1 do 5
różnią się o najwyżej 0,031 stopnia. Progi 10 i 20 wyraźnie szkodzą, bo zostaje 5 957 i 2 854 trasy treningowe zamiast
14 988. Szkodzą nawet przy ocenie tylko na trasach z ≥ 20 przejściami, czyli na populacji, o którą chodziło opiekunowi:
MAE 0,906 i 0,938. Tam najlepsze są progi 3–5 (0,799 i 0,793), a próg 2 daje 0,813. Wskazówkę opiekuna stosujemy więc
do oceny (≥ 5 przejść, osobno też ≥ 10 i ≥ 20), a do treningu lepszy jest niski próg: więcej danych daje tu więcej niż
czystsze etykiety. Wszystkie populacje i tabela szumu etykiet:
[`results/threshold/threshold_table.md`](results/threshold/threshold_table.md) i `threshold_curves.png`.

### Porównanie z literaturą: ten sam podział co GradeNet i PointGrade

Uczymy tylko na części train podziału GradeNet (20 157 tras) i oceniamy na jego teście (2 497 tras, 10 klas V4–V13)
([`results/literature/literature_table.md`](results/literature/literature_table.md)).

| metoda | exact | ±1 | macro-F1 | źródło |
|---|---|---|---|---|
| GradeNet (artykuł) | 46,7% | 84,7% | 0,255 | [arXiv:2102.01788](https://arxiv.org/abs/2102.01788), Tab. 2 |
| GradeNet (ponowne uruchomienie w pracy PointGrade) | 47,78% | 86,98% | 0,2347 | [arXiv:2609.17770](https://arxiv.org/abs/2609.17770), Tab. 1 |
| XGBoost (w pracy PointGrade) | 44,65% | 85,70% | 0,2016 | arXiv:2609.17770, Tab. 1 |
| PointGrade bez geometrii chwytów | 52,42% | 84,96% | 0,1900 | arXiv:2609.17770, Tab. 1 |
| PointGrade (ze skanami 3D chwytów) | 54,18% | 88,01% | 0,2750 | arXiv:2609.17770, Tab. 1 |
| nasz: klasa większościowa | 34,24% | 63,32% | 0,0510 | `results/literature/gradenet_split.json` |
| nasz: boosting (one-hot + geometria) | 50,22% | 84,54% | 0,2277 | jw. |
| nasz: DeepSet, klasyfikacja | 53,54% | 86,54% | 0,2266 | jw. |
| nasz: DeepSet + CORAL | 52,66% | 89,07% | 0,2578 | jw. |

* Test jest ten sam. Baseline klasy większościowej daje dokładnie te liczby (34,24% / 63,32% / 0,0510), które researcher
  policzył wprost z pliku etykiet GradeNet ([`docs/literatura.md`](docs/literatura.md) § 3). 12 tras podziału
  (2 w teście) ma w surowych danych powtórzony wpis chwytu: scalamy powtórzenia zamiast je usuwać.
* Zastrzeżenia: (1) architekturę wybraliśmy na naszej walidacji, a 315 z 2 497 tras testu GradeNet należy do naszej
  walidacji. Wagi w tym eksperymencie uczymy jednak tylko na train GradeNet. (2) PointGrade nie podaje rodzaju F1.
  (3) 5 tras testu ma ten sam zestaw chwytów z tymi samymi rolami co trasa treningowa, a 11 bez względu na role.
* Wniosek: DeepSet zna tylko pozycje i role chwytów, a i tak jest blisko PointGrade, który używa skanów 3D chwytów
  (exact 53,54% wobec 54,18%). DeepSet + CORAL ma najwyższe ±1 w tabeli (89,07% wobec 88,01%), ale niższe macro-F1 od
  PointGrade (0,2578 wobec 0,2750). PointGrade nie podaje MAE. Nasze MAE w stopniach V wynosi 0,607, a GradeNet w swoim
  notebooku ma 0,7405 (`docs/literatura.md` § 2.3).
* Wyników Dharmy i Fushimiego (SetTransformer i DeepSet z meta-uczeniem) nie da się porównać wprost: inny układ chwytów
  (MoonBoard 2024), 7 klas V4–V10 i średnia z 25 podziałów walidacyjnych bez osobnego testu. Ich najlepsze średnie
  to 48,07% exact (XGBoost Stacking) i 83,10% ±1 (Neural Stacking) ([doi:10.1007/s10994-026-07089-9](https://doi.org/10.1007/s10994-026-07089-9),
  Tab. 4; szczegóły w `docs/literatura.md` § 2.2 i § 4c).

### Hipoteza opiekuna: typ i kierunek chwytów

Do modelu dodajemy atrybuty każdego chwytu z mapy boardu: typ (krawądka, kieszeń, szczypanie, oblak, klamka) i kierunek
użytecznej strony (CruxCoach, etykiety maszynowe), eksperckie oceny GradeNet (użyteczność w 6 kierunkach, ocena dla lewej
i prawej ręki), oficjalną orientację i zestaw chwytów. Dodajemy też sumy par kolejnych chwytów ciągnących w tę samą lub
przeciwną stronę. Porównania na walidacji (1 717 tras) ze sparowanym bootstrapem; reguła przyjęcia (zapisana w kodzie
przed pomiarem): MAE spada przy jednostronnym p < 0,05
([`results/hypothesis/hypothesis_table.md`](results/hypothesis/hypothesis_table.md),
[`results/hypothesis/attribute_groups_table.md`](results/hypothesis/attribute_groups_table.md)). Wiersze „tylko …”
pochodzą z analizy grup cech, którą dodaliśmy po pomiarze na teście: liczona tylko na walidacji, nie wpływa na wybór modelu.

| model | bez atrybutów → z atrybutami (MAE) | ΔMAE, 95% CI |
|---|---|---|
| DeepSet + CORAL (zna tożsamość chwytów) | 0,705 → 0,735 | +0,030 [+0,010; +0,049] |
| boosting z one-hot chwytów | 0,822 → 0,831 | +0,009 [−0,031; +0,051] |
| boosting z one-hot chwytów, tylko typ + kierunek | 0,822 → 0,849 | +0,027 [−0,006; +0,059] |
| DeepSet + CORAL bez tożsamości chwytów (tylko pozycje) | 0,764 → 0,707 | −0,056 [−0,089; −0,024] |
| boosting tylko na geometrii | 1,138 → 0,854 | −0,284 [−0,338; −0,224] |
| … tylko typ + kierunek (CruxCoach) | 1,138 → 1,089 | −0,049 [−0,097; −0,002] |
| … tylko eksperckie oceny GradeNet | 1,138 → 0,885 | −0,253 [−0,307; −0,196] |
| … tylko orientacja + zestaw | 1,138 → 1,040 | −0,098 [−0,150; −0,045] |
| … tylko pary „ta sama / przeciwna strona” | 1,138 → 1,062 | −0,076 [−0,119; −0,034] |

* **Model, który zna tożsamość chwytów, nic nie zyskuje.** DeepSet + CORAL z atrybutami jest nawet gorszy, więc model
  końcowy zostaje bez nich. Na stałym boardzie model uczy się z danych, jak trudny jest każdy z 140 chwytów, a atrybuty
  powtarzają tę informację. Na teście różnica jest podobna (MAE 0,678 bez atrybutów i 0,692 z nimi).
* **Atrybuty niosą prawdziwy sygnał o trudności.** Model, który widzi tylko położenie chwytów, poprawia się wyraźnie.
  Najwięcej dają eksperckie oceny GradeNet. Typ i kierunek z CruxCoach dają mało, ale istotnie. Istotne są też same pary
  kierunków, czyli cecha wprost z hipotezy o dwóch chwytach ciągnących w tę samą stronę. Czy takie pary utrudniają ruch,
  czy go ułatwiają, wymaga osobnej analizy: test mierzy tylko, że niosą informację.
* Atrybuty mogą się przydać tam, gdzie tożsamość chwytu mówi mało, np. przy rzadko używanych chwytach. Inny układ
  chwytów, na którym tożsamość nic by nie mówiła, jest poza zakresem projektu.
* **Wynik dla typu i kierunku jest wstępny**: to etykiety maszynowe ze średnią pewnością 0,47 (typ) i 0,41 (kierunek)
  (`board/README.md`). Przed ostatecznym wnioskiem trzeba je ręcznie sprawdzić.

### Analiza błędów (walidacja, model końcowy)

Szczegóły: [`results/error_analysis/val_error_analysis.md`](results/error_analysis/val_error_analysis.md).

* **Trudne trasy są zaniżane.** 6B+ (768 z 1 717 tras) model trafia w 89,1%. Od 6C+ w górę średni błąd ze znakiem
  wynosi od −0,65 do −1,95 stopnia, czyli model ściąga wyceny w stronę częstych, łatwych stopni.
* **Benchmarki i bardzo popularne trasy** wypadają gorzej: MAE 1,091 dla benchmarków i 0,982 dla tras z ≥ 100
  przejściami, wobec 0,610 dla tras z 10–19 przejściami.
* **Szum etykiet ogranicza wynik.** Na 444 trasach z ≥ 20 przejściami i wyceną użytkowników wycena autora zgadza się
  z wyceną użytkowników w 77,7%. Model zgadza się z autorem w 49,3%, a z użytkownikami w 48,0%.
* Trasy z małą liczbą chwytów mają większy błąd: MAE 0,953 dla 5–6 chwytów i 0,353 dla ≥ 11 chwytów.

Co z tego wynika dla kolejnej iteracji: [`docs/nastepne-kroki.md`](docs/nastepne-kroki.md) § 1.
<!-- RESULTS-END -->

## Uruchomienie od zera

Wymagania: Python 3.11–3.13 i [uv](https://docs.astral.sh/uv/). GPU nie jest potrzebne, wszystko liczy się na CPU.

```bash
git clone git@github.com:qbakom/climb-vision.git && cd climb-vision
uv sync --extra dev               # środowisko z przypiętymi wersjami (uv.lock); torch w wersji CPU
uv run climbvision-pipeline       # pobranie danych -> podział -> modele -> test -> tabele w results/
uv run pytest                     # testy
```

Bez `uv`: `python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && pip install -e . --no-deps`.

Etapy pipeline'u (`src/climbvision/pipeline.py`): `download → prepare → split → datastats → threshold → ladder → hypothesis
→ select → final → literature → errors → report`. Wybrane etapy uruchamia `--stages a,b`, a `--from final` startuje od podanego.
Test dymny to `--fast`: mniej iteracji i epok, wyniki trafiają do `results/smoke/`, zbiór testowy nie jest używany.
Seed jest stały (2026), wersje bibliotek są przypięte w `uv.lock` i `requirements.txt`. Na innym CPU wyniki sieci mogą się
różnić o ułamki punktu procentowego.

## Jak użyć oceniarki

```python
from climbvision.predict import predict
from climbvision.route import Route

pred = predict(Route(start=("F5",), middle=("E8", "H10", "G13", "E15"), top=("G18",)))
print(pred.grade, pred.grade_v)        # najbardziej prawdopodobna wycena (Font) i odpowiednik V
print(pred.probabilities)              # rozkład prawdopodobieństwa po 13 wycenach Font (6B+ ... 8B+)
```

```bash
uv run climbvision-predict "F5:s E8 H10 G13 E15 G18:t"      # s = start, t = top, bez sufiksu = środek
uv run climbvision-predict --problem-id 20153 --json         # trasa z pobranego zbioru, wynik jako JSON
```

`Route` używa identyfikatorów chwytów z mapy boardu (pozycje siatki MoonBoard, np. `F5`). `predict()` odrzuca chwyty spoza układu.
Naruszenia reguł MoonBoard (1–2 chwyty startowe i topowe) zwraca jako `warnings`. Model i jego karta leżą w `models/`.

## Mapa boardu (produkt M)

`board/moonboard2016.json` to jeden plik ze 140 chwytami układu MoonBoard 2016 (40 OS + 50 A + 50 B). Dla każdego chwytu zawiera:
pozycję na siatce, współrzędne w cm na płaszczyźnie ściany, zestaw i numer chwytu, orientację z oficjalnej karty
ustawienia, typ i kierunek, cechy eksperckie GradeNet oraz źródło każdego pola. Opis pól, źródeł i sposobu użycia jest
w [`board/README.md`](board/README.md).

```python
from climbvision.board import load_board
b = load_board()
b.hold("F5").hold_type, b.xy_cm("F5")
b.nearest_hold(x_cm=118.0, y_cm=95.0, max_dist_cm=10)   # ("F5", 5.39): pozycja dłoni (po homografii) -> chwyt
```

## Kontrakt części wideo (produkt B)

* [`docs/3-aspekty.md`](docs/3-aspekty.md): sekwencja chwytów rąk, postoje i błędy (poprawki chwytu, chwyty spoza
  trasy, odpadnięcia), z definicjami i sposobem pomiaru.
* [`docs/instrukcja-anotacji.md`](docs/instrukcja-anotacji.md): nagrywanie i anotacja.
* [`schemas/video-analysis.schema.json`](schemas/video-analysis.schema.json) oraz przykład
  [`schemas/examples/video-analysis.example.json`](schemas/examples/video-analysis.example.json) (syntetyczny).

```bash
uv run climbvision-video validate schemas/examples/video-analysis.example.json
uv run climbvision-video from-csv anotacja.csv --meta meta.json -o anotacja.json   # arkusz -> JSON
uv run climbvision-video compare model.json anotacja.json                           # model vs ręczna anotacja
```

## Struktura

```
README.md                    ten plik: uruchomienie, wyniki, predict()
data/README.md               datasheet (dane surowe pobiera pipeline; nie są w repo)
board/                       mapa boardu (M) + README + źródła
src/climbvision/             data/ (pobieranie, przygotowanie, podział), features, models/, experiments/,
                             predict.py, cli.py, video/ (kontrakt B)
models/                      zapisany najlepszy model + karta modelu
results/                     metrics.json, summary.md, tabele, macierze pomyłek, split/ (ID testu + sha256)
schemas/                     video-analysis.schema.json + przykłady
docs/                        przewodnik, literatura, 3 aspekty, instrukcja anotacji, następne kroki, podsumowanie,
                             mail do twórców
tests/                       testy jednostkowe
```

## Licencje i źródła

Kod: MIT. Dane tras: zobacz `data/README.md` (nie są redystrybuowane). Typy i kierunki chwytów w mapie boardu:
„Hold types by CruxCoach (https://github.com/CruxCoach/CruxCoach), CC BY 4.0”. Pozostałe źródła mapy: `board/README.md`.
