# PlaceMux – Matching Quality Sign-off (Phase 2 Task 10)

Production-ready Streamlit app demonstrating matching quality sign-off, payment monitoring, and monetization impact. Includes realistic sample data generation, CSV upload support, data validation, and export features.

## Features
- Sample and upload data source
- Live dashboard with refresh and regenerate
- Payment monitoring (counts, percentages, charts)
- Matching quality metrics and confusion matrix
- Monetization impact and revenue lift
- Automated data validation and cleaning
- Quality sign-off logic with thresholds
- Exportable reports (CSV)
- Scalability notes and caching

## Folder Structure
- `app.py` - main Streamlit app
- `utils/data_manager.py` - data generation, validation, KPI calculations
- `requirements.txt` - python dependencies
- `data/` - place CSV files here (ignored by git)

## Installation
1. Create virtual environment: `python -m venv .venv`
2. Activate it and install: `pip install -r requirements.txt`

## Running
Run the app with:

```bash
streamlit run app.py
```

## Scalability
- Uses `st.cache_data` for expensive operations.
- Pandas vectorized operations for large datasets.
- For production, use a proper data warehouse and async job queues for heavy processing.

## Error Handling
- Gracefully handles missing/invalid CSVs and falls back to sample data.
- Shows Streamlit warnings for issues; does not expose Python exceptions.

## Business Use Cases
- Validate matching algorithm before deployment
- Monitor payments and revenue impact
- Produce sign-off-ready reports for stakeholders

## Future Improvements
- Add authentication and RBAC
- Add interactive drill-down charts
- Persist reports and scheduling
