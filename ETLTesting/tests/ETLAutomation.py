import pandas as pd
import pytest
from utils.data_loader import *

#1. RowCount Validation
def test_row_count(source_df, target_df):
    assert source_df.shape[0] == target_df.shape[0], 'RowCount mismatch'

#2. Schema validation
def test_schema(source_df, target_df):
    assert list(source_df.columns) == list(target_df.columns), 'schema_mismatch'

#3.datatype validation
def test_datatype_mismatch(source_df, target_df):
    print(source_df.dtypes)
    print(target_df.dtypes)
    #because source_df.dtypes is a series and to compare series
    #we need equals
    #assert source_df.dtypes.equals(target_df.dtypes), 'Datatype mismatch'
    for col in source_df.columns:
        assert source_df[col].dtype == target_df[col].dtype, 'Datatype mismatch'
    #assert source_df.dtypes.to_dict() == target_df.dtypes.to_dict(), 'Datatype mismatch'

#4.target duplicate records check
def test_target_dup_records(target_df):
    dup_count = target_df.duplicated(subset=['customer_id']).sum()
    assert dup_count == 0, 'dup records found'

#5.source and target dup check
def test_dup_records(source_df, target_df):
    src_dup_count = source_df.duplicated(subset=['customer_id']).sum()
    tgt_dup_count = target_df.duplicated(subset=['customer_id']).sum()
    assert tgt_dup_count <= src_dup_count, 'dup records found compared to source'

#6.primary / business key uniqueness
def test_unique_businesskey(target_df):
    assert target_df['customer_id'].is_unique, 'businesskey is not unique'

#7. check Non null errors
def test_for_nullvalues(target_df):
    #assert not target_df.isnull().values.any(), 'Null Values found'
    null_count = target_df.isnull().values.any()
    assert null_count == 0, 'null values found'


#8. Transformation logic validation
def test_transformation_logic(source_df, transformed_target_df):
    expected_fullname = source_df['first_name'] + ' ' + source_df['last_name']
    actual_fullname = transformed_target_df['full_name']
    assert expected_fullname.equals(actual_fullname), 'transformation ;logic mismatch'

#9. Data Reconciliation validation (Aggregate validation)
def test_data_aggregation(source_df, transformed_target_df):
    source_agg = source_df.groupby('country').size()
    target_agg = transformed_target_df.groupby('country').size()
    assert source_agg.equals(target_agg), 'aggregation mismatch'

#10. Incremental load validation
def test_incremental_load(source_df, target_df):
    #last updated timestamp
    #last_loaded_ts = control_table['updated_ts'].max()
    last_loaded_ts = '2025-12-26 20:07:00'
    #filter incremented rows
    incremental_source_df = source_df[source_df['updated_ts'] > last_loaded_ts ]
    missing_keys = set(incremental_source_df['customer_id']) - set(target_df['customer_id'])
    assert len(missing_keys) == 0, f"Incremental records missing in target: {missing_keys}"
    assert len(incremental_source_df) == len(target_df[target_df['updated_ts'] > last_loaded_ts]),\
        "Incremental record count mismatch between source and target"

#11. Referential integrity validation

#12. Data Quality validation
def test_data_quality(target_df):
    invalid_customer_ids = target_df[~target_df['customer_id'].astype(str).str.isdigit()]
    invalid_full_name = target_df[~target_df['full_name'].str.replace(" ", "").str.isalpha()]
    assert len(invalid_customer_ids) == 0 and len(invalid_full_name) == 0 , \
    f"Invalid customer ids: {invalid_customer_ids}, invalid fullnames: {invalid_full_name}"

#14. SCD Type 1 validation
def test_scd_type1(source_df, target_df, businesskey='customer_id', cols=['country', 'full_name']):
    source_df['full_name'] = source_df['first_name'] + ' ' + source_df['last_name']
    for col in cols:
        merged_df = source_df[[businesskey, col]].merge(
            target_df[[businesskey, col]], how='inner', on=businesskey, suffixes=('_src', '_tgt'))
        mismatch = merged_df [ merged_df[f'{col}_src'] != merged_df[f'{col}_tgt'] ]
        assert mismatch.empty, f"scd type 1 mismatch on col {col} : \n {mismatch}"

#15. SCD Type 2 validation
def test_scd_type2(source_df, target_df, businesskey='customer_id', cols=['country', 'full_name']):
    #find rows that have is_Currrent as Y
    #check if duplicate business key is present in the rows fetched
    current_rows_df = target_df [ target_df['is_current'] == 'Y']
    duplicate_current_rows = current_rows_df.duplicated(subset=[businesskey], keep=False)
    assert not duplicate_current_rows.any(), 'duplicate rows found for businesskey'

    # Source must contain only latest records
    assert source_df[businesskey].is_unique, \
        'Source contains multiple rows per business key'

    #check current_row matches source
    #source system does not hold history so it makes sense to merge with current_rows_df
    source_df['full_name'] = source_df['first_name'] + ' ' + source_df['last_name']
    merged_df = source_df.merge( current_rows_df, on= businesskey, how='inner', suffixes=('_src', '_tgt'))
    for col in cols:
        mismatch = merged_df[ merged_df[f'{col}_src'] != merged_df[f'{col}_tgt']]
        assert mismatch.empty, f"scd type 2 mismatch on col {col} : \n {mismatch}"


















