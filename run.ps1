$ErrorActionPreference = "Stop"

python scripts/download_data.py
python -m src.prepare_data
python -m src.build_database
python -m src.retail_analysis
python -m src.ab_test_analysis
python -m src.create_reports
python -m src.create_excel
python -m unittest discover -s tests -p "test_*.py" -v

Write-Host "Pipeline complete. Run: streamlit run dashboard/app.py"
