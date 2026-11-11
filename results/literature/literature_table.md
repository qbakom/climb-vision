# Porównanie z literaturą na podziale GradeNet/PointGrade (V4–V13, 10 klas)

Podział: train 20157, dev 2442, test 2497 (pliki ze https://github.com/jrchang612/MoonBoardRNN/tree/master/preprocessing). W surowych danych 10 tras train, 0 dev i 2 test ma powtórzony wpis chwytu: scalamy powtórzenia, żeby ocenić model na dokładnie tym samym podziale. W teście 5 tras ma ten sam zestaw chwytów z tymi samymi rolami (start/środek/top) co jakaś trasa treningowa, a 11 ten sam zestaw chwytów bez względu na role. Eksperyment uruchamiamy po zamrożeniu wyboru modelu (results/selection.json), więc nie wpływa na ten wybór.

| metoda | test exact | test ±1 | test F1 (macro) | źródło |
|---|---|---|---|---|
| GradeNet (Duh & Chang 2021), as reported in PointGrade Table 1 | 47.8% | 87.0% | 0.2347 | arXiv:2609.17770, Tabela 1 |
| XGBoost Regressor (PointGrade Table 1) | 44.6% | 85.7% | 0.2016 | arXiv:2609.17770, Tabela 1 |
| PointGrade (Stotz et al. 2026), Table 1 'Ours' | 54.2% | 88.0% | 0.2750 | arXiv:2609.17770, Tabela 1 |
| PointGrade 'Ours (No Hold Geometry)', Table 1 | 52.4% | 85.0% | 0.1900 | arXiv:2609.17770, Tabela 1 |
| nasz: prior_majority | 34.2% | 63.3% | 0.0510 | results/literature/gradenet_split.json |
| nasz: hgb[onehot+geom] | 50.2% | 84.5% | 0.2277 | results/literature/gradenet_split.json |
| nasz: deepset-ce | 53.5% | 86.5% | 0.2266 | results/literature/gradenet_split.json |
| nasz: deepset-coral | 52.7% | 89.1% | 0.2578 | results/literature/gradenet_split.json |
