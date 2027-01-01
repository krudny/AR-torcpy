# Materiały do prezentacji 2: torcpy na Aresie

Projekt: Algorytmy Równoległe, Akademia Górniczo-Hutnicza w Krakowie. Autorzy: Kamil Rudny, Oliwia Łośko.
Termin: konsultacje 4.01.2027.
Pliki: `prezentacja-2.md`, `prezentacja-2.pdf` (buduje `./build-presentation-2.sh`). Wykresy i tabele robi `python3 make_charts.py` z plików w `results/`.

**Oznaczenia źródeł:** **[A]** artykuł (`paper.pdf`), **[R]** README torcpy (github.com/IBM/torc_py), **[N]** nasze pomiary na Aresie, **[W]** ogólna wiedza, do sprawdzenia w dokumentacji.
To są materiały pomocnicze do sprawdzenia, a nie ostateczna interpretacja.

Pomiary domyślne pochodzą z joba **22197915** (`results/env.txt`, `results/sacct.txt`). Same pliki CSV nie mają numeru joba w środku. Dla pomiarów po strojeniu (`results/b1_tuned.csv`) nie mamy numeru joba.

---

## Slajd 1: tytuł

**O co chodzi:** druga prezentacja, tym razem z wynikami.

**Co widać / co się wydarzyło:** jeden job na dwóch węzłach, skończył się jako `COMPLETED` [N: `sacct.txt`, job 22197915].

**Co powiedzieć:** „Ostatnio był plan, teraz pokazujemy pierwsze pomiary."

**Możliwe pytanie:** „Czy to już wyniki końcowe?" Nie. Strojenie i profilowanie dopiero przed nami.

## Slajd 2: czym jest torcpy?

**O co chodzi:** przypomnienie z pierwszej prezentacji.

**Co widać / co się wydarzyło:** slajd skopiowany z `presentation.md` [A][R].

**Co powiedzieć:** „torcpy rozdaje zadania na procesy i wątki, a MPI działa pod spodem."

**Możliwe pytanie:** „Czy trzeba pisać MPI?" Nie, robi to torcpy [A].

## Slajd 3: postęp prac

**O co chodzi:** co z planu testów jest zrobione.

**Co widać / co się wydarzyło:** są trzy testy: równy `map`, nierówny `map` i Fibonacci [N: `b1_b2_map.csv`, `b3_stealing.csv`, `b4_fib.csv`, job 22197915]. Równy `map` został też dostrojony [N: `b1_tuned.csv`, numer joba nieznany]. Nie ma pomiarów z wieloma wątkami na proces ani z `py-spy`.

**Co powiedzieć:**
- torcpy rozdaje zadania na rdzenie i węzły, a MPI chowa pod spodem [A].
- Główne testy są za nami, dla `map` mamy już strojenie. Fibonacci jeszcze czeka.

**Możliwe pytanie:** „Czemu nie ma wątków?" Ten pomiar jest jeszcze do zrobienia.

## Slajd 4: metody pomiarów

**O co chodzi:** na czym i jak liczyliśmy.

**Co widać / co się wydarzyło:** [N: `env.txt`, job 22197915]
- węzły `ac0114` i `ac0115`, każdy ma 2 procesory Xeon Platinum 8268 po 24 rdzenie,
- Python 3.11.5, Open MPI 4.1.6, mpi4py 3.1.5, torcpy z GitHuba,
- pełne wersje: torcpy z GitHuba, commit zapisany w `env.txt`.

**Co powiedzieć:**
- Bierzemy medianę, bo pojedynczy wolny przebieg mniej ją psuje niż średnią [W].
- Speedup zawsze liczymy względem tego samego czasu sekwencyjnego, dla wszystkich trzech bibliotek.
- Efektywność 100% znaczy, że każdy worker jest w pełni wykorzystany.

**Możliwe pytanie:** „Jakie były zadania?" Pętle o zadanej liczbie kroków, patrz slajd 5.

## Slajd 5: obciążenia testowe

**O co chodzi:** jakie zadania liczą testy `map`.

**Co widać / co się wydarzyło:** [N: `b_map.py`, skryptu nie ma w repo]
- `uniform`: 960 zadań po 300 000 iteracji,
- `skew8`: 200 zadań, co 8. ma 1 200 000 iteracji, pozostałe po 120 000,
- `rand`: 200 zadań, od 50 000 do 600 000 iteracji, ziarno 42.

**Co powiedzieć:** „Długość zadania ustawiamy liczbą kroków pętli."

**Możliwe pytanie:** „Czemu stałe ziarno?" Żeby każdy przebieg liczył te same zadania [W].

## Slajd 6: czym jest strojenie?

**O co chodzi:** co znaczy „wynik domyślny" i „po strojeniu".

**Co widać / co się wydarzyło:** na 96 workerach [N: `b1_b2_map.csv` (domyślny), `b1_tuned.csv` (pozostałe)]: 4,936 s domyślnie, od 0,752 do 0,285 s po zmianach. Na 16–48 workerach szybszy bywa wariant `chunksize=10`, `yieldtime=0,001`; na wykresach jest zawsze `0,0001`.

**Co powiedzieć:** „Zadania są te same, zmieniamy tylko dwa ustawienia torcpy."

**Możliwe pytanie:** „Czy to najlepsze możliwe wartości?" Nie wiadomo, sprawdzonych było tylko kilka wariantów.

## Slajd 7: skalowanie `map`

**O co chodzi:** ile razy szybciej liczy torcpy, gdy dajemy więcej workerów, przed i po strojeniu. To samo równe obciążenie.

**Co widać / co się wydarzyło:**

Domyślnie (`chunksize=1`, `yieldtime=0,01`, stealing wyłączony) [N: `b1_b2_map.csv`, job 22197915]:

| workery | czas (s) | speedup | efektywność |
| --- | --- | --- | --- |
| 1 | 25,47 | 1,00 | 100% |
| 2 | 13,07 | 1,95 | 97% |
| 4 | 6,55 | 3,89 | 97% |
| 8 | 3,32 | 7,67 | 96% |
| 16 | 1,68 | 15,12 | 94% |
| 32 | 0,98 | 25,89 | 81% |
| 48 | 1,00 | 25,39 | 53% |
| 96 | 4,94 | 5,15 | 5% |

Po strojeniu (`chunksize=10`, `yieldtime=0,0001`, 3 powtórzenia) [N: `b1_tuned.csv`]:

| workery | mediana (s) | min–max (s) | speedup | efektywność |
| --- | --- | --- | --- | --- |
| 16 | 1,630 | 1,614–1,658 | 15,61 | 98% |
| 32 | 0,817 | 0,805–0,867 | 31,13 | 97% |
| 48 | 0,580 | 0,577–0,862 | 43,89 | 91% |
| 96 | 0,285 | 0,284–0,288 | 89,34 | 93% |

Na 96 jest 17 razy szybciej niż domyślnie.

Który parametr ile daje, na 96 [N: `b1_tuned.csv`]:

| `chunksize` | `yieldtime` | czas (s) |
| --- | --- | --- |
| 1 | 0,001 | 0,752 |
| 10 | 0,001 | 0,321 |
| 1 | 0,0001 | 0,356 |
| 10 | 0,0001 | 0,285 |

**Co powiedzieć:**
- Słaby wynik na 96 nie był granicą torcpy, tylko skutkiem ustawień domyślnych.
- Pomaga zarówno krótszy sen, jak i większe porcje. Najlepiej razem.

**Możliwe pytanie:** „Czemu domyślne ustawienia tak szkodzą?" Wiemy, co pomogło, ale nie zmierzyliśmy, gdzie dokładnie ginął czas. Przypuszczenie: bezczynne wątki śpią za długo, a przy `chunksize=1` idzie dużo osobnych wiadomości przez proces 0.

**Drugie pytanie:** „Czy `chunksize=10` z domyślnym snem by wystarczył?" Nie wiemy, takiego wariantu nie ma w pliku.

## Slajd 8: porównanie bibliotek

**O co chodzi:** ten sam równy `map` w trzech bibliotekach. torcpy po strojeniu, dwie pozostałe bez.

**Co widać / co się wydarzyło:** [N: `b1_b2_map.csv`, job 22197915; torcpy: `b1_tuned.csv`]

| workery | torcpy (po strojeniu) | multiprocessing | mpi4py.futures |
| --- | --- | --- | --- |
| 16 | 15,61× | 15,92× | 15,20× |
| 32 | 31,13× | 30,39× | 30,25× |
| 48 | 43,89× | 41,51× | 45,53× |
| 95 / 96 | 89,34× (96) | brak | 62,97× (95) |

Na 96 torcpy ma 0,285 s, a `mpi4py.futures` na 95 ma 0,404 s. Na 48 `mpi4py.futures` jest jeszcze trochę szybszy.

`multiprocessing` do 8 workerów ma efektywność lekko ponad 100% (np. 8,05× na 8). To drobna różnica względem czasu sekwencyjnego, przypuszczalnie zwykły rozrzut pomiaru.

**Co powiedzieć:**
- Po strojeniu torcpy wygrywa na dwóch węzłach.
- To nie jest do końca równe porównanie: stroiliśmy tylko torcpy.
- `multiprocessing` nie wyjdzie poza jeden węzeł [A].

**Możliwe pytanie:** „Czemu 95, a nie 96?" Przypuszczenie: w `mpi4py.futures` jeden proces jest masterem i nie liczy [A], więc z 96 procesów zostaje 95 workerów.

## Slajd 9: work stealing krok po kroku

**O co chodzi:** jak działa kradzież zadań, zanim pokażemy wyniki.

**Co widać / co się wydarzyło:** slajd skopiowany z `presentation.md` [A][R]. To opis mechanizmu, nie pomiar.

**Co powiedzieć:** „Bezczynny worker najpierw patrzy do własnej kolejki, potem prosi o zadanie inny proces."

**Możliwe pytanie:** „Czy stealing jest domyślnie włączony?" Nie, włącza go `TORCPY_STEALING`.

## Slajd 10: nierównomierne rozłożenie zadań

**O co chodzi:** czy kradzież zadań pomaga, gdy zadania są nierówne. 8 workerów.

**Co widać / co się wydarzyło:** [N: `b3_stealing.csv`, `b3_logs.txt`, job 22197915]

| obciążenie | wył.: mediana (min–max) | wł.: mediana (min–max) |
| --- | --- | --- |
| `skew8` | 2,63 s (2,63–2,69) | 1,34 s (1,33–1,45) |
| `rand` | 1,27 s (1,26–1,31) | 1,14 s (1,10–1,21) |

- Bez stealingu każdy proces wykonał po 75 zadań.
- Ze stealingiem przy `skew8` proces 0 wykonał 31 zadań, a pozostałe od 74 do 89.
- Przy `rand` ze stealingiem było od 69 do 79 zadań na proces.
- W logach z włączonym stealingiem pojawiły się ostrzeżenia UCX.

**Co powiedzieć:**
- Równa liczba zadań to nie to samo co równa ilość pracy.
- Przy `skew8` stealing skraca czas prawie 2×, przy `rand` tylko o trochę (1,12×).

**Możliwe pytanie:** „Co to jest `skew8`?" 200 zadań, co ósme 10 razy dłuższe (1 200 000 iteracji zamiast 120 000). Przy 8 procesach i cyklicznym rozdawaniu długie trafiają do jednego [N: `b_map.py`].

## Slajd 11: stealing: zadania na proces

**O co chodzi:** kto ile zadań wykonał przy `skew8`.

**Co widać / co się wydarzyło:** bez stealingu po 75 zadań na proces, ze stealingiem proces 0 wykonał 31, pozostałe od 74 do 89 [N: `b3_logs.txt`, job 22197915]. W logach są ostrzeżenia UCX.

**Co powiedzieć:** „Proces z długimi zadaniami robi ich mniej, resztę przejmują inni."

**Możliwe pytanie:** „Czy ostrzeżenia UCX psują wynik?" Job skończył się poprawnie, wpływu na czas nie mierzyliśmy.

## Slajd 12: Fibonacci

**O co chodzi:** zadania tworzą kolejne zadania. Liczymy `fib(35)`. Wszystkie przebiegi dały 9227465.

**Co widać / co się wydarzyło:** [N: `b4_fib.csv`, job 22197915]
- Bez stealingu najlepszy czas to 0,53 s (próg 28, 32 workery).
- Ze stealingiem od 4 workerów w górę jest od 2,0 do 42,4 razy wolniej. Najgorzej przy progu 25 i 48 workerach: 24,52 s zamiast 0,58 s.
- Ze stealingiem więcej workerów prawie zawsze znaczy dłużej. Spodziewaliśmy się, że stealing pomoże.
- Na 1 workerze próg 28 jest wolniejszy (5,43 s) niż próg 25 (4,42 s). Tego też nie umiemy wyjaśnić.
- Przy progu 25 i 4 workerach bez stealingu duży rozrzut: 1,56–3,13 s.

**Co powiedzieć:** „Stealing nie zawsze pomaga. Tutaj mocno szkodzi."

**Możliwe pytanie:** „Czemu?" Przypuszczenie: zadań jest dużo i są drobne, a każda kradzież to wiadomość przez MPI i czekanie, więc narzut przerasta zysk. Nie zmierzyliśmy tego.

**Drugie pytanie:** „Co robi próg?" Przypuszczenie: poniżej niego liczymy zwykłą rekurencją, bez nowych zadań.

## Slajd 13: wnioski i dalsze kroki

**O co chodzi:** trzy wnioski, główny sukces i plan na 18.01.

**Co widać / co się wydarzyło:** na 96 rdzeniach zeszliśmy z 4,94 s [N: `b1_b2_map.csv`] do 0,285 s [N: `b1_tuned.csv`], czyli 17 razy szybciej, z efektywnością 93%.

**Co powiedzieć:**
- Wąskim gardłem były ustawienia domyślne: `yieldtime=0,01 s` i `chunksize=1`.
- Stealing pomaga przy `skew8`, a szkodzi przy Fibonaccim.
- Na 18.01: czasy yield dla Fibonacciego ze stealingiem i tryb hybrydowy (`TORCPY_WORKERS > 1`).

**Możliwe pytanie:** „Czy te same ustawienia pomogą Fibonacciemu?" Nie wiemy, jeszcze tego nie zmierzyliśmy.

---

## Czego nie wiemy

- Ile było powtórzeń pomiarów domyślnych (po strojeniu były 3).
- Numer joba i środowisko dla `b1_tuned.csv`.
- Czy `yieldtime` zmienialiśmy dla serwera i workera razem (zakładamy, że tak) i czy stealing był wyłączony.
- Jaki `chunksize` miały testy `skew8` i `rand`.
- Log pokazuje `created=600` przy 200 zadaniach, więc liczby na proces to przypuszczalnie suma z 3 powtórzeń.
- Jak procesy były rozłożone na węzły i rdzenie.
- Czy „worker" to w każdym teście jeden proces. Logi potwierdzają to tylko dla 8 workerów w teście stealingu.
- Gdzie dokładnie ginął czas na 96 workerach przy ustawieniach domyślnych i skąd spowolnienie Fibonacciego ze stealingiem. Wyjaśnienia wyżej to przypuszczenia.
