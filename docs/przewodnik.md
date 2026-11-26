# Przewodnik: jak przeprowadzić kogoś przez ClimbVision MVP

Dla osoby, która przedstawia projekt opiekunowi, zespołowi albo nowym osobom. Liczby pochodzą z README § Wyniki
i plików w `results/`, a wyniki komend z naszego przebiegu. **Wersja krótka (ok. 15 min):** § 1, potem wiersze 5, 7
(tylko pierwsze cztery komendy) i 10 z planu. **Wersja dla zespołu (ok. 45 min):** cały plan, demo i zasady pracy (§ 6).

## Przygotowanie (przed spotkaniem)

```bash
git clone git@github.com:qbakom/climb-vision.git && cd climb-vision
uv sync --extra dev
uv run pytest                                            # wszystkie testy zielone, kilkanaście sekund
uv run climbvision-pipeline --stages download,prepare    # dane do demo z --problem-id (nie ma ich w repo)
```

W zakładkach otwórz: `README.md` (sekcja Wyniki), `results/final/confusion_test.png`, `board/README.md`,
`docs/3-aspekty.md` i `docs/nastepne-kroki.md`. Pełnego pipeline'u nie uruchamiaj na żywo, bo trwa ponad godzinę
(u nas ok. 77 minut na 12 rdzeniach CPU). Wszystkie wyniki są w repo.

## 1. Historia w minutę

1. Cel na rok: aplikacja, która analizuje wspinanie na standaryzowanym boardzie. Na start: oceniarka trudności tras
   i gotowy format danych dla części wideo.
2. Dane: 30 642 publiczne problemy MoonBoard 2016 (zbiór autorów GradeNet). 15% odłożyliśmy na test, zanim powstał
   kod jakiegokolwiek modelu.
3. Oceniarka z listy chwytów (start, środek, top) przewiduje wycenę. Na teście trafia dokładnie w 51,9% tras,
   a z dokładnością do jednego stopnia w 84,0%. Samo zgadywanie najczęstszej wyceny daje 44,7% i 60,1%.
4. Na tym samym podziale co literatura jesteśmy blisko PointGrade (53,5% wobec 54,2%), choć nie używamy skanów 3D
   chwytów.
5. Wideo: format danych, instrukcja nagrań i anotacji oraz skrypty porównania są gotowe. Brakuje tylko nagrań zespołu.

## 2. Plan spotkania

| # | temat | co pokazać | sedno | min |
|---|---|---|---|---|
| 1 | Po co to jest | `README.md`, góra | Fundament projektu: oceniarka (A), mapa boardu (M), kontrakt wideo (B), plan (D). Jedna komenda odtwarza wszystkie wyniki. | 2 |
| 2 | Dane | `data/README.md` § 1, 3, 6 | MoonBoard 2016: 140 chwytów, kąt 40°, siatka 11 × 18. Zbiór nie ma licencji, więc danych nie ma w repo i każdy pobiera je skryptem. Mail do Moon Climbing jest gotowy, status prawny do potwierdzenia. | 3 |
| 3 | Uczciwy test | `results/split/`, `git log --reverse` (pierwszy commit `9e30688`), suma kontrolna (§ 4) | Test odcięty i zapisany przed pierwszym modelem i użyty raz. Duplikaty tras zawsze po jednej stronie podziału. Bez tego wynik byłby zawyżony. | 3 |
| 4 | Jak działa oceniarka | § 3 niżej | Trasa to zbiór chwytów, mała sieć na zbiorach i wycena porządkowa. | 5 |
| 5 | Wyniki | README § Wyniki, `results/final/confusion_test.png` | Każdy szczebel drabinki poprawia poprzedni. Regresja porządkowa jest lepsza od klasyfikacji. Benchmarki są trudniejsze. Jesteśmy blisko PointGrade. | 6 |
| 6 | Hipoteza opiekuna | README § Hipoteza opiekuna | Cechy chwytów (typ, kierunek, oceny ekspertów GradeNet) pomagają modelowi, który widzi tylko położenie chwytów: MAE 1,138 → 0,854, sam typ i kierunek → 1,089. Modelowi, który zna każdy chwyt, nie pomagają (0,705 → 0,735). Typy i kierunki to etykiety maszynowe, więc ten wynik jest wstępny. | 3 |
| 7 | Demo | § 4 niżej | Mniej chwytów daje trudniejszą trasę. Na benchmarkach z testu model raz trafia, a raz się myli. | 5 |
| 8 | Mapa boardu | `board/moonboard2016.json`, `board/README.md` | Jeden plik dla oceniarki i wideo. Współrzędne w cm są z oficjalnego szablonu Moon, a każde pole ma źródło. Ręczna anotacja typów chwytów to zadanie na teraz. | 3 |
| 9 | Wideo | `docs/3-aspekty.md`, `schemas/`, demo § 4 | Trzy aspekty: sekwencja chwytów, postoje, błędy. Anotacja i model zapisują ten sam JSON, a `compare` liczy metryki. | 5 |
| 10 | Co dalej, kto co robi | `docs/nastepne-kroki.md` | Oceniarka v2, generator tras, bety z wideo i ocena 0–100%. Pokaż tabelę zadań i ustalcie właścicieli. | 5 |

## 3. Jak działa oceniarka (do opowiedzenia bez wzorów)

* **Wejście:** trasa to zbiór chwytów z rolami, np. `F5:s E8 H10 G13 E15 G18:t` (`s` = start, `t` = top, bez
  sufiksu = środek). Kolejności ruchów nie znamy, bo MoonBoard jej nie zapisuje.
* **Sieć (DeepSet):** każdy chwyt zamieniamy na wektor, który opisuje, który to chwyt (każdy z 140 ma własny wyuczony
  wektor), jaką ma rolę i gdzie wisi (x, y w cm z mapy boardu). Ta sama mała sieć przetwarza każdy chwyt. Potem liczymy
  średnią i maksimum po wszystkich chwytach, więc kolejność chwytów nie ma znaczenia. Druga mała sieć daje wynik.
* **Wycena porządkowa (CORAL):** zamiast wybierać jedną z 13 wycen, model odpowiada na 12 pytań: „czy trudniejsza
  niż 6B+?”, „czy trudniejsza niż 6C?” i tak dalej. Wycena to mediana tego rozkładu, więc czasem nie jest najwyższym
  słupkiem (przykład w demo). Taki model uwzględnia kolejność wycen, więc jego pomyłki są bliżej prawdy: w drabince
  ±1 rośnie o 4–6 punktów procentowych względem zwykłej klasyfikacji.
* **Model końcowy** to 3 takie sieci z różnymi seedami, a ich wynik jest uśredniony. Plik `models/grade_model.pt`
  ma ok. 1 MB, a trening trwa ok. 2 minuty na CPU (`seconds` w `results/final/test_metrics.json`).
* **Uczciwie:** prosty boosting na tych samych danych jest prawie równie dobry (MAE 0,701 wobec 0,678). Główna
  wartość MVP to czysty protokół (odłożony test, usunięte duplikaty, próg jakości, porównanie z literaturą) i gotowe
  komponenty, a nie wyrafinowany model.

## 4. Demo (komendy do skopiowania)

```bash
# Test odłożony przed modelami: lista ID zgadza się z sumą kontrolną z pierwszego commita
(cd results/split && sha256sum -c test_ids.sha256)       # test_ids.txt: OK

# Łatwy benchmark „an-easy-problem” (6B+), a potem ta sama trasa bez kolejnych chwytów
uv run climbvision-predict "F5:s E8 H10 G13 E15 G18:t"   # 6B+ (99,6%)
uv run climbvision-predict "F5:s E8 H10 E15 G18:t"       # 6B+ (90,0%)
uv run climbvision-predict "F5:s H10 E15 G18:t"          # 6C: najwyższy słupek to 6B+ (43,0%), ale mediana to 6C
uv run climbvision-predict "F5:s H10 G18:t"              # 7B: trzy chwyty, duże ruchy

# Benchmarki ze zbioru testowego (model ich nie widział; potrzebne pobrane dane)
uv run climbvision-predict --problem-id 67015            # kemal-s-var: wycena 7A, model 7A
uv run climbvision-predict --problem-id 44029            # crossover: wycena 7A, model 6B+ (błąd o 3 stopnie)
```

Co powiedzieć: z mniejszą liczbą chwytów ruchy są dłuższe i model podnosi wycenę, chociaż nikt mu tej reguły nie
podał. Benchmarki to jego słaby punkt: dokładnie trafia 23,9% z 67 benchmarków testu, to zadanie dla oceniarki v2.

```python
# W kodzie (tak skorzysta backend i generator tras)
from climbvision.predict import predict
from climbvision.route import Route
p = predict(Route.parse("F5:s E8 H10 G13 E15 G18:t"))
p.grade, p.grade_v, p.probabilities          # '6B+', 'V4', rozkład po 13 wycenach

from climbvision.board import load_board
load_board().nearest_hold(x_cm=118.0, y_cm=95.0, max_dist_cm=10)   # ('F5', 5.39): pozycja dłoni -> chwyt
```

```bash
# Wideo: arkusz anotacji -> JSON -> walidacja -> porównanie z „modelem” (ta sama anotacja bez wiersza z G13)
uv run climbvision-video from-csv schemas/examples/annotation-template.csv \
    --meta schemas/examples/annotation-meta.example.json -o /tmp/anotacja.json
uv run climbvision-video validate /tmp/anotacja.json
grep -v ',G13,' schemas/examples/annotation-template.csv > /tmp/model.csv
uv run climbvision-video from-csv /tmp/model.csv --meta schemas/examples/annotation-meta.example.json -o /tmp/model.json
uv run climbvision-video compare /tmp/model.json /tmp/anotacja.json
```

Wynik `compare`: podobieństwo sekwencji 0,875, czułość użytych chwytów 0,83, a najdłuższy postój o 1,2 s za długi.
Pominięty chwyt skleja dwa odstępy w jeden dłuższy postój. To jedna z trudności opisanych w `docs/3-aspekty.md`.

## 5. Pytania, które padną

* **„51,9% to mało?”** Wycena jest subiektywna. Na 444 trasach walidacji z ≥ 20 przejściami wycena autora zgadza się
  z wyceną użytkowników w 77,7% przypadków. Zgadywanie najczęstszej wyceny daje 44,7%. Na tym samym podziale co
  literatura GradeNet ma 46,7%, a PointGrade 54,2%.
* **„Po co deep learning?”** Sieć na zbiorach chwytów to wymagany szczebel drabinki. Jest mała, a boosting jest
  prawie tak samo dobry (§ 3).
* **„Czemu benchmarki wychodzą gorzej?”** Model zaniża trudne trasy: od 6C+ w górę średnio o 0,65–1,95 stopnia
  (`results/error_analysis/`). Benchmarków w teście jest tylko 67, więc ten wynik jest mało pewny.
* **„Opiekun mówił, żeby brać trasy z dużą liczbą przejść.”** Oceniamy na trasach z ≥ 5 przejściami (osobno też
  ≥ 10 i ≥ 20). Trening tylko na trasach z ≥ 10 albo ≥ 20 przejściami był gorszy nawet na trasach z ≥ 20 przejściami
  (MAE 0,906 i 0,938 wobec 0,813), bo zostaje za mało danych.
* **„Czy wolno używać tych danych?”** Zbiór nie ma licencji, a Moon Climbing nie udostępnia danych (FAQ). Danych nie
  ma w repo, użycie jest dydaktyczno-badawcze, a mail do twórców jest gotowy (`docs/mail-do-tworcow.md`).
  Interpretacji prawnej nie sprawdzaliśmy (`data/README.md` § 6).
* **„Zadziała na innej ścianie?”** Nie. Model zna tylko MoonBoard 2016 w tym układzie chwytów, a inne ściany są poza
  zakresem projektu.
* **„Jak to odtworzyć?”** `uv run climbvision-pipeline`. Wersje bibliotek są przypięte, a seed stały. Na innym CPU
  wyniki sieci mogą się różnić o ułamki punktu procentowego.

## 6. Zasady pracy dla zespołu

1. **Zbiór testowy jest zamrożony** (`results/split/`). Etap `split` przerywa pipeline, jeśli suma kontrolna się nie
   zgadza. Pomysły porównujemy na walidacji, a test mierzymy raz na koniec iteracji, po zapisaniu wyboru w
   `results/selection.json`. Wielokrotne „sprawdzanie na teście” po cichu zawyża wynik.
2. **Mapa boardu jest wspólna.** Każda zmiana `board/moonboard2016.json` podbija `map_version`, a pliki wideo
   zapisują `board_map_version`. Ręczne etykiety typów chwytów trafiają do pól `manual`.
3. **Jeden format wideo.** Anotacja i model zapisują ten sam JSON. `stats` liczy `climbvision-video finalize`, nigdy
   człowiek, a przed commitem uruchamiamy `validate`.
4. **Nie commitujemy** danych tras (`data/raw`, `data/processed`), przewidywań dla pojedynczych tras ani nagrań.
   W plikach używamy tylko pseudonimów (`climber-01`).
5. **Każda liczba w dokumentach ma źródło:** plik z `results/` albo link.
6. **Testy na GitHubie** (Actions) uruchamiają się przy każdym pushu na `main` i przy pull requestach. Przed merge'em
   mają być zielone.

| chcę… | plik |
|---|---|
| użyć modelu | `src/climbvision/predict.py`, `cli.py`, `route.py` |
| zmienić cechy albo modele | `features.py`, `models/classic.py`, `models/setnet.py` |
| dodać eksperyment | `experiments/stages.py` i lista `STAGES` w `pipeline.py` |
| dane i podział | `data/download.py`, `prepare.py`, `split.py`, `stats.py` |
| mapa boardu | `board.py` (odczyt), `board_build.py` (budowa z `board/sources/`) |
| wideo | `video/aspects.py`, `contacts.py`, `evaluate.py`, `io.py`, `cli.py` |
