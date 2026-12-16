import json
import pandas as pd
import pytest
from src.main import DataValidationError, impute_data, load_config, validate_data

def data():
 return pd.DataFrame({"order_id":[1,2,3],"customer_id":[1,2,3],"restaurant_id":[1,1,2],
 "order_time":["a","b","c"],"delivery_minutes":[20,None,40],"order_amount":[100,120,None],
 "distance_km":[1,None,3],"delivery_status":["delivered","delivered","cancelled"]})

def test_imputation_fills_missing_values():
 out, report=impute_data(data(),["delivery_minutes","order_amount","distance_km"])
 assert out[["delivery_minutes","order_amount","distance_km"]].isna().sum().sum()==0
 assert report["records_processed"]==3

def test_duplicate_ids_rejected():
 d=data(); d.loc[1,"order_id"]=1
 with pytest.raises(DataValidationError): validate_data(d)

def test_missing_column_rejected():
 with pytest.raises(DataValidationError): validate_data(data().drop(columns=["delivery_status"]))

def test_bad_config_rejected(tmp_path):
 p=tmp_path/"config.json"; p.write_text(json.dumps({"record_count":0,"missing_rate":.1}))
 with pytest.raises(DataValidationError): load_config(p)
