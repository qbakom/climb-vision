> Notatki robocze z researchu (2026-11-11), skopiowane do repo jako źródło dowodów. Ścieżki `/srv/root/...`, `board-map-sources/`, `board-map-work/`, `zrodla/` itp. odnoszą się do maszyny, na której powstały; skrypty są w `docs/notatki/skrypty/`.

# Źródła danych o wycenach tras na boardach — notatki do datasheetu i maila

Stan: 2026-11-11 (strony, API i repozytoria sprawdzone tego dnia, o ile nie zaznaczono inaczej).
Oznaczenia: **[L]** plik lokalny; **[S]** liczba policzona lokalnie skryptem z `/srv/root/cv-scratch/research/data-sources-scripts/` (uruchamiać `python3 -I <skrypt> <ścieżka>`); **UNVERIFIED** = niesprawdzone.
Nie logowano się nigdzie, nie obchodzono Cloudflare, nie uruchamiano BoardLib.

## 0. Najważniejsze fakty

1. Nasz plik `moonGen_scrape_2016_final` (30 642 problemy) pobrali autorzy GradeNet (Ray Chang), a nie autorzy moonGen. Użyli zmodyfikowanego scrapera Selenium z moonGen i byli zalogowani na konto moonboard.com. Znaczniki czasu w danych dają okno 2020-04-22 10:31 – 2020-04-23 02:00 (sekcja 1.5).
2. Każdy rekord ma dane osobowe autora trasy: imię, nazwisko, miasto, kraj, nick i GUID. Unikalnych autorów jest 6 815 [S].
3. W MoonBoardRNN obowiązuje Apache-2.0. Ani LICENSE, ani README nie mówią nic o licencji danych ani o zgodzie Moon Climbing. moonGen nie ma licencji.
4. Moon Climbing pisze publicznie: „Can i have access to the moonboard dataset? No - we do not share our user data. Please don't ask!” ([MoonBoard App FAQ](https://moonclimbing.com/using-moonboard-app/)).
5. moonboard.com:
   - robots.txt ma `Content-Signal: search=yes,ai-train=no,use=reference` z zastrzeżeniem praw na podstawie art. 4 dyrektywy (UE) 2019/790.
   - Strona główna zwraca 403 (wyzwanie Cloudflare).
   - Nie znaleziono regulaminu aplikacji ani danych. Aplikacja iOS odsyła do standardowej EULA Apple.
6. Dharma & Fushimi opublikowali swoje dane MoonBoard 2024 w repo [fuppo27/patr2025](https://github.com/fuppo27/patr2025):
   - 17 309 problemów surowych i 10 388 po czyszczeniu (to drugie zgadza się z Tabelą 3 artykułu).
   - Repo nie ma licencji.
   - Brak liczby przejść, gwiazdek, kąta i dat.
7. Największe świeże źródło publiczne to nocne snapshoty SQLite Boardsesh (stan 2026-11-11):
   - MoonBoard 2016: 95 640 problemów; MoonBoard 2024: 43 217; Kilter (layout 1): 389 872.
   - Pola: `ascensionist_count`, `quality_average`, `benchmark_difficulty`, `angle`, `created_at`.
   - Dane MoonBoard pochodzą z przechwycenia API aplikacji iOS. Licencji danych brak.
8. BoardLib v0.16.0:
   - Komenda `database` działa tylko dla boardów Aurora, bez MoonBoard.
   - Pobranie bazy z APK nie wymaga logowania, synchronizacja wymaga.
   - Kilter odszedł od Aurora w marcu 2026. Baza Kilter obejmuje trasy do stycznia 2026 i nie da się jej już synchronizować.

## 1. Pochodzenie wybranych danych (MoonBoard 2016, GradeNet)

### 1.1 Łańcuch pochodzenia

| Etap | Fakt | Źródło |
|---|---|---|
| Kod scrapera | gestalt-howard/moonGen (Howard Tai, Aaron Wu), projekt CS230 Winter 2020. Repo utworzone 2020-01-20, skrypty scrapujące wypchnięte 2020-03-08 (commit `ee862ea` „Push of scraping and base pytorch scripts”), ostatni push 2020-03-30 | GitHub API `repos/gestalt-howard/moonGen`; `git log` |
| Własny zbiór moonGen (nie ma go w repo) | „13,589 problems” MB2016 | `howard/final_report/final_report.tex`, sekcja „Dataset and Features” (@`5d73ff0`) |
| Nasz plik | Ray Chang (jrchang612) użył zmodyfikowanej kopii scrapera i pobrał dane 2020-04-22/23. W artykule GradeNet: „RC adapted the source code from gestalt-howard’s Github project moonGen to scrape the MoonBoard data and organized the dataset.” Ścieżki w notebooku wskazują na jego komputer: `/Users/jrchang612/moonGen_scrape_2016…` | sekcje 1.3 i 1.5; arXiv:2102.01788v1, sekcja z wkładem autorów |
| Publikacja | `raw_data/moonGen_scrape_2016_final`, commit `fc77baf` z 2020-04-23 16:57 PDT („add scraped raw data”). Plik w HEAD `f25af6d` jest identyczny: blob `e9a70c8980af…` | `git log`, `git ls-tree` |
| Nasza kopia | [L] `/srv/root/cv-scratch/dl-moonrnn/moonGen_scrape_2016_final`: 18 644 006 B, `git hash-object` = `e9a70c8980af848652d927488001a0024528cf76` (identyczna z repo), sha256 `19c5322b…80318ec`, mtime 2026-11-11 20:42 CET (data pobrania lokalnej kopii) | `ls`, `git hash-object`, `sha256sum` |
| Artykuł | „We scraped 30634 MoonBoard problems using a modified Selenium scraping script based on gestalt-howard’s Github project moonGen.” Filtry: skala V, usunięte V14 (24), 1 problem z błędnym startem, 6 z nierealną liczbą chwytów, wszystkie bez powtórzeń. Zostało 25 096 problemów, podział 20 157 / 2 442 / 2 497 | [arXiv:2102.01788v1](https://arxiv.org/abs/2102.01788), sekcja 3, s. 3 |
| Ponowne użycie | PointGrade używa tego samego podziału 20157/2442/2497 | [L] `/srv/root/climb-vision-lit/pointgrade.txt` l. 188–191 (arXiv:2609.17770v1, sekcja „Dataset”) |

- Rozbieżność w liczbie problemów: artykuł podaje 30 634, plik ma 30 642. Przyczyna różnicy 8 problemów: UNVERIFIED.
- Rozbieżność w opisie źródła:
  - PointGrade pisze, że dane „extracted … from the official MoonBoard app”.
  - GradeNet pisze o „MoonBoard’s official website”.
  - Kod faktycznie scrapuje stronę moonboard.com przez Selenium.

### 1.2 gestalt-howard/moonGen (@`5d73ff0`)

- **Metoda:**
  - Selenium + Chrome w trybie incognito + BeautifulSoup.
  - Scraper przeklikuje strony listy problemów (Kendo grid) dla „MoonBoard 2016”.
  - Następnie wchodzi na stronę każdego problemu i parsuje z HTML `var problem = JSON.parse('...')`.
  - Funkcje: `click_holdsetup`, `process_all_pages`, `scrape_problems`, `parse_target_json` w `howard/scraping/moonboard_helper.py`.
- **Logowanie: tak.** `howard/scraping/scrape_main.ipynb` (komórki 3–6) wczytuje `credentials.txt` (username/password) i przed scrapowaniem wywołuje `loginMoonBoard(browser, 'https://moonboard.com/', username, password)`.
- **Limity zapytań:**
  - W kodzie nie ma throttlingu. Jest tylko `time.sleep(2)` po zalogowaniu i `sleep_val=1` s przy ponawianiu nieudanych prób.
  - README nie wspomina o limitach ani o robots.txt.
- **README:** „This is the project repository for the CS230 Winter 2020 course project”, dalej tylko instrukcje uruchamiania. Nic o warunkach użycia danych.
- **Licencja:** brak. GitHub API zwraca `license: null`, w drzewie nie ma pliku LICENSE.
- W fazie listy scraper zbierał też gwiazdki (`num_stars`, `num_empty` w `get_problem_meta`). W naszym pliku gwiazdek nie ma.

### 1.3 jrchang612/MoonBoardRNN (@`f25af6d`, commit wskazany w zadaniu)

- **README:** „The raw data from the MoonBoard website was scraped using the code in https://github.com/gestalt-howard/moonGen. We acknowledged the permission from Howard (Cheng-Hao) Tai to use that code.”
  - Zgoda dotyczy kodu.
  - O zgodzie Moon Climbing na dane README nie mówi nic.
  - W artykule (s. 3 i Acknowledgements) też jest tylko zgoda H. Tai na kod.
- **LICENSE:**
  - Standardowy tekst Apache License 2.0, obowiązujący od commitu `cd5838b` (2020-06-06). Wcześniej repo miało licencję MIT „Copyright (c) 2020 Ray Chang” (`21dc566`, 2020-04-23).
  - Linia „Copyright [yyyy] [name of copyright owner]” w dodatku została niewypełniona.
  - Tekst licencji nie wspomina o danych. Czy Apache-2.0 obejmuje dane zescrapowane z serwisu osoby trzeciej: UNVERIFIED (kwestia prawna).
- **Zmodyfikowany scraper** (historia repo: `scraping/moonboard_helper.py` @`8b60fa6`; folder usunięty w `3d098ff` 2020-06-08):
  - Dodana funkcja `parse_moves_and_others` zbiera z JSON strony pola `Grade`, `UserGrade`, `IsBenchmark`, `Repeats`, `ProblemType`, `IsMaster`, `Setter`.
  - Dodane `time.sleep(1)` po każdym kliknięciu strony listy.
  - Innych limitów nie ma.
- **Logowanie:**
  - Notebook GradeNet (`scraping/scrape_main.ipynb` @`8b60fa6`) też wywołuje `loginMoonBoard(...)`.
  - We wcześniejszej wersji tego notebooka w historii repo widnieją dane logowania autora. Nie przytaczamy ich.
- **Output notebooka @`8b60fa6`:**
  - Ostatnia przeklikana strona listy to 2049.
  - „Number of problems: 30673”.
  - 31 komunikatów „Failed to read”, co daje 30 642 problemy w pliku końcowym.
- W tym samym commicie `fc77baf` jest też `raw_data/moonGen_scrape_2017_final` (sekcja 3). Usunięto go z HEAD w `5ee3384` (2020-05-23).

### 1.4 Zawartość pliku (zweryfikowane lokalnie)

- Plik to pickle z samymi typami prostymi: `pickletools` nie znalazł opcodów GLOBAL/REDUCE.
- Wczytany unpicklerem blokującym wszystkie globale.
- [S] `inspect_gradenet_raw.py`.

| Pole | Zawartość | Liczby [S] |
|---|---|---|
| klucz, `url` | ID problemu; `https://moonboard.com/Problems/View/<id>/<slug>` | 30 642 rekordy; ID 19 219–367 894 |
| `start` / `mid` / `end` | `[x, y]`, x 0–10 (A–K), y 0–17 | 3–28 chwytów na problem |
| `grade` | Font | 6B 9; 6B+ 10 153; 6C 3 836; 6C+ 4 617; 7A 4 045; 7A+ 3 074; 7B 1 551; 7B+ 1 622; 7C 1 061; 7C+ 389; 8A 181; 8A+ 51; 8B 29; 8B+ 24 |
| `user_grade` | Font albo `None` | wypełnione w 8 972 |
| `is_benchmark` | bool | True: 367 |
| `repeats` | int, stan na 2020-04 | ≥1: 25 117; ≥2: 20 730; ≥5: 13 526; ≥10: 8 283; ≥20: 3 975; ≥50: 1 508; ≥100: 860; mediana 3 |
| `problem_type` | `None` / „Crimp” | Crimp: 52 |
| `is_master` | bool | True: 0 |
| `setter` | dict: `Id` (GUID), `Nickname`, `Firstname`, `Lastname`, `City`, `Country`, `ProfileImageUrl`, `CanShareData` | 6 815 unikalnych `Id`; `CanShareData=False`: 838 problemów (189 autorów); znaczenie pola UNVERIFIED |

- **Brakujące pola:** gwiazdki / ocena jakości, data dodania, kąt, liczba prób, nazwa (jest tylko slug w URL), metoda (np. „Feet follow hands”).
- **Splity GradeNet** [L] `/srv/root/cv-scratch/dl-moonrnn/{training,dev,test}_seq_n_12_rmrp0`:
  - X ma kształt (n, 12, 22), Y to klasy 0–9.
  - n = 20 157 / 2 442 / 2 497; razem 25 096 unikalnych kluczy, bez przecięć między splitami.
  - [S] `splits_y.py` (unpickler z allowlistą trzech globali numpy).

### 1.5 Data pobrania: dowody

- **Znaczniki czasu w `ProfileImageUrl`.** Każdy `setter.ProfileImageUrl` kończy się `?<18 cyfr>`.
  - Po interpretacji jako .NET `DateTime.Ticks` wszystkie 30 642 wartości mieszczą się w oknie 2020-04-22 10:31:54 – 2020-04-23 02:00:51. Strefa czasowa serwera jest nieznana.
  - Wartości maleją monotonicznie wzdłuż kolejności rekordów (ID malejąco). Wyjątek to 1 para na 30 641.
  - Ten sam autor ma różne wartości w 3 739 z 6 815 przypadków.
  - Wniosek: to cache-buster generowany przy każdym żądaniu, czyli moment pobrania strony. Sama interpretacja jako ticks .NET jest UNVERIFIED.
  - Średnie tempo to ~1,53 s na problem (46 931 s między pierwszym a ostatnim rekordem). [S] `inspect_gradenet_raw.py`.
- **Plik 2017 z tego samego commitu:** okno 2020-04-20 15:46 – 2020-04-21 12:28, ~1,90 s na problem [S].
- **Zgodność z historią repo:**
  - Commit `efb5fcf` „add scraped MoonBoard raw data” jest z 2020-04-23 16:52 PDT.
  - Repo MoonBoardRNN utworzono 2020-04-23T23:49:27Z (GitHub API).
- **Wniosek:** dane to stan moonboard.com z 22–23 kwietnia 2020 r. Własny scrape moonGen (13 589 problemów) powstał wcześniej, między 2020-01-20 a 2020-03-16. Dokładna data: UNVERIFIED.

## 2. Warunki Moon Climbing / moonboard.com

### 2.1 Sprawdzone źródła (2026-11-11, bez logowania)

| Źródło | Wynik |
|---|---|
| https://moonboard.com/ | HTTP 403, strona „Just a moment...” (Cloudflare) dla curl i WebFetch. Nie obchodzono |
| https://moonboard.com/robots.txt (identyczny na www.) | dostępny; cytaty w 2.2 |
| https://moonclimbing.com/terms-and-conditions/ | regulamin sklepu, sekcje: DISCLAIMER, PRICING & AVAILABILITY, CANCELLATION POLICY, PRODUCT COLOUR, COMPLAINTS, BMC. Nic o automatycznym dostępie, scrapingu ani danych aplikacji |
| https://moonclimbing.com/privacy-policy-cookie-restriction-mode/ | polityka prywatności sklepu (konto, zamówienia, cookies). Nic o danych aplikacji MoonBoard |
| https://moonclimbing.com/using-moonboard-app/ | FAQ aplikacji; cytat w 2.2 |
| App Store „Moon Board”, Moon Climbing Ltd, wersja 1.3.77 (https://apps.apple.com/gb/app/moon-board/id6446842142) | opis kończy się „Terms of Use (EULA): https://www.apple.com/legal/internet-services/itunes/dev/stdeula/”. Link „Privacy Policy” prowadzi do https://www.moonboard.com/privacy-policy (na żywo 403) |
| Archiwum: https://web.archive.org/web/20240223071641/https://moonboard.com/privacy-policy | „MoonBoard - PRIVACY NOTICE” w stanie z 2024-02-23 (najnowszy snapshot wg Wayback availability API). Menu nie linkuje do żadnego regulaminu |
| Wayback availability API dla `moonboard.com/terms`, `/Home/Terms`, `/terms-and-conditions` | brak snapshotów |
| Google Play `com.moonclimbing.moonboard` (link z moonclimbing.com) | HTTP 404 (US i GB) |
| [Boardsesh LEGAL.md](https://github.com/marcodejongh/boardsesh/blob/main/LEGAL.md) (stan 10-08-2026) | „As of the last review of Moon Climbing's public-facing legal documents (February 2026), we did not find app-specific Terms of Service, an End User License Agreement, or a contributed-content license governing the MoonBoard app or its climb database”. Zgadza się z naszym wynikiem |

**Wynik:** w żadnym ze sprawdzonych dokumentów Moon Climbing nie znaleziono zapisów o automatycznym dostępie, scrapingu ani ponownym użyciu danych tras.

### 2.2 Cytaty

- **robots.txt** (https://moonboard.com/robots.txt):
  - Reguły: `User-agent: *` / `Content-Signal: search=yes,ai-train=no,use=reference` / `Allow: /`.
  - „ai-train: training or fine-tuning AI models.”
  - „ANY RESTRICTIONS EXPRESSED VIA CONTENT SIGNALS ARE EXPRESS RESERVATIONS OF RIGHTS UNDER ARTICLE 4 OF THE EUROPEAN UNION DIRECTIVE 2019/790 ON COPYRIGHT AND RELATED RIGHTS IN THE DIGITAL SINGLE MARKET.”
  - Całkowicie zablokowane boty, m.in.: GPTBot, ClaudeBot, CCBot, Google-Extended, anthropic-ai (sekcja „Cloudflare Managed content”).
- **MoonBoard App FAQ:** „Can i have access to the moonboard dataset? No - we do not share our user data. Please don't ask!”
- **Apple Standard EULA, pkt a:** „You may not copy (except as permitted by this license and the Usage Rules), reverse-engineer, disassemble, attempt to derive the source code of, modify, or create derivative works of the Licensed Application …”
- **MoonBoard Privacy Notice** (archiwum z 2024-02-23):
  - „In some circumstances we will anonymise your personal data … for research or statistical purposes …”
  - Kontakt: „Email address: info@moonclimbing.com”, „Postal address: 28 Cross Smithfield, Sheffield S3 7AU”.
- **Zmiana aplikacji i API w 2026** ([wpis z 11/07/2026, „Update October 2026”](https://moonclimbing.com/News/post/moonboard-app-update-important-information)):
  - „An updated version of the MoonBoard app began rolling out on Monday, 22 June …”
  - „the current live app and its API will continue to be accessible for six weeks after we have reached 100% of downloads of the new app.”
- **Dyrektywa (UE) 2019/790** ([EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790)):
  - art. 4 ust. 3: wyjątek TDM nie działa, gdy użycie „has not been expressly reserved … such as machine-readable means”;
  - art. 4 ust. 4: „This Article shall not affect the application of Article 3”;
  - art. 3: wyjątek TDM dla „research organisations and cultural heritage institutions … for the purposes of scientific research”;
  - art. 7 ust. 1: postanowienia umowne sprzeczne z art. 3 są „unenforceable”.
  - Czy projekt studencki PW mieści się w art. 3 i w polskiej implementacji: UNVERIFIED, do konsultacji z opiekunem.

## 3. Inne publiczne zbiory MoonBoard

**Jak szukano:**
- GitHub search API `q=moonboard`: 238 repozytoriów; sprawdzono te z danymi.
- Hugging Face API `search=moonboard`: 2 zbiory.
- Zenodo API `q=moonboard`: 0.
- Kaggle (WebSearch `site:kaggle.com`): nic dla MoonBoard.

**Uwaga:** licencja repozytorium dotyczy kodu. Status prawny zescrapowanych danych jest wszędzie niejasny.

| Zbiór (link) | Set / kąt | Liczba problemów | Pola: przejścia / gwiazdki / benchmark / data / role chwytów / kąt | Licencja | Ostatnia zmiana | Pochodzenie, uwagi |
|---|---|---|---|---|---|---|
| [MoonBoardRNN `raw_data/moonGen_scrape_2017_final` @fc77baf](https://github.com/jrchang612/MoonBoardRNN/tree/fc77baf6838901c7e65c248b7730522deab4f0fd/raw_data) | Masters 2017; kąt prawdopodobnie 40° (UNVERIFIED) | 27 744 [S]; `repeats`≥1: 23 170, ≥5: 12 369 | tak / nie / tak (276) / nie / tak / nie | Apache-2.0 (repo) | dodany 2020-04-23, usunięty z HEAD 2020-05-23 | scrape GradeNet z 2020-04-20/21; dane osobowe autorów jak w 2016 |
| [ClementBM/climbing-moonboard-ai `artifacts/data/`](https://github.com/ClementBM/climbing-moonboard-ai/tree/9bf0e221867e15913d2b56709dae1ab5825fd0cb/artifacts/data) | 2016 / 40° | 30 642 (`scrape_2016_final` to ten sam blob `e9a70c89…` co nasz plik) + pliki JSON per wycena | jak nasz plik | MIT (repo) | 2023-11-13 | kopia danych GradeNet; README: „The data comes from https://www.moonboard.com/” |
| [e-sr/moonboard `problems/fetch/`](https://github.com/e-sr/moonboard/tree/ccd78f587ab189acea6dd7ce8a6d4f086f65db69/problems/fetch) | 2016 / brak pola kąta; Masters 2017 / brak pola kąta | 2016: 25 907 (≥5 przejść: 12 098); M2017: 19 885 (≥5: 8 265) [S `dates.py`] | tak (`Repeats`) / nie (`Rating` = 0 we wszystkich) / tak (351; 404) / tak (`DateInserted`, do 2019-04-03) / tak (`IsStart`, `IsEnd`) / nie | GPL-3.0 (repo) | dane z 2019-05-09; repo 2022-03-03 | POST `https://www.moonboard.com/Problems/GetProblems` z ciasteczkami sesji przeglądarki (`_MoonBoard`, `__RequestVerificationToken`), `fetch_problem.py`; `Setter` z imieniem i nazwiskiem |
| [wd7512/Moonboard-Analysis `Raw/`](https://github.com/wd7512/Moonboard-Analysis/tree/12b34e816a0d797702580505264c0c3fab366fc6/Raw) | jak e-sr | 25 907 / 19 885 (ten sam stan, `DateInserted` do 2019-04-03) [S] | jak e-sr, bez `Setter` | MIT (repo) | 2026-09-24 („Remove Setter PII from raw Moonboard data (#52)”) | README: „25,738 unique routes after deduplication and preprocessing” (domyślny pełny zbiór); w repo wyniki benchmarków ML |
| [scajanus/moonboardsearch `scripts/scrape/readhar/2017/flat.json`](https://github.com/scajanus/moonboardsearch/tree/c767f50ece06be8cedbce1c0879e4327b38d75ed/scripts/scrape/readhar) (`2019/flat.json` identyczny) | 2016 (kąt `None`) 27 340; M2017 40° 26 355; M2017 25° 3 738; M2019 40° 1 105; M2019 25° 27 | 58 565 [S `misc_counts.py scajanus`] | tekst `RepeatText` / nie / tak (698) / tak (do 2020-02-24) / tak / tak (`MoonboardConfiguration`) | brak | 2020-03-18 | pliki HAR z www.moonboard.com; `FirstName`/`LastName`; opis kluczy w `README-keys.txt` (m.in. „Rating - IGNORE all ratings were 0”) |
| [andrew-houghton/moon-board-climbing `moon/utils/2016.json`, `2017.json`](https://github.com/andrew-houghton/moon-board-climbing/tree/ae149586099f4e0a0ee3664404f6493f19f6ad61/moon/utils) = [lucien1011/MoonBoard-Route](https://github.com/lucien1011/MoonBoard-Route) (identyczne md5) | 2016; 2017 | 13 570; 18 865 [S `inspect_any_json.py`] | nie / tak (`UserRating` 0–3) / nie / nie / nie (płaska lista `Moves`) / nie | MIT (oba repo) | dodane 2019-06-04 (andrew-houghton); lucien 2022-06-30 | README lucien: „scraped back in 2018” |
| [smchase/Moonboard-Guidebook `app/public/benchmarks.json`](https://github.com/smchase/Moonboard-Guidebook/blob/6bf7fa9e667be8161088ae86a9b19b4ccfa118d1/app/public/benchmarks.json) | 2016-40: 549; 2017-40: 203; 2017-25: 336; 2019-40: 107; 2019-25: 399; 2020-40 (Mini): 366 | 1 960, same benchmarki [S `misc_counts.py guidebook`] | tak / tak (`avg_user_stars` + `user_stars_breakdown`, 6 przedziałów; skala UNVERIFIED) / tylko benchmarki / tak (`date_created`, do 2023-09-02) / tak / tak | MIT (repo) | plik 2024-12-04; repo 2024-12-09 | API aplikacji `restapimoonboard.ems-x.com` z tokenem z loginu i hasła (`setup/get_access_token.py`); dodatkowo `avg_user_grade`, rozkład prób, `sandbag_score` |
| [fuppo27/patr2025 `data/`](https://github.com/fuppo27/patr2025/tree/1947ec9b84c4e084e734e557a4ee77383585916d/data) (Dharma & Fushimi) | MoonBoard 2024; kąt nieopisany | `cleaned_moonboard2024.json`: 17 309; `…_grouped.json`: 10 388 [S `misc_counts.py patr`] | nie / nie / tak (261; 243) / nie / nie (płaska lista `holds`; powtórzenia pozycji w 8 656 z 17 309) / nie | brak | 2026-05-09 (jedyny commit) | szczegóły w 3.1 |
| Boardsesh snapshots ([dokumentacja](https://github.com/marcodejongh/boardsesh/blob/main/docs/board-snapshots-dataset.md), [manifest](https://snapshots.boardsesh.com/board-snapshots/v1-gzip/manifest.json)) | layouty MoonBoard: 2016 (2), 2024 (3), Masters 2017 (4), Masters 2019 (5), Mini 2020 (6), Mini 2025 (7), 2010 (1); 25°/40° | 2016: 95 640; 2024: 43 217; M2017: 75 654; M2019: 59 586; Mini2020: 8 009; Mini2025: 5 245; 2010: 128 (manifest `generatedAt` 2026-11-11T18:55:58Z) [S `misc_counts.py manifest`] | tak (`ascensionist_count`) / tak (`quality_average`, skala 0–5) / tak (`benchmark_difficulty`) / tak (`created_at`) / tak (`frames`) / tak (`angle`, statystyki per (climb, angle)) | brak licencji danych; „you are welcome to use them” (LEGAL.md) | co noc | szczegóły w 3.2 |
| [HF Bendang/moonboard_instruct](https://huggingface.co/datasets/Bendang/moonboard_instruct) | 2016/40, 2017/40, 2017/25, 2019/40, 2019/25, 2020/40 | 181 015 wierszy instrukcji; unikalne sekwencje chwytów: 2016/40 42 732; 2017/40 28 083; 2017/25 6 896; 2019/40 13 090; 2019/25 1 984; 2020/40 2 411 [S `bendang.py`] | nie / nie / nie / nie / tak (start/end w tekście) / tak | brak tagu | 2024-08-14 | tylko pary instruction/output; pochodzenie nieopisane |
| [HF taehunhan/moonboard_dataset](https://huggingface.co/datasets/taehunhan/moonboard_dataset) | — | 409 wierszy Q&A (datasets-server) | to nie są trasy | brak | 2025-04-02 | nieprzydatny |
| [a1773620/Moonboard-Grade-Prediction](https://github.com/a1773620/Moonboard-Grade-Prediction) (Petashvili & Rodda) | 2016 / 2017 / 2019 | w repo brak tras (tylko `dataset/targets.csv`, 954 B). W artykule (Tabela I): 28 568 / 24 083 / 11 375 tras, w tym 545 / 336 / 383 benchmarków. Tekst deklaruje filtr ≥5 przejść; czy Tabela I podaje liczby po filtrze: UNVERIFIED | — | brak | 2023-11-21 | [arXiv:2311.12419v1](https://arxiv.org/abs/2311.12419), Tabela I, sekcja VI: „These datasets were scraped from the Moonboard API” |
| [PatrickD3003/board_dataset_generator](https://github.com/PatrickD3003/board_dataset_generator) | MoonBoard (wersja UNVERIFIED) | 595 zrzutów ekranu + `boards.db` (liczba wierszy UNVERIFIED) | UNVERIFIED | brak | 2024-07-10 | README: „This project read moonboard phone screenshot and …” (OpenCV); związek z P. Dharmą UNVERIFIED |

### 3.1 Dharma & Fushimi (Machine Learning 2026, 115:147, DOI 10.1007/s10994-026-07089-9): czy udostępnili dane

- **Data Availability**, s. 23 z 24: „The Python codes and raw datasets used and analyzed during the current study will be available at https://github.com/fuppo27/patr2025.”
  - Źródło: PDF wgrany przez użytkownika, [L] `/tmp/oivo-uploads/6257dcff-62c9-4f28-9090-ad41afa7ce8d/meta-learning-based_integration_of_set_encoder_out-*.pdf`.
  - Plik `/srv/root/climb-vision-lit/dharma-fushimi-2026.pdf` to w rzeczywistości strona HTML „Client Challenge”, a nie PDF.
- **Status: dane są opublikowane.**
  - Repo [fuppo27/patr2025](https://github.com/fuppo27/patr2025): utworzone 2026-04-29, jeden commit `1947ec9` z 2026-05-09 („all files are included”).
  - `license: null` (GitHub API).
  - README opisuje kod, nie źródło danych.
- **Artykuł**, sekcja 4.1 i Tabela 3, s. 10:
  - „derived from the MoonBoard 2024 problem database, which originally contained 10,388 problems”.
  - Rozkład: V4 3 246, V5 3 104, V6 1 367, V7 826, V8 1 050, V9 485, V10 310.
  - Podział 80/20 stratyfikowany. „No separate test set was constructed”.
- **Zgodność z repo:** plik `cleaned_moonboard2024_grouped.json` ma dokładnie te liczby [S]. Plik `cleaned_moonboard2024.json` ma 17 309 rekordów [S].
- **Sposób pozyskania danych:** artykuł go nie opisuje (szukano słów „collect”, „obtain”, „app”, „website”, „scrap”). UNVERIFIED.

### 3.2 Boardsesh: szczegóły (dotyczy też Kiltera)

- **Status:**
  - Publiczne nocne pliki SQLite: „plain, publicly fetchable SQLite files”.
  - Stabilny jest tylko URL manifestu; artefakty są usuwane po 14 dniach.
  - Źródło: [docs/board-snapshots-dataset.md](https://github.com/marcodejongh/boardsesh/blob/main/docs/board-snapshots-dataset.md).
- **Tabele:**
  - `board_climbs`: m.in. `uuid`, `layout_id`, `setter_username`, `name`, `angle`, `frames`, `created_at`, `is_listed`.
  - `board_climb_stats`: `angle`, `display_difficulty`, `benchmark_difficulty`, `ascensionist_count`, `difficulty_average`, `quality_average`, `fa_username`, `fa_at`.
  - Sprawdzone lokalnie na plikach moonboard/1, moonboard/7 i kilter/2 [S `sqlite_schema.py`].
- **Pochodzenie danych MoonBoard** ([docs/moonboard-catalog-import.md](https://github.com/marcodejongh/boardsesh/blob/76b62823ff62de80d7a35b1020b870e134af0d8d/docs/moonboard-catalog-import.md)):
  - „They come from the MoonBoard iOS app's REST API (see the `moonboard-scraper` repo)”.
  - „MoonBoard has no sync daemon”: import jest ręczny.
  - W dokumencie wspomniano import z 2026-09-07 („141,802 of 279,035 problems resolved”).
  - Ten sam dokument mapuje holdsetupy aplikacji na layouty: 1→2 (2016), 15→4 (M2017), 17→5 (M2019), 19→6 (Mini 2020), 21→3 (2024), 22→7 (Mini 2025), 23→1 (2010).
- **MoonBoard 2016 (layout 2)**, artefakt `board-snapshots/v1-gzip/moonboard/2/2026-11-11T07-21-19-967Z.db`, [S `mbstats.py`]:
  - 95 640 problemów, w tym 94 232 `is_listed`.
  - `angle` problemu: 40° 91 987; 25° 1 921; brak 1 732. `created_at` od 2016-03-01 do 2026-09-07.
  - Statystyki 40°: 93 361 wierszy; `benchmark_difficulty` w 570; `quality_average` w 72 762; `ascensionist_count`≥5 w 36 477; ≥20 w 10 638.
  - Statystyki 25°: 2 201 wierszy, w tym 0 benchmarków.
  - `display_difficulty` to liczby 13–31. Mapowanie na Font jest w katalogu Boardsesh (`board_difficulty_grades`): UNVERIFIED.
  - `fa_at` jest pusty we wszystkich wierszach.
- **MoonBoard 2024 (layout 3)** [S `mbstats.py`]:
  - 43 217 problemów, w tym 38 637 `is_listed`.
  - `angle`: 40° 36 146; 25° 4 566; brak 2 505. `created_at` od 2023-11-23 do 2026-09-06.
  - 40°: 38 461 wierszy statystyk, 468 benchmarków, ≥5 przejść w 10 584.
  - 25°: 4 837 wierszy, 41 benchmarków.
- **Prawa i warunki** ([LEGAL.md](https://github.com/marcodejongh/boardsesh/blob/main/LEGAL.md)):
  - Kod jest na Apache-2.0, ale „That licence covers the code. It does not cover the hosted service …”.
  - O snapshotach: „public SQLite files of the climb catalogs … you are welcome to use them”.
  - „If you redistribute or build on this data, you are responsible for how you use it — attribute setters … and don't present the dataset as officially sourced from any board manufacturer.”

## 4. Boardy Aurora i Kilter

### 4.1 BoardLib (lemeryfertitta/BoardLib, v0.16.0, HEAD `6943d66` z 2026-10-28, licencja MIT)

| Komenda | Obsługiwane boardy | Logowanie | Uwagi (README / kod @6943d66) |
|---|---|---|---|
| `database` | wszystkie boardy Aurora (aurora, decoy, grasshopper, kilter, soill, tension, touchstone); „The Moonboard is not currently supported for the database command” | pobranie bez loginu; synchronizacja wymaga loginu | pobiera APK z `https://d.apkpure.net/b/APK/com.auroraclimbing.<app>` i wyciąga `assets/db.sqlite3` (`db/aurora.py`); bez `--username`: „No username provided, skipping database synchronization.” (`__main__.py`). Dla Kiltera: baza z ostatniej aplikacji opartej na Aurora, „climbs up to January 2026”, „can no longer be synchronized” |
| `logbook` | Aurora, Kilter (nowe API), Moonboard | tak (hasło ze zmiennej `<BOARD>_PASSWORD` albo z promptu) | tylko własny logbook użytkownika; Moon: logowanie formularzem moonboard.com (`api/moon.py`); README: „The Moonboard web API currently appears to be broken for some iterations of the board, including 2016 and 2024.” |
| `images` | Aurora, „except the Kilter Board since March 2026” | nie | wymaga bazy |
| `download-all` | wszystkie Aurora | opcjonalnie, do synchronizacji | dodane w PR #77 (2026-03) |

**Zmiany łamiące i zgłoszenia (z historii commitów i [issues](https://github.com/lemeryfertitta/BoardLib/issues)):**
- 2025-06-16/17: „More fixes related to login and sync API changes” (`609a1ae`, `a13985d`). Wcześniej #62 „Login For Tension Board Not Wokring” (zamknięte 2025-07-06).
- 2025-07: #65 „Aurora will soon block this again” (zamknięte 2025-07-18); „Fix syncing” (`b24b4c9`).
- 2025-08-12: „remove database username requirement” (`46fd78b`).
  - #70 (2025-08-25), maintainer: „the password is only needed for synchronizing the database to the latest state”.
  - Hasło dotyczy konta Kilter, nie APKPure.
- 2026-02/03:
  - #75 „Moonboard Login not working anymore …” (zamknięte 2026-03-15).
  - PR #76: generyczny nagłówek User-Agent (`5528b8e`).
- 2026-03-27, #78 „Kilter Aurora API got removed, new app uses Keycloak auth + PowerSync sync” (otwarte).
  - Endpointy nowej aplikacji: `https://idp.kiltergrips.com/…/token`, `https://portal.kiltergrips.com/api`.
  - Nikt nie raportuje dostępu do publicznych danych tras bez logowania.
  - Maintainer: „Aurora was hostile towards these projects”.
- 2026-06-16, #79 „MoonBoard Map markers endpoint removed” (otwarte).
- 2026-07-15, #80 „Boardsesh database snapshots” (otwarte). Maintainer 2026-08-07: snapshoty „definitely could replace the `database` command implementation”.
- 2026-10-26/28: PR #81 „Add an API module for the new Kilter Board app”, v0.16.0.
  - README: „In March 2026, Kilter left Aurora Climbing for a new app and shut down the old Aurora server (kilterboardapp.com)”.
  - „The new API has no benchmark or mirror information”.

### 4.2 Regulamin Aurora (Tension Board 2, https://tensionboardapp2.com/terms-of-use, „Last Updated: February 27, 2023”)

- Zakazy (lista zabronionych działań):
  - „use any automated system, including, without limitation, “robots,” “spiders,” “offline readers,” etc., to access the Websites or the Services in a manner that sends more request messages to Aurora than a human can reasonably produce …”;
  - „collect or harvest any information relating to an identifiable individual, including Account names …”;
  - „reverse engineer, disassemble, decompile, decode, adapt or otherwise attempt to derive or gain access to or extract the source code any of the Aurora IP …”.
- Licencja na aplikację: „only for the purpose of accessing the Services for personal, non-commercial use”.
- Treści użytkowników: „you grant Aurora a perpetual, unrestricted, unlimited, non-exclusive, irrevocable license to fully exploit all of the Contributed Content”.
- Regulaminu nowej aplikacji Kilter (Kilter Grips) nie sprawdzano: UNVERIFIED.

### 4.3 Publiczne zbiory Kilter

| Zbiór | Rozmiar | Pola (`climb_stats`: przejścia / trudność / jakość / kąt / benchmark) | Licencja | Ostatnia zmiana | Uwagi |
|---|---|---|---|---|---|
| Boardsesh snapshot `kilter/1` ([manifest](https://snapshots.boardsesh.com/board-snapshots/v1-gzip/manifest.json)) | 389 872 trasy; 380 359 wierszy statystyk [S] | `ascensionist_count` / `difficulty_average`, `display_difficulty` / `quality_average` (0–5) / `angle` / `benchmark_difficulty` | brak licencji danych (sekcja 3.2) | 2026-11-11 | #80: „kilter/1 is the full Kilter original-layout catalog”; schemat sprawdzony na `kilter/2` |
| Baza z APK przez BoardLib `database kilter` | UNVERIFIED (nie uruchamiano) | tabela `climb_stats` (`display_difficulty`, `benchmark_difficulty`, `difficulty_average` itd., `db/aurora.py`) | regulamin Aurora (4.2) | trasy do 01.2026 | APK z APKPure |
| [HF ilsenatorov/kilterboard](https://huggingface.co/datasets/ilsenatorov/kilterboard) | 69 172 wiersze (datasets-server) | kolumny `text`, `angle`, `uuid`, `ascents`, `difficulty`, `len` | brak tagu | 2024-07-03 | — |
| [HF Vilin97/KilterBoard](https://huggingface.co/datasets/Vilin97/KilterBoard) | tag 100K–1M; dokładna liczba UNVERIFIED (datasets-server zwrócił 500) | SQLite `kilter_splits.sqlite`; filtry „ascensionist_count > 0”, „difficulty_numeric ≤ 30.5”, 3–50 chwytów; layout 1, size 10, sets {1, 20}; podział 80/10/10 po UUID | MIT | 2025-07-15 | „Data source: BoardLib repo + Kilter app” |
| [HF stfamod/Kilter-Board-Dataset](https://huggingface.co/datasets/stfamod/Kilter-Board-Dataset) | UNVERIFIED | tokeny `source` / `target`; filtry „Minimum Ascensionists: 5”, „Quality Rating: Greater than 2.6”, layouty Original i Homewall | MIT | 2025-07-24 | dane zakodowane, bez surowych pól |
| [HF gabriead/Kilterboard](https://huggingface.co/datasets/gabriead/Kilterboard) | 178 732 wiersze | `input` / `target` | brak tagu | 2025-07-21 | format nieopisany |
| [HF eastonlee/kilterboard](https://huggingface.co/datasets/eastonlee/kilterboard) | 6 584 / 1 559 / 481 | jedna kolumna `text` | apache-2.0 (tag) | 2024-09-03 | — |
| [HF atrbyg24/Kilterboard](https://huggingface.co/datasets/atrbyg24/Kilterboard) i [Kaggle atrbyg24/kilterboard](https://www.kaggle.com/datasets/atrbyg24/kilterboard) | HF: 1 344 obrazy; Kaggle: UNVERIFIED (strona renderowana JS) | obrazy, wycena w nazwie pliku (`5a-V1-…png`) | apache-2.0 (tag HF) | HF 2025-04-17 | jedyny zbiór Kilter znaleziony na Kaggle |
| [GitHub nnott3/KilterTransformer `data/climbs_cleaned.csv`](https://github.com/nnott3/KilterTransformer/blob/a5e4fafa52bf0c73959ec6837a942e53166eb7c3/data/climbs_cleaned.csv) | 76 992 wiersze × 40 kolumn [S `misc_counts.py kiltercsv`] | `ascensionist_count` (≥5: 47 174) / `display_difficulty`, `difficulty_average` / `quality_average` / `angle_y` 20–60° (40°: 25 580) / brak kolumny benchmark | brak | 2025-11-23 | layout 1; `created_at` od 2018-05-14 do 2025-07-15; README: „All data are fetched from boardlib library” |
| [GitHub Declan-Stockdale-Garbutt/KilterBoard_climb_generator `data/db.sqlite3`](https://github.com/Declan-Stockdale-Garbutt/KilterBoard_climb_generator) | UNVERIFIED (nie pobierano) | kopia bazy Aurora | brak | 2023-05-24 | — |

## 5. Rekomendacja (fakty)

1. **Źródło dla MVP: dane GradeNet MoonBoard 2016 (40°).**
   - Dostępność: plik jest lokalnie, identyczny z repo (`e9a70c89…`).
   - Rozmiar: 30 642 problemy surowe; po filtrze ≥1 powtórzenie 25 117 [S] (GradeNet: 25 096).
   - Porównywalność z literaturą: ten sam podział 20 157 / 2 442 / 2 497 co GradeNet ([arXiv:2102.01788](https://arxiv.org/abs/2102.01788), s. 3) i PointGrade ([L] `pointgrade.txt` l. 188–191).
   - Inne prace nie dają takiego porównania:
     - Board-to-board: 2016, 28 568 tras w Tabeli I (filtr ≥5 przejść według tekstu); dane nieopublikowane.
     - Dharma & Fushimi: MB2024, 10 388 problemów; inny board.
2. **Brakujące pola w naszych danych [S]:**
   - ocena jakości / gwiazdki;
   - data dodania;
   - kąt (2016: tylko 40°, pole w pliku nie istnieje);
   - liczba prób;
   - metoda;
   - nazwa.
   - `user_grade` jest tylko w 8 972 rekordach.
   - `repeats` to stan z kwietnia 2020.
3. **Filtr „duża liczba przejść”:** liczba tras według progu w naszym pliku to ≥1: 25 117; ≥5: 13 526; ≥10: 8 283; ≥20: 3 975; ≥50: 1 508 [S].
4. **Dane osobowe:** pola `setter` (imię, nazwisko, miasto, kraj, GUID, nick) nie są potrzebne do modelu.
   - Precedens usunięcia: wd7512/Moonboard-Analysis, commit z 2026-09-24 „Remove Setter PII …”.
   - Dla datasheetu: z zawartości wynika, że surowego pliku nie należy redystrybuować.
5. **Rozszerzenie, jeśli zespół zechce więcej pól:** snapshot Boardsesh MoonBoard 2016 (sekcja 3.2).
   - Ma gwiazdki, liczbę przejść, benchmarki, daty i kąt 25°/40°.
   - Pochodzenie: przechwycenie API aplikacji iOS.
   - Brak licencji danych.
   - ID problemów inne niż moonboard.com (UUID). Mapowanie przez `board_climb_aliases` w katalogu: UNVERIFIED.
6. **Czy prosić Moon Climbing o świeży eksport?**
   - **Pełny eksport: nieuzasadniony.**
     - FAQ odpowiada wprost: „No - we do not share our user data. Please don't ask!”.
     - MVP od eksportu nie zależy.
   - **Wąska prośba: uzasadniona.** Chodzi o zgodę / brak sprzeciwu na niekomercyjne użycie danych 2016 z 2020 r. oraz opcjonalnie o zanonimizowane pola na poziomie problemu, bez danych użytkowników. Powody:
     - repo GradeNet nie ma licencji danych;
     - robots.txt moonboard.com zastrzega `ai-train=no` na podstawie art. 4 dyrektywy 2019/790;
     - nie znaleziono regulaminu aplikacji ani danych.
   - Projekt maila (PL i EN): `/srv/root/cv-scratch/research/mail-draft.md`.
   - Adres: info@moonclimbing.com z MoonBoard Privacy Notice (archiwum Wayback z 2024-02-23). Strona na żywo daje 403, więc aktualność adresu: UNVERIFIED.
   - Adresy e-mail na moonclimbing.com są ukryte przez Cloudflare email obfuscation (nie dekodowano).
   - Adres pocztowy: Moon Climbing Ltd, 28 Cross Smithfield, Sheffield, S3 7AU, UK ([terms-and-conditions](https://moonclimbing.com/terms-and-conditions/); [general-enquiries](https://moonclimbing.com/general-enquiries/)).
7. **Do datasheetu wpisać:**
   - źródło: MoonBoardRNN @`f25af6d`, plik `raw_data/moonGen_scrape_2016_final`;
   - stan danych: 2020-04-22/23;
   - data pobrania kopii: 2026-11-11;
   - warunki użycia: brak licencji danych; FAQ i robots.txt jak w sekcji 2;
   - liczba problemów przed filtrem i po filtrze oraz rozkład wycen (sekcja 1.4).

## 6. Czego nie sprawdzono (UNVERIFIED)

- Aktualnej treści https://www.moonboard.com/privacy-policy (403) ani tego, czy istnieje regulamin dostępny tylko po zalogowaniu.
- Liczby wierszy w Vilin97/KilterBoard i stfamod; zawartości `db.sqlite3` u Declana; strony Kaggle (JS).
- Rozkładu kątów i progów przejść w snapshotach Boardsesh dla layoutów 4–7 (policzone tylko dla 2016 i 2024).
- Pozostałych repozytoriów z wyszukiwania GitHub (np. covertg/moonboard-learner, christopherPMello/MoonBoard-Grade-Estimator, Andres-Unt/moonboard_predict).
- Interpretacji prawnej: zakres art. 3 dyrektywy dla projektu studenckiego, status danych z 2020 r., RODO dla pól `setter`.
