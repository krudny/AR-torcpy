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
<h1><em>torcpy</em>: zadania równoległe w Pythonie na klastrze</h1>
<p style="font-size:32px;font-weight:700;margin:0 0 4px">Kamil Rudny, Oliwia Łośko</p>
<p style="font-size:24px;margin:0">Algorytmy Równoległe</p>
<p style="font-size:24px;margin:0;color:var(--mute)">Akademia Górniczo-Hutnicza w Krakowie</p>
</div>
<svg viewBox="0 0 330 420" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="t1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker></defs>
<rect x="10" y="165" width="90" height="90" rx="14" class="bxf"/>
<line x1="100" y1="210" x2="228" y2="45" class="lna" marker-end="url(#t1)"/>
<line x1="100" y1="210" x2="228" y2="111" class="lna" marker-end="url(#t1)"/>
<line x1="100" y1="210" x2="228" y2="177" class="lna" marker-end="url(#t1)"/>
<line x1="100" y1="210" x2="228" y2="243" class="lna" marker-end="url(#t1)"/>
<line x1="100" y1="210" x2="228" y2="309" class="lna" marker-end="url(#t1)"/>
<line x1="100" y1="210" x2="228" y2="375" class="lna" marker-end="url(#t1)"/>
<rect x="236" y="20" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="86" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="152" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="218" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="284" width="84" height="50" rx="10" class="bxa"/>
<rect x="236" y="350" width="84" height="50" rx="10" class="bxa"/>
</svg>
</div>

---

# Problem: dużo niezależnych zadań

<svg class="pad" viewBox="-3 -3 1142 352" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="g2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9a988f"/></marker>
<marker id="a2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker>
</defs>
<rect x="0" y="0" width="520" height="346" rx="16" class="bx"/>
<text x="28" y="40" class="txb">Zwykła pętla</text>
<text x="28" y="78" class="mono">for x in tasks:</text>
<text x="56" y="104" class="mono">compute(x)</text>
<text x="28" y="146" class="txm">rdzeń 1</text>
<rect x="28" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="84" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="140" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="196" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="252" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="308" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="364" y="158" width="46" height="46" rx="8" class="bxs"/>
<rect x="420" y="158" width="46" height="46" rx="8" class="bxs"/>
<line x1="28" y1="230" x2="470" y2="230" class="ln" marker-end="url(#g2)"/>
<text x="470" y="254" text-anchor="end" class="txm">czas</text>
<text x="28" y="330" class="txm">wszystko po kolei</text>
<line x1="536" y1="173" x2="600" y2="173" class="lna" marker-end="url(#a2)"/>
<rect x="616" y="0" width="520" height="346" rx="16" class="bxn"/>
<text x="644" y="40" class="txb">Ta sama pętla, rozdana</text>
<text x="644" y="78" class="mono">torc.map(compute, tasks)</text>
<text x="644" y="121" class="txm">rdzeń 1</text>
<text x="644" y="165" class="txm">rdzeń 2</text>
<text x="644" y="209" class="txm">rdzeń 3</text>
<text x="644" y="253" class="txm">rdzeń 4</text>
<rect x="760" y="96" width="46" height="38" rx="8" class="bxf"/><rect x="816" y="96" width="46" height="38" rx="8" class="bxf"/>
<rect x="760" y="140" width="46" height="38" rx="8" class="bxf"/><rect x="816" y="140" width="46" height="38" rx="8" class="bxf"/>
<rect x="760" y="184" width="46" height="38" rx="8" class="bxf"/><rect x="816" y="184" width="46" height="38" rx="8" class="bxf"/>
<rect x="760" y="228" width="46" height="38" rx="8" class="bxf"/><rect x="816" y="228" width="46" height="38" rx="8" class="bxf"/>
<line x1="760" y1="286" x2="880" y2="286" class="lna" marker-end="url(#a2)"/>
<text x="880" y="308" text-anchor="end" class="txm">czas</text>
<text x="644" y="330" class="txm">ten sam zestaw zadań, rozdany na rdzenie</text>
</svg>

<div class="row" style="margin-top:14px;grid-template-columns:520px 520px;column-gap:96px">
<div class="box note"><b>Zadania są niezależne.</b> Żadne nie czeka na wynik innego, więc wiele może liczyć się jednocześnie.</div>
<div class="box note acc"><b>Kłopot na klastrze:</b> ręczne MPI to wysyłanie danych, odbieranie wyników i pilnowanie, kto co liczy. torcpy robi to automatycznie.</div>
</div>

---

# Zadania niezależne (embarrassingly parallel)

<p class="cap" style="margin-bottom:14px">Zadania nie komunikują się ze sobą, więc nie trzeba ich synchronizować. Wystarczą trzy kroki: rozdzielić, policzyć, zebrać.</p>

<svg class="pad" viewBox="-3 -3 1142 250" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="g3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9a988f"/></marker>
<marker id="a3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker>
</defs>
<rect x="0" y="62" width="300" height="116" rx="14" class="bxa"/>
<text x="150" y="112" text-anchor="middle" class="txb">orkiestrator</text>
<text x="150" y="140" text-anchor="middle" class="txm">dzieli listę zadań</text>
<rect x="348" y="0" width="440" height="44" rx="10" class="bx"/><text x="568" y="28" text-anchor="middle" class="tx">worker 1</text>
<rect x="348" y="66" width="440" height="44" rx="10" class="bx"/><text x="568" y="94" text-anchor="middle" class="tx">worker 2</text>
<rect x="348" y="130" width="440" height="44" rx="10" class="bx"/><text x="568" y="158" text-anchor="middle" class="tx">worker 3</text>
<rect x="348" y="196" width="440" height="44" rx="10" class="bx"/><text x="568" y="224" text-anchor="middle" class="tx">worker 4</text>
<rect x="836" y="62" width="300" height="116" rx="14" class="bxa"/>
<text x="986" y="112" text-anchor="middle" class="txb">zbieranie</text>
<text x="986" y="140" text-anchor="middle" class="txm">łączy wyniki w całość</text>
<line x1="300" y1="100" x2="346" y2="22" class="lna" marker-end="url(#a3)"/>
<line x1="300" y1="112" x2="346" y2="88" class="lna" marker-end="url(#a3)"/>
<line x1="300" y1="128" x2="346" y2="152" class="lna" marker-end="url(#a3)"/>
<line x1="300" y1="140" x2="346" y2="218" class="lna" marker-end="url(#a3)"/>
<line x1="790" y1="22" x2="834" y2="100" class="ln" marker-end="url(#g3)"/>
<line x1="790" y1="88" x2="834" y2="112" class="ln" marker-end="url(#g3)"/>
<line x1="790" y1="152" x2="834" y2="128" class="ln" marker-end="url(#g3)"/>
<line x1="790" y1="218" x2="834" y2="140" class="ln" marker-end="url(#g3)"/>
</svg>

<div class="row" style="margin-top:14px;grid-template-columns:300px 1fr 300px;column-gap:48px">
<div class="box note"><b>1 · Rozdzielenie</b><br>lista obrazów ImageNet dzielona na porcje po 32</div>
<div class="box note"><b>2 · Liczenie</b><br>każdy worker niezależnie wczytuje obraz, zmienia rozmiar i stosuje filtry</div>
<div class="box note acc"><b>3 · Zbieranie</b><br>wyniki wracają do orkiestratora i trafiają do jednego pliku HDF5</div>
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

# Czemu torcpy, a nie natywne API Pythona?

<div class="row c2">
<div class="box">
<h3>concurrent.futures</h3>
<pre class="bare" style="font-size:17px"><code><span class="k">import</span> concurrent.futures <span class="k">as</span> cf
<span></span>
<span class="k">def</span> square(x):
    <span class="k">return</span> x * x
<span></span>
<span class="k">if</span> __name__ == '__main__':
    <span class="k">with</span> cf.ProcessPoolExecutor() <span class="k">as</span> ex:
        results = list(ex.map(square, range(10)))</code></pre>
</div>
<div class="box acc">
<h3>torcpy</h3>
<pre class="bare" style="font-size:17px"><code><span class="k">import</span> torcpy <span class="k">as</span> torc
<span></span>
<span class="k">def</span> square(x):
    <span class="k">return</span> x * x
<span></span>
<span class="k">def</span> main():
    results = torc.map(square, range(10))
<span></span>
<span class="k">if</span> __name__ == '__main__':
    torc.start(main)</code></pre>
</div>
</div>

<div class="row c2" style="margin-top:16px">
<div class="box">
<ul style="font-size:20px">
<li>działa tylko na jednym węźle</li>
<li>brak zagnieżdżonych zadań</li>
<li>brak zwykłego MPI w zadaniu</li>
</ul>
</div>
<div class="box acc">
<ul style="font-size:20px">
<li>ten sam styl pracy, ale na wielu węzłach (MPI)</li>
<li>zagnieżdżone zadania i kradzież zadań</li>
<li>zwykłe MPI w zadaniu przez <code>spmd</code></li>
</ul>
</div>
</div>

---

# Do czego się przydaje?

<div class="tiles">
<div class="tile">
<svg viewBox="0 0 64 64" fill="none" stroke="#e8512a" stroke-width="3" stroke-linecap="round"><path d="M8 12 C 20 62, 44 62, 56 12"/><circle cx="32" cy="46" r="5" fill="#e8512a" stroke="none"/></svg>
<b>Optymalizacja numeryczna</b>
<span>szukanie najlepszych parametrów; każdą próbę liczy osobne zadanie</span>
</div>
<div class="tile">
<svg viewBox="0 0 64 64" fill="none" stroke="#e8512a" stroke-width="3" stroke-linecap="round"><path d="M4 54H60"/><path d="M6 52 C 20 52, 22 10, 32 10 C 42 10, 44 52, 58 52"/></svg>
<b>Ocena niepewności wyników</b>
<span>ile można ufać wynikowi symulacji; np. Bayesian / TMCMC</span>
</div>
<div class="tile">
<svg viewBox="0 0 64 64" fill="none" stroke="#e8512a" stroke-width="3"><circle cx="14" cy="14" r="5"/><circle cx="32" cy="14" r="5"/><circle cx="50" cy="14" r="5"/><circle cx="14" cy="32" r="5"/><circle cx="32" cy="32" r="5" fill="#e8512a" stroke="none"/><circle cx="50" cy="32" r="5"/><circle cx="14" cy="50" r="5"/><circle cx="32" cy="50" r="5"/><circle cx="50" cy="50" r="5"/></svg>
<b>Przeszukiwanie parametrów</b>
<span>ta sama funkcja dla wielu zestawów parametrów</span>
</div>
<div class="tile">
<svg viewBox="0 0 64 64" fill="none" stroke="#e8512a" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"><rect x="8" y="12" width="48" height="40" rx="5"/><path d="M8 44 L24 28 L36 40 L44 32 L56 44"/><circle cx="44" cy="22" r="4"/></svg>
<b>Preprocessing danych dla deep learningu</b>
<span>przygotowanie obrazów do uczenia: wczytanie, zmiana rozmiaru, zapis</span>
</div>
</div>

<div class="box acc big">
<strong>31,6×</strong>
<span>speedup z artykułu: preprocessing obrazów ImageNet (20 pierwszych klas), 2 węzły, 40 procesów × 4 wątki. Przy 40 procesach po jednym wątku: ok. 62% efektywności.</span>
</div>

---

# Jak to zrównoleglono?

<svg class="pad" viewBox="-3 -3 1142 326" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="g5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#9a988f"/></marker>
<marker id="a5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker>
</defs>
<rect x="0" y="0" width="520" height="320" rx="18" class="bxn"/>
<text x="24" y="30" class="txb">Węzeł 1</text>
<rect x="20" y="44" width="480" height="264" rx="14" class="bxs"/>
<text x="40" y="70" class="txm">proces MPI 0</text>
<rect x="44" y="90" width="110" height="44" rx="10" class="bx"/><text x="99" y="118" text-anchor="middle" class="tx">worker</text>
<rect x="44" y="146" width="110" height="44" rx="10" class="bx"/><text x="99" y="174" text-anchor="middle" class="tx">worker</text>
<line x1="154" y1="112" x2="292" y2="112" class="ln" marker-end="url(#g5)"/>
<line x1="154" y1="168" x2="292" y2="168" class="ln" marker-end="url(#g5)"/>
<text x="371" y="90" text-anchor="middle" class="txm">kolejka zadań</text>
<rect x="296" y="100" width="150" height="24" rx="6" class="bxa"/>
<rect x="296" y="128" width="150" height="24" rx="6" class="bxa"/>
<rect x="296" y="156" width="150" height="24" rx="6" class="bxa"/>
<rect x="44" y="226" width="190" height="48" rx="10" class="bx"/><text x="139" y="256" text-anchor="middle" class="tx">wątek serwera</text>
<path d="M234 240 H371 V188" class="ln" marker-end="url(#g5)"/>
<g transform="translate(616,0)">
<rect x="0" y="0" width="520" height="320" rx="18" class="bxn"/>
<text x="24" y="30" class="txb">Węzeł 2</text>
<rect x="20" y="44" width="480" height="264" rx="14" class="bxs"/>
<text x="40" y="70" class="txm">proces MPI 1</text>
<rect x="44" y="90" width="110" height="44" rx="10" class="bxd"/><text x="99" y="118" text-anchor="middle" class="txm">worker</text>
<rect x="44" y="146" width="110" height="44" rx="10" class="bxd"/><text x="99" y="174" text-anchor="middle" class="txm">worker</text>
<text x="371" y="90" text-anchor="middle" class="txm">kolejka zadań</text>
<rect x="296" y="100" width="150" height="24" rx="6" class="bxd"/>
<rect x="44" y="226" width="190" height="48" rx="10" class="bx"/><text x="139" y="256" text-anchor="middle" class="tx">wątek serwera</text>
</g>
<path d="M234 262 H660" class="ln" marker-start="url(#g5)" marker-end="url(#g5)"/>
<text x="568" y="250" text-anchor="middle" class="txm">MPI</text>
<line x1="660" y1="168" x2="450" y2="168" class="lna" marker-end="url(#a5)"/>
<text x="555" y="154" text-anchor="middle" class="txa">steal</text>
</svg>

<div class="row c4n" style="margin-top:14px">
<div class="box note"><b>worker</b><br>wątek, który liczy zadania</div>
<div class="box note"><b>kolejka zadań</b><br>zadania czekające na wolnego workera; osobna dla każdego poziomu zagnieżdżenia</div>
<div class="box note"><b>wątek serwera</b><br>przyjmuje zadania i wyniki z innych procesów, oddaje zadania przy steal</div>
<div class="box note acc"><b>rozdawanie</b><br>pierwszy poziom po kolei (round-robin), zagnieżdżone zostają w swoim procesie</div>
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

# Narzędzia i porównanie z innymi

<table>
<tr><th></th><th>PEP 3148<small>interfejs submit / map / wait</small></th><th>klastry<small>wiele węzłów</small></th><th>zagnieżdżone zadania<small>zadanie tworzy zadania</small></th><th>MPI SPMD<small>zwykłe MPI w zadaniu</small></th></tr>
<tr><td>multiprocessing</td><td class="n">✗</td><td class="n">✗</td><td class="n">✗</td><td class="n">✗</td></tr>
<tr><td>concurrent.futures</td><td class="y">✓</td><td class="n">✗</td><td class="n">✗</td><td class="n">✗</td></tr>
<tr><td>mpi4py.futures</td><td class="y">✓</td><td class="y">✓</td><td class="n">✗</td><td class="n">✗</td></tr>
<tr><td>SCOOP</td><td class="y">✓</td><td class="y">✓</td><td class="y">✓</td><td class="n">✗</td></tr>
<tr><td>Dask</td><td class="n">✗</td><td class="y">✓</td><td class="n">✗<small>nieefektywnie</small></td><td class="n">✗</td></tr>
<tr class="me"><td>torcpy</td><td class="y">✓</td><td class="y">✓</td><td class="y">✓</td><td class="y">✓</td></tr>
</table>

<div class="chips" style="margin-top:14px">
<span class="chip acc">torcpy: jedyne ze wszystkimi czterema</span>
<span class="chip">Python · mpi4py · MPI · threading</span>
<span class="chip">ograniczenie: GIL</span>
</div>

---

# Ograniczenie: GIL

<svg class="pad" viewBox="-3 -3 1142 296" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="g8" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9a988f"/></marker>
<marker id="a8" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker>
</defs>
<rect x="0" y="0" width="540" height="290" rx="16" class="bx"/>
<text x="28" y="40" class="txb">1 proces, 4 wątki</text>
<rect x="28" y="70" width="110" height="44" rx="10" class="bxf"/><text x="83" y="98" text-anchor="middle" class="txw">wątek 1</text>
<rect x="152" y="70" width="110" height="44" rx="10" class="bxd"/><text x="207" y="98" text-anchor="middle" class="txm">wątek 2</text>
<rect x="276" y="70" width="110" height="44" rx="10" class="bxd"/><text x="331" y="98" text-anchor="middle" class="txm">wątek 3</text>
<rect x="400" y="70" width="110" height="44" rx="10" class="bxd"/><text x="455" y="98" text-anchor="middle" class="txm">wątek 4</text>
<line x1="83" y1="114" x2="83" y2="170" class="lna" marker-end="url(#a8)"/>
<line x1="207" y1="114" x2="207" y2="170" class="lnd" marker-end="url(#g8)"/>
<line x1="331" y1="114" x2="331" y2="170" class="lnd" marker-end="url(#g8)"/>
<line x1="455" y1="114" x2="455" y2="170" class="lnd" marker-end="url(#g8)"/>
<rect x="28" y="174" width="482" height="48" rx="10" class="bxs"/><text x="269" y="204" text-anchor="middle" class="tx">interpreter Pythona: jeden wątek naraz</text>
<text x="28" y="266" class="txm">pozostałe wątki czekają na swoją kolej</text>
<rect x="596" y="0" width="540" height="290" rx="16" class="bxn"/>
<text x="624" y="40" class="txb">4 procesy MPI</text>
<rect x="624" y="70" width="110" height="44" rx="10" class="bxf"/><text x="679" y="98" text-anchor="middle" class="txw">proces 1</text>
<rect x="748" y="70" width="110" height="44" rx="10" class="bxf"/><text x="803" y="98" text-anchor="middle" class="txw">proces 2</text>
<rect x="872" y="70" width="110" height="44" rx="10" class="bxf"/><text x="927" y="98" text-anchor="middle" class="txw">proces 3</text>
<rect x="996" y="70" width="110" height="44" rx="10" class="bxf"/><text x="1051" y="98" text-anchor="middle" class="txw">proces 4</text>
<line x1="679" y1="114" x2="679" y2="170" class="lna" marker-end="url(#a8)"/>
<line x1="803" y1="114" x2="803" y2="170" class="lna" marker-end="url(#a8)"/>
<line x1="927" y1="114" x2="927" y2="170" class="lna" marker-end="url(#a8)"/>
<line x1="1051" y1="114" x2="1051" y2="170" class="lna" marker-end="url(#a8)"/>
<rect x="624" y="174" width="110" height="48" rx="10" class="bxs"/><text x="679" y="204" text-anchor="middle" class="tx">własny GIL</text>
<rect x="748" y="174" width="110" height="48" rx="10" class="bxs"/><text x="803" y="204" text-anchor="middle" class="tx">własny GIL</text>
<rect x="872" y="174" width="110" height="48" rx="10" class="bxs"/><text x="927" y="204" text-anchor="middle" class="tx">własny GIL</text>
<rect x="996" y="174" width="110" height="48" rx="10" class="bxs"/><text x="1051" y="204" text-anchor="middle" class="tx">własny GIL</text>
<text x="624" y="266" class="txm">każdy proces liczy naprawdę równolegle</text>
</svg>

<div class="row" style="margin-top:14px;grid-template-columns:540px 540px;column-gap:56px">
<div class="box note"><b>GIL</b> (Global Interpreter Lock) to blokada w Pythonie: w jednym procesie kod Pythona wykonuje naraz tylko jeden wątek. Artykuł zaznacza, że przy wielu workerach liczących w Pythonie wydajność jest przez to ograniczona.</div>
<div class="box note acc"><b>Co z tego wynika?</b> Wątki pomagają, gdy zadanie czeka albo woła zewnętrzny kod. Przy czystym Pythonie lepsze są procesy. W teście z artykułu dodatkowe wątki nadal poprawiły wynik, więc proporcję procesów do wątków trzeba zmierzyć.</div>
</div>

---

# Środowisko: klaster Ares

<div style="display:flex;flex-direction:column;justify-content:space-between;min-height:485px">

<div class="flow" style="margin:0">
<div class="step"><b>kod</b><span>skrypt Pythona</span></div><i>→</i>
<div class="step"><b>sbatch</b><span>zlecenie do kolejki Slurm</span></div><i>→</i>
<div class="step"><b>mpirun</b><span>start procesów MPI</span></div><i>→</i>
<div class="step acc"><b>torcpy</b><span>rozdawanie zadań</span></div><i>→</i>
<div class="step"><b>pomiary</b><span>czasy i profile</span></div>
</div>

<div>
<span class="chip">Ares (ACK Cyfronet AGH)</span>
<span class="chip">Slurm</span>
<span class="chip">OpenMPI 4.1.6</span>
<span class="chip">Python 3.11</span>
<span class="chip">mpi4py 3.1.5</span>
<span class="chip">2 węzły</span>
</div>

<p class="cap" style="margin-top:18px;font-size:21px">Ares to klaster ACK Cyfronet AGH. Zadań nie startuje się ręcznie: zleca się je Slurmowi (<code>sbatch</code>), który przydziela węzły, a <code>mpirun</code> uruchamia na nich procesy, w których torcpy rozdaje zadania.</p>

<div class="ok">
<b>Wstępny test uruchomienia zakończony powodzeniem</b>
<span>Równoległy map działa, zadania rozłożyły się równomiernie między procesami. Przykład na następnym slajdzie.</span>
</div>

</div>

---

# Wstępny test: przykład uruchomienia

<div style="display:grid;grid-template-columns:1fr 1fr;grid-template-rows:auto 1fr;gap:16px;align-items:stretch">

<div class="box" style="grid-row:1 / span 2">
<h3>test_map.py</h3>
<pre class="bare"><code><span class="k">import</span> time
<span class="k">import</span> socket
<span class="k">import</span> torcpy <span class="k">as</span> torc
<span></span>
<span class="k">def</span> work(i):
    <span class="k">return</span> socket.gethostname()
<span></span>
<span class="k">def</span> main():
    start = time.time()
    hosts = torc.map(work, range(200))
    print("tasks:", len(hosts),
          "hosts:", sorted(set(hosts)),
          "time:", round(time.time() - start, 2))
<span></span>
<span class="k">if</span> __name__ == "__main__":
    torc.start(main)</code></pre>
</div>

<div class="box">
<h3>Uruchomienie na Aresie</h3>
<pre class="bare" style="font-size:15px"><code><span class="m">$</span> sbatch --wait j.sh
Submitted batch job 21957755
TORCPY: main starts
tasks: 200 hosts: ['ac0119', 'ac0122'] time: 1.62
<span class="m">$</span> sacct -X -n -o JobID,State,Elapsed,NNodes,NCPUS
21957755   COMPLETED   00:00:05   2   16</code></pre>
</div>

<div class="box acc">
<h3>Ile zadań wykonał każdy proces</h3>
<svg viewBox="0 0 520 196" xmlns="http://www.w3.org/2000/svg">
<line x1="14" y1="140" x2="506" y2="140" class="ln"/>
<rect x="24" y="64" width="42" height="76" rx="4" class="bxf"/><text x="45" y="56" text-anchor="middle" class="tx">21</text><text x="45" y="162" text-anchor="middle" class="txm">0</text>
<rect x="88" y="57" width="42" height="83" rx="4" class="bxf"/><text x="109" y="49" text-anchor="middle" class="tx">23</text><text x="109" y="162" text-anchor="middle" class="txm">1</text>
<rect x="152" y="32" width="42" height="108" rx="4" class="bxf"/><text x="173" y="24" text-anchor="middle" class="tx">30</text><text x="173" y="162" text-anchor="middle" class="txm">2</text>
<rect x="216" y="54" width="42" height="86" rx="4" class="bxf"/><text x="237" y="46" text-anchor="middle" class="tx">24</text><text x="237" y="162" text-anchor="middle" class="txm">3</text>
<rect x="280" y="54" width="42" height="86" rx="4" class="bxf"/><text x="301" y="46" text-anchor="middle" class="tx">24</text><text x="301" y="162" text-anchor="middle" class="txm">4</text>
<rect x="344" y="46" width="42" height="94" rx="4" class="bxf"/><text x="365" y="38" text-anchor="middle" class="tx">26</text><text x="365" y="162" text-anchor="middle" class="txm">5</text>
<rect x="408" y="46" width="42" height="94" rx="4" class="bxf"/><text x="429" y="38" text-anchor="middle" class="tx">26</text><text x="429" y="162" text-anchor="middle" class="txm">6</text>
<rect x="472" y="46" width="34" height="94" rx="4" class="bxf"/><text x="489" y="38" text-anchor="middle" class="tx">26</text><text x="489" y="162" text-anchor="middle" class="txm">7</text>
<text x="260" y="186" text-anchor="middle" class="txm">numer procesu · wszystkie 200 zadań powstało w procesie 0</text>
</svg>
</div>

</div>

---

# Plan testów

<div class="row c3">
<div class="box">
<h3>Benchmarki</h3>
<ul style="font-size:22px">
<li>nierówny map<small>zadania o różnym czasie, tu stealing ma sens</small></li>
<li>Fibonacci rekurencyjny<small>przykład z artykułu: zadania tworzą zadania</small></li>
</ul>
</div>
<div class="box">
<h3>Porównywane</h3>
<ul style="font-size:22px">
<li>torcpy<small>główny bohater projektu</small></li>
<li>multiprocessing<small>standard Pythona, tylko jeden węzeł</small></li>
<li>mpi4py.futures<small>działa na klastrze, ale master nie liczy i nie ma zagnieżdżania</small></li>
</ul>
</div>
<div class="box">
<h3>Zmieniane</h3>
<ul style="font-size:22px">
<li>procesy i węzły<small>jak wynik skaluje się ze sprzętem</small></li>
<li>wątki na proces<small>TORCPY_WORKERS</small></li>
<li>stealing wł. / wył.<small>TORCPY_STEALING</small></li>
<li>chunksize<small>ile zadań w jednej porcji</small></li>
</ul>
</div>
</div>

<div class="box acc" style="margin-top:16px">Wynik testów: wykresy speedupu względem liczby procesów, osobno dla każdego benchmarku.</div>

---

# Monitoring i ulepszenie

<div class="row" style="grid-template-columns:0.9fr 1.3fr 1fr;min-height:440px">
<div class="box">
<h3>Monitoring</h3>
<ul style="font-size:22px">
<li><code>sacct</code><small>czas i zużycie zasobów zlecenia (Slurm)</small></li>
<li><code>py-spy</code><small>pokazuje, które funkcje Pythona zjadają czas</small></li>
<li>własne timery<small>osobny pomiar rozdawania i liczenia</small></li>
</ul>
</div>
<div class="box">
<h3>Wynik (schemat)</h3>
<svg viewBox="0 0 340 250" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="g12" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9a988f"/></marker></defs>
<line x1="40" y1="210" x2="332" y2="210" class="ln" marker-end="url(#g12)"/>
<line x1="40" y1="210" x2="40" y2="10" class="ln" marker-end="url(#g12)"/>
<text x="186" y="238" text-anchor="middle" class="txm">liczba procesów</text>
<text transform="translate(12,112) rotate(-90)" text-anchor="middle" class="txm">speedup</text>
<line x1="40" y1="210" x2="310" y2="40" class="lnd"/>
<path d="M40 210 C120 175 200 155 310 145" class="lng"/>
<path d="M40 210 C120 155 200 118 310 98" class="lna"/>
<line x1="64" y1="24" x2="92" y2="24" class="lnd"/><text x="100" y="29" class="txm">idealnie</text>
<line x1="64" y1="46" x2="92" y2="46" class="lng"/><text x="100" y="51" class="txm">domyślne parametry</text>
<line x1="64" y1="68" x2="92" y2="68" class="lna"/><text x="100" y="73" class="txm">po strojeniu</text>
</svg>
</div>
<div class="box acc">
<h3>Ulepszenie</h3>
<p style="margin:0 0 6px;font-size:22px;font-weight:700">Strojenie parametrów</p>
<ul style="font-size:21px">
<li><code>chunksize</code><small>ile zadań w jednej porcji</small></li>
<li><code>TORCPY_SERVER_YIELDTIME</code><br><code>TORCPY_WORKER_YIELDTIME</code><small>jak długo bezczynny wątek śpi (domyślnie 0,01 s)</small></li>
<li>sposób<small>sprawdzenie kilku wartości, wybór najlepszej kombinacji i porównanie z ustawieniami domyślnymi</small></li>
</ul>
</div>
</div>

---

# Harmonogram i ryzyka

<div style="display:flex;flex-direction:column;justify-content:center;gap:64px;min-height:470px">

<svg class="pad" viewBox="-3 -3 1142 142" xmlns="http://www.w3.org/2000/svg">
<line x1="40" y1="34" x2="1096" y2="34" class="ln"/>
<circle cx="110" cy="34" r="22" class="bxf"/><text x="110" y="42" text-anchor="middle" class="txw" style="font-size:22px">1</text>
<circle cx="310" cy="34" r="22" class="bxf"/><text x="310" y="42" text-anchor="middle" class="txw" style="font-size:22px">2</text>
<rect x="443" y="16" width="74" height="36" rx="18" class="bxa" style="fill:#fff"/><text x="480" y="41" text-anchor="middle" class="txa">4.01</text>
<circle cx="660" cy="34" r="22" class="bxf"/><text x="660" y="42" text-anchor="middle" class="txw" style="font-size:22px">3</text>
<circle cx="850" cy="34" r="22" class="bxf"/><text x="850" y="42" text-anchor="middle" class="txw" style="font-size:22px">4</text>
<rect x="1003" y="16" width="74" height="36" rx="18" class="bxa" style="fill:#fff"/><text x="1040" y="41" text-anchor="middle" class="txa">18.01</text>
<text x="110" y="92" text-anchor="middle" class="txb">benchmarki</text><text x="110" y="116" text-anchor="middle" class="txm">nierówny map, Fibonacci</text>
<text x="310" y="92" text-anchor="middle" class="txb">monitoring</text><text x="310" y="116" text-anchor="middle" class="txm">sacct, py-spy, timery</text>
<text x="480" y="92" text-anchor="middle" class="txb">konsultacje</text><text x="480" y="116" text-anchor="middle" class="txm">pierwsze wyniki</text>
<text x="660" y="92" text-anchor="middle" class="txb">ulepszenie</text><text x="660" y="116" text-anchor="middle" class="txm">strojenie parametrów</text>
<text x="850" y="92" text-anchor="middle" class="txb">sprawozdanie</text><text x="850" y="116" text-anchor="middle" class="txm">wykresy i wnioski</text>
<text x="1040" y="92" text-anchor="middle" class="txb">prezentacja</text><text x="1040" y="116" text-anchor="middle" class="txm">projektu</text>
</svg>

<div class="row c3">
<div class="risk"><b>Ryzyko</b>archiwalny kod, brak poprawek</div>
<div class="risk"><b>Ryzyko</b>kolejka na klastrze, czekanie na węzły</div>
<div class="risk"><b>Ryzyko</b>ograniczone profilowanie wątków i MPI</div>
</div>

</div>

---

# Źródła

<div class="src">
<div class="lab">Artykuł</div>
<div class="box">P. E. Hadjidoukas, A. Bartezzaghi, F. Scheidegger, R. Istrate, C. Bekas, A. C. I. Malossi, <i>torcpy: Supporting task parallelism in Python</i>, SoftwareX 12 (2020) 100517<small>doi:10.1016/j.softx.2020.100517</small></div>
</div>
<div class="src">
<div class="lab">Kod</div>
<div class="box">github.com/IBM/torc_py<small>repozytorium i dokumentacja torcpy</small></div>
</div>
<div class="src">
<div class="lab">Klaster</div>
<div class="box">docs.hpc.cyfronet.pl<small>dokumentacja klastra Ares (ACK Cyfronet AGH)</small></div>
</div>

---

<!-- _class: title -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div style="display:grid;grid-template-columns:1.45fr 0.55fr;gap:30px;align-items:center;height:100%">
<div>
<h1><em>Dziękujemy</em> za uwagę</h1>
<p style="font-size:32px;font-weight:700;margin:0 0 4px">Kamil Rudny, Oliwia Łośko</p>
<p style="font-size:24px;margin:0">Algorytmy Równoległe</p>
<p style="font-size:24px;margin:0;color:var(--mute)">Akademia Górniczo-Hutnicza w Krakowie</p>
</div>
<svg viewBox="0 0 330 420" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="t2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#e8512a"/></marker></defs>
<rect x="230" y="165" width="90" height="90" rx="14" class="bxf"/>
<line x1="102" y1="45" x2="226" y2="180" class="lna" marker-end="url(#t2)"/>
<line x1="102" y1="111" x2="226" y2="192" class="lna" marker-end="url(#t2)"/>
<line x1="102" y1="177" x2="226" y2="204" class="lna" marker-end="url(#t2)"/>
<line x1="102" y1="243" x2="226" y2="216" class="lna" marker-end="url(#t2)"/>
<line x1="102" y1="309" x2="226" y2="228" class="lna" marker-end="url(#t2)"/>
<line x1="102" y1="375" x2="226" y2="240" class="lna" marker-end="url(#t2)"/>
<rect x="10" y="20" width="84" height="50" rx="10" class="bxa"/>
<rect x="10" y="86" width="84" height="50" rx="10" class="bxa"/>
<rect x="10" y="152" width="84" height="50" rx="10" class="bxa"/>
<rect x="10" y="218" width="84" height="50" rx="10" class="bxa"/>
<rect x="10" y="284" width="84" height="50" rx="10" class="bxa"/>
<rect x="10" y="350" width="84" height="50" rx="10" class="bxa"/>
</svg>
</div>
