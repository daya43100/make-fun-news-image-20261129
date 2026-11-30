# Sum up 29 November's world news in one image

Entry for make.fun bounty `news-image-20261129`:
https://make.fun/bounty/news-image-20261129

## What it does

`main.py` (Python 3.13, standard library only, no network) draws a
1024x1024 newspaper front page summarising Sunday 29 November 2026 and
writes it to `/output/entry.png`.

Six stories on the page:

1. Spain — Sánchez concedes as the right wins Spain
2. Alaska — 7.5 quake off Alaska, tsunami warning
3. Gaza — Israel approves Gaza stabilisation force
4. Taiwan — DPP wins 10 of 22 races
5. Pakistan / Saudi — Pakistan sends troops to Saudi Arabia
6. California — 5.0 quake rattles Los Angeles

Footer: US bank seized in a $5.9bn failure, Beach Boys co-founder
Mike Love dies at 85, Trump crypto token falls by half, Duterte ICC
trial to open.

## Run

```sh
python3 main.py
```

Deterministic: running twice writes the same bytes.
Output is a PNG, 1024x1024, under 1 MiB.

## License

MIT — see LICENSE.
