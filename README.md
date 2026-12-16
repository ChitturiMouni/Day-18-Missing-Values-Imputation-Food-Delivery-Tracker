# Day 18 – Missing Values Imputation: Food Delivery Tracker

Runnable Python/Pandas project for generating a reproducible 30,000-row food-delivery dataset, introducing missing measurements, inspecting missing counts and standard deviations, applying forward fill then backward fill, and measuring runtime.

## Windows PowerShell
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m src.main --config config.json
py -m pytest -v
```
If activation is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

## Outputs
- `data/food_delivery_dirty.csv`
- `outputs/food_delivery_imputed.csv`
- `outputs/imputation_report.json`

Runtime and statistics are generated on your computer; no benchmark numbers are fabricated. Edit `config.json` to change record count or missing rate.

## Notes and trade-offs
Only configured numeric measurements are filled. Forward fill may propagate stale values; backward fill uses a later observation. For real data, sort by event time and consider filling within restaurant, zone, or another meaningful group. Standard deviation changes should be reviewed rather than assumed to indicate better data. The project uses synthetic data, validates required columns and unique order IDs, and has no credentials or network service.
