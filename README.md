# Zippto Night Owl
- `sql/` cleaning and the 12 queries, `analysis.py` margin, experiment and forecast, `app.py` dashboard, `report.py` builds `outputs/report.pdf`.

## Run
    pip install -r requirements.txt -r requirements-analysis.txt reportlab
    # copy the dataset files into raw/ (not committed)
    python analysis.py
    streamlit run app.py
`report.py` uses a Linux font path; on Windows change it to a font that has the rupee sign.
Report numbers are typed into `report.py`, so update them if a query changes.
