# ClimbVision — MVP

Fundament projektu zespołowego ClimbVision (PW, 2026/27). Repozytorium zawiera:

* **A — oceniarka trudności tras** MoonBoard 2016: dane, zamrożony zbiór testowy, drabinkę modeli, ewaluację,
  zapisany model, funkcję `predict()` i CLI;
* **M — mapę boardu** `board/moonboard2016.json`, wspólną dla oceniarki i części wideo;
* **B — kontrakt części wideo**: 3 aspekty, instrukcję anotacji, JSON Schema z przykładem, skrypty walidacji
  i ewaluacji oraz bazowy detektor kontaktu dłoń–chwyt;
* **D — następne kroki** (`docs/nastepne-kroki.md`).

Dokumenty są po polsku, kod i komentarze po angielsku.

<!-- RESULTS-START -->
## Wyniki

UZUPEŁNIANE po przebiegu pipeline'u.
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
Szybki test dymny to `--fast`: kilka minut, wyniki trafiają do `results/smoke/`, zbiór testowy nie jest używany.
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
docs/                        literatura, 3 aspekty, instrukcja anotacji, następne kroki, podsumowanie, mail do twórców
tests/                       testy jednostkowe
```

## Licencje i źródła

Kod: MIT. Dane tras: zobacz `data/README.md` (nie są redystrybuowane). Typy i kierunki chwytów w mapie boardu:
„Hold types by CruxCoach (https://github.com/CruxCoach/CruxCoach), CC BY 4.0”. Pozostałe źródła mapy: `board/README.md`.
