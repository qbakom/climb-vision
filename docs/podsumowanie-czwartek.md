# Podsumowanie na czwartek 12.11.2026 (10 zdań)

1. Zbudowaliśmy fundament ClimbVision: oceniarkę trudności tras MoonBoard 2016 z funkcją `predict()` i CLI, wspólną
   mapę 140 chwytów boardu, kontrakt danych dla części wideo i plan następnych kroków, a całość od pobrania danych do
   tabel wyników odtwarza jedna komenda `uv run climbvision-pipeline`.
2. Pracujemy na publicznym zbiorze 30 642 problemów zebranym w 2020 r. przez autorów GradeNet, z którego po walidacji
   i usunięciu 113 duplikatów zostało 30 507 tras, a 15% z nich (4 576) odłożyliśmy jako test w pierwszym commicie,
   zanim powstał kod modeli ([`data/README.md`](../data/README.md)).
3. Zgodnie ze wskazówką ze spotkania 05.11 oceniamy na trasach z ≥ 5 przejściami, ale trening tylko na trasach z ≥ 10
   lub ≥ 20 przejściami pogorszył wynik nawet na trasach z ≥ 20 przejściami (zostaje za mało danych), więc trenujemy
   od 2 przejść ([`results/threshold/threshold_table.md`](../results/threshold/threshold_table.md)).
4. Drabinka modeli (baseline, regresja logistyczna na cechach geometrycznych, boosting, DeepSet i Set Transformer)
   pokazała, że w każdej rodzinie regresja porządkowa jest lepsza od zwykłej klasyfikacji i obniża średni błąd
   o 0,08–0,15 stopnia ([`results/ladder/ladder_table.md`](../results/ladder/ladder_table.md)).
5. Model końcowy, DeepSet z głowicą porządkową CORAL, zmierzony raz na 2 019 trasach testowych trafia dokładnie
   w 51,9% tras, z dokładnością do jednego stopnia Font w 84,0% i średnio myli się o 0,678 stopnia, podczas gdy klasa
   większościowa daje 44,7%, 60,1% i 1,646 ([`results/final/test_table.md`](../results/final/test_table.md)).
6. Na 67 benchmarkach testu wynik jest wyraźnie słabszy (23,9% trafień, MAE 1,194), a analiza błędów pokazuje, że model
   zaniża trudne trasy i ściąga wyceny w stronę najczęstszego 6B+
   ([`results/error_analysis/val_error_analysis.md`](../results/error_analysis/val_error_analysis.md)).
7. Na tym samym podziale co literatura (test GradeNet: 2 497 tras, skala V4–V13) nasz DeepSet osiąga 53,5% trafień,
   a z głowicą CORAL 89,1% w ±1 stopniu, wobec 46,7% i 84,7% w GradeNet oraz 54,2% i 88,0% w PointGrade, który
   dodatkowo korzysta ze skanów 3D chwytów
   ([`results/literature/literature_table.md`](../results/literature/literature_table.md)).
8. Hipoteza o kierunku i typie chwytów potwierdziła się częściowo: atrybuty chwytów, w tym pary kolejnych chwytów
   ciągnących w tę samą stronę, poprawiają model widzący tylko położenie chwytów (MAE z 1,138 do 0,854), ale nie pomagają
   modelowi, który zna tożsamość każdego chwytu i na stałym boardzie uczy się tej informacji z danych
   ([`results/hypothesis/`](../results/hypothesis/)).
9. Typy i kierunki chwytów to na razie etykiety maszynowe o niskiej pewności, więc ten wynik jest wstępny, a kolejna
   iteracja oceniarki zaczyna się od ręcznej anotacji 140 chwytów, lepszego wyceniania trudnych tras i uczenia na
   wycenie społeczności ([`docs/nastepne-kroki.md`](nastepne-kroki.md)).
10. Część wideo ma gotowy kontrakt (3 aspekty, instrukcja nagrań i anotacji, JSON Schema z przykładem, skrypty
    porównania model–anotacja) i czeka na pierwsze nagrania zespołu do pilota, a ponieważ status prawny danych jest
    niejasny (brak licencji, Moon Climbing nie udostępnia danych), przygotowaliśmy mail do twórców i prosimy o pomoc
    w potwierdzeniu, że użycie badawcze jest dopuszczalne ([`docs/mail-do-tworcow.md`](mail-do-tworcow.md)).
