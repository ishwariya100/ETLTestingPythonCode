import pandas as pd
import pytest

@pytest.fixture
def source_df():
    return pd.read_csv("C://Users//16094//Desktop//customers.csv")

@pytest.fixture
def target_df():
    return pd.read_csv("C://Users//16094//Downloads//Target_customers.csv")

@pytest.fixture
def dup_target_df():
    return pd.read_csv("C://Users//16094//Downloads//dup_Target_customers.csv")

@pytest.fixture
def transformed_target_df():
    return pd.read_csv("C://Users//16094//Downloads//Target_Transformed_customers_correct.csv")

