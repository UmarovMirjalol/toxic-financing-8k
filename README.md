# Toxic Financing in Real Time: replication code

This repository holds the code for "Toxic Financing in Real Time: Shorting Death-Spiral Disclosures in 8-K Filings" by Mirjalol Umarov (2026). It rebuilds every table and figure in the paper.

All inputs are free and public:

- SEC EDGAR submissions JSON and full-text filings
- SEC fails-to-deliver files
- SEC XBRL frames for shares outstanding
- Kenneth French data library (FF5 and momentum, daily)
- Yahoo Finance daily prices

Before you download anything from the SEC, set a User-Agent with your own contact details, as the SEC fair-access policy requires. Keep requests under 10 per second.

## Pipeline

Run the scripts in this order:

| Step | Script | Output |
|---|---|---|
| 1 | `01_fetch_edgar_submissions.py` | EDGAR submissions JSON into `data/sub/`, using a list of CIKs and the URL template `https://data.sec.gov/submissions/CIK{cik10}.json` |
| 1 | `01_fetch_prices.py` | Yahoo daily prices into `data/pxl/` |
| 2 | `02_load_prices.py` | `px.pkl`: adjusted open, close and volume |
| 3 | `03_returns.py` | `ret.pkl`: daily returns and dollar-volume quintile |
| 4 | `04_filings.py` | `filings.pkl`: all filings with acceptance timestamps and items |
| 5 | `05_filing_events.py` | `filings2.pkl` (reaction day `i0`), `expivot.pkl` (excess returns versus the dollar-volume quintile) and `dvqpivot.pkl` |
| 6 | `06_events302.py` | `s302.pkl`: Item 3.02 events, their windows and the serial-issuer count |
| 7 | `07_download_8k_text.py` | full submission text of every Item 3.02 filing into `txt/` |
| 8 | `08_text_classes.py` | the 8 text classes, fixed before any returns were looked at, into `s302txt.pkl` |
| 9 | `09_download_ftd_xbrl.sh` | fails-to-deliver zip files and XBRL frames |
| 10 | `10_parse_ftd.py` | `ftd.pkl` |
| 11 | `11_controls.py` | `feat.pkl`: regression controls for every non-earnings 8-K |
| 12 | `12_results.py` | `out/results.json`, daily strategy returns and `out/events.csv` |
| 13 | `13_figures.py` | Figures 1 to 3 |
| 14 | `14_delistings_in_sample.py` | Form 25 and Form 15 filings within the holding window |
| 15 | `15_efts_survivorship.py` | EDGAR full-text search for toxic Item 3.02 filings, including firms that have since vanished |
| 16 | `16_unclipped_check.py` | event returns without clipping, and without windows that contain a fall of more than 50% |

## Strategy rules

Apply these rules to the live EDGAR feed:

1. Take each new 8-K that has Item 3.02.
2. Keep the stock only if it is in the top two dollar-volume quintiles, using the 20-day average dollar volume.
3. Remove the SEC header, then flag the filing as toxic if its text matches the final `VSTRICT` (floating price set off the lowest price), the final `STRICT` (equity line) or the `prefund` pattern in `08_text_classes.py`.
4. Short the stock at the close of the reaction day. The reaction day is the filing date if the filing was accepted before 15:45 ET, otherwise the next trading day.
5. Buy an equal dollar amount of SPY.
6. Hold for 20 trading days.
7. Weight each position at 1/max(N, 10), where N is the number of open positions.

`out/events.csv` lists every classified event with its 20-day short return.

## Repository layout

- `code/`: the pipeline scripts listed above
- `out/`: results (`results.json`), classified events (`events.csv`), daily strategy returns and Figures 1 to 3
- `borrow/`: script and event list for checking borrow fees against iBorrowDesk
- `paper/`: the paper as a PDF

Raw downloads (EDGAR, prices, fails-to-deliver) are not stored here; the scripts fetch them.
