import argparse, json, time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"order_id","customer_id","restaurant_id","order_time","delivery_minutes","order_amount","distance_km","delivery_status"}

class DataValidationError(ValueError): pass

def load_config(path):
    try: cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as e: raise FileNotFoundError(f"Config not found: {path}") from e
    except json.JSONDecodeError as e: raise DataValidationError(f"Invalid JSON: {e}") from e
    if not isinstance(cfg.get("record_count"), int) or cfg["record_count"] < 1: raise DataValidationError("record_count must be a positive integer")
    if not isinstance(cfg.get("missing_rate"), (int,float)) or not 0 <= cfg["missing_rate"] < 1: raise DataValidationError("missing_rate must be in [0, 1)")
    return cfg

def generate_dataset(cfg, path):
    rng=np.random.default_rng(cfg["random_seed"]); n=cfg["record_count"]
    df=pd.DataFrame({
      "order_id":np.arange(1,n+1),
      "customer_id":rng.integers(1000,1000+max(100,n//3),n),
      "restaurant_id":rng.integers(1,501,n),
      "order_time":pd.date_range("2026-01-01",periods=n,freq="min").astype(str),
      "delivery_minutes":rng.normal(35,10,n).clip(10,100).round(2),
      "order_amount":rng.normal(350,120,n).clip(50,2000).round(2),
      "distance_km":rng.normal(4,2,n).clip(.2,25).round(2),
      "delivery_status":rng.choice(["delivered","cancelled","in_transit"],n,p=[.82,.08,.10])
    })
    for col in cfg["numeric_columns"]:
        if col not in df: raise DataValidationError(f"Unknown numeric column: {col}")
        df.loc[rng.random(n)<cfg["missing_rate"],col]=np.nan
    path=ROOT/path; path.parent.mkdir(parents=True,exist_ok=True); df.to_csv(path,index=False)
    return df

def validate_data(df):
    absent=REQUIRED-set(df.columns)
    if absent: raise DataValidationError(f"Missing columns: {sorted(absent)}")
    if df.empty: raise DataValidationError("Dataset is empty")
    if df.order_id.isna().any() or df.order_id.duplicated().any(): raise DataValidationError("order_id must be non-null and unique")

def impute_data(df, cols):
    validate_data(df); out=df.copy()
    before=out[cols].std().to_dict(); missing=out[cols].isna().sum().to_dict()
    out[cols]=out[cols].ffill().bfill()
    after=out[cols].std().to_dict(); remaining=out[cols].isna().sum().to_dict()
    report={"records_processed":len(out),"missing_values_before":{k:int(v) for k,v in missing.items()},
      "missing_values_after":{k:int(v) for k,v in remaining.items()},
      "standard_deviation_before":{k:None if pd.isna(v) else float(v) for k,v in before.items()},
      "standard_deviation_after":{k:None if pd.isna(v) else float(v) for k,v in after.items()},
      "method":"forward fill followed by backward fill",
      "caution":"Fill assumes adjacent records are suitable donors; validate this for real data."}
    return out,report

def run(config_path):
    cfg=load_config(config_path); start=time.perf_counter()
    dirty=generate_dataset(cfg,Path(cfg["input_file"]))
    clean,report=impute_data(dirty,cfg["numeric_columns"])
    elapsed=time.perf_counter()-start
    output=ROOT/cfg["output_file"]; report_path=ROOT/cfg["report_file"]
    output.parent.mkdir(parents=True,exist_ok=True); report_path.parent.mkdir(parents=True,exist_ok=True)
    clean.to_csv(output,index=False); report["elapsed_seconds"]=round(elapsed,4)
    report["output_file"]=str(output.relative_to(ROOT))
    report_path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Processed {len(clean):,} records in {elapsed:.4f} seconds")
    print(f"Imputed CSV: {output}"); print(f"Report: {report_path}")
    print("Remaining missing values:",report["missing_values_after"])
    return report

def main():
    p=argparse.ArgumentParser(); p.add_argument("--config",default="config.json"); a=p.parse_args()
    path=Path(a.config); run(path if path.is_absolute() else ROOT/path)
if __name__=="__main__": main()
