# Instrukcja nagrywania i anotacji (produkt B)

Dla osoby nagrywającej (Grzesiek) i anotatorów. Definicje aspektów: [`3-aspekty.md`](3-aspekty.md). Format wyniku:
[`schemas/video-analysis.schema.json`](../schemas/video-analysis.schema.json). [WU] = The Way Up
([arXiv:2505.12854](https://arxiv.org/abs/2505.12854)), [N] = [`docs/notatki/wayup-notes.md`](notatki/wayup-notes.md).
Wartości oznaczone **propozycja** to nasze założenia do sprawdzenia na pilocie.

## 1. Zgody i prywatność

* Nagrywamy **tylko członków zespołu**, każdego po podpisaniu pisemnej zgody. Zgoda opisuje cel, zakres, miejsce
  przechowywania, brak publikacji i prawo do wycofania. Nie nagrywamy osób trzecich i nie pobieramy cudzych filmów.
  Na nagrywanie zgadza się też obsługa ściany.
* W plikach używamy tylko pseudonimów (`climber-01`, `annotator-01`). Lista pseudonimów i zgody leżą poza repo.
* Wideo trzymamy na prywatnym dysku zespołu, nigdy w repo.

## 2. Nagrywanie

| | ClimbVision | The Way Up |
|---|---|---|
| mocowanie | statyw, stały kadr przez całą sesję, bez zoomu, stabilizacja wyłączona | GoPro z ręki + stabilizacja w DaVinci Resolve (§3.1, §3.3) |
| pozycja | przed boardem, na osi kolumny F, oś obiektywu możliwie prostopadle do płyty; na start 4 m od płyty, 1,5 m wysokości (**propozycja**), zmierzone wartości wpisujemy w `camera` | 90° do pionowej ściany, wybrane z 3 testowanych pozycji (§3.1) |
| kadr | cała płyta (244 cm, 3 panele po 122 cm) z kickboardem (37 cm) i marginesem na kończyny (`board/README.md`) | cała droga w pionowym kadrze (§3.1) |
| jakość | ≥ 1920×1080, **60 fps**, stała liczba klatek, kadr poziomy (**propozycja**) | nagrane 3840×2160 przy 50 fps; anotacje na 720×1280 przy 25 fps (§3.1, §3.3) |
| druga kamera (opcja) | z boku i z przodu (`front_left`/`front_right`), synchronizacja klaśnięciem, osobny plik i homografia | kamera na piersi odrzucona, bo plątała się w linę (§3.1) |
| światło, ubiór | równe światło, bez okien i lamp w kadrze, zablokowana ekspozycja i ostrość; ubranie kontrastujące z płytą, odsłonięte nadgarstki | ciemne ubranie testowane bez podanego wyniku (§3.2) |

Przy przewieszeniu 40° kamera stoi przed boardem pochylona w górę. Homografia nadal działa, bo płyta jest płaszczyzną.

**Przed każdą sesją i po każdym poruszeniu kamery:** (1) ustawić i zablokować kadr; (2) nagrać kilka sekund pustej płyty,
z tej klatki liczymy homografię; (3) zapalić problem na LED-ach i pokazać kartkę z `video_id`; (4) wypełnić
`<video_id>.meta.json` według [`annotation-meta.example.json`](../schemas/examples/annotation-meta.example.json):
`video`, `board` (`moonboard2016`, `board_map_version` `1.0.0`, homografia, kąt), `climber`, `problem` (start/środek/top
z aplikacji albo `data/processed/problems.csv`), `source`; (5) po nagraniu sprawdzić stałe fps
(`ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,avg_frame_rate -of csv=p=0 plik.mp4`). Przy zmiennym
fps konwertujemy plik: `ffmpeg -i plik.mp4 -vf fps=60 plik_cfr.mp4`.

**Homografia (obraz → ściana w cm).** Na klatce pustej płyty zaznaczamy środki (śruby) czterech chwytów narożnych:
`A5`, `K5`, `A18`, `K18` (`method: "hold_points"`), oraz ≥ 2 chwyty kontrolne na środku płyty (**propozycja**).
Można też użyć narożników siatki `A1`, `K1`, `A18`, `K18` (`four_corner`). `Board.xy_cm` zna także puste pola.
Dioda LED problemu świeci 10 cm pod śrubą chwytu, więc też może być punktem kontrolnym. Błąd na punktach kontrolnych
(`reprojection_error_cm`) musi być wyraźnie mniejszy niż 10 cm, czyli próg dopasowania ręki do chwytu.

```python
import numpy as np
from climbvision.board import load_board
from climbvision.video.contacts import estimate_homography, image_to_wall
b = load_board()
ref = {"A5": (px, py), "K5": (px, py), "A18": (px, py), "K18": (px, py)}   # piksele z klatki pustej płyty
ctrl = {"F5": (px, py), "G13": (px, py)}                                    # chwyty kontrolne
H = estimate_homography(np.array(list(ref.values())), np.array([b.xy_cm(h) for h in ref]))
err = np.hypot(*(image_to_wall(H, np.array(list(ctrl.values()))) - np.array([b.xy_cm(h) for h in ctrl])).T)
```

## 3. Definicje dla anotatora

Czas w sekundach od pierwszej klatki: `t = klatka / fps`, klatki liczone od 0.

| pojęcie | reguła | zapis |
|---|---|---|
| kontakt (ręka lub stopa) | „A hold was considered in use when the climber intentionally touched it. Incidental contact was not annotated” [WU §3.4]. Anotujemy tylko faktyczne użycie, nie muśnięcie | wiersz `contact`: `limb`, `hold_id`, `t_start`, `t_end` |
| początek / koniec | początek: „actively grasped or stepped on”, koniec: „released or stepped off” [WU §3.4]; `t_end` = ostatnia klatka z kontaktem (**propozycja**) | `t_start`, `t_end` |
| zasłonięty początek / koniec | szacujemy z ruchu ramienia i tułowia, jak WU (§3.4); pomaga drugi widok | — |
| okluzja | kończyna na chwycie zakryta w > 50% [WU §3.4] | kolumna `occluded_frames`, np. `260-284 310-358` |
| stopa na kickboardzie lub ścianie | WU zapisuje `w` (§3.4) | puste `hold_id`, `notes: kickboard` |
| poprawka chwytu | ta sama ręka puszcza chwyt i wraca na niego w < 1,0 s | dwa wiersze `contact` z przerwą |
| chwyt spoza trasy | celowy kontakt ręki z chwytem spoza problemu | zwykły `contact` z prawdziwym `hold_id` |
| odpadnięcie | utrata kontaktu z boardem przed topem; zeskok po topie się nie liczy | `limb: body`, `event_type: fall`, `t_start` = puszczenie ostatniej ręki |
| top | obie ręce na chwycie topowym (lub po jednej na dwóch topach) | `limb: body`, `hold_id` topu, `event_type: top` |
| postój | wynika z kontaktów (odstęp ≥ 2 s między nowymi kontaktami rąk) | nic nie wpisujemy |

## 4. Narzędzie i konwersja

* **Arkusz** (działa od razu): szablon [`annotation-template.csv`](../schemas/examples/annotation-template.csv) + odtwarzacz
  z przewijaniem klatka po klatce. Kolumny: `t_start,t_end,limb,hold_id,event_type,notes`, opcjonalnie
  `frame_start,frame_end,occluded_frames,confidence`. Separatorem może być przecinek albo średnik, a liczby mogą mieć
  przecinek dziesiętny (eksport z polskich ustawień jest obsługiwany).
  ```bash
  uv run climbvision-video from-csv anotacja.csv --meta <video_id>.meta.json -o <video_id>.json
  ```
* **CVAT / Label Studio** (oś czasu wideo) wygodniej zaznaczają przedziały. Eksport trzeba przekonwertować do CSV
  z szablonu. Konwertera jeszcze nie ma, to zadanie na start. Nazwę narzędzia wpisujemy w `source.tool`.

## 5. Przykład (syntetyczny, nie z nagrania)

Benchmark 20153 „an-easy-problem” (start `F5`, środek `E8 H10 G13 E15`, top `G18`). Fragment szablonu:

```csv
t_start,t_end,limb,hold_id,event_type,notes
1.2,3.4,left_hand,F5,contact,
1.25,4.4,right_hand,F5,contact,both hands share the single start hold
3.55,8.0,left_hand,E8,contact,
4.6,6.2,right_hand,H10,contact,
6.45,9.1,right_hand,H10,contact,regrip: same hand back on H10 after 0.25 s
8.1,10.3,left_hand,G13,contact,
11.2,13.2,body,G18,top,"both hands on the top hold, controlled"
```

Statystyki policzone przez `from-csv` (takie same jak w
[`video-analysis.example.json`](../schemas/examples/video-analysis.example.json)): `n_hand_moves: 6`,
`pauses: {count: 2, longest_s: 3.5, longest_t_start: 4.6, total_s: 5.8}`, `errors: {regrips: 1, off_route_touches: 0,
falls: 0, total: 1}`, `ascent: {duration_s: 10.3, topped: true}`. Dwa kontakty z `H10` z przerwą 0,25 s to jedna wizyta
i jedna poprawka. Odstępy ≥ 2 s między nowymi kontaktami rąk to 2,3 s i 3,5 s.

## 6. Nazwy i miejsce plików (propozycja)

`video_id` = `RRRR-MM-DD_<climber_id>_<problem_id>_a<nr próby>_<widok>`, np. `2026-11-20_climber-01_20153_a1_front`.
Wideo leży na dysku zespołu. `data/video/meta/<video_id>.meta.json`, `data/video/annotations/<annotator>/<video_id>.{csv,json}`,
`data/video/predictions/<model>/<video_id>.json`. Każdy anotator i każdy model ma własny katalog, bo `compare katalog/ katalog/`
łączy pliki w pary po `video_id` i przerywa pracę przy duplikacie.

## 7. Kontrola jakości

1. `uv run climbvision-video validate <pliki>.json` sprawdza schemat, mapę chwytów, kolejność i czasy zdarzeń oraz zgodność
   `stats` z `compute_stats`. Po ręcznej edycji JSON uruchamiamy `climbvision-video finalize <plik>`.
2. Każde `on_route: false` sprawdzamy na nagraniu z LED-ami (czy to prawdziwy chwyt spoza trasy, a nie błąd anotacji).
3. **Podwójna anotacja** 20% filmów (**propozycja**): `uv run climbvision-video compare annotations/<B>/ annotations/<A>/`.
   Każda różnica w sekwencji lub w liczbie poprawek, odpadnięć czy postojów oznacza wspólny przegląd. Uzgodniona wersja
   to ground truth. `mean_onset_error_s` między ludźmi pokazuje, jak dokładnie można wyznaczyć czas kontaktu.

## 8. Zgodność z The Way Up

| The Way Up [N] | ClimbVision |
|---|---|
| `lh` / `rh` / `lf` / `rf` | `limb`: `left_hand` / `right_hand` / `left_foot` / `right_foot` |
| numer chwytu z topo drogi | `hold_id` = pole siatki MoonBoard (inne ściany, nie da się przeliczyć) |
| `w` (ściana) | stopa: `hold_id: null`; ręka na ścianie (4 wiersze w ich danych) nie ma odpowiednika |
| `startFrame`, `endFrame` (25 fps) | `frame_start`, `frame_end`, `t = klatka / fps`, `video.fps = 25` |
| `framesOccluded` (`"a-b, c-d"`) | `occluded_frames: [[a, b], [c, d]]` |
| `bolt_holes.json` (4 punkty + `homography_mat`) | `board.homography` z nazwanymi punktami. W 20 z 21 ich plików dwa górne punkty są zamienione [N] |
| jedyny typ zdarzenia: użycie chwytu | `contact`; `fall` i `top` są tylko u nas |

Dane WU są publiczne: Zenodo, CC BY 4.0, [DOI 10.5281/zenodo.15196866](https://doi.org/10.5281/zenodo.15196866), jeden
`dataset.zip` (20 889 661 515 B) z filmami i adnotacjami. Kodu autorów nie znaleźliśmy [N].
