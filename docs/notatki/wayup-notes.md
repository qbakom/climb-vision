> Notatki robocze z researchu (2026-11-11), skopiowane do repo jako źródło dowodów. Ścieżki `/srv/root/...`, `board-map-sources/`, `board-map-work/`, `zrodla/` itp. odnoszą się do maszyny, na której powstały; skrypty są w `docs/notatki/skrypty/`.

# The Way Up (Maschek & Schedl 2025): notatki dla produktu B (kontrakt analizy wideo)

Stan na 2026-11-11. Zakres: zbiór danych, definicje, format adnotacji, metoda, wyniki, dostępność, mapowanie na nasz format zdarzeń.

## 0. Źródła i oznaczenia

| Skrót | Źródło |
|---|---|
| [P s.N L…] | arXiv:2505.12854v1, https://arxiv.org/abs/2505.12854 ; PDF `/srv/root/climb-vision-lit/2505.12854v1.pdf` (strona N/12), tekst `/srv/root/climb-vision-lit/way-up.txt` (linie L) |
| [CVF] | wersja CVPRW 2025: https://openaccess.thecvf.com/content/CVPR2025W/CVSPORTS/papers/Maschek_The_Way_Up_A_Dataset_for_Hold_Usage_Detection_in_CVPRW_2025_paper.pdf ; kopia `/srv/root/cv-scratch/research/wayup-papers/cvprw2025_wayup_paper.pdf`, supp `.../wayup-papers/cvprw2025_wayup_supplemental.pdf` |
| [Z] | Zenodo API https://zenodo.org/api/records/15196867 ; kopia `/srv/root/cv-scratch/research/wayup-meta/zenodo_record_15196867.json` |
| [ZIP] | spis członków `dataset.zip` (central directory pobrany przez HTTP Range): `/srv/root/cv-scratch/research/wayup-meta/dataset_zip_listing.txt` |
| [RM] | `README.md` z `dataset.zip`: `/srv/root/cv-scratch/research/wayup-sample/README.md` |
| [A1] | `/srv/root/cv-scratch/research/wayup-scripts/analyze_wayup.out.txt` (format, anomalie, statystyki z 68 plików) |
| [A2] | `.../wayup-scripts/check_homography.out.txt` (spójność zapisanych homografii) |
| [A3] | `.../wayup-scripts/check_homography_fixed.out.txt` (homografie po korekcie) |
| [A4] | `.../wayup-scripts/verify_paper_numbers.out.txt` (odtworzenie Tab. 3 i tożsamości metryk) |
| [A5] | `.../wayup-scripts/participants_aggregate.out.txt` (agregaty `participant_form_data.csv`) |

Wersje publikacji:
- arXiv: tylko v1 (19 May 2025), licencja CC BY 4.0, komentarz „accepted at the International Workshop on Computer Vision in Sports (CVsports) at CVPR 2025”. Źródło: https://arxiv.org/abs/2505.12854
- CVPRW 2025, BibTeX CVF: `pages = {6209-6217}` (https://openaccess.thecvf.com/content/CVPR2025W/CVSPORTS/html/Maschek_The_Way_Up_A_Dataset_for_Hold_Usage_Detection_in_CVPRW_2025_paper.html, kopia `wayup-meta/cvf_openaccess_page.html`). Inne serwisy podają inne strony: 6163-6171 (https://mlanthology.org/cvprw/2025/maschek2025cvprw-way/), 6153-6161 + DOI 10.1109/CVPRW67362.2025.00613 (https://pure.fh-ooe.at/en/publications/the-way-up-a-dataset-for-hold-usage-detection-in-sport-climbing/). IEEE Xplore nie sprawdzano, więc strony i DOI IEEE: UNVERIFIED.
- Numeracja tabel arXiv → CVF: Tab. 4 → supp Tab. S1; Tab. 5 → Tab. 4; Tab. 6 → Tab. 5. Wartości porównałem wyrywkowo (Tab. 2–6, 1.51/1.20, 0.5 s, tIoU, FPS, „73.8%”): zgodne [CVF]. Dalej używam numeracji arXiv.

## 1. Zbiór danych

| Cecha | Wartość | Źródło |
|---|---|---|
| Wideo | 22 (11 sesji × 2 drogi) | [P s.3 L123], [ZIP] |
| Wspinacze | 10; 5 K / 5 M; wzrost 156–183 cm (śr. 173.5); wiek 18–54; uczestnik nr 2 nagrany 2× (p2a, p2b), raz w czarnym ubraniu | [P s.4 L152–156], [A5] |
| Doświadczenie | od pierwszego razu do >15 lat; w formularzu przedziały do „more than 10 years”; wszyscy „gym” | [P s.4 L153–155], [A5] |
| Drogi | `orange` 4c (same klamy, krótkie ruchy, chwyty blisko); `green` 5a (klamy + 2 slopery/krawądki u góry, dłuższe, dynamiczne ruchy) | [P s.3 L129–134] |
| Chwyty na drodze | orange: id 0–30 (31 bboxów, 14 `isFoothold`); green: id 0–21 (22 bboxy, 9 `isFoothold`) | Fig. 1 [P s.3], [A1] |
| Ściana | hala, wysokość 8.5 m, 0° (pion), auto-belay | [P s.3 L128; s.4 L146], [RM] |
| Kamera | 1× GoPro Hero 9, z ręki (handheld), pod kątem 90° do ściany, tryb portretowy | [P s.3 L135–136; s.4 L143], [Z] `ac:captureDevice` |
| Pozycje v1/v2/v3 | testowane 3 pozycje (Fig. 2), wybrana v1 = na wprost ściany. Z rysunku: v2, v3 bliżej ściany i coraz bardziej z boku (prawa strona). Odległość i wysokość kamery: nie podano (UNVERIFIED) | [P s.4 Fig. 2, L140] |
| Test 2 kamer | kamera z tyłu + kamera na klatce piersiowej; odrzucone: „the chest-mounted camera often became tangled in the auto belay rope” | [P s.4 L144–148] |
| Oryginał | 3840x2160, 50 FPS (`*_large.mp4`) | [P s.4 L143, L168–169], [RM] |
| Wersja z adnotacjami | 720×1280 (portret), 25 FPS (`*.mp4`) | [P s.4 L164], [RM] |
| Preprocessing | wycięte przygotowanie i opuszczanie; usunięte audio; stabilizacja DaVinci Resolve 18.6 (perspective mode, camera lock); rozmycie twarzy osób postronnych | [P s.4 L164–172] |
| Czas | łącznie 1546.52 s, śr. 70.30 s/wideo | [P s.6 L257] |
| Czas green | suma 931.6, śr. 84.69, SD 37.46, min 51.2, max 188.24 s | [P s.6 Tab. 2] |
| Czas orange | suma 614.92, śr. 55.90, SD 14.74, min 38.64, max 88.48 s | [P s.6 Tab. 2] |
| Użycia chwytów | 940 (ręce 481, stopy 459); green 496, orange 444 | [P s.6 Tab. 3] |
| Śr. czas użycia | 5.27 s (ręce 5.55, stopy 4.97) | [P s.6 Tab. 3] |
| Śr. okluzja użycia | 26.98 % (ręce 50.53, stopy 2.19) | [P s.6 Tab. 3] |
| Warunki | 4 dni; raz tłok w hali (ruch w tle); w 1 nagraniu brak 2 pierwszych ruchów | [P s.4 L158–159] |
| Zgody | „All participants provided informed consent for filming and dataset publication.” | [P s.4 L159–160] |
| Prywatność | twarze osób niebiorących udziału rozmyte; Zenodo: `bystander anonymization`. Czy twarze uczestników są zamazane: UNVERIFIED (wideo nie oglądane) | [P s.4 L167–168], [Z] |
| Licencja danych | CC-BY-4.0 (`metadata.license.id: "cc-by-4.0"`), `access_right: open` | [Z] |

Sprawdzenia własne:
- Tab. 2 to dokładnie `max(endFrame)/25` każdego wideo (suma, średnia, min, max, SD z próby; orange SD 14.73 vs 14.74) [A1]. Czyli długość klipu = koniec ostatniej adnotacji.
- Tab. 3 odtwarza się z 940 wierszy CSV (rozbieżności w §3.7) [A4].
- Notatki z nagrań w `participant_form_data.csv`: u nr 5 osoby przechodzą przed kamerą („orange route: frames 1295-1351, green route: frames 1820-1910”; fps tych klatek nie podano, UNVERIFIED); u nr 8 „video recording starts late for orange route” (pasuje do braku 2 ruchów, przypisanie UNVERIFIED) [A5].

## 2. Definicje (cytaty)

| Pojęcie | Cytat / fakt | Źródło |
|---|---|---|
| Użycie (contact) | „A hold was considered in use when the climber intentionally touched it. Incidental contact was not annotated, such as briefly brushing a hold while reaching for another.” | [P s.5 L208–210] |
| Etapy | Fig. 3: „(a) not touched”, „(b) touched”, „(c) used”; „Only in the case of (c) was the hold annotated as used.” | [P s.5 L191–194] |
| Start | „The start frame was defined as the moment the climber actively grasped or stepped on the hold.” | [P s.5 L210] |
| Koniec | „The end frame was marked when the hold was released or stepped off.” | [P s.5 L211–212] |
| Okluzja na starcie/końcu | „If the extremity was occluded at the start or end of a hold’s use, body movement was analyzed to estimate when contact was made or released.” | [P s.5–6 L212, L243] |
| Okluzja | „listing frame ranges where the extremity on a hold was more than 50 % covered by other body parts, primarily occurring for hands.” | [P s.6 L243–244] |
| Kończyny | „The first letter denotes the side (l for left, r for right), while the second letter indicates the extremity (h for hand, f for foot). Thus, this leads to 4 possible variants (lh, lf, rh, rf).” Czyli ręce i stopy | [P s.5 L203–205] |
| Id chwytu | „Each hold in both routes was annotated and assigned a unique identifier”; „The hold corresponds to the hold identifier from the route topo.” | [P s.5 L199, L205] |
| Ściana | „If the climber used the wall instead of a designated hold, a w was recorded as a placeholder for the hold number.” README: „a _w_ mwans [sic] that the climber was actively using the wall without a hold to get higher.” | [P s.5 L205–206], [RM] |
| Czas użycia | „the duration (start and end in frames)”; README: „NOTE: The frame numbers are for the videos at 25 FPS!” | [P s.5 L202], [RM] |
| Kolejność użycia | deklarowana („usage order”), ale w plikach nie ma osobnego pola; kolejność wynika z `startFrame`, a 5 wierszy łamie porządek chronologiczny | [P s.1 L18], [A1] |
| Footholds | „Since distinguishing dedicated footholds may be relevant, each hold also specifies this information.” | [P s.6 L246] |

Przypadki bez reguły w artykule (stan w danych):
- Kilka kończyn na jednym chwycie: dozwolone, osobne wiersze (np. p1/orange: `lh 4` i `rh 4` od klatki 260) [`wayup-sample/p1/orange_holdUsage.csv`].
- Ta sama kończyna na 2 chwytach naraz: 1 przypadek (p1/green `lh 19` 3356–3612 i `lh 20` 3534–3876) [A1].
- Czy klatka końcowa jest włączna: nie podano (UNVERIFIED). Artykuł liczy czas jako (end−start)/25, tak odtwarza się Tab. 3 [A4].
- Chwyt 0: na Fig. 1 to szeroki prostokąt przy dolnej krawędzi. W danych ma bbox szerokości do 279 px, `isFoothold: true`, używają go tylko stopy (lf 19, rf 16), a w układzie ściany leży na Y≈−3, czyli pod dolnym rzędem otworów [A1], [A3]. Interpretacja własna: podłoże/start z ziemi (UNVERIFIED, autorzy tego nie definiują).

## 3. Proces adnotacji i dokładny format plików

### 3.1 Proces
- Adnotator: „an experienced climbing coach with a background in competition climbing”. Jedna osoba, zgodności między adnotatorami nie raportowano [P s.5 L198–199].
- Narzędzie do adnotacji: nie podano (UNVERIFIED). Koszt czasowy: nie podano (UNVERIFIED).
- Bboxy chwytów są osobne dla każdego wideo („As the camera position varies slightly across recordings…”) [P s.6 L245–246]. Centrum tego samego chwytu przesuwa się między wideo maks. o 97/122 px (green x/y) i 146/106 px (orange) [A1].

### 3.2 Pliki w katalogu `p<ID>/` (`<route>` ∈ {`green`,`orange`}) [RM], [ZIP]

| Plik | Zawartość | Rozmiar [ZIP] |
|---|---|---|
| `<route>.mp4` | 720×1280, 25 FPS; „Annotations are for these videos.” | 13 171 886 – 64 888 492 B |
| `<route>_large.mp4` | 4K, 50 FPS; „Annotations have to be converted to work with these videos.” (wzoru nie podano) | 475 528 729 – 2 435 922 126 B |
| `<route>_holdUsage.csv` | interwały użycia chwytów | 678 – 1 446 B |
| `<route>_routeAnnotation.json` | bboxy chwytów (px) + `isFoothold` | 2 308 – 3 256 B |
| `<route>_bolt_holes.json` | homografia + punkty referencyjne | 452 – 467 B (p2a/green: 41 318 B) |

Konwersja na 4K/50 FPS: artykuł mówi tylko, że adnotacje „can be transformed” [P s.4 L169–170]. Naiwna konwersja (klatka×2, xy×3) zadziała tylko przy identycznym przycięciu i stabilizacji `_large.mp4`, czego nie sprawdzono (UNVERIFIED).

### 3.3 `<route>_holdUsage.csv`
- README: „_limb holdId | startFrame | EndFrame | occlusionRanges_” [RM].
- Faktyczny format we wszystkich 22 plikach [A1]:
  - CSV z separatorem `,` i końcami linii CRLF.
  - Nagłówek `p1,startFrame,endFrame,framesOccluded`. Pierwsza komórka to id katalogu uczestnika, a nie nazwa pola.
  - Kolumna 1: `"<limb> <holdId>"` w jednej komórce, oddzielone spacją. `limb` ∈ {`lh`,`rh`,`lf`,`rf`}, `holdId` = liczba (indeks z topo) albo `w`.
  - Kolumny 2–3: `startFrame`, `endFrame`, liczby całkowite, klatki wideo 25 FPS. Numeracja najpewniej od 0, bo wiele plików zaczyna się od 0.
  - Kolumna 4: `framesOccluded` pusta, `a-b` albo w cudzysłowie lista `"a-b, c-d"` (spacja opcjonalna). Wszystkie zakresy mieszczą się w [start, end].
- Przykład: p1/orange, pierwsze 4 wiersze, identyczne z Tab. 1 artykułu [P s.5]:
```
p1,startFrame,endFrame,framesOccluded
rh 4,0,208,"0-47,123-208"
lh 4,260,358,"260-284, 310-358"
rh 4,260,382,"260-332, 339-382"
lf 0,292,465,
```
  Wiersz 1: prawa ręka na chwycie 4 w klatkach 0–208 (0–8.32 s przy 25 FPS), ręka >50 % zasłonięta w klatkach 0–47 i 123–208.
- Anomalie [A1]:
  - 3 wiersze bez spacji: `lh2` (p1/green l.3), `lh4` i `lh6` (p4/orange l.5–6).
  - 31 wierszy z `w`: rf 19, lf 8, lh 3, rh 1.
  - 1 wiersz `lf (wrong hold),854,864,` (p4/green l.27), wliczony do 940 w Tab. 3 [A4].
  - 5 wierszy poza kolejnością chronologiczną.

### 3.4 `<route>_routeAnnotation.json`
- Schemat z README: `{"holds":[{"topLeftCorner": {"x": [x1], "y": [y1]}, "bottomRightCorner": {"x": [x2], "y": [y2]}, "isFoothold": [bool]}, ...]}`, „(0,0) is in the top left corner of the image.”, piksele wideo 720×1280 [RM].
- Id chwytu = indeks w tablicy `holds`, pola `id` brak. Liczba elementów 31/22 daje id 0–30/0–21 z Fig. 1, a wszystkie id użyte w CSV mieszczą się w zakresie [A1].
- Wektor `isFoothold` jest identyczny we wszystkich 11 nagraniach danej drogi [A1].
- Rozmiar bboxów: szerokość med. 23 px (green) / 16 px (orange), wysokość med. 20 / 17 px, chwyt 0 do 279 px szerokości [A1].
- Przykład (p1/orange, element 4 = chwyt 4): `{"topLeftCorner": {"x": 365, "y": 807}, "bottomRightCorner": {"x": 389, "y": 830}, "isFoothold": false}`

### 3.5 `<route>_bolt_holes.json` (homografia, kalibracja 4-narożnikowa)
- README: „This file stores the homography matrix associated with the recording and the image and world coordinates used to compute it.” [RM]
- Artykuł: testowano siatkę 350 otworów montażowych. 4 narożniki dały średni błąd „1.51 pixels”, a pełne 350 punktów „1.20 pixels”, więc wybrano 4 narożniki. Dystorsji nie korygowano, bo homografia była wystarczająca dla płaskiej ściany [P s.6 L247–254].
- Pola w 21 z 22 plików [A1]:
  - `img_coords`: 4×[x,y] w px wideo 720×1280.
  - `world_coords`: 4×[X,Y,Z] = (0,0,0), (135,0,0), (0,510,0), (135,510,0).
  - `homography_mat`: 3×3, mapuje obraz → płaszczyznę ściany. Reprojekcja 4 punktów daje błąd 0.000.
- Wyjątek: `p2a/green_bolt_holes.json` ma 350 par punktów i nie ma `homography_mat` [A1].
- Jednostki świata nie są podane. Siatka 10×35 z krokiem 15 (X 0–135, Y 0–510, Z=0) wskazuje na cm (UNVERIFIED) [A1].
- Przykład (p1/green, jedyny plik z poprawną kolejnością punktów):
```json
{"img_coords":[[202.0,1029.0],[543.0,1025.0],[258.0,77.0],[477.0,91.0]],
 "world_coords":[[0.0,0.0,0.0],[135.0,0.0,0.0],[0.0,510.0,0.0],[135.0,510.0,0.0]],
 "homography_mat":[[0.6126246161,0.0360367421,-160.8319801016],[-0.0063841624,-0.5442498440,561.3226902461],[-0.0001188389,0.0005960060,1.0]]}
```
- **Błąd w danych (analiza własna):**
  - W 20 z 21 plików z `homography_mat` (wszystkie poza p1/green) dwa górne `img_coords` są zamienione względem `world_coords`, przez co czworokąt się przecina („bow-tie”).
  - Zapisane macierze to dokładnie `cv2.getPerspectiveTransform` liczone na tych punktach [A2].
  - Skutek: rozrzut pozycji tego samego chwytu między nagraniami sięga 525/4786 j. (orange, X/Y), a dla 187/341 centrów chwytów orange mianownik rzutowy jest ujemny [A2].
  - Korekta: zamienić `img_coords[2]↔[3]`, gdy czworokąt jest samoprzecinający, i przeliczyć H. Rozrzut spada wtedy do mediany 1.4/2.3 j. (green) i 1.3/2.9 j. (orange), maks. 4.4/3.1 i 8.1/4.9 j. [A3].
- Liczby 1.51 i 1.20 z artykułu odtworzyłem dokładnie jako średni błąd mapowania obraz→ściana w jednostkach świata, nie w px, na `p2a/green_bolt_holes.json` (4 narożniki vs LSQ na 350 punktach) [A2]. „pixels” w artykule to więc najpewniej jednostki świata (interpretacja).

### 3.6 Pliki globalne [ZIP], [RM], [A5]
- `README.md` (2 407 B).
- `participant_form_data.csv` (1 418 B, 10 wierszy):
  - Kolumny: `Participant ID`, `Age` (przedziały, np. `18-24 years`), `height (in cm)`, `gender`, `For how long have you been climbing?`, `How often do you climb?`, `Do you prefer rope climbing or bouldering?`, `Do you mostly climb in the gym or outdoors?`, `Is there anything else you would like to tell us?`, `notes`.
  - `Participant ID` przyjmuje wartości 1–10, bez a/b.
- `topo_green.png` (6 859 727 B) i `topo_orange.png` (6 959 343 B): topo z id chwytów. Nie pobrane.

### 3.7 Rozbieżności artykuł vs dane
- Tab. 3, „entire dataset / hands / avg. hold occlusion”: artykuł 50.53 %, z CSV 50.63 % (tyle samo daje średnia ważona 46.99 i 54.91) [A4].
- Tab. 3, „hands avg. usage duration (entire)”: artykuł 5.55 s, z CSV 5.5595 s (kwestia zaokrąglenia) [A4]. Pozostałe komórki Tab. 3 są zgodne.
- Tekst: YOLOv8 dla rąk „73.8%” [P s.10 L442], a Tab. 5: 73.9 % [P s.9].
- Nazwy uczestników: artykuł `p01…p10`, `p02a/b`; katalogi `p1…p10`, `p2a/b`; formularz `1…10`.

## 4. Metoda i wyniki

### 4.1 Modele i implementacja
| Model | Wariant | Rozmiar | Punkt stopy | Źródło |
|---|---|---|---|---|
| MediaPipe heavy | `pose_landmarker_heavy` | 29.2 MB | palce (toe) | [P s.7 L298–299, Fig. 4a] |
| YOLOv8-pose X | `yolov8x-pose` | 132 MB | tylko kostka (ankle) | [P s.7 L299, Fig. 4b] |
| ViTPose L | `vitpose-l-coco_25` (easy_ViTPose) | 1.14 GB | palce (toe) | [P s.7 L299, L315] |
- Trzy modele wybrano po „preliminary evaluation” modeli z ref. 20–24 (AlphaPose, OpenPose, YOLOv8, ViTPose, MediaPipe) [P s.7 L298; s.12].
- easy_ViTPose: https://github.com/JunkyByte/easy_ViTPose (w artykule literówka „github.co/…”). `coco_25` to „coco dataset + feet”, wyjście `(25, 3)`, licencja Apache-2.0 według GitHuba. Dokładne nazwy punktów stopy: UNVERIFIED.
- MediaPipe Pose Landmarker zwraca 33 punkty: `left/right_wrist` 15/16, `left/right_index` 19/20, `heel` 29/30, `foot_index` 31/32 (https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker). Który punkt artykuł nazywa „toe”: UNVERIFIED.
- Środowisko: Python 3.10.7, CUDA 12.3, PyTorch 2.1.2+cu121, OpenCV 4.8.0.76. Laptop z GTX 1050 (4 GB VRAM), 8 GB RAM, i7-8750H. Wejście: wideo 720×1280 / 25 FPS [P s.7 L301–306].

### 4.2 Dopasowanie kończyny do chwytu
- Ręka: prostokątny obszar zainteresowania (AABB) wyśrodkowany na nadgarstku, bo „hand placement on a hold can extend in any direction from the wrist” [P s.7 L280–281].
- Stopa: obszar rozszerzony w dół. Przy punkcie palców wystarcza mały margines. Przy samej kostce stosują duży obszar przesunięty w dół („toe positions never exceeded ankle height”) [P s.7 L281–288].
- Kryterium: przecięcie obszaru z bboxem chwytu z `routeAnnotation.json` [P s.6 L265–266; s.7 L279].
- Wielkości marginesów i progi odległości: nie podano liczbowo (UNVERIFIED).
- Minimalny czas: „The detected overlap must persist for at least 0.5 seconds (12.5 frames)”. Próg dobrany empirycznie spośród 0–2 s [P s.7 L289–292].
- Koniec użycia: „A hold is considered unused when the last overlapping limb is moved.” [P s.7 L292]
- Drgania detekcji: „if a new overlap is detected for a hand or foot that matches a detection from a previous frame, the previous timestamp is used for the 0.5-second threshold instead of restarting from the current frame.” [P s.7 L293–295]
- Odporność: obraz przycięty do obszaru chwytów z marginesem; przy braku detekcji używane są poprzednie keypointy [P s.7 L309–312].

### 4.3 Metryki
- TP: „a hold that was correctly recognized as used”. FP: rozpoznany, ale nieużyty. FN: użyty, ale nierozpoznany. TN pominięte [P s.8 L330–334].
- TP wymaga, by zakres czasu detekcji nakładał się na GT (tIoU>0). Drugi wariant: tIoU>0.5 [P s.8 L335–336, L365–368].
- tIoU = |Tp ∩ Tg| / |Tp ∪ Tg| [P s.8 L359–363].
- Raportowane osobno dla rąk i stóp, per droga (Tab. 5) i per wideo (Tab. 4). Do tego średnie tIoU, czas na klatkę i liczba klatek bez detekcji [P s.8 L327–328, L368–369].
- Wzór „accuracy” bez TN nie jest podany. Z liczb wynika accuracy = TP/(TP+FP+FN): tożsamość A = 1/(1/S+1/P−1) zgadza się we wszystkich 36 komórkach Tab. 5–6 z odchyłką maks. 0.08 pp [A4].
- Jednostka dopasowania jest niejednoznaczna: definicja mówi o chwycie („a hold…”), ale zapisywano „detected hold-limb combinations” [P s.8 L323, L330] (UNVERIFIED).

### 4.4 Wyniki
tIoU>0, Tab. 5 [P s.9] (%):

| Model | Acc | Sens | Prec | Acc ręce | Acc stopy | Acc orange | Acc green |
|---|---|---|---|---|---|---|---|
| ViTPose L | 86.6 | 94.6 | 91.1 | 80.1 | 94.5 | 83.6 | 89.9 |
| YOLOv8-pose X | 75.3 | 95.3 | 78.2 | 73.9 | 76.8 | 70.9 | 80.2 |
| MediaPipe H | 83.5 | 92.6 | 89.5 | 76.6 | 91.9 | 80.3 | 87.0 |

tIoU>0.5, Tab. 6 [P s.9] (%):

| Model | Acc | Sens | Prec | Acc orange | Acc green |
|---|---|---|---|---|---|
| ViTPose L | 69.3 | 75.7 | 89.1 | 68.0 | 70.6 |
| YOLOv8-pose X | 62.8 | 79.7 | 74.7 | 59.4 | 66.3 |
| MediaPipe H | 68.2 | 75.7 | 87.3 | 64.6 | 71.8 |

- Średnie tIoU: ViTPose 0.70, MediaPipe 0.71, YOLOv8 0.73 [P s.9 L424].
- Szybkość na GTX 1050: MediaPipe 0.12 s/klatkę (8.19 FPS), YOLOv8 0.15 s (7.06 FPS), ViTPose 0.25 s (4.11 FPS) [P s.9 L426–428].
- Klatki bez pozy: MediaPipe >150 klatek w 3 wideo; YOLOv8 >35 w 2 wideo i 1–15 w 11 wideo; ViTPose 2–10 w 7 wideo [P s.9–10 L429–434].
- Accuracy per wideo (Tab. 4 [P s.8], zakresy z [P s.9 L420–423]):
  - ViTPose: 64.7–95.1 % (orange), 76.9–97.3 % (green).
  - YOLOv8: 50.0–84.3 % / 68.2–91.3 %.
  - MediaPipe: 63.3–95.4 % / 69.8–97.3 %.
- Wnioski autorów [P s.10 L466–471]:
  - ViTPose: najdokładniejszy, ale 2× wolniejszy.
  - MediaPipe: najszybszy, zawodzi przy zasłoniętej głowie.
  - YOLOv8: najsłabszy, bo ma kostkę zamiast palców.

## 5. Trudności opisane przez autorów

| Trudność | Dowód | Co zrobili |
|---|---|---|
| Ręce zasłonięte tułowiem | okluzja rąk 50.53 % vs stóp 2.19 % (Tab. 3); accuracy rąk < stóp we wszystkich modelach (Tab. 5); „Longer occlusions of the hands behind the climber’s upper body frequently lead to detection inaccuracies” [P s.10 L444–445] | zakresy okluzji w adnotacji; kamera na klatce piersiowej przetestowana i odrzucona; jedna kamera prostopadła [P s.4 L144–148] |
| Konwencja szkieletu (nadgarstek zamiast palców dłoni, kostka zamiast palców stopy) | YOLOv8 stopy 76.8 % vs >90 % u pozostałych [P s.10 L439–440] | asymetryczny obszar zainteresowania, większy dla kostki; plan: modele z punktami na palcach („can potentially improve our results significantly”) [P s.10 L483–484] |
| Niestabilna poza wysoko na ścianie | [P s.7 L292–294] | ponowne użycie wcześniejszego znacznika czasu; pamięć ostatnich keypointów |
| MediaPipe gubi pozę, gdy głowa jest schowana (wspinacz patrzy w dół) | >100 kolejnych klatek w 3 przypadkach, accuracy 63.3 / 69.8 / 72.3 % [P s.10 L455–458] | brak; opisane jako trade-off |
| Przypadkowe, krótkie kontakty | [P s.7 L289–291] | próg 0.5 s; kontaktów incydentalnych nie adnotowano |
| Ruch i ludzie w tle | [P s.4 L158–159] | crop do obszaru chwytów; rozmycie twarzy |
| Kamera z ręki | [P s.6 L245] | stabilizacja w DaVinci; bboxy i homografia osobno dla każdego wideo |
| Dystorsja obiektywu | [P s.6 L248–249] | brak kalibracji, homografia uznana za wystarczającą |
| Precyzja czasu | tIoU>0.5 wyraźnie gorsze (Tab. 6). Według autorów powód to mało przetwarzanych klatek [P s.10 L459–463] | brak |
| Doświadczenie wspinacza | brak korelacji z accuracy [P s.10 L452–454] | brak |
| Ciemne ubranie | jedna osoba nagrana 2×, raz w czerni [P s.4 L155–156] | wniosku nie podano; który z p2a/p2b jest w czerni: UNVERIFIED |

## 6. Dostępność

### 6.1 Dane
- Publiczne na Zenodo, open access, CC-BY-4.0, wersja `1.0.0`, opublikowane 2025-04-12. Pole `meeting` wskazuje CVsports @ CVPR 2025 [Z].
- DOI z ref. 3 (10.5281/zenodo.15196866) to concept DOI. Rozwiązuje się tak: doi.org (302) → https://zenodo.org/doi/10.5281/zenodo.15196866 → rekord https://zenodo.org/records/15196867, którego version DOI to 10.5281/zenodo.15196867. Sprawdzone 2026-11-11 przez WebFetch i Zenodo API (`/api/records/15196866` → 302 → `/api/records/15196867`, kopia `wayup-meta/zenodo_api_15196866_redirect.html`).
- Rekord ma jeden plik: `dataset.zip`, 20 889 661 515 B, md5 `a46cbca826a7f28ab591a4900ce5a1c9` [Z].
- Zawartość zipa: 125 wpisów, czyli 11 katalogów i 114 plików [ZIP]:
  - w korzeniu `README.md`, `participant_form_data.csv`, `topo_green.png`, `topo_orange.png`;
  - katalogi `p1 p2a p2b p3 p4 p5 p6 p7 p8 p9 p10`, w każdym 10 plików (§3.2).
  - Sumy rozmiarów: 22× wideo 720p = 532 497 012 B; 22× 4K = 20 353 465 415 B; 68 plików adnotacji i metadanych = 138 040 B; 2× PNG = 13 819 070 B (`wayup-meta/dataset_zip_central_directory.json`).
- Co pobrałem: tylko 68 plików adnotacji i metadanych (`*_holdUsage.csv`, `*_routeAnnotation.json`, `*_bolt_holes.json`, `README.md`, `participant_form_data.csv`) do `/srv/root/cv-scratch/research/wayup-sample/`.
  - Metoda: HTTP Range na publicznym pliku Zenodo (central directory + pojedyncze pliki, CRC32 sprawdzone).
  - Wideo i PNG nie pobrane. Każde żądanie mogło zaciągnąć do ~1 KB cudzych bajtów; zostały odrzucone w pamięci.
  - Skrypt `wayup-scripts/zipfetch.py`, log `wayup-scripts/zipfetch_fetch.log`.

### 6.2 Kod autorów
- Nie znaleziono publicznego kodu (stan 2026-11-11). Sprawdzone:
  - strona arXiv, mlanthology, Pure FH OÖ, Zenodo: brak linku do kodu;
  - GitHub API search: `hold usage climbing` i `climbing hold usage detection` dają 0 wyników, `maschek` nie daje repo o wspinaczce;
  - repo użytkownika https://github.com/schedldave (profil „David C. Schedl”, 40 repo): nic powiązanego;
  - repo użytkownika https://github.com/MaschekAnna (3 repo): nic powiązanego, a tożsamość z autorką jest UNVERIFIED.

### 6.3 Repozytoria stron trzecich (nie od autorów; README czytane 2026-11-11)
- https://github.com/zongyang078/HoldOn (MIT):
  - wspólny format zdarzeń „(video_id, limb, hold_id, start_frame, end_frame, score)”;
  - używa tylko wersji 720p/25 FPS;
  - „The Way Up camera intrinsics are unknown”;
  - wyników jeszcze brak („TODO”).
- https://github.com/vgalizzi/beta (MIT, wczesna faza): planuje ewaluację na The Way Up z tIoU 0.0 i 0.5, wyników brak.

## 7. Mapowanie na nasz format `{t_start, t_end, limb, hold_id, event_type}`

| Way Up | Nasze pole | Reguła |
|---|---|---|
| `startFrame` | `t_start` [s] | `startFrame / 25` (fps adnotacji). Zachować też `frame_start` |
| `endFrame` | `t_end` [s] | `endFrame / 25`. Przyjąć przedział półotwarty [t_start, t_end), zgodny z (end−start)/25 z artykułu [A4]. Włączność w oryginale: UNVERIFIED |
| kol. 1: `lh`/`rh`/`lf`/`rf` | `limb` | `lh→LH`, `rh→RH`, `lf→LF`, `rf→RF`. Parser musi tolerować brak spacji: `^([lr][hf])\s*(\S.*)$` |
| kol. 1: `<int>` | `hold_id` | przy imporcie `wayup:<route>:<int>`; u nas id z mapy MoonBoard 2016 |
| kol. 1: `w` | `hold_id="WALL"`, `event_type="wall_use"` | 31 wierszy |
| chwyt `0` (dolny pas) | `hold_id="FLOOR"` | interpretacja z §2 |
| `(wrong hold)` | odrzucić albo `hold_id="UNKNOWN"` + flaga jakości | 1 wiersz |
| interwał użycia (jedyny typ w Way Up) | `event_type="hold_use"` | |
| `framesOccluded` | nowe pole `occluded: [[t0,t1],…]` [s] | `a/25`, `b/25` |
| kolejność wierszy | pochodne `seq` | sortować po `t_start`, bo pliki nie są w pełni posortowane |
| `routeAnnotation.json` (bbox px, indeks topo) | mapa płyty + opcjonalnie `hold_bbox_px` per wideo | u nas id pozycyjne zamiast indeksu topo |
| `isFoothold` | rola chwytu w problemie (start/mid/end z danych MoonBoard) | reguły dla stóp na MoonBoard: UNVERIFIED |
| `bolt_holes.json` | `calibration.H_img_to_board` (3×3) + `reference_points` | jawnie nazwane narożniki (BL, BR, TL, TR) i jednostki (cm); walidować wypukłość czworokąta, żeby nie powtórzyć błędu z §3.5 |

- Eksport zwrotny do formatu Way Up: `"<limb.lower()> <id>"`, klatki `round(t*25)`, okluzje jako `"a-b, c-d"`. Wymaga zapisu fps i indeksów klatek.
- Żeby nasze GT było porównywalne z Way Up, przejmujemy ich semantykę: start = chwycenie lub stanięcie, koniec = puszczenie lub zejście, kontakty incydentalne pomijamy, okluzja liczona przy >50 %. Ewaluacja tak jak w §4.3 (tIoU>0 i >0.5, osobno ręce i stopy).

Co musimy dodać, bo Way Up tego nie ma:
- Płyta: `board_id` (np. `moonboard2016`), zestawy chwytów (A, B, Original School Holds), kąt 40°, `problem_id`/URL MoonBoard. Źródło: kontekst zadania, w tej notatce UNVERIFIED.
- `hold_id` z naszej mapy MoonBoard 2016: kolumna A–K + rząd 1–18, co odpowiada GradeNet `[x,y]` (x 0–10, y od 0). W `/srv/root/cv-scratch/dl-moonrnn/HoldFeature2016LeftHand.csv` jest 140 chwytów z X 0–10 i Y 1–17. Kody specjalne: `WALL`, `FLOOR`, `UNKNOWN`.
- Czas: `fps_native`, `fps_annotation`, `frame_index_base` (0), konwencja końca przedziału, `video_id`, długość, rozdzielczość, orientacja.
- Kamera: model, tryb obiektywu/FOV, sposób montażu (statyw czy ręka), odległość, wysokość i kąt względem płyty, czy stabilizowano, intrinsics (Way Up ich nie ma, w [ZIP] brak takich plików).
- Kalibracja: H obraz→płyta, nazwane punkty referencyjne (narożniki płyty), błąd reprojekcji, jednostki.
- Pochodzenie: `source` (manual/model), adnotator, narzędzie, wersja, model pozy z wersją i progami (np. 0.5 s), `confidence`.
- Próba: pseudonim wspinacza, `attempt_id`, wynik (top / odpadnięcie).
