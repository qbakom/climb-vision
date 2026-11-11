# Trzy aspekty analizy wideo (produkt B)

Kontrakt i detektor bazowy są w kodzie: [`aspects.py`](../src/climbvision/video/aspects.py),
[`contacts.py`](../src/climbvision/video/contacts.py), [`evaluate.py`](../src/climbvision/video/evaluate.py) i
[`video-analysis.schema.json`](../schemas/video-analysis.schema.json). Nagrań i pilota jeszcze nie ma.
Anotator i model zapisują te same zdarzenia: `contact` (kończyna na chwycie), `fall` i `top`. Wszystkie statystyki liczy z nich
jedna funkcja `compute_stats`, więc wynik ręczny i wynik modelu porównuje się 1:1 (`climbvision-video compare`).
[WU] = The Way Up (Maschek i Schedl, [arXiv:2505.12854](https://arxiv.org/abs/2505.12854)), [N] = nasze notatki
[`docs/notatki/wayup-notes.md`](notatki/wayup-notes.md). Liczby spoza kodu i źródeł oznaczono **propozycja** albo **szacunek**.

## Dlaczego te trzy

Na standaryzowanym boardzie chwyty mają stałe, znane miejsca: 140 pozycji z współrzędnymi w cm w
[`board/moonboard2016.json`](../board/moonboard2016.json). Nie trzeba więc wykrywać chwytów na obrazie. WU musiało zaznaczać
ich ramki w każdym filmie (§3.4). Nam wystarczy jedna homografia obraz → ściana na ustawienie kamery. Według WU 4 narożniki
dają błąd 1,51, a 350 punktów 1,20 (§3.4; jednostki: [N]). Wszystkie trzy aspekty sprowadzają się do jednego pytania:
**na którym chwycie jest ręka i od kiedy do kiedy**. Lista chwytów problemu (`problem.start/middle/top`) mówi, co jest topem
i co jest spoza trasy. Nie trzeba niczego trenować: wystarczy gotowy model pozy (MediaPipe, 33 punkty), geometria i progi
nastrojone na pilocie. Techniki (kąty stawów, środek ciężkości) nie mierzymy, bo wymaga 3D.

## Pomiar z wideo (wspólny)

1. **Homografia:** `estimate_homography` z ≥ 4 punktów o znanych `Board.xy_cm` (np. narożniki `A1`, `K1`, `A18`, `K18`),
   raz na ustawienie kamery.
2. **Model pozy** na każdej klatce. Punkt ręki to średnia z nadgarstka, małego i wskazującego palca (MediaPipe 15/17/19 i
   16/18/20). Punkt stopy to pięta i palce (29/31 i 30/32). Przeliczenie na cm: `image_to_wall`.
3. **Kontakty:** `detect_contacts`. Kończyna jest na najbliższym chwycie (`Board.nearest_hold`), gdy jest bliżej niż 10 cm
   (połowa kroku siatki 20 cm), rusza się wolniej niż 20 cm/s (okno 0,2 s) i trwa to ≥ 0,5 s. Próg 0,5 s wypadł w WU
   najlepiej spośród testowanych 0–2 s (§4). Przy 60 fps to 30 klatek „nieruchomej dłoni”.
4. **Zapis:** JSON z `source.kind = "model"`, potem `finalize` (statystyki) i `compare` z anotacją.

Brakuje jeszcze skryptu MediaPipe → punkty → `detect_contacts`, bo `mediapipe` nie jest zależnością, oraz automatycznego
wykrywania `fall` i `top`. To pierwsze zadanie pilota (`docs/nastepne-kroki.md`).

## Aspekt 1: sekwencja chwytów użytych rękami

* **Definicja (dla anotatora):** kontakt to celowe użycie chwytu, od aktywnego chwycenia do puszczenia. Muśnięcie w
  przelocie się nie liczy (definicja WU §3.4). Wizyta to kontakt jednej ręki z jednym chwytem. Wynik: wizyty w kolejności
  rozpoczęcia (`stats.hand_sequence`: `order`, `limb`, `hold_id`, `t_start`, `t_end`, `on_route`).
* **Ground truth:** każdy kontakt każdej ręki to wiersz `contact`, także na chwytach spoza trasy. Dwie ręce na jednym chwycie
  to dwa wiersze.
* **Trudność → obejście:** chwyty leżą co 20 cm (między rzędami 6–7 i 12–13 co 22 cm), a model zwraca punkt przy nadgarstku,
  podczas gdy chwyt trzyma się palcami (WU §4). Ręka może więc trafić na sąsiedni chwyt. Na pilocie mierzymy odległość punktu
  ręki od środka chwytu w anotowanych kontaktach i dobieramy punkt ręki oraz `max_dist_cm`.
* **Metryki:** podobieństwo sekwencji (1 − Levenshtein / długość, z rękami i bez), precyzja i czułość zbioru użytych chwytów,
  precyzja i czułość wizyt (ta sama ręka i chwyt, IoU czasu ≥ 0,5), średni błąd początku kontaktu w s.
  Punkt odniesienia WU (ściana pionowa): MediaPipe heavy, ręce, tIoU > 0: accuracy 76,6%, sensitivity 89,2%, precision 84,4%
  (Tab. 5).

## Aspekt 2: postoje

* **Definicja:** postój to odstęp **≥ 2,0 s** między początkami dwóch kolejnych wizyt rąk, obojętnie której ręki.
  Wynik: liczba postojów, **najdłuższy postój** (s) z momentem rozpoczęcia, łączny czas postojów. Czas na starcie przed
  pierwszym ruchem też się liczy. Powrót ręki na ten sam chwyt po ≥ 1 s (np. po magnezjowaniu) to nowa wizyta.
* **Ground truth:** nic dodatkowego, aspekt wynika z wierszy aspektu 1.
* **Trudność → obejście:** pominięta wizyta skleja dwa odstępy w fałszywy postój. Dlatego wynik czytamy razem z czułością
  wizyt z aspektu 1, a wrażliwość na próg sprawdza `compare --min-pause-s`.
* **Metryki:** błąd bezwzględny liczby postojów, najdłuższego i łącznego czasu.

## Aspekt 3: błędy

* **Definicje:** **poprawka chwytu**: ta sama ręka wraca na ten sam chwyt w czasie < 1,0 s od puszczenia, bez innego chwytu
  po drodze. **Chwyt spoza trasy**: wizyta ręki na chwycie spoza listy problemu; stopy się nie liczą.
  **Odpadnięcie**: zdarzenie `fall`, czyli utrata kontaktu z boardem przed topem.
* **Ground truth:** poprawka to dwa wiersze `contact` z krótką przerwą. `fall` i `top` to wiersze z `limb = body`.
* **Trudność → obejście:** poprawka „w miejscu” może umknąć detektorowi, bo ręka zostaje w promieniu 10 cm. Na pilocie
  liczymy, ile poprawek z anotacji model wykrył, i ewentualnie skracamy okno wygładzania. Błędów jest mało, więc część
  problemów w zbiorze ma być na granicy możliwości wspinacza (**propozycja**).
* **Metryki:** błąd bezwzględny liczby poprawek, odpadnięć i chwytów spoza trasy.

## Trudności wspólne i obejścia

| trudność | dane | obejście |
|---|---|---|
| ręce zasłonięte tułowiem | średnia okluzja użycia chwytu: ręce 50,53%, stopy 2,19% (WU Tab. 3); accuracy MediaPipe: ręce 76,6%, stopy 91,9% (Tab. 5) | druga kamera z boku i z przodu; `occluded_frames` w anotacji, żeby oceniać zasłonięte kontakty osobno |
| poza gubiona, gdy głowa jest schowana | > 100 klatek bez pozy w 3 filmach WU (§5.1) | pilot liczy klatki bez pozy; zapasowo ViTPose (najdokładniejszy w WU, ok. 2× wolniejszy, §5.1) |
| przewieszenie 40° (w WU ściana pionowa, §3.1) | ręka na chwycie jest przed płaszczyzną ściany | kamera możliwie prostopadle do płyty, statyw, stały kadr; po poruszeniu kamery nowa homografia |
| precyzja czasu | wyniki przy tIoU > 0,5 wyraźnie gorsze niż przy tIoU > 0 (WU Tab. 5–6) | 60 fps (**propozycja**; WU liczyło na 25 fps); raportujemy błąd początku kontaktu |
| ubranie, światło, tło | WU nagrało test w ciemnym ubraniu bez podanego wyniku (§3.2); ruch w tle (§3.2) | ubranie kontrastujące z płytą, odsłonięte nadgarstki, równe światło, w kadrze tylko board i wspinacz |

## Ground truth: kto, ile, jak długo (propozycja)

* **Nagrania:** Grzesiek wspina się i nagrywa ze statywu. Nagrywamy tylko członków zespołu, za pisemną zgodą.
  Instrukcja: [`instrukcja-anotacji.md`](instrukcja-anotacji.md).
* **Zbiór ewaluacyjny:** 20 filmów = 5 problemów benchmark × 2 próby × 2 widoki (przód i bok, nagrywane jednocześnie).
  Skala jak w WU (22 filmy). Wspinacz jest jeden, więc wyniki nie uogólniają się na innych wspinaczy.
* **Anotacja:** pozostałe 5 osób po 4 filmy, w arkuszu, konwersja `climbvision-video from-csv`. 20% filmów (4)
  anotuje niezależnie druga osoba, a zgodność liczy `compare`. W WU anotował jeden trener, a zgodności nie podano (§3.4).
* **Czas:** 30–60 min na film z rękami i stopami, czyli 12–24 h łącznie (**szacunek, niezweryfikowane**; zmierzymy na pilocie).

## Pilot (nie odbył się: brak nagrań)

3–5 filmów, 1–2 problemy, przód i bok, w tym jedno odpadnięcie i jeden film w ciemnym ubraniu (**propozycja**). Pilot sprawdza:
(1) czy cały board z kickboardem jest w kadrze i fps są stałe; (2) błąd homografii na ≥ 2 chwytach kontrolnych;
(3) odsetek klatek bez pozy i rozkład `visibility` punktów rąk i stóp; (4) **na próbce klatek** (np. co 30.) ręczną ocenę,
czy punkt każdej ręki i stopy leży na właściwej kończynie (tak / zamiana lewa-prawa / brak), osobno dla rąk i stóp,
przodu i boku; (5) czas pełnej anotacji; (6) strojenie progów `detect_contacts` przez `compare`; (7) decyzje przed
zbiorem ewaluacyjnym: widoki, pozycja kamery, zamrożone progi.
