# Datasheet: MoonBoard 2016 — trasy i wyceny

Wszystkie liczby w tym pliku pochodzą z `results/data/data_stats.json`, `results/split/split_manifest.json`
i `results/threshold/threshold_metrics.json`. Te pliki generuje `uv run climbvision-pipeline`
(etapy `prepare`, `split`, `datastats`, `threshold`).
Surowych danych nie ma w repozytorium. Każdy pobiera je sam z oryginalnego źródła (`data/raw/`, plik w `.gitignore`).

## 1. Wybór boardu i źródła

| | |
|---|---|
| Board | **MoonBoard 2016**: Hold Set A + Hold Set B + Original School Holds, ściana 40°, siatka 11 kolumn (A–K) × 18 rzędów |
| Dlaczego ten | (1) największy publiczny zbiór tras dla jednego, stałego układu chwytów: 30 642 problemy w pobranym pliku; (2) na tych samych danych i tym samym podziale są wyniki w literaturze: GradeNet (Duh & Chang, [arXiv:2102.01788](https://arxiv.org/abs/2102.01788)) i PointGrade (Stotz i in., [arXiv:2609.17770](https://arxiv.org/abs/2609.17770)), więc możemy porównać się wprost; (3) do tego samego układu są publiczne cechy chwytów: ekspertów GradeNet, oficjalna orientacja z karty ustawienia chwytów i typy CruxCoach (`board/README.md`) |
| Alternatywy | MoonBoard 2024 (Dharma i Fushimi 2026) ma inny zestaw chwytów, a ich dane nie mają licencji (`docs/literatura.md`). Kilter (boardy Aurora) ma regulowany kąt i ok. 1,2 tys. pozycji chwytów; przegląd źródeł jest w `docs/literatura.md` § Źródła danych |
| Źródło plików | repozytorium GradeNet [`jrchang612/MoonBoardRNN`](https://github.com/jrchang612/MoonBoardRNN), commit `f25af6dd163c247e8bc150e612ac232618502031`. Plik `raw_data/moonGen_scrape_2016_final` (sha256 `19c5322b…80318ec`) to dane zebrane ze strony moonboard.com narzędziem [`gestalt-howard/moonGen`](https://github.com/gestalt-howard/moonGen) |
| Licencja | plik `LICENSE` repozytorium MoonBoardRNN to Apache-2.0. Prawa do samych tras (nazwy, układy, wyceny) mają Moon Climbing i autorzy tras; szczegóły w § 6 |
| Data pobrania | `first_downloaded_utc` w `data/raw/download_manifest.json`; nasz przebieg: 2026-11-11 19:53 UTC. Data zebrania danych przez autorów jest w § 6 |
| Pobieranie | `src/climbvision/data/download.py`: 8 plików z przypiętego commita. Każdy plik jest sprawdzany sumą sha256, a niezgodność przerywa pipeline |

## 2. Pola jednej trasy (`data/processed/problems.csv`)

| pole | opis | uwagi |
|---|---|---|
| `problem_id`, `name`, `url` | ID i nazwa z adresu moonboard.com | |
| `start`, `mid`, `end` | chwyty jako pozycje siatki (np. `F5`), rozdzielone `;` | w danych: `[x, y]`, x = 0…10 → A…K, y = 0…17 → rząd 1…18 |
| `grade_font` | wycena (Font) po scaleniu 6B→6B+ | `grade_font_raw` = oryginał |
| `user_grade_font` | wycena głosujących użytkowników (jeśli jest) | 8 929 tras po deduplikacji |
| `repeats` | liczba przejść | mediana 3, 75. percentyl 10, 90. percentyl 25 |
| `is_benchmark` | flaga „benchmark” (wycena zatwierdzona przez Moon) | 365 tras po deduplikacji |
| kąt | zawsze 40° (MoonBoard 2016 ma stały kąt) | brak pola |
| ocena jakości (gwiazdki) | **brak w źródle** | do uzyskania tylko od twórców (`docs/mail-do-tworcow.md`) |
| stopnie | MoonBoard nie oznacza osobno chwytów na stopy | |
| autor trasy | **usunięty**: dane osobowe nie są potrzebne do modelu | |

## 3. Filtry i liczby tras

| krok | tras | źródło liczby |
|---|---|---|
| surowy plik | 30 642 | `raw_problems` |
| odrzucone przy walidacji formatu (ten sam chwyt dwa razy w trasie) | 22 | `rejected` |
| poprawne | 30 620 | `valid_problems` |
| usunięte duplikaty i niemal-duplikaty (ten sam zestaw chwytów; 105 grup, w 26 grupach różne wyceny) | 113 (w tym 67 dokładnych kopii z tymi samymi rolami chwytów) | `duplicates` |
| **po deduplikacji** | **30 507** | `after_dedup` |
| ≥ 1 przejście | 25 016 | `by_threshold` |
| ≥ 5 przejść (**populacja ewaluacji**) | 13 463 | `by_threshold` |
| ≥ 10 przejść | 8 238 | `by_threshold` |
| ≥ 20 przejść | 3 950 | `by_threshold` |

Próg dla treningu wybrano na walidacji: ≥ 2 przejścia, bo dało najmniejsze MAE (`chosen_t_train` w `results/threshold/threshold_metrics.json`; tabela: `results/threshold/threshold_table.md`). Ewaluacja obejmuje trasy z ≥ 5 przejściami,
bo dopiero od tej liczby przejść pojawia się wycena użytkowników. Na części treningowej user grade ma 77 z 3 067 tras
z 3–4 przejściami, 1 518 z 3 770 tras z 5–9 przejściami i 2 351 z 3 103 tras z 10–19 przejściami
(`label_noise` w `results/threshold/threshold_metrics.json`). Wyniki dla progów 1, 10 i 20 też są raportowane.

## 4. Rozkład wycen

| wycena | po deduplikacji | ≥ 5 przejść |
|---|---|---|
| 6B+ | 10 097 | 6 021 |
| 6C | 3 823 | 2 067 |
| 6C+ | 4 607 | 1 531 |
| 7A | 4 031 | 1 465 |
| 7A+ | 3 055 | 816 |
| 7B | 1 545 | 652 |
| 7B+ | 1 620 | 471 |
| 7C | 1 055 | 291 |
| 7C+ | 389 | 110 |
| 8A | 181 | 33 |
| 8A+ | 51 | 4 |
| 8B | 29 | 2 |
| 8B+ | 24 | 0 |

Zbiór jest silnie niezbalansowany: 6B+ to 33% tras po deduplikacji i 45% tras z ≥ 5 przejściami. Klasa większościowa
jest więc mocnym baseline'em dla dokładności dokładnej. Dlatego raportujemy też MAE, ±1 i macro-F1.

## 5. Podział (zamrożony przed pierwszym modelem)

* Stratyfikacja po (wycena × przedział przejść: 0, 1–4, 5–19, ≥ 20), 15% test, potem 15% reszty jako walidacja, seed 2026.
  Kolejność w warstwie wyznacza sha256(seed:sól:id), więc podział nie zależy od wersji numpy ani scikit-learn.
* Grupy duplikatów trafiają w całości na jedną stronę. Usunięte kopie mają stronę reprezentanta w `results/split/duplicates.csv`.
* Liczności: train 22 042, val 3 889, test 4 576 (po deduplikacji); przy ≥ 5 przejściach: 9 727 / 1 717 / 2 019.
* `results/split/test_ids.txt` + `test_ids.sha256`; sprawdzenie: `cd results/split && sha256sum -c test_ids.sha256`.
* Podział trafił do repozytorium w commicie `9e30688` (pierwszy commit), zanim powstał jakikolwiek kod modeli.
  Etap `split` przy każdym uruchomieniu liczy go od nowa i przerywa pracę, jeśli sumy kontrolne się różnią.

## 6. Pochodzenie i warunki użycia

* **Kto i kiedy zebrał dane:** autorzy GradeNet (Duh i Chang, projekt kursu Stanford CS230, wiosna 2020) zmodyfikowaną
  kopią scrapera Selenium z [moonGen](https://github.com/gestalt-howard/moonGen), na zalogowanym koncie moonboard.com.
  Znaczniki czasu renderowania stron zapisane w rekordach wskazują 2020-04-22 10:31 – 2020-04-23 02:00, według zegara serwera
  (`raw_provenance.page_render_time_from_ticks` w `results/data/data_stats.json`). Liczba przejść to stan z tego dnia.
  Źródła: [arXiv:2102.01788](https://arxiv.org/abs/2102.01788) § 3, s. 3; commity `fc77baf` i `8b60fa6` w MoonBoardRNN.
* **Licencja:** Apache-2.0 w MoonBoardRNN obejmuje kod i nie mówi nic o danych. moonGen nie ma licencji.
  README MoonBoardRNN wspomina tylko zgodę autora moonGen na użycie kodu scrapera. Zgody Moon Climbing nie znaleźliśmy.
* **Stanowisko Moon Climbing:** FAQ aplikacji: „Can i have access to the moonboard dataset? No - we do not share our user data.
  Please don't ask!” ([moonclimbing.com/using-moonboard-app](https://moonclimbing.com/using-moonboard-app/)).
  `moonboard.com/robots.txt` zawiera `ai-train=no` z powołaniem na art. 4 dyrektywy (UE) 2019/790.
  Regulaminu aplikacji ani danych nie znaleźliśmy (stan na 2026-11-11, bez logowania).
* **Co z tego wynika dla nas (zasady przyjęte w projekcie):**
  1. Sami nie zbieramy danych z moonboard.com i nie obchodzimy logowania. Używamy wyłącznie zbioru opublikowanego
     publicznie przez badaczy w 2020 r.
  2. Surowych ani przetworzonych danych tras nie umieszczamy w repozytorium. Każdy pobiera je skryptem z oryginalnego źródła.
     W repozytorium są tylko ID problemów (podział, w tym lista 113 usuniętych duplikatów z wyceną i liczbą przejść),
     zagregowane wyniki i 25 przykładów największych błędów w `results/error_analysis/` (ID, link, wycena, chwyty).
     Przewidywania dla pojedynczych problemów (`results/**/*predictions*.csv`) pipeline zapisuje tylko lokalnie.
  3. Dane autorów tras (imię, nazwisko, miasto, kraj, ID konta; 6 815 autorów,
     `raw_provenance.distinct_setters_removed`) usuwamy przy pierwszym wczytaniu (`prepare.py`). Model ich nie potrzebuje.
  4. Użycie wyłącznie dydaktyczno-badawcze, bez celów komercyjnych.
  5. Prośbę do Moon Climbing o brak sprzeciwu (i opcjonalnie świeży, zanonimizowany eksport) przygotowaliśmy w
     [`docs/mail-do-tworcow.md`](../docs/mail-do-tworcow.md). Interpretacji prawnej (np. wyjątku dla badań naukowych,
     art. 3 dyrektywy 2019/790) **nie weryfikowaliśmy**. Do potwierdzenia z opiekunem.
* **Bezpieczeństwo:** pliki źródłowe to pickle Pythona. Wczytujemy je ograniczonym unpicklerem (`SafeUnpickler`), który
  dopuszcza tylko kontenery Pythona i tablice numpy, więc podmieniony plik nie wykona kodu. Każdy plik ma też
  sprawdzaną sumę sha256.

## 7. Znane ograniczenia danych

* Etykieta to wycena widoczna na stronie, czyli wycena autora trasy (dla benchmarków zatwierdzona przez Moon). Wśród tras
  z ≥ 20 przejściami wycena użytkowników różni się od wyceny autora w 18–26% przypadków (zależnie od przedziału przejść;
  `label_noise`). To przybliżony sufit dokładności dokładnej dla każdego modelu uczonego na tych etykietach.
* Brak ocen jakości (gwiazdek), dat dodania i nowszych tras (zrzut z ok. 2020 r.).
* Mało tras w najwyższych wycenach (8A+ i wyżej: 104 po deduplikacji, 6 z ≥ 5 przejściami). Model praktycznie ich nie przewiduje.
