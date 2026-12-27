# Zippto Night Owl: are late-night orders making or losing money?

**Losing.** Since launch, night orders lose ₹21.52 each (day orders earn ₹97.17). Keep night delivery, stop the fee waiver, and trial fewer night stores in Gurugram and Hyderabad.

## Deliverables
- Report: [report/report.pdf](report/report.pdf)
- CFO memo (1 page): [report/cfo_memo.pdf](report/cfo_memo.pdf)
- Live dashboard: https://zippto-night-owl-janvi.streamlit.app
- SQL: [sql/](sql/) · answers with queries: [outputs/answers.md](outputs/answers.md)

## The 12 answers
| # | Question | Answer |
|---|---|---|
| 1 | Delivered orders | 316,981 |
| 2 | Net GMV by city since launch (₹) | Bengaluru 32,123,772 > Mumbai 29,164,027 > Gurugram 17,017,373 > Hyderabad 16,815,853 |
| 3 | Night share | 16.89% |
| 4 | AOV night / day | ₹475.08 / ₹575.30 |
| 5 | On-time night / day | 80.31% / 66.58% |
| 6 | Contribution margin per order night / day | −₹21.52 / ₹97.17 |
| 7 | Most negative night city | Hyderabad (−₹52.14) |
| 8 | Night repeat rate | 85.72% |
| 9 | Refund rate night / day | 2.72% / 1.81% |
| 10 | Duplicate rows removed | 3,702 |
| 11 | Raw UTC rows | 102,224 |
| 12 | Night orders per user, free / control | 0.7467 / 0.6501 (+14.85%) |

## Run it
```bash
pip install -r requirements.txt -r requirements-analysis.txt reportlab
python src/run.py        # cleaning + 12 answers
python src/analysis.py   # experiment, scenarios, habit, forecast
python src/make_pdfs.py  # report and memo (rewrites report/)
python -m streamlit run app/streamlit_app.py
```

## Assumptions
- Margin = 22% × (GMV − discount) + delivery fee − rider − packaging − night store cost, as in the cost sheet. Refund sensitivity is in the report.
- Refunds take the original order's timestamp.
- The written text in the report and memo is fixed in `src/make_pdfs.py`; if the data changes, update it.

## Bonus
- Habit analysis: do night users also order more during the day?
- 4-week night demand forecast.
- "Ask the data" page: type a question, Google's Gemini writes the SQL, and the app shows the query and result. It uses a free Gemini API key, stored in Streamlit secrets as `GEMINI_API_KEY` or typed into the page.