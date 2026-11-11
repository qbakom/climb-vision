# Następne kroki (produkt D)

## 1. Oceniarka: kolejna iteracja

WYNIKI-A (uzupełniane po przebiegu)

## 2. Generator tras o zadanej trudności z `predict()`

* **Pętla:** propozycja trasy → `predict(route)` → kara `|E[wycena] − cel|` + kary za łamanie reguł → poprawka.
  Na start: przeszukiwanie lokalne (symulowane wyżarzanie). Ruchy: dodaj, usuń albo przesuń chwyt na sąsiednie pole;
  start na dole (rzędy 2–6), top w rzędzie 18. Później model generatywny warunkowany wyceną,
  np. jak DeepRouteSet z repozytorium GradeNet albo dyfuzja na zbiorach chwytów.
* **Testy poprawności przed oceną:** 1–2 chwyty startowe i 1–2 topowe (`Route.problems()`), wszystkie chwyty z mapy
  boardu, osiągalność. Osiągalność: każdy ruch w kolejności wysokości nie dłuższy niż ruchy w prawdziwych trasach;
  próg to wysoki percentyl cechy `max_step` w danych. Bez „wiszących” chwytów.
* **Bez kopii istniejących tras:** odrzucamy trasę, jeśli jakaś trasa ze zbioru ma ten sam zestaw chwytów
  (`hold_key` z `data/split.py`) albo podobieństwo Jaccarda zbiorów chwytów ≥ 0,8 (próg do ustalenia).
* **Niepewność:** `GradePrediction.probabilities` pozwala odrzucać trasy, przy których model jest niepewny
  (płaski rozkład), zamiast ufać samej wycenie punktowej.
* **Test na prawdziwym boardzie (ślepy):** np. 10 tras wygenerowanych na 3 poziomach + 10 prawdziwych benchmarków
  z tych samych wycen, w losowej kolejności. Wspinacze wyceniają je, nie wiedząc, które są wygenerowane.
  Mierzymy MAE między celem a wyceną wspinaczy i porównujemy z MAE dla benchmarków. Potrzebny dostęp do
  MoonBoard 2016 (Grzesiek ustala ściankę). Liczby tras to propozycja.

## 3. Wideo + model: bety i ocena przejścia względem wzorca

* Z nagrań (`schemas/video-analysis.schema.json`) odczytujemy **prawdziwą kolejność ruchów** (`stats.hand_sequence`:
  która ręka, który chwyt, kiedy). To bety, których dane z MoonBoard nie zawierają.
* Bety służą dwóm celom: (1) cechy sekwencyjne dla oceniarki, jak w BetaMove/GradeNet, ale z prawdziwych przejść zamiast
  heurystyki; (2) **ocena przejścia 0–100% względem wzorca**. Sekwencję i czasy użytkownika wyrównujemy do bety wzorcowej
  (np. DTW na sekwencji chwytów + kara za błędy i postoje z aspektów 2–3) i mapujemy na skalę 0–100.
* Wymaga to kilku wzorcowych przejść na trasę. Proponujemy zacząć od 5 popularnych benchmarków 6B+–6C+.

## 4. Proponowany podział pierwszych zadań (6 osób)

| osoba | pierwsze zadanie | na czym bazuje |
|---|---|---|
| Jakub | pipeline wideo: MediaPipe → punkty dłoni → homografia → `detect_contacts` → JSON; pilot na 3–5 nagraniach (`docs/3-aspekty.md`) | `src/climbvision/video/`, mapa boardu |
| Grzesiek | nagrania według `docs/instrukcja-anotacji.md` (pierwsze ~20 filmów), anotacja razem z drugą osobą, potem testy E2E aplikacji i organizacja ślepego testu tras | schemat JSON, szablon CSV |
| ZP | oceniarka v2: etykiety społeczności (`user_grade`), ręczne atrybuty chwytów, analiza błędów, wizualizacje wyników | `results/`, `src/climbvision/experiments/` |
| Magda | backend: API `predict()` + baza (użytkownicy, filmy, analizy jako JSON zgodny ze schematem), profil użytkownika | `climbvision.predict`, schemat JSON |
| Szymon | frontend: wgrywanie filmu, widok analizy (sekwencja na grafice boardu, postoje, błędy), wykres postępu z ≥ 2 filmów | schemat JSON, mapa boardu (`wall_cm`) |
| Tsimafei | CI (GitHub Actions: `pytest` + `climbvision-pipeline --fast`), Docker, wdrożenie, UX widoków; ręczna anotacja typów chwytów razem z ZP lub Grześkiem | repo, `board/README.md` |
