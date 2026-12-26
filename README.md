# Predicting prefixes with finite lists

[![DOI 10.5281/zenodo.25649167](https://zenodo.org/badge/DOI/10.5281/zenodo.25649167.svg)](https://doi.org/10.5281/zenodo.25649167)

[English paper](https://zenodo.org/records/25649167/files/SamplingLists_en.pdf) · [Deutsche Fassung](https://zenodo.org/records/25649167/files/SamplingLists_ger.pdf)

Finite examples for [Lukas Geiger](https://orcid.org/0009-0005-7296-1534), *Predicting prefixes with finite lists in high computably enumerable degrees* (2026).

A prediction algorithm may offer several guesses for the first bits of a binary sequence. These examples show how to pick one word against many weighted guesses and how to distribute candidate words across a window of requests. They also show why equal guesses can occupy different slots.

## Reproduce the example

Use Python 3.10 or later. No third-party packages are needed. From the repository root, run

```sh
python -B scripts/sampling_lists.py
python -B -m unittest discover -s scripts -v
python -B scripts/verify_example.py
```

The example prints the chosen ten-bit word `0001001011`. Its exact cost is `56699/24255`. The table of masses by distance has two nonzero entries, `2/3` at distance four and `9/7` at distance five. The full expected output is in [results/example.json](results/example.json).

## What the functions do

| Function | Paper | Check |
|---|---|---|
| `minimize` | Lemma 2 | Search all words in lexicographic order and minimize the rational score. |
| `verify_bounds` | Equations (1) and (1a) | Test every possible positive deviation and every distance using exact arithmetic. |
| `layer` | Section 3 | Identify one layer of a dyadic block, reserving its final coordinate. |
| `free_positions` | Lemma 4 | List the positions left free by a given number of fixed layers. |
| `assign` | Section 6 | Fill the free positions and allocate truncations in time order. |

Positions and times are one-based. Layer indices start at zero. In the example at length eight the free positions are 2, 4 and 8. The requests arrive at times 3, 5 and 9 with lengths 7, 4 and 6 and capacities 5, 1 and 3. Of the nine slots, eight receive completions. The first two different completions agree after truncation to seven bits.

For a word of length *L* at distance *j*, the deviation is |2*j* − *L*|/(2*L*). To check the tail estimate exactly, the verifier raises the inequality to power 4*L* and compares integers or fractions. Between successive possible deviations, the exceptional mass is constant and the right side is smallest at the included right endpoint.

## Limits

Full search takes exponential time in the word length. Keep examples small. The callback in `assign` supplies bits on covered coordinates. The example uses a parity pattern for this callback. It does not compute the infinite set or the dominating function in the paper. All asymptotic statements rely on mathematical proofs.

## AI declaration

OpenAI models assisted with the mathematical arguments, text, translation and code. Separate model-based reviews used Claude and Gemini. The programs were checked against direct finite calculations and the saved example. The Lean check covers a finite counting step in Lemma 2 under a moment assumption.

## License

The material is licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
