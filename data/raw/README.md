# Raw data

The raw datasets are not committed to Git because they are large and retain
their original licenses.

Run:

```powershell
python scripts/download_data.py
```

## Online Retail II

- Creator: Daqing Chen
- Repository: UCI Machine Learning Repository
- DOI: https://doi.org/10.24432/C5CG6D
- License: Creative Commons Attribution 4.0 International
- File: `online_retail_II.xlsx`

The project uses the two annual transaction sheets as one invoice-line dataset.
Non-product adjustment codes, cancellations, returns, non-positive prices and
non-positive quantities are handled explicitly in the warehouse.

## Cookie Cats experiment

- Scenario: moving the first game gate from level 30 to level 40
- Sample: 90,189 players in the public experiment extract
- Distribution: DataCamp project and Kaggle community mirror
- File: `cookie_cats.csv`

The downloader retrieves a public GitHub mirror of the experiment CSV. The data
file is not redistributed in this repository. Check the source terms before
republishing it.

