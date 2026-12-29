# Instrukcja uruchomienia projektu `torcpy` na klastrze Ares (ACK Cyfronet AGH)

Krótka ściągawka **krok po kroku** z komendami do skopiowania i wklejenia w terminalu SSH na Aresie.

> **Ustawienia klastra zapisane centralnie w [config/ares.env](config/ares.env):**
> - Grant: `plgar2026-cpu`
> - Partycja: `plgrid`
> - Moduł: `mpi4py/3.1.5-gompi-2023b` (Python 3.11.5 + OpenMPI 4.1.6-GCC-13.2.0 + mpi4py 3.1.5)
> - Każdy skrypt automatycznie wyłącza Condę `(base)`, wykonuje `module purge` i ładuje poprawny moduł.

---

## Krok 1: Pobranie lub aktualizacja repozytorium na Aresie

Po zalogowaniu na Aresa (`ssh <login>@ares.cyfronet.pl`):

```bash
# Jeśli klonujesz po raz pierwszy:
git clone <URL_TWOJEGO_REPO> AR-torcpy
cd AR-torcpy

# Jeśli repo już istnieje — pobierz najnowsze zmiany:
cd ~/AR-torcpy
git fetch origin
git checkout setup_torcpy_benchmarks_ares
git pull
```

*(Jeśli branch został już zmergowany do `main`, użyj `git checkout main && git pull`.)*

---

## Krok 2: Jednorazowa konfiguracja środowiska (`.venv`)

Uruchom **raz** na węźle dostępowym Aresa (z katalogu głównego repozytorium):

```bash
bash scripts/setup_env.sh
```

Skrypt:
1. Wyłączy Condę `(base)`, zrobi `module purge` i załaduje `mpi4py/3.1.5-gompi-2023b`.
2. Utworzy `.venv` z flagą `--system-site-packages` (korzysta z klastrowego `mpi4py` — bez jego kompilacji).
3. Zainstaluje `torcpy` z `IBM/torc_py` (`--no-deps`), `termcolor`, `py-spy`, `pandas`, `matplotlib`.
4. Zweryfikuje poprawność importów i potwierdzi, że `mpi4py` pochodzi z modułu klastrowego.

---

## Krok 3: Szybki test weryfikacyjny (`smoke_test.sh`, limit 5 min)

Przed wysłaniem długich benchmarków odpal 5-minutowy smoke test na 2 węzłach (8 procesów MPI, 16 CPU):

```bash
sbatch scripts/smoke_test.sh
```

Sprawdź status w kolejce:

```bash
squeue -u $USER
```

Gdy zadanie się zakończy (zniknie z `squeue`), sprawdź logi:

```bash
# Podgląd wyjścia najnowszego smoke testu
ls -lt logs/torcpy_smoke_*.out | head -n 1
cat $(ls -t logs/torcpy_smoke_*.out | head -n 1)

# Sprawdzenie ewentualnych błędów (ostrzeżenia UCX na końcu mogą się pojawić — ważne, że job zakończył się SUKCESEM)
cat $(ls -t logs/torcpy_smoke_*.err | head -n 1)
```

W logu `.out` powinieneś zobaczyć:
- wynik `test_map.py` (200 zadań rozłożonych na 2 węzły i 8 procesów),
- czasy mini-wersji obu benchmarków dla `sequential`, `torcpy`, `multiprocessing` i `mpi4py.futures`,
- linię `SMOKE TEST ZAKOŃCZONY SUKCESEM!`.

---

## Krok 4: Uruchomienie ETAPU 1 (główne benchmarki) i ETAPU 2 (monitoring/profilowanie)

### Podgląd komend bez wysyłania (opcjonalnie):

```bash
bash scripts/run_stage1.sh --dry-run
```

### Wysłanie ETAPU 1 (zgrupowane w 6 jobów Slurma, domyślnie 3 powtórzenia):

```bash
bash scripts/run_stage1.sh
```

Zostanie wysłanych **tylko 6 zgrupowanych zadań** (żeby nie czekać długo w kolejce):
1. `s1_1node_baseline_mp` — czysty baseline sekwencyjny $T_1$ + `multiprocessing` (1–16 procesów + `chunksize`)
2. `s1_1node_torcpy_w1` — `torcpy` na 1 węźle (1–16 procesów MPI, `stealing` 0/1, `chunksize`)
3. `s1_1node_torcpy_threads` — `torcpy` na 1 węźle: wątki vs procesy (`TORCPY_WORKERS` 1/2/4, `--cpus-per-task=5`, efekt GIL)
4. `s1_2nodes_torcpy` — `torcpy` na 2 węzłach (2–16 procesów MPI, `stealing` 0/1, `chunksize`, hybrydowo `WORKERS=2`)
5. `s1_1node_mpi4py_futures` — `mpi4py.futures` na 1 węźle (`P = 2, 3, 5, 9, 17` = 1 master + 1..16 workerów)
6. `s1_2nodes_mpi4py_futures` — `mpi4py.futures` na 2 węzłach (`P = 3, 5, 9, 17` = 1 master + 2..16 workerów)

### Wysłanie ETAPU 2 (profilowanie `py-spy` z auto-fallbackiem na `cProfile`):

```bash
sbatch scripts/run_stage2_profile.sh
```

### Podgląd kolejki i postępu:

```bash
squeue -u $USER
# Podgląd na żywo wyjścia wybranego zadania:
tail -f logs/s1_2nodes_torcpy_<JOB_ID>.out
```

*(Jeśli chcesz ponownie uruchomić tylko jedną grupę z Etapu 1, np. z 5 powtórzeniami: `bash scripts/run_stage1.sh --only s1_2nodes_torcpy --repeats 5`.)*

---

## Krok 5 (po konsultacjach): ETAP 3 — strojenie parametrów `torcpy`

Porównuje ustawienia domyślne (`stealing=0, chunksize=1, yieldtime=0.01`) z siatką kombinacji `chunksize` oraz `TORCPY_SERVER_YIELDTIME` / `TORCPY_WORKER_YIELDTIME` w 2 zgrupowanych jobach (1 i 2 węzły):

```bash
bash scripts/run_stage3_tuning.sh --dry-run
bash scripts/run_stage3_tuning.sh
```

---

## Krok 6: Scalenie wyników, zebranie `sacct`, wykresy i pobranie danych

Gdy zadania z `squeue -u $USER` się zakończą, wykonaj po kolei na Aresie:

```bash
# 1) Załaduj środowisko projektu (można też użyć samego python3 z .venv)
source config/ares.env && ares_load_env

# 2) Scal wszystkie surowe pliki results/raw/*.csv -> results/benchmarks.csv (pomijając smoke test)
python3 scripts/merge_results.py --exclude-smoke

# 3) Zbierz statystyki Slurma (sacct) dla wszystkich wysłanych zadań -> results/sacct_summary.csv
bash scripts/collect_sacct.sh

# 4) Wygeneruj wykresy PNG i tabelę zbiorczą -> results/plots/
python3 analysis/plot_results.py
```

### Wysłanie wyników `results/` na GitHuba (zalecane):

```bash
git status
git add results/
git commit -m "Add Ares benchmark results (Stage 1 & 2)"
git push
```

### Alternatywnie: pobranie folderu `results/` lokalnie przez `scp` (uruchom na SWOIM komputerze):

```bash
scp -r <login>@ares.cyfronet.pl:~/AR-torcpy/results ./results_ares
```

Wykresy możesz też wygenerować lub dostosować lokalnie na swoim komputerze:

```bash
python3 analysis/plot_results.py --input results/benchmarks.csv --agg median
```

---

## Najczęstsze problemy i szybka diagnostyka

- **Conda `(base)` wchodzi w konflikt z modułem Pythona:**
  Wszystkie skrypty `.sh` automatycznie dezaktywują Condę i usuwają jej ścieżki z `PATH`. Jeśli uruchamiasz coś ręcznie na Aresie, wywołaj najpierw `source config/ares.env && ares_load_env`.
- **Ostrzeżenia UCX w pliku `.err` (`unexpected tag-receive descriptor ...`):**
  Znane ostrzeżenie warstwy komunikacyjnej na Aresie podczas zamykania MPI — jeśli `sacct` pokazuje `COMPLETED`, a pliki pojawiły się w `results/raw/`, wynik jest w pełni poprawny.
- **`py-spy` zwraca błąd uprawnień (`ptrace`):**
  `scripts/run_stage2_profile.sh` wykrywa to automatycznie i przełącza się na `cProfile`, zapisując raport tekstowy top 40 funkcji w `results/profiles/*_cprofile_rank0.txt`.
- **`mpi4py.futures` wymaga minimum 2 procesów MPI:**
  W `mpi4py.futures` rank `0` jest masterem i nie wykonuje obliczeń, dlatego wszystkie skrypty dla `W` workerów uruchamiają `W + 1` procesów MPI, a na wykresach oś X prezentuje liczbę workerów obliczeniowych `W`.
