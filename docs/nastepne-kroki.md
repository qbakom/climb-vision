# Następne kroki (produkt D)

## 1. Oceniarka: kolejna iteracja

Punkt wyjścia: DeepSet + CORAL, test MAE 0,678, benchmarki MAE 1,194 (README § Wyniki).

* **Trudne trasy są zaniżane** (od 6C+ średnio o 0,65–1,95 stopnia, `results/error_analysis/`). Do sprawdzenia: wagi klas
  albo koszt błędu w stracie, progi CORAL dobrane pod MAE, osobne metryki dla ≥ 7A.
* **Etykiety:** wycena autora i użytkowników zgadza się w 77,7% tras z ≥ 20 przejściami. Do sprawdzenia: uczenie na
  wycenie społeczności tam, gdzie jest, albo na miękkich etykietach.
* **Hipoteza opiekuna:** ręczna anotacja typu i kierunku 140 chwytów (pole `manual` w mapie) i ponowny pomiar; atrybuty
  pomagają dziś tylko modelowi bez tożsamości chwytów (`results/hypothesis/`).
* **Sekwencja ruchów:** cechy kolejności ruchów (jak BetaMove w GradeNet), docelowo prawdziwe bety z wideo (§ 3).
* **Ocena:** benchmarków w teście jest tylko 67, więc wyniki na nich podajemy z przedziałem ufności (bootstrap).

## 2. Generator tras o zadanej trudności z `predict()`

* **Pętla:** propozycja trasy → `predict(route)` → kara `|E[wycena] − cel|` + kary za łamanie reguł → poprawka.
  Na start przeszukiwanie lokalne (dodaj, usuń albo przesuń chwyt; start w rzędach 2–6, top w rzędzie 18), później model
  generatywny warunkowany wyceną (np. DeepRouteSet z repozytorium GradeNet).
* **Poprawność:** 1–2 chwyty startowe i topowe (`Route.problems()`), tylko chwyty z mapy, żaden ruch dłuższy niż wysoki
  percentyl `max_step` w prawdziwych trasach. Odrzucamy kopie istniejących tras (ten sam `hold_key` albo podobieństwo
  Jaccarda ≥ 0,8, próg do ustalenia) i trasy z płaskim rozkładem `GradePrediction.probabilities`.
* **Ślepy test na boardzie:** np. 10 tras wygenerowanych na 3 poziomach i 10 benchmarków z tych samych wycen, w losowej
  kolejności. Wspinacze wyceniają je, nie wiedząc, które są wygenerowane; porównujemy MAE celu z MAE benchmarków.
  Liczby to propozycja; ściankę z MoonBoard 2016 ustala Grzesiek.

## 3. Wideo + model: bety i ocena przejścia względem wzorca

* Z nagrań odczytujemy **prawdziwe bety** (`stats.hand_sequence`: ręka, chwyt, czas), których dane MoonBoard nie mają.
  Służą jako cechy sekwencyjne oceniarki zamiast heurystyki BetaMove oraz do **oceny przejścia 0–100% względem wzorca**:
  sekwencję użytkownika wyrównujemy do bety wzorcowej (np. DTW) z karami za błędy i postoje z aspektów 2–3.
* Potrzeba kilku wzorcowych przejść na trasę; na start 5 popularnych benchmarków 6B+–6C+.

## 4. Proponowany podział pierwszych zadań (6 osób)

| osoba | pierwsze zadanie | na czym bazuje |
|---|---|---|
| Jakub | pipeline wideo: MediaPipe → punkty dłoni → homografia → `detect_contacts` → JSON; pilot na 3–5 nagraniach (`docs/3-aspekty.md`) | `src/climbvision/video/`, mapa boardu |
| Grzesiek | nagrania według `docs/instrukcja-anotacji.md` (pierwsze ~20 filmów), anotacja razem z drugą osobą, potem testy E2E aplikacji i organizacja ślepego testu tras | schemat JSON, szablon CSV |
| ZP | oceniarka v2: etykiety społeczności (`user_grade`), ręczne atrybuty chwytów, analiza błędów, wizualizacje wyników | `results/`, `src/climbvision/experiments/` |
| Magda | backend: API `predict()` + baza (użytkownicy, filmy, analizy jako JSON zgodny ze schematem), profil użytkownika | `climbvision.predict`, schemat JSON |
| Szymon | frontend: wgrywanie filmu, widok analizy (sekwencja na grafice boardu, postoje, błędy), wykres postępu z ≥ 2 filmów | schemat JSON, mapa boardu (`wall_cm`) |
| Tsimafei | CI (GitHub Actions: `pytest` + `climbvision-pipeline --fast`), Docker, wdrożenie, UX widoków; ręczna anotacja typów chwytów razem z ZP lub Grześkiem | repo, `board/README.md` |
