# Materiały do prezentacji: torcpy

Projekt: Algorytmy Równoległe, Akademia Górniczo-Hutnicza w Krakowie. Autorzy: Kamil Rudny, Oliwia Łośko.
Terminy: konsultacje 4.01 (pierwsze wyniki), prezentacja 18.01.
Plik prezentacji: `presentation.md`, PDF budujesz przez `./build-presentation.sh`.

**Oznaczenia źródeł:** **[A]** artykuł (`paper.pdf`), **[R]** README torcpy (github.com/IBM/torc_py), **[N]** nasze uruchomienie na Aresie, **[W]** ogólna wiedza, do sprawdzenia w dokumentacji.
To są materiały pomocnicze do weryfikacji, a nie ostateczna interpretacja.

## Dwa pojęcia na start

- **Zadanie (task)** to funkcja plus jej argumenty, np. „przeskaluj obraz nr 17". Zadania są niezależne, więc można je liczyć jednocześnie.
- **Klaster** to wiele komputerów (węzłów) połączonych siecią. Programy na różnych węzłach nie widzą wspólnej pamięci, więc muszą wysyłać sobie dane. Standard do tego to **MPI**. Ręczne pisanie MPI jest żmudne, a torcpy ukrywa je pod prostym `map`.

---

## Slajd 1: tytuł

Biblioteka do rozdawania zadań w Pythonie, także na klastrze. Rysunek pokazuje jedno zadanie rozdane na wiele.
Artykuł: Hadjidoukas i in. (IBM Research Zurich), SoftwareX 12 (2020) 100517. Wersja kodu 0.1.1, licencja EPL 1.0 [A].

## Slajd 2: problem

**O co chodzi:** masz np. dużo plików do przetworzenia, każdy niezależnie. Zwykła pętla robi je po kolei na jednym rdzeniu. Te same zadania można rozdać na wiele rdzeni i całość kończy się szybciej. Na slajdzie jest 8 zadań i 4 rdzenie, ale to tylko schemat i nie mówi, ile razy szybciej.

**Co powiedzieć:**
- Zadania są niezależne, więc nic nie stoi na przeszkodzie, żeby liczyć je naraz.
- Na jednym komputerze Python ma gotowe narzędzia (`multiprocessing`, `concurrent.futures`). Artykuł podkreśla, że obsługują tylko jeden węzeł, więc na klastrze nie wystarczą [A].
- Na klastrze potrzeba MPI, a torcpy ukrywa je za prostym interfejsem.

**Możliwe pytanie:** „Czym to się różni od zwykłego multiprocessingu?" Odpowiedź: multiprocessing działa tylko na jednym komputerze, a torcpy także na wielu.

## Slajd 3: zadania niezależne (embarrassingly parallel)

**O co chodzi:** „embarrassingly parallel" (dosłownie „żenująco równoległe") to najłatwiejszy rodzaj równoległości: zadania są niezależne i nie muszą się ze sobą komunikować, więc nie trzeba ich synchronizować. Nazwa nie oznacza, że coś jest złe, tylko że zrównoleglenie jest „zbyt proste, żeby było czym się chwalić" [W].

**Trzy kroki:**
1. **Rozdzielenie:** orkiestrator (u nas proces 0 z funkcją `main`) dzieli listę zadań i rozdaje je workerom.
2. **Liczenie:** każdy worker robi swoje zadania sam, bez rozmów z innymi.
3. **Zbieranie:** wyniki wracają do orkiestratora, który łączy je w całość.

**Przykład z artykułu [A]:** przygotowanie obrazów ImageNet do uczenia sieci. `torc.map` rozdziela obrazy porcjami po 32 (`chunksize`). Każde zadanie wczytuje obraz, zmienia rozmiar i stosuje filtry. Wyniki wracają i są zapisywane do jednego pliku HDF5. Z takimi zadaniami torcpy radzi sobie najlepiej.

**Powiązanie z kolejnymi slajdami:** to jest ten schemat, który torcpy automatyzuje (slajd 4 i dalej). Kradzież zadań (slajd 8) pomaga, gdy zadania trwają różnie długo.

**Możliwe pytanie:** „Skoro zadania są niezależne, po co cokolwiek poza pętlą?" Odpowiedź: ktoś musi je rozdać, zebrać wyniki i dopilnować, żeby żaden worker nie czekał bez pracy.

## Slajd 4: czym jest torcpy?

**O co chodzi:** to biblioteka do tzw. równoległości zadaniowej (task parallelism). Rozdajesz wiele zadań, a biblioteka sama dba o to, kto je liczy.

- **PEP 3148** to dokument opisujący standardowy interfejs „futures" w Pythonie (od wersji 3.2). `submit(f, arg)` wysyła zadanie i zwraca „obietnicę" wyniku (future). `wait()` czeka na zakończenie. `map(f, lista)` robi to samo dla całej listy i zwraca listę wyników [A]. torcpy ma ten sam interfejs, więc ktoś znający `concurrent.futures` od razu go rozumie.
- **spmd:** domyślnie jeden proces (master) rozdaje pracę innym. `spmd(f)` uruchamia funkcję `f` na wszystkich procesach naraz, jak w klasycznym MPI. Dzięki temu można wywołać stary kod MPI wewnątrz zadania [A].
- **Kod na slajdzie** (przykład z README, nazwy po angielsku [R]): `square` podnosi liczbę do kwadratu, `torc.map` liczy ją równolegle dla liczb 0–9, a `torc.start(main)` uruchamia całość. Start: `mpirun -n N python3 script.py` [R].

**Możliwe pytanie:** „Po co `if __name__ == '__main__'`?" Odpowiedź: artykuł mówi, że `start` jest funkcją kolektywną i musi być wywołana wewnątrz `__main__` [A].

## Slajd 5: czemu torcpy, a nie natywne API Pythona?

**O co chodzi:** `concurrent.futures` to wbudowany w Pythona moduł (od wersji 3.2) do równoległego liczenia zadań. `ProcessPoolExecutor` rozdaje zadania procesom, a `ThreadPoolExecutor` wątkom [A]. Interfejs jest ten sam co w torcpy (PEP 3148): `submit`, `map`, `wait`. Różnica jest w tym, gdzie to działa.

**Co powiedzieć:**
- Kod wygląda prawie tak samo. Kto zna `concurrent.futures`, od razu zrozumie torcpy.
- Artykuł: oba natywne moduły (`multiprocessing` i `concurrent.futures`) obsługują tylko jeden węzeł wielordzeniowy i nie nadają się do klastrów i superkomputerów [A].
- Według tabeli 1 `concurrent.futures` nie ma zagnieżdżonych zadań ani zwykłego MPI (SPMD) [A].
- torcpy dodaje: pracę na wielu węzłach przez MPI, zagnieżdżone zadania, kradzież zadań i `spmd` [A].
- Różnica w kodzie: torcpy wymaga `torc.start(main)` zamiast menedżera `with ...Executor()`, a uruchamia się je przez `mpirun` [R].

**Możliwe pytanie:** „Po co torcpy, skoro wystarczy `concurrent.futures`?" Odpowiedź: gdy wystarczy jeden komputer, faktycznie wystarczy. torcpy ma sens, gdy zadań jest tyle, że potrzeba kilku węzłów klastra.

## Slajd 6: do czego się przydaje

**O co chodzi:** wszystkie cztery zastosowania mają wspólną cechę: dużo niezależnych obliczeń.

- **Optymalizacja numeryczna:** szukanie najlepszych parametrów modelu. Każda próba to osobne zadanie.
- **Ocena niepewności wyników:** ocena, jak bardzo można ufać wynikowi symulacji. **TMCMC** (Transitional Markov Chain Monte Carlo) to metoda bayesowska, która wymaga wielu niezależnych symulacji [A, W].
- **Przeszukiwanie parametrów:** ta sama funkcja dla wielu zestawów parametrów.
- **Preprocessing dla deep learningu:** przygotowanie obrazów do uczenia sieci (wczytanie, zmiana rozmiaru, zapis do jednego pliku) [A].

**Liczby z artykułu [A]:**
- Test: 20 pierwszych klas ImageNet, 2 węzły IBM Power S822LC, `chunksize` 32.
- **Efektywność** to speedup podzielony przez liczbę rdzeni. Przy 40 procesach po jednym wątku wynosi ok. 62%. To znaczy, że 40 procesów działa jak ok. 25 idealnych (moje przeliczenie [W]).
- Maksymalny speedup 31,6× przy 40 procesach × 4 wątki. Artykuł tłumaczy brak idealnego skalowania tym, że dekompresja obrazów mocno obciąża pamięć węzła.

**Uwaga:** artykuł podaje też, że TMCMC osiągnął ponad 90% efektywności na 1024 węzłach Piz Daint. Dotyczyło to wersji C/C++ (TORC), a nie samego torcpy [A]. Nie przypisujcie tego torcpy.

## Slajd 7: jak to zrównoleglono?

**O co chodzi:** program to wiele procesów MPI, zwykle jeden na węzeł. Każdy proces ma trzy elementy [A]:

- **Workery (wątki robocze):** liczą zadania. Liczbę ustawia `TORCPY_WORKERS` (domyślnie 1).
- **Kolejki zadań:** lista zadań czekających na liczenie. Są osobne kolejki dla różnych poziomów zagnieżdżenia.
- **Wątek serwera:** jeden na proces. Przyjmuje zadania z innych procesów, odbiera gotowe wyniki i obsługuje prośby o kradzież zadań.

**Dwie zasady rozdawania [A]:**
- Zadania pierwszego poziomu rozdawane są po kolei, cyklicznie (round-robin).
- Zadania zagnieżdżone (tworzone przez inne zadania) zostają w tym samym procesie.
- Razem z kradzieżą to sprzyja kradzieży dużych zadań, a drobne liczą się lokalnie.

**Inne fakty z artykułu [A]:**
- Gdy jest jeden proces z wieloma wątkami, wszystko idzie przez pamięć współdzieloną, bez MPI.
- Zadania to słowniki Pythona, które mają mniejszy narzut niż obiekty.
- Wynik zadania wraca do procesu, który je utworzył.
- Rysunek jest uproszczony: jeden proces na węzeł. Artykuł pisze tak samo.

**Możliwe pytanie:** „Dlaczego wątki, skoro Python ma GIL?" Odpowiedź na slajdzie 10.

## Slajd 8: work stealing

**O co chodzi:** kradzież pracy to równoważenie obciążenia. Jeśli worker skończył swoje zadania, a inny proces ma ich za dużo, bezczynny worker bierze zadania od niego. Przydaje się, gdy zadania trwają różnie długo.

**Kroki [A]:**
1. Bezczynny worker szuka zadania w lokalnych kolejkach, zaczynając od najwyższego niepustego poziomu.
2. Jeśli nic nie ma, wysyła prośbę (synchroniczną) do wątku serwera następnego procesu (wg numeru rank).
3. Serwer szuka zadania w swoich kolejkach, zaczynając od najniższego poziomu (najmniejsze zadania).
4. Jeśli znajdzie, zadanie wraca do workera. Jeśli nie, worker pyta kolejny proces, aż coś dostanie albo sprawdzi wszystkie.
5. Worker liczy zadanie.

Serwer używa nieblokujących wywołań MPI z oddawaniem procesora, bo blokujące `MPI_Recv` spowalniały workery [A].

**Ważne:** `TORCPY_STEALING` jest domyślnie wyłączony [A]. Żeby zobaczyć efekt, musicie go włączyć. To dobry temat porównania „stealing wł./wył." w projekcie.

**Możliwe pytanie:** „Skąd serwer wie, że ma wolne zadania?" Z własnych kolejek. Nie ma centralnego planisty, każdy proces ma swoje.

## Slajd 9: narzędzia i porównanie z innymi

**Narzędzia [A]:** Python, mpi4py (wiązania MPI dla Pythona), moduły standardowe `threading` i `queue`.

**Tabela (tabela 1 z artykułu [A]):**
- **PEP 3148:** standardowy interfejs `submit` / `map` / `wait`.
- **Klastry:** praca na wielu węzłach.
- **Zagnieżdżone zadania:** zadanie może tworzyć kolejne zadania i na nie czekać.
- **MPI SPMD:** możliwość użycia zwykłego kodu MPI wewnątrz zadania.

**Teza artykułu:** torcpy jako jedyne ma wszystkie cztery cechy naraz [A]. Dask ma zagnieżdżanie tylko „nieefektywnie" (przez dodatkowych workerów). `mpi4py.futures` ma master, który nie bierze udziału w obliczeniach, a torcpy ma.

**Pytanie:** „Dlaczego Dask nie ma PEP 3148?" Odpowiedź: tak podaje artykuł (wersja Dask 1.2.2). Nowsze wersje mogą się różnić.

## Slajd 10: ograniczenie GIL

**O co chodzi:** GIL (Global Interpreter Lock) to blokada w interpreterze Pythona. W jednym procesie kod Pythona wykonuje naraz tylko jeden wątek, choćby wątków było cztery. Pozostałe czekają na swoją kolej. Artykuł zaznacza, że przy wielu workerach wykonujących kod Pythona wydajność jest przez to ograniczona [A].

**Lewa strona rysunku:** 1 proces, 4 wątki. Tylko wątek 1 ma „przepustkę", pozostałe czekają.
**Prawa strona:** 4 procesy MPI. Każdy ma własny interpreter i własny GIL, więc liczą naprawdę równolegle. Dlatego procesy MPI nie są blokowane tak jak wątki.

**Co z tego dla projektu:**
- Wątki pomagają, gdy zadanie głównie czeka (dysk, sieć) albo woła zewnętrzny kod, np. skrypt symulacji [W]. W artykule zadania wołały zewnętrzny skrypt [A].
- Przy czystym Pythonie lepsze są procesy [W].
- W teście z artykułu dodatkowe wątki nadal poprawiły wynik (31,6× przy 40×4) [A], więc proporcję procesów do wątków trzeba zmierzyć, a nie zgadywać.

**Możliwe pytanie:** „To po co torcpy ma wątki?" Odpowiedź: workery to wątki, a wątek serwera działa obok nich. Artykuł mówi, że ta kombinacja daje elastyczność (tryb MPI+X) [A].

## Slajd 11: środowisko, klaster Ares

**O co chodzi:** to droga programu od kodu do wyniku na klastrze.
- **Ares** to klaster ACK Cyfronet AGH.
- **Slurm** to system kolejkowy: nie uruchamiacie programu bezpośrednio, tylko zlecacie go.
- **`sbatch`** wysyła do Slurma skrypt z opisem zlecenia (ile węzłów, procesów, jak długo). Skrypt zwykle zawiera linie `#SBATCH` [W].
- **`mpirun`** uruchamia wiele procesów jednego programu.
- **torcpy** w tych procesach rozdaje zadania.
- **Pomiary:** czasy i profile.

Wstępny test uruchomienia zakończył się powodzeniem [N]. Szczegóły na slajdzie 12.

**Uwaga:** artykuł testowano na Pythonie 3.6.9 i IBM Spectrum MPI [A]. My mamy Python 3.11 i OpenMPI, więc wyniki bezwzględne mogą się różnić.

## Slajd 12: wstępny test, przykład uruchomienia

Dane z wyjścia są z naszego uruchomienia na Aresie [N]. Kod `test_map.py` to uproszczony przykład napisany pod to wyjście. Prawdziwy skrypt może się różnić.

**Co robi kod:**
- `torc.map(work, range(200))` tworzy 200 zadań.
- Każde zadanie zwraca nazwę węzła, na którym się wykonało (`socket.gethostname()`).
- `sorted(set(hosts))` to lista węzłów, które w ogóle liczyły. Wyszły dwa: `ac0119` i `ac0122`, więc zadania faktycznie rozeszły się po obu węzłach.
- `time: 1.62` to czas (w sekundach) całego `map`, zmierzony w skrypcie.

**Co znaczy wyjście:**
- `sbatch --wait j.sh` zleca zadanie Slurmowi i czeka, aż się skończy.
- Linie `TORCPY: node[i]: created=..., executed=...` wypisuje torcpy na końcu dla każdego procesu (8 procesów, numerowanych 0–7). `created` to ile zadań powstało w tym procesie, `executed` ile wykonał.
- `created=200` ma tylko proces 0, bo tam działa `main`. Wykonały je wszystkie 8 procesów: 21, 23, 30, 24, 24, 26, 26, 26 (razem 200). Dlatego wykres na slajdzie ma 8 słupków.
- `sacct`: zlecenie `COMPLETED`, trwało 5 s, użyło 2 węzłów i 16 CPU.

**Uwaga o równomierności:** przy idealnym rozdaniu byłoby po 25. Różnice (21–30) mogą wynikać z kradzieży zadań albo z kolejności pracy workerów. Nie wiemy, czy w `j.sh` był włączony `TORCPY_STEALING`. Sprawdźcie i powiedzcie to wprost, jeśli ktoś zapyta.

**Komunikaty UCX** (`unexpected tag-receive descriptor ... was not matched`) pojawiły się na końcu. Zlecenie skończyło się jako COMPLETED, więc nie zepsuły wyniku, ale warto je zapamiętać jako ostrzeżenie środowiska [W]. Nie pokazujemy ich na slajdzie.

**Nie pokazujemy** wcześniejszej nieudanej próby (job 21957754, `FAILED` po 1 s). To normalne przy konfiguracji skryptu.

## Slajd 13: plan testów

**O co chodzi:** wyniki mają mówić, kiedy torcpy się opłaca.

- **Nierówny map:** zadania o różnym czasie trwania. Tu stealing powinien pomóc, bo bez niego część workerów kończy wcześniej [W].
- **Fibonacci rekurencyjny:** przykład z artykułu (Listing 1). Zadanie tworzy dwa podzadania i czeka na nie. `wait()` zwalnia wątek workera, żeby mógł liczyć inne zadania [A]. Poniżej pewnej głębokości liczy się sekwencyjnie, żeby nie tworzyć za dużo zadań.
- **torcpy, multiprocessing, mpi4py.futures:** baza odniesienia. `multiprocessing` działa tylko na jednym węźle. `mpi4py.futures` działa na klastrze, ale master nie liczy i nie ma zagnieżdżania [A].
- **Zmieniane parametry:**
  - procesy i węzły (jak wynik skaluje się ze sprzętem),
  - wątki na proces (`TORCPY_WORKERS`),
  - stealing (`TORCPY_STEALING`),
  - **chunksize:** ile zadań `map` pakuje w jedną porcję. W artykule użyto 32, żeby zmniejszyć liczbę zadań [A].

**Wynik testów:** wykresy speedupu względem liczby procesów, osobno dla każdego benchmarku. **Speedup** to czas na jednym procesie podzielony przez czas na N procesach.

**Pomysł:** autorzy stroili torcpy na benchmarkach z `mpi4py.futures` (`run_julia.py`, `perf_primes.py`) [A]. Można ich użyć jako gotowych testów.

## Slajd 14: monitoring i ulepszenie

**Monitoring:**
- **`sacct`:** polecenie Slurma, które pokazuje czas i zużycie zasobów zlecenia [W]. Już go używamy (slajd 12).
- **`py-spy`:** profiler Pythona, pokazuje, które funkcje zjadają czas [W]. Nie wymaga zmian w kodzie.
- **Własne timery:** mierzymy osobno rozdawanie i liczenie (artykuł mierzył spawnowanie, wykonanie i czekanie razem [A]).

**Ulepszenie: strojenie parametrów.**
- **`chunksize`:** większe porcje to mniejszy narzut, ale mniej równomierne obciążenie [W].
- **`TORCPY_SERVER_YIELDTIME`, `TORCPY_WORKER_YIELDTIME`:** jak długo bezczynny wątek serwera lub workera „śpi", oddając procesor. Domyślnie 0,01 s [A]. Artykuł podkreśla, że serwer powinien używać nieblokujących wywołań MPI z oddawaniem procesora [A].
- **Sposób:** sprawdzamy kilka wartości każdego parametru, wybieramy najlepszą kombinację i porównujemy z ustawieniami domyślnymi.

**Wykres (schemat):** pokazuje, co chcemy uzyskać. Przerywana szara linia to idealne skalowanie, szara to ustawienia domyślne, pomarańczowa to po strojeniu. Kształt krzywych jest ilustracyjny, bez liczb. Prawdziwe wykresy zrobimy z pomiarów.

## Slajd 15: harmonogram i ryzyka

**Harmonogram:** benchmarki i monitoring przed konsultacjami 4.01, kiedy pokażemy pierwsze wyniki. Po nich ulepszenie (strojenie parametrów) i sprawozdanie, a 18.01 prezentacja projektu. Podział kroków wokół 4.01 to nasze założenie, bo nie mamy dat pośrednich.

**Ryzyka:**
- **Archiwalny kod:** repozytorium zarchiwizowane przez właściciela 22.07.2024 [R]. Nie spodziewamy się poprawek.
- **Kolejka na klastrze:** czekanie na węzły ogranicza liczbę prób.
- **Ograniczone profilowanie:** trudno zajrzeć naraz w wątki Pythona i MPI.
- **Czwarte ryzyko, którego nie ma na slajdzie:** artykuł wymienia obsługę wyjątków w zadaniach i lepszą zgodność z PEP 3148 jako plany autorów [A]. Wynika z tego, że w wersji 0.1 mogą być braki. Warto sprawdzić, co się dzieje, gdy zadanie rzuci wyjątek.

## Slajd 16: źródła

- P. E. Hadjidoukas, A. Bartezzaghi, F. Scheidegger, R. Istrate, C. Bekas, A. C. I. Malossi, *torcpy: Supporting task parallelism in Python*, SoftwareX 12 (2020) 100517, doi:10.1016/j.softx.2020.100517.
- github.com/IBM/torc_py (kod i dokumentacja).
- docs.hpc.cyfronet.pl (dokumentacja klastra Ares).

## Slajd 17: dziękujemy za uwagę

Podpis: Kamil Rudny, Oliwia Łośko, Algorytmy Równoległe, Akademia Górniczo-Hutnicza w Krakowie.

---

## Czego nie wiemy

- Wartości z tabeli porównawczej dotyczą wersji z 2020 roku (np. Dask 1.2.2, SCOOP 0.7.1.1). Mogły się zmienić.
- Opisy narzędzi oznaczone **[W]** pochodzą z ogólnej wiedzy. Sprawdźcie je w dokumentacji (`docs.hpc.cyfronet.pl`, strona py-spy).
- Zawartość `j.sh` (w tym czy był włączony stealing) znacie tylko wy.
