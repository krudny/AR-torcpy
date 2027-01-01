---
marp: true
paginate: true
size: 16:9
footer: "Kamil Rudny · Oliwia Łośko — Algorytmy Równoległe, AGH"
style: |
  section {
    --accent: #e8512a;
    --ink: #1b1b1a;
    --mute: #77766f;
    --line: #d8d6cf;
    --soft: #f0efea;
    font-family: -apple-system, "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    background: #fbfbf9;
    color: var(--ink);
    font-size: 26px;
    line-height: 1.4;
    padding: 46px 72px 64px;
    display: block;
    place-content: start;
  }
  section.title { display: flex; flex-direction: column; place-content: center; }
  svg.pad { width: calc(100% + 6px); margin: 0 -3px; }
  h1 {
    font-size: 42px; font-weight: 700; letter-spacing: -0.02em;
    margin: 0 0 20px; color: var(--ink);
  }
  h1::after {
    content: ""; display: block; width: 52px; height: 5px;
    background: var(--accent); margin-top: 12px; border-radius: 3px;
  }
  section.title h1 { font-size: 62px; line-height: 1.1; margin-bottom: 36px; }
  section.title h1 em { font-style: normal; color: var(--accent); }
  section > footer { font-size: 15px; color: var(--mute); left: 72px; right: 160px; bottom: 26px; }
  section::after { font-size: 16px; color: var(--mute); right: 72px; bottom: 26px; background: none; }
  ul { padding-left: 1.1em; margin: 0; }
  li { margin: 0.4em 0; }
  li::marker { color: var(--accent); }
  li small { display: block; color: var(--mute); font-size: 0.72em; line-height: 1.3; }
  strong { font-weight: 700; }
  code {
    background: var(--soft); color: var(--ink); border-radius: 6px;
    padding: 0.05em 0.3em; font-size: 0.85em;
  }
  pre {
    background: #fff; border: 2px solid var(--line); border-radius: 14px;
    padding: 20px 24px; font-size: 21px; line-height: 1.5; margin: 0;
  }
  pre code { background: none; padding: 0; font-size: inherit; }
  pre code span { color: var(--ink) !important; }
  pre code .hljs-keyword, pre code .hljs-built_in { color: var(--accent) !important; }
  pre code .hljs-comment { color: var(--mute) !important; }
  pre.bare { background: none; border: none; padding: 0; font-size: 16.5px; line-height: 1.45; }
  pre.bare .k { color: var(--accent); }
  pre.bare .m { color: var(--mute); }

  .row { display: grid; gap: 16px; align-items: stretch; }
  .c2 { grid-template-columns: 1fr 1fr; }
  .c3 { grid-template-columns: 1fr 1fr 1fr; }
  .c4 { grid-template-columns: 1fr 1fr 1fr 1fr; }
  .c4n { grid-template-columns: 252px 16px 252px 96px 252px 16px 252px; column-gap: 0; }
  .c4n > :nth-child(1) { grid-column: 1; }
  .c4n > :nth-child(2) { grid-column: 3; }
  .c4n > :nth-child(3) { grid-column: 5; }
  .c4n > :nth-child(4) { grid-column: 7; }
  .box { border: 2px solid var(--line); border-radius: 14px; padding: 16px 22px; background: #fff; }
  .box.acc { border-color: var(--accent); }
  .box h3 {
    margin: 0 0 8px; font-size: 19px; font-weight: 700; color: var(--accent);
    text-transform: uppercase; letter-spacing: 0.06em;
  }
  .note { font-size: 19px; line-height: 1.35; padding: 12px 18px; }
  .chips { margin-top: 16px; }
  .chip {
    display: inline-block; border: 1.5px solid var(--line); border-radius: 999px;
    padding: 4px 16px; font-size: 20px; margin: 4px 8px 4px 0; background: #fff;
  }
  .chip.acc { border-color: var(--accent); color: var(--accent); font-weight: 600; }
  .cap { font-size: 19px; line-height: 1.35; color: var(--mute); margin: 0; }
  .mute { color: var(--mute); }

  svg { display: block; width: 100%; }
  svg .bx   { fill: #fff; stroke: #cfcdc5; stroke-width: 2; }
  svg .bxs  { fill: #f0efea; stroke: #cfcdc5; stroke-width: 2; }
  svg .bxn  { fill: none; stroke: #cfcdc5; stroke-width: 2; }
  svg .bxd  { fill: none; stroke: #b8b6ad; stroke-width: 2; stroke-dasharray: 6 5; }
  svg .bxa  { fill: #fff; stroke: #e8512a; stroke-width: 2.5; }
  svg .bxf  { fill: #e8512a; stroke: none; }
  svg .ln   { stroke: #9a988f; stroke-width: 2; fill: none; }
  svg .lng  { stroke: #9a988f; stroke-width: 3; fill: none; }
  svg .lnd  { stroke: #9a988f; stroke-width: 2; fill: none; stroke-dasharray: 6 5; }
  svg .lna  { stroke: #e8512a; stroke-width: 3; fill: none; }
  svg .lnad { stroke: #e8512a; stroke-width: 3; fill: none; stroke-dasharray: 8 6; }
  svg .tx   { fill: #1b1b1a; font-size: 18px; }
  svg .txb  { fill: #1b1b1a; font-size: 22px; font-weight: 700; }
  svg .txm  { fill: #77766f; font-size: 17px; }
  svg .txa  { fill: #e8512a; font-size: 19px; font-weight: 700; }
  svg .txw  { fill: #fff; font-size: 18px; font-weight: 600; }
  svg .mono { fill: #77766f; font-size: 19px; font-family: ui-monospace, Menlo, Consolas, monospace; }
  svg .hl   { paint-order: stroke; stroke: #fbfbf9; stroke-width: 8px; stroke-linejoin: round; }

  .g3 { display: grid; grid-template-columns: 1fr 1fr; column-gap: 40px; row-gap: 16px; align-items: stretch; }
  .g3 pre { font-size: 19px; line-height: 1.5; }
  .pts { margin-top: -4px !important; display: flex; flex-direction: column; justify-content: space-between; margin: 0; padding-left: 1.1em; font-size: 21px; line-height: 1.35; }
  .pts li { margin: 0; }
  .pts ul { font-size: 19px; margin: 4px 0 0; }
  .pts ul li { margin: 2px 0; }
  .g3 .box { display: flex; align-items: center; font-size: 19px; line-height: 1.35; padding: 12px 18px; }
  .g3 .cap { align-self: stretch; display: flex; align-items: center; padding: 12px 0; }

  .flow { display: flex; align-items: stretch; gap: 10px; margin: 6px 0 22px; }
  .flow .step {
    flex: 1; border: 2px solid var(--line); border-radius: 14px; background: #fff;
    padding: 16px 10px; text-align: center;
  }
  .flow .step.acc { border-color: var(--accent); }
  .flow .step b { display: block; font-size: 26px; font-family: ui-monospace, Menlo, Consolas, monospace; }
  .flow .step span { font-size: 17px; color: var(--mute); line-height: 1.25; display: block; margin-top: 4px; }
  .flow i { color: var(--accent); font-style: normal; font-size: 34px; align-self: center; }
  .ok {
    border-left: 6px solid var(--accent); background: #fff; border-radius: 0 12px 12px 0;
    padding: 14px 22px; margin-top: 0;
  }
  .ok b { font-size: 26px; }
  .ok span { display: block; color: var(--mute); font-size: 21px; }

  .tiles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; align-items: stretch; }
  .tile { border: 2px solid var(--line); border-radius: 14px; background: #fff; padding: 22px 18px; }
  .tile svg { width: 64px; height: 64px; display: block; margin-bottom: 14px; }
  .tile b { display: block; font-size: 23px; line-height: 1.25; }
  .tile span { display: block; font-size: 18px; color: var(--mute); margin-top: 6px; }
  .big { display: flex; align-items: center; gap: 22px; margin-top: 16px; padding: 16px 24px; }
  .big strong { font-size: 54px; color: var(--accent); line-height: 1; }
  .big span { font-size: 22px; }

  section table { display: table; border-collapse: collapse; width: 100%; font-size: 22px; margin: 0; }
  section table th, section table td { background: none; border: none; }
  section table tr { background: transparent !important; }
  th { font-weight: 600; color: var(--mute); font-size: 18px; text-align: center; padding: 6px 8px 12px; }
  th small { display: block; font-weight: 400; font-size: 14px; line-height: 1.2; margin-top: 2px; }
  td { text-align: center; padding: 10px 8px; border-top: 1px solid var(--line) !important; }
  td:first-child { text-align: left; font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 21px; }
  tr.me td { background: rgba(232, 81, 42, 0.09) !important; font-weight: 700; }
  .y { color: #2e9e5b; font-weight: 700; font-size: 28px; }
  .n { color: #d64545; font-weight: 700; font-size: 28px; }
  td small { display: block; font-size: 14px; color: var(--mute); font-weight: 400; line-height: 1; }

  .risk { border: 2px solid var(--line); border-radius: 12px; background: #fff; padding: 16px 20px; font-size: 22px; line-height: 1.3; }
  .risk b { display: block; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--mute); margin-bottom: 2px; }

  .src { display: grid; grid-template-columns: 170px 1fr; gap: 20px; align-items: center; }
  .src + .src { margin-top: 14px; }
  .src .lab { font-size: 19px; font-weight: 700; color: var(--accent); text-transform: uppercase; letter-spacing: 0.06em; }
  .src .box { font-size: 22px; line-height: 1.35; }
  .src .box small { display: block; color: var(--mute); font-size: 17px; margin-top: 4px; }
---

<!-- _class: title -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div style="display:grid;grid-template-columns:1.45fr 0.55fr;gap:30px;align-items:center;height:100%">
<div>
<h1><em>torcpy</em> na Aresie: pierwsze wyniki</h1>
<p style="font-size:32px;font-weight:700;margin:0 0 4px">Kamil Rudny, Oliwia Łośko</p>
<p style="font-size:24px;margin:0">Algorytmy Równoległe</p>
<p style="font-size:24px;margin:0;color:var(--mute)">Akademia Górniczo-Hutnicza w Krakowie</p>
</div>
<svg viewBox="0 0 330 420" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="t9" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker></defs>
<rect x="10" y="165" width="90" height="90" rx="14" class="bxf"/>
<line x1="100" y1="210" x2="228" y2="45" class="lna" marker-end="url(#t9)"/>
<line x1="100" y1="210" x2="228" y2="111" class="lna" marker-end="url(#t9)"/>
<line x1="100" y1="210" x2="228" y2="177" class="lna" marker-end="url(#t9)"/>
<line x1="100" y1="210" x2="228" y2="243" class="lna" marker-end="url(#t9)"/>
<line x1="100" y1="210" x2="228" y2="309" class="lna" marker-end="url(#t9)"/>
<line x1="100" y1="210" x2="228" y2="375" class="lna" marker-end="url(#t9)"/>
<rect x="236" y="20" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="86" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="152" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="218" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="284" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="350" width="84" height="50" rx="10" class="bxa"/>
</svg>
</div>

---

# Czym jest torcpy?

<div class="g3">
<ul class="pts">
<li><b>Biblioteka Pythona</b> do równoległości zadaniowej: wiele niezależnych zadań liczy się naraz</li>
<li><b>Jeden komputer albo klaster.</b> Ten sam skrypt, a pod spodem działa MPI, którego nie trzeba pisać ręcznie</li>
<li><b>Interfejs jak <code>concurrent.futures</code></b> (PEP 3148):
<ul>
<li><code>submit</code>: wysyła jedno zadanie</li>
<li><code>map</code>: wysyła całą listę zadań</li>
<li><code>wait</code>: czeka na wyniki</li>
</ul></li>
<li><b><code>spmd</code></b> pozwala w razie potrzeby przełączyć się na zwykłe MPI</li>
</ul>

```python
import torcpy as torc

def square(x):
    return x * x

def main():
    results = torc.map(square, range(10))
    print(results)

if __name__ == '__main__':
    torc.start(main)
```

<div class="box acc">Zadanie to funkcja i jej argumenty. torcpy rozdaje je procesom i wątkom.</div>
<div class="box acc"><span>Funkcja <code>square</code> liczy się równolegle dla liczb 0–9, a <code>results</code> to zwykła lista. Start: <code>mpirun -n N python3 script.py</code></span></div>
</div>

---

# Postęp prac

<h3 style="margin:0 0 6px;font-size:22px;color:var(--accent);text-transform:uppercase;letter-spacing:0.06em">Zrobione</h3>
<ul style="font-size:24px">
<li><b>Równomierne rozłożenie zadań:</b> <code>map</code>, porównanie torcpy, multiprocessing i mpi4py.futures</li>
<li><b>Nierównomierne rozłożenie zadań:</b> obciążenia <code>skew8</code> i <code>rand</code></li>
<li><b>Zbadanie mechanizmu stealingu:</b> włączony i wyłączony</li>
<li><b>Zadania zagnieżdżone:</b> Fibonacci</li>
<li><b>Strojenie torcpy</b> dla równomiernego rozłożenia zadań</li>
</ul>
<h3 style="margin:30px 0 6px;padding-top:20px;border-top:2px solid var(--line);font-size:22px;color:var(--mute);text-transform:uppercase;letter-spacing:0.06em">Do zrobienia</h3>
<ul style="font-size:24px">
<li>kilka wątków w jednym procesie (<code>TORCPY_WORKERS</code>)</li>
<li>strojenie Fibonacciego ze stealingiem</li>
<li>profilowanie <code>py-spy</code>, czyli sprawdzenie, gdzie ginie czas</li>
</ul>

---

# Metody pomiarów

<table>
<tr><th>test</th><th>co jest mierzone</th><th>jak</th></tr>
<tr><td>równy map</td><td>czas zadań o jednakowej długości</td><td>1–96 workerów, trzy biblioteki i wersja sekwencyjna</td></tr>
<tr><td>nierówny map</td><td>czas i liczba zadań na proces</td><td>8 workerów, stealing wył. i wł.</td></tr>
<tr><td>Fibonacci</td><td>czas <code>fib(35)</code> z zadaniami zagnieżdżonymi</td><td>1–48 workerów, progi 25, 28, 30</td></tr>
</table>
<div class="row c2" style="margin-top:22px">
<div class="box">
<h3>Środowisko</h3>
<ul style="font-size:21px">
<li>Ares, 2 węzły (<code>ac0114</code>, <code>ac0115</code>)</li>
<li>węzeł: 2 × Xeon Platinum 8268, 48 rdzeni</li>
<li>Python 3.11.5, Open MPI 4.1.6, mpi4py 3.1.5</li>
<li>torcpy z GitHuba (IBM/torc_py)</li>
</ul>
</div>
<div class="box acc">
<h3>Miary</h3>
<ul style="font-size:21px">
<li>Czas: mediana z powtórzeń</li>
<li>Speedup = czas sekwencyjny / czas równoległy</li>
<li>Efektywność = speedup / N</li>
</ul>
</div>
</div>

---

# Obciążenia testowe

<p style="margin:0 0 14px;font-size:22px">Jedno zadanie to pętla o <code>n_iter</code> krokach: więcej kroków, dłuższe zadanie. Fragment <code>b_map.py</code>:</p>

```python
def work(n_iter):
    s = 0
    for i in range(n_iter):
        s += (i * i) % 97
    return s

if variant == "uniform":
    tasks = [300000] * 960
elif variant == "skew8":
    tasks = [1200000 if i % 8 == 0 else 120000 for i in range(200)]
elif variant == "rand":
    rng = random.Random(42)
    tasks = [rng.randint(50000, 600000) for _ in range(200)]
```

---

# Czym jest strojenie?

<p style="margin:0 0 12px;font-size:23px"><b>Strojenie</b> to zmiana ustawień torcpy, żeby te same zadania liczyły się szybciej.</p>
<div class="row c2">
<div class="box">
<h3><code>chunksize</code></h3>
<p style="margin:0;font-size:22px">Ile zadań trafia do procesu w jednej porcji. Większa porcja to mniej wiadomości MPI.</p>
</div>
<div class="box">
<h3><code>yieldtime</code></h3>
<p style="margin:0;font-size:22px">Jak długo bezczynny wątek śpi, zanim znów sprawdzi, czy jest praca.</p>
</div>
</div>
<p class="cap" style="margin:12px 0 2px">Równomierne rozłożenie zadań, 96 workerów</p>
<style scoped>td { padding: 1px 8px; font-size: 20px; } td:first-child { font-size: 19px; } th { padding: 2px 8px 4px; } .box { padding: 10px 20px; } .box h3 { margin-bottom: 4px; }</style>
<!-- gen:tuning -->
<table>
<tr><th>wariant</th><th>chunksize</th><th>yieldtime</th><th>czas</th></tr>
<tr><td>domyślny</td><td>1</td><td>0,01 s</td><td>4,936 s</td></tr>
<tr><td>próba 1</td><td>1</td><td>0,001 s</td><td>0,752 s</td></tr>
<tr><td>próba 2</td><td>1</td><td>0,0001 s</td><td>0,356 s</td></tr>
<tr><td>próba 3</td><td>10</td><td>0,001 s</td><td>0,321 s</td></tr>
<tr class="me"><td>po strojeniu</td><td>10</td><td>0,0001 s</td><td>0,285 s</td></tr>
</table>
<!-- /gen:tuning -->
<p class="cap" style="margin-top:8px"><b>Wynik domyślny:</b> bez zmiany ustawień.<br><b>Wynik po strojeniu:</b> wariant najszybszy na 96 workerach.</p>

---

# Skalowanie `map`: przed i po strojeniu

<div class="row" style="grid-template-columns:850px 1fr;align-items:center">
<div>
<!-- gen:speedup-torcpy -->
<svg viewBox="0 0 850 470" xmlns="http://www.w3.org/2000/svg">
<line x1="57" y1="408.0" x2="62" y2="408.0" class="ln"/><text x="52" y="414.0" text-anchor="end" class="txm">0</text>
<line x1="57" y1="330.0" x2="62" y2="330.0" class="ln"/><text x="52" y="336.0" text-anchor="end" class="txm">20</text>
<line x1="57" y1="252.0" x2="62" y2="252.0" class="ln"/><text x="52" y="258.0" text-anchor="end" class="txm">40</text>
<line x1="57" y1="174.0" x2="62" y2="174.0" class="ln"/><text x="52" y="180.0" text-anchor="end" class="txm">60</text>
<line x1="57" y1="96.0" x2="62" y2="96.0" class="ln"/><text x="52" y="102.0" text-anchor="end" class="txm">80</text>
<line x1="57" y1="18.0" x2="62" y2="18.0" class="ln"/><text x="52" y="24.0" text-anchor="end" class="txm">100</text>
<line x1="68.8" y1="408" x2="68.8" y2="413" class="ln"/><text x="68.8" y="432" text-anchor="middle" class="txm">1</text>
<line x1="116.0" y1="408" x2="116.0" y2="413" class="ln"/><text x="116.0" y="432" text-anchor="middle" class="txm">8</text>
<line x1="170.0" y1="408" x2="170.0" y2="413" class="ln"/><text x="170.0" y="432" text-anchor="middle" class="txm">16</text>
<line x1="278.0" y1="408" x2="278.0" y2="413" class="ln"/><text x="278.0" y="432" text-anchor="middle" class="txm">32</text>
<line x1="386.0" y1="408" x2="386.0" y2="413" class="ln"/><text x="386.0" y="432" text-anchor="middle" class="txm">48</text>
<line x1="494.0" y1="408" x2="494.0" y2="413" class="ln"/><text x="494.0" y="432" text-anchor="middle" class="txm">64</text>
<line x1="602.0" y1="408" x2="602.0" y2="413" class="ln"/><text x="602.0" y="432" text-anchor="middle" class="txm">80</text>
<line x1="710.0" y1="408" x2="710.0" y2="413" class="ln"/><text x="710.0" y="432" text-anchor="middle" class="txm">96</text>
<line x1="62" y1="408" x2="710" y2="408" class="ln"/><line x1="62" y1="18" x2="62" y2="408" class="ln"/><text x="386" y="462" text-anchor="middle" class="txm">liczba workerów</text><text transform="translate(16,213) rotate(-90)" text-anchor="middle" class="txm">speedup</text><line x1="62.0" y1="408.0" x2="710.0" y2="33.6" class="lnd"/><text x="720.0" y="39.6" class="txm">ideał</text>
<path d="M68.8 404.1 L75.5 400.4 L89.0 392.8 L116.0 378.1 L170.0 349.0 L278.0 307.0 L386.0 309.0 L710.0 387.9" class="lng"/>
<circle cx="68.8" cy="404.1" r="5" class="bx"/>
<circle cx="75.5" cy="400.4" r="5" class="bx"/>
<circle cx="89.0" cy="392.8" r="5" class="bx"/>
<circle cx="116.0" cy="378.1" r="5" class="bx"/>
<circle cx="170.0" cy="349.0" r="5" class="bx"/>
<circle cx="278.0" cy="307.0" r="5" class="bx"/>
<circle cx="386.0" cy="309.0" r="5" class="bx"/>
<circle cx="710.0" cy="387.9" r="5" class="bx"/>
<text x="722.0" y="393.9" text-anchor="start" class="tx hl">domyślnie</text>
<path d="M170.0 347.1 L278.0 286.6 L386.0 236.8 L710.0 59.6" class="lna"/>
<circle cx="170.0" cy="347.1" r="5" class="bxf"/>
<circle cx="278.0" cy="286.6" r="5" class="bxf"/>
<circle cx="386.0" cy="236.8" r="5" class="bxf"/>
<circle cx="710.0" cy="59.6" r="5" class="bxf"/>
<text x="722.0" y="65.6" text-anchor="start" class="txa hl">po strojeniu</text>
</svg>
<!-- /gen:speedup-torcpy -->
</div>
<div>
<div class="box acc"><strong style="display:block;font-size:54px;color:var(--accent);line-height:1.1">89,3×</strong><span style="font-size:21px">po strojeniu na 96 rdzeniach, efektywność 93%</span><span style="display:block;font-size:21px;margin-top:8px"><b>0,285 s</b> zamiast 4,94 s: 17× szybciej</span></div>
<p class="cap" style="margin-top:16px"><b>Domyślnie:</b><br><code>chunksize=1</code>, <code>yieldtime=0,01 s</code></p>
<p class="cap" style="margin-top:12px"><b>Po strojeniu:</b><br><code>chunksize=10</code>, <code>yieldtime=0,0001 s</code></p>
</div>
</div>

---

# Porównanie bibliotek

<div class="row" style="grid-template-columns:850px 1fr;align-items:center">
<div>
<!-- gen:speedup-libs -->
<svg viewBox="0 0 850 470" xmlns="http://www.w3.org/2000/svg">
<line x1="57" y1="408.0" x2="62" y2="408.0" class="ln"/><text x="52" y="414.0" text-anchor="end" class="txm">0</text>
<line x1="57" y1="330.0" x2="62" y2="330.0" class="ln"/><text x="52" y="336.0" text-anchor="end" class="txm">20</text>
<line x1="57" y1="252.0" x2="62" y2="252.0" class="ln"/><text x="52" y="258.0" text-anchor="end" class="txm">40</text>
<line x1="57" y1="174.0" x2="62" y2="174.0" class="ln"/><text x="52" y="180.0" text-anchor="end" class="txm">60</text>
<line x1="57" y1="96.0" x2="62" y2="96.0" class="ln"/><text x="52" y="102.0" text-anchor="end" class="txm">80</text>
<line x1="57" y1="18.0" x2="62" y2="18.0" class="ln"/><text x="52" y="24.0" text-anchor="end" class="txm">100</text>
<line x1="68.8" y1="408" x2="68.8" y2="413" class="ln"/><text x="68.8" y="432" text-anchor="middle" class="txm">1</text>
<line x1="116.0" y1="408" x2="116.0" y2="413" class="ln"/><text x="116.0" y="432" text-anchor="middle" class="txm">8</text>
<line x1="170.0" y1="408" x2="170.0" y2="413" class="ln"/><text x="170.0" y="432" text-anchor="middle" class="txm">16</text>
<line x1="278.0" y1="408" x2="278.0" y2="413" class="ln"/><text x="278.0" y="432" text-anchor="middle" class="txm">32</text>
<line x1="386.0" y1="408" x2="386.0" y2="413" class="ln"/><text x="386.0" y="432" text-anchor="middle" class="txm">48</text>
<line x1="494.0" y1="408" x2="494.0" y2="413" class="ln"/><text x="494.0" y="432" text-anchor="middle" class="txm">64</text>
<line x1="602.0" y1="408" x2="602.0" y2="413" class="ln"/><text x="602.0" y="432" text-anchor="middle" class="txm">80</text>
<line x1="710.0" y1="408" x2="710.0" y2="413" class="ln"/><text x="710.0" y="432" text-anchor="middle" class="txm">96</text>
<line x1="62" y1="408" x2="710" y2="408" class="ln"/><line x1="62" y1="18" x2="62" y2="408" class="ln"/><text x="386" y="462" text-anchor="middle" class="txm">liczba workerów</text><text transform="translate(16,213) rotate(-90)" text-anchor="middle" class="txm">speedup</text><line x1="62.0" y1="408.0" x2="710.0" y2="33.6" class="lnd"/><text x="720.0" y="39.6" class="txm">ideał</text>
<path d="M68.8 404.0 L75.5 400.1 L89.0 392.2 L116.0 376.6 L170.0 345.9 L278.0 289.5 L386.0 246.1" class="lng"/>
<circle cx="68.8" cy="404.0" r="5" class="bx"/>
<circle cx="75.5" cy="400.1" r="5" class="bx"/>
<circle cx="89.0" cy="392.2" r="5" class="bx"/>
<circle cx="116.0" cy="376.6" r="5" class="bx"/>
<circle cx="170.0" cy="345.9" r="5" class="bx"/>
<circle cx="278.0" cy="289.5" r="5" class="bx"/>
<circle cx="386.0" cy="246.1" r="5" class="bx"/>
<text x="398.0" y="264.1" text-anchor="start" class="tx hl">multiprocessing</text>
<path d="M68.8 404.3 L75.5 400.6 L89.0 393.2 L116.0 378.0 L170.0 348.7 L278.0 290.0 L386.0 230.4 L703.2 162.4" class="lng"/>
<rect x="63.8" y="399.3" width="10" height="10" class="bx"/>
<rect x="70.5" y="395.6" width="10" height="10" class="bx"/>
<rect x="84.0" y="388.2" width="10" height="10" class="bx"/>
<rect x="111.0" y="373.0" width="10" height="10" class="bx"/>
<rect x="165.0" y="343.7" width="10" height="10" class="bx"/>
<rect x="273.0" y="285.0" width="10" height="10" class="bx"/>
<rect x="381.0" y="225.4" width="10" height="10" class="bx"/>
<rect x="698.2" y="157.4" width="10" height="10" class="bx"/>
<text x="715.2" y="168.4" text-anchor="start" class="tx hl">mpi4py.futures</text>
<path d="M170.0 347.1 L278.0 286.6 L386.0 236.8 L710.0 59.6" class="lna"/>
<circle cx="170.0" cy="347.1" r="5" class="bxf"/>
<circle cx="278.0" cy="286.6" r="5" class="bxf"/>
<circle cx="386.0" cy="236.8" r="5" class="bxf"/>
<circle cx="710.0" cy="59.6" r="5" class="bxf"/>
<text x="722.0" y="65.6" text-anchor="start" class="txa hl">torcpy</text>
</svg>
<!-- /gen:speedup-libs -->
</div>
<div>
<div class="box acc" style="font-size:22px"><b>Po strojeniu torcpy wyprzedza mpi4py.futures:</b><br>0,285 s i 89,3× (96)<br>kontra 0,404 s i 63,0× (95).</div>
<ul style="font-size:18px;color:var(--mute);margin-top:14px;line-height:1.3">
<li>na 48: mpi4py.futures 45,5×, torcpy 43,9×</li>
<li><code>multiprocessing</code>: brak 96, działa tylko na jednym węźle</li>
<li>95, nie 96: jeden proces mpi4py.futures zarządza</li>
<li>strojony tylko torcpy</li>
</ul>
</div>
</div>

---

# Work stealing krok po kroku

<svg class="pad" viewBox="-3 -4 1142 342" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="g6" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9a988f"/></marker>
<marker id="a6" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker>
</defs>
<rect x="30" y="0" width="220" height="50" rx="12" class="bxa"/><text x="140" y="31" text-anchor="middle" class="tx">worker (bezczynny)</text>
<rect x="310" y="0" width="220" height="50" rx="12" class="bx"/><text x="420" y="31" text-anchor="middle" class="tx">kolejka lokalna</text>
<rect x="630" y="0" width="220" height="50" rx="12" class="bxs"/><text x="740" y="31" text-anchor="middle" class="tx">wątek serwera sąsiada</text>
<rect x="900" y="0" width="220" height="50" rx="12" class="bxs"/><text x="1010" y="31" text-anchor="middle" class="tx">kolejka sąsiada</text>
<line x1="140" y1="50" x2="140" y2="336" class="lnd"/>
<line x1="420" y1="50" x2="420" y2="336" class="lnd"/>
<line x1="740" y1="50" x2="740" y2="336" class="lnd"/>
<line x1="1010" y1="50" x2="1010" y2="336" class="lnd"/>
<line x1="140" y1="94" x2="418" y2="94" class="ln" marker-end="url(#g6)"/>
<text x="280" y="82" text-anchor="middle" class="tx">1  jest zadanie?</text>
<line x1="420" y1="128" x2="142" y2="128" class="lnd" marker-end="url(#g6)"/>
<text x="280" y="118" text-anchor="middle" class="txm">pusta</text>
<line x1="140" y1="176" x2="738" y2="176" class="lna" marker-end="url(#a6)"/>
<text x="440" y="164" text-anchor="middle" class="txa hl">2  prośba o zadanie do serwera sąsiada (MPI)</text>
<line x1="740" y1="220" x2="1008" y2="220" class="ln" marker-end="url(#g6)"/>
<text x="875" y="208" text-anchor="middle" class="tx">3  bierze zadanie</text>
<line x1="740" y1="264" x2="142" y2="264" class="lnad" marker-end="url(#a6)"/>
<text x="440" y="252" text-anchor="middle" class="txa hl">4  zadanie wraca</text>
<rect x="40" y="292" width="200" height="38" rx="10" class="bxf"/><text x="140" y="317" text-anchor="middle" class="txw">worker liczy</text>
</svg>

<div class="row c2" style="margin:14px 16px 0 30px">
<div class="box note"><b>Najpierw lokalnie.</b> Worker szuka w kolejkach własnego procesu. Gdy są puste, pyta kolejne procesy, aż dostanie zadanie albo sprawdzi wszystkie.</div>
<div class="box note acc"><b>Po co?</b> Zadania trwają różnie długo, więc bez kradzieży część workerów kończyłaby wcześniej i czekała. Domyślnie wyłączone: <code>TORCPY_STEALING</code>.</div>
</div>

---

# Nierównomierne rozłożenie zadań

<div class="row c2" style="margin-bottom:24px">
<div class="box">
<h3><code>skew8</code></h3>
<p style="margin:0;font-size:22px">200 zadań: co 8. ma 1,2 mln iteracji, pozostałe po 120 tys. Przy 8 procesach długie trafiają do jednego.</p>
</div>
<div class="box">
<h3><code>rand</code></h3>
<p style="margin:0;font-size:22px">200 zadań o losowej długości od 50 tys. do 600 tys. iteracji, stałe ziarno (42).</p>
</div>
</div>
<!-- gen:steal-times -->
<table>
<tr><th>obciążenie, 8 workerów</th><th>stealing wył.</th><th>stealing wł.</th><th>przyspieszenie</th></tr>
<tr><td>skew8</td><td>2,63 s</td><td>1,34 s</td><td>1,97×</td></tr>
<tr><td>rand</td><td>1,27 s</td><td>1,14 s</td><td>1,12×</td></tr>
</table>
<!-- /gen:steal-times -->
<div class="ok" style="margin-top:22px"><b>Wniosek:</b><span>Przy <code>skew8</code> stealing skraca czas prawie 2×, przy <code>rand</code> tylko 1,12×.</span></div>

---

# Stealing: zadania na proces

<div class="row c2" style="margin-top:14px">
<!-- gen:steal-tasks -->
<div class="box"><h3>skew8, stealing wył.</h3>
<svg viewBox="0 0 500 190" xmlns="http://www.w3.org/2000/svg">
<line x1="6" y1="150" x2="494" y2="150" class="ln"/>
<rect x="14" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="36" y="44.5" text-anchor="middle" class="tx">75</text><text x="36" y="172" text-anchor="middle" class="txm">0</text>
<rect x="74" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="96" y="44.5" text-anchor="middle" class="tx">75</text><text x="96" y="172" text-anchor="middle" class="txm">1</text>
<rect x="134" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="156" y="44.5" text-anchor="middle" class="tx">75</text><text x="156" y="172" text-anchor="middle" class="txm">2</text>
<rect x="194" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="216" y="44.5" text-anchor="middle" class="tx">75</text><text x="216" y="172" text-anchor="middle" class="txm">3</text>
<rect x="254" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="276" y="44.5" text-anchor="middle" class="tx">75</text><text x="276" y="172" text-anchor="middle" class="txm">4</text>
<rect x="314" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="336" y="44.5" text-anchor="middle" class="tx">75</text><text x="336" y="172" text-anchor="middle" class="txm">5</text>
<rect x="374" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="396" y="44.5" text-anchor="middle" class="tx">75</text><text x="396" y="172" text-anchor="middle" class="txm">6</text>
<rect x="434" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="456" y="44.5" text-anchor="middle" class="tx">75</text><text x="456" y="172" text-anchor="middle" class="txm">7</text>
</svg></div>
<div class="box acc"><h3>skew8, stealing wł.</h3>
<svg viewBox="0 0 500 190" xmlns="http://www.w3.org/2000/svg">
<line x1="6" y1="150" x2="494" y2="150" class="ln"/>
<rect x="14" y="109.7" width="44" height="40.3" rx="4" class="bxf"/><text x="36" y="101.7" text-anchor="middle" class="tx">31</text><text x="36" y="172" text-anchor="middle" class="txm">0</text>
<rect x="74" y="35.6" width="44" height="114.4" rx="4" class="bxf"/><text x="96" y="27.6" text-anchor="middle" class="tx">88</text><text x="96" y="172" text-anchor="middle" class="txm">1</text>
<rect x="134" y="34.3" width="44" height="115.7" rx="4" class="bxf"/><text x="156" y="26.3" text-anchor="middle" class="tx">89</text><text x="156" y="172" text-anchor="middle" class="txm">2</text>
<rect x="194" y="34.3" width="44" height="115.7" rx="4" class="bxf"/><text x="216" y="26.3" text-anchor="middle" class="tx">89</text><text x="216" y="172" text-anchor="middle" class="txm">3</text>
<rect x="254" y="49.9" width="44" height="100.1" rx="4" class="bxf"/><text x="276" y="41.9" text-anchor="middle" class="tx">77</text><text x="276" y="172" text-anchor="middle" class="txm">4</text>
<rect x="314" y="52.5" width="44" height="97.5" rx="4" class="bxf"/><text x="336" y="44.5" text-anchor="middle" class="tx">75</text><text x="336" y="172" text-anchor="middle" class="txm">5</text>
<rect x="374" y="53.8" width="44" height="96.2" rx="4" class="bxf"/><text x="396" y="45.8" text-anchor="middle" class="tx">74</text><text x="396" y="172" text-anchor="middle" class="txm">6</text>
<rect x="434" y="49.9" width="44" height="100.1" rx="4" class="bxf"/><text x="456" y="41.9" text-anchor="middle" class="tx">77</text><text x="456" y="172" text-anchor="middle" class="txm">7</text>
</svg></div>
<!-- /gen:steal-tasks -->
</div>
<p class="cap" style="margin-top:18px"><b>Słupki:</b> liczba zadań wykonanych przez procesy 0–7, łącznie w 3 powtórzeniach.<br><b>Wniosek:</b> ze stealingiem proces 0 wykonuje 31 zadań zamiast 75, resztę przejmują inne.</p>

---

# Fibonacci: zadania zagnieżdżone

<p class="cap" style="margin-bottom:10px">Czas <code>fib(35)</code> w sekundach (mediana). Próg (<code>cutoff</code>): poniżej niego liczy zwykła rekurencja, bez nowych zadań.</p>
<!-- gen:fib -->
<table>
<tr><th>próg, stealing</th><th>1<small>worker</small></th><th>4<small>workery</small></th><th>8<small>workerów</small></th><th>16<small>workerów</small></th><th>32<small>workerów</small></th><th>48<small>workerów</small></th></tr>
<tr><td>25, wył.</td><td>4,42</td><td>2,02</td><td>1,32</td><td>0,65</td><td>0,55</td><td>0,58</td></tr>
<tr><td>28, wył.</td><td>5,43</td><td>0,79</td><td>0,61</td><td>0,55</td><td>0,53</td><td>0,56</td></tr>
<tr><td>30, wył.</td><td>2,03</td><td>0,67</td><td>0,58</td><td>0,57</td><td>0,58</td><td>0,59</td></tr>
<tr class="me"><td>25, wł.</td><td>4,44</td><td>7,30</td><td>8,35</td><td>11,08</td><td>17,89</td><td>24,52</td></tr>
<tr class="me"><td>28, wł.</td><td>5,18</td><td>2,44</td><td>2,94</td><td>6,04</td><td>7,88</td><td>9,26</td></tr>
<tr class="me"><td>30, wł.</td><td>2,06</td><td>1,37</td><td>1,79</td><td>2,22</td><td>4,79</td><td>5,38</td></tr>
</table>
<!-- /gen:fib -->
<div class="ok" style="margin-top:16px"><b>Tutaj stealing szkodzi</b><span>Od 4 workerów w górę jest od 2 do 42 razy wolniej niż bez niego.</span></div>

---

# Wnioski i dalsze kroki

<div class="box" style="display:grid;grid-template-columns:40px 1fr;align-items:center;padding:10px 22px;margin-bottom:10px;font-size:23px"><span style="color:var(--accent);font-size:28px;font-weight:700">1</span><span>Wąskim gardłem były ustawienia domyślne: <code>yieldtime=0,01 s</code> i <code>chunksize=1</code>.</span></div>
<div class="box" style="display:grid;grid-template-columns:40px 1fr;align-items:center;padding:10px 22px;margin-bottom:10px;font-size:23px"><span style="color:var(--accent);font-size:28px;font-weight:700">2</span><span>Przy nierównym obciążeniu <code>skew8</code> stealing daje prawie 2×.</span></div>
<div class="box" style="display:grid;grid-template-columns:40px 1fr;align-items:center;padding:10px 22px;margin-bottom:10px;font-size:23px"><span style="color:var(--accent);font-size:28px;font-weight:700">3</span><span>Przy Fibonaccim stealing mocno spowalnia, więc trzeba go sprawdzać pomiarem.</span></div>
<div class="ok" style="margin-top:18px"><b>17× szybciej na 2 węzłach</b><span>Równy <code>map</code> na 96 rdzeniach: z 4,94 s do 0,285 s, efektywność 93%.</span></div>
<div class="box" style="margin-top:18px">
<h3>Dalsze kroki na 18.01</h3>
<ul style="font-size:23px">
<li>strojenie <code>yieldtime</code> dla Fibonacciego ze stealingiem, gdzie nadal widać narzut</li>
<li>testy trybu hybrydowego (<code>TORCPY_WORKERS &gt; 1</code>)</li>
</ul>
</div>
