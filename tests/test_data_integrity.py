import pandas as pd
import pytest
from conftest import ROOT
@pytest.mark.parametrize('name,count', [('bom_clean',214),('costed_bom_clean',214),('price_conditions_clean',506),('vendors_clean',19),('materials_clean',61),('exchange_rates_clean',30),('old_bom_clean',214),('supplier_prices_clean',704),('historical_suppliers_clean',557),('historical_fx_clean',36),('historical_extraction_issues',0)])
def test_record_counts(name,count):
    assert len(pd.read_csv(ROOT/'data'/'processed'/f'{name}.csv')) == count

def test_price_units():
    df=pd.read_csv(ROOT/'data'/'processed'/'price_conditions_clean.csv')
    assert df.Per.value_counts().to_dict()=={1:352,100:58,1000:96}
