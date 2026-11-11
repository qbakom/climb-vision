# Mail do Moon Climbing: zgoda na użycie danych i (opcjonalnie) świeży eksport

## Po co

* Dane MVP (MoonBoard 2016, 30 642 problemy) pochodzą z publicznego repozytorium badawczego GradeNet
  ([jrchang612/MoonBoardRNN](https://github.com/jrchang612/MoonBoardRNN)). Autorzy GradeNet zebrali je
  w dniach 22–23.04.2020 ze strony moonboard.com, zalogowani na konto (szczegóły: `data/README.md` § 6).
* Repozytorium ma licencję Apache-2.0 na kod, ale nie ma licencji na dane. Zgody Moon Climbing nie znaleźliśmy.
* Moon Climbing w FAQ aplikacji: „Can i have access to the moonboard dataset? No - we do not share our user data.
  Please don't ask!” ([moonclimbing.com/using-moonboard-app](https://moonclimbing.com/using-moonboard-app/)).
  `moonboard.com/robots.txt` zawiera `ai-train=no` z powołaniem na art. 4 dyrektywy (UE) 2019/790.
* Dlatego mail **nie prosi o dane użytkowników**. Prosi o brak sprzeciwu wobec niekomercyjnego, dydaktycznego użycia
  zbioru z 2020 r. Opcjonalnie prosi o zanonimizowany eksport na poziomie problemu z polami, których nam brakuje:
  ocena jakości (gwiazdki), data dodania, kąt, nowsze trasy.
* MVP nie czeka na odpowiedź. Jeśli Moon zgłosi sprzeciw, zespół przechodzi na inne źródło (`docs/literatura.md` § Źródła danych).

## Przed wysłaniem

* Uzupełnić pola w nawiasach i wysłać z adresu uczelnianego @pw.edu.pl, po akceptacji opiekuna.
* Adresat: **info@moonclimbing.com**. Adres pochodzi z sekcji „Contact details” MoonBoard Privacy Notice w archiwum
  Wayback z 2024-02-23: https://web.archive.org/web/20240223071641/https://moonboard.com/privacy-policy.
  Strona na żywo zwraca 403, więc aktualność adresu jest niezweryfikowana. Adres pocztowy na wszelki wypadek:
  Moon Climbing Ltd, 28 Cross Smithfield, Sheffield, S3 7AU, UK ([terms-and-conditions](https://moonclimbing.com/terms-and-conditions/)).
* Interpretacja prawna (np. wyjątek eksploracji tekstów i danych dla badań naukowych, art. 3 dyrektywy 2019/790)
  **nie była weryfikowana**. Warto ją potwierdzić z opiekunem lub działem prawnym uczelni.

---

## Wersja angielska (do wysłania)

**Subject:** Student project at Warsaw University of Technology: request for permission to use MoonBoard problem data for non-commercial research

Dear Moon Climbing team,

We are a team of six third-year students at Warsaw University of Technology (Politechnika Warszawska). In the 2026/27
academic year we are running a non-commercial, year-long team project called "ClimbVision", supervised by
[supervisor's name]. One part of the project is a model that estimates the grade of a MoonBoard 2016 (40°) problem
from its hold layout.

We have read the answer in your app FAQ that you do not share user data, and we are not asking for any: no names,
accounts, logbooks or individual ascents.

We would like to ask two things:

1. Would you have any objection to us using, for research and teaching purposes only, the MoonBoard 2016 problem set
   that was published in 2020 in the open GradeNet/MoonBoardRNN research repository (a Stanford CS230 course
   project)? We only use the holds, grade, repeat count and benchmark flag, and we have removed all information about
   the setters.
2. If it were possible, could you share a one-off, anonymised, problem-level export for MoonBoard 2016 with these
   fields: problem ID, holds with role (start / intermediate / finish), angle, setter grade and community grade,
   number of repeats, average star rating, benchmark flag and date added? Problems with at least a few repeats would be
   enough.

We commit to the following:
- the data will be used only by our team and only within this project;
- we will not publish or redistribute the raw data, and our reports will show only aggregate statistics and model results;
- we will credit "MoonBoard / Moon Climbing Ltd" as the source;
- we will delete the data on your request or at the end of the project.

We would be glad to share our results with you: the report, the metrics and the trained grade-estimation model.

Kind regards,
[Name], on behalf of the ClimbVision team
[Faculty], Warsaw University of Technology
[university e-mail address]

---

## Wersja polska (do wglądu zespołu)

**Temat:** Projekt studencki Politechniki Warszawskiej: prośba o zgodę na niekomercyjne użycie danych problemów MoonBoard

Szanowni Państwo,

jesteśmy sześcioosobowym zespołem studentów 3. roku Politechniki Warszawskiej. W roku akademickim 2026/27 realizujemy
niekomercyjny, roczny projekt zespołowy „ClimbVision” pod opieką [imię i nazwisko opiekuna]. Jednym z elementów
projektu jest model, który szacuje wycenę problemu na MoonBoard 2016 (40°) na podstawie układu chwytów.

Znamy odpowiedź z FAQ aplikacji, że nie udostępniają Państwo danych użytkowników, i o takie dane nie prosimy:
żadnych nazwisk, kont, logbooków ani przejść konkretnych osób.

Chcielibyśmy zapytać o dwie rzeczy:
1. Czy nie mają Państwo zastrzeżeń wobec wykorzystania przez nas, wyłącznie do celów badawczo-dydaktycznych, zbioru
   problemów MoonBoard 2016 opublikowanego w 2020 r. w otwartym repozytorium badawczym GradeNet/MoonBoardRNN
   (projekt kursu CS230, Stanford)? Używamy tylko chwytów, wyceny, liczby powtórzeń i flagi benchmark.
   Wszystkie informacje o autorach tras usunęliśmy.
2. Jeśli byłoby to możliwe: czy mogliby Państwo przekazać jednorazowy, zanonimizowany eksport na poziomie problemu
   dla MoonBoard 2016 z polami: ID problemu, chwyty z rolą (start / środek / top), kąt, wycena autora i wycena
   społeczności, liczba powtórzeń, średnia ocena (gwiazdki), flaga benchmark, data dodania? Wystarczyłyby nam
   także same problemy z co najmniej kilkoma powtórzeniami.

Zobowiązujemy się, że:
- dane posłużą wyłącznie zespołowi i tylko w tym projekcie;
- nie opublikujemy ani nie przekażemy dalej surowych danych, a w raportach pokażemy tylko statystyki zbiorcze i wyniki modelu;
- podamy źródło „MoonBoard / Moon Climbing Ltd”;
- na Państwa prośbę lub po zakończeniu projektu usuniemy dane.

Chętnie podzielimy się wynikami: raportem, metrykami i wytrenowanym modelem do szacowania wycen.

Z wyrazami szacunku
[Imię i nazwisko], w imieniu zespołu ClimbVision
[Wydział], Politechnika Warszawska
[adres e-mail @pw.edu.pl]
