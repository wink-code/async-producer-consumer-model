'''This is a class to process data from different sources.'''
from pathlib import Path
import pandas as pd
from typing import Literal
import re
from typing import Union

'''
This package just support the numerical table, if your table contains non-numerical elements, you can try to insert peremeter `errors='ignore'` into the `tansfer_data`.
'''

def transfer_data(
    data_path:str,header:int=0,
    errors:Literal['coerce','ignore']='coerce',
    parse_dates:Union[list[int,...],None]=[0],
    sheet_name:Union[str,None]=0
    )->pd.DataFrame:
    ''' This is a function to load datapath and try to transfer it into a dataframe.'''
    ''' This function is just for table which includes time series. 
    And the default parameter `parse_dates` is set [0], which means that your time column index is assumed to be the fisrt. '''
    registry = {'.xlsx':pd.read_excel,'.csv':pd.read_csv,'.xls':pd.read_excel}
    data_path = Path(data_path)

    try:
        signal = _check_data_path(data_path,registry)
    except FileNotFoundError:
        return

    if signal:  # conduct the next implementations
        reader = registry[data_path.suffix]
        try:
            df = reader(data_path,header=header,parse_dates=parse_dates,sheet_name=sheet_name)
        except Exception as e:
            print(f"error:{e}, fail to read the file:{data_path}, check please.")
            df = None
            raise e
        # else:
        #     print(df.dtypes)
    else:   # the file type is not supported
        print('Not supported file suffix.')
        return None
    
    if df is not None:
        cleaned_df = _clean_data(df,errors)

    return cleaned_df


def _check_data_path(data_path:Path,registry)->bool:
    ''' Firstly, we need to make sure the path exists, and is in our registry.'''
    if not data_path.exists():
        raise FileNotFoundError
    if data_path.suffix in registry:
        return True
    return False


def _clean_data(df:pd.DataFrame,errors)->pd.DataFrame:
    '''transfer data into correct type. And remove or replace the unrecorded datas'''
    non_numeric_columns = df.select_dtypes(exclude=['number','datetime64','datetime64[ns]'])
    df.columns = df.columns.astype('string')
    for col in df:
        # avoid transfer the datetime data into numeric, actually it will transfer that into standardized timestamp
        if df[col].dtype.name.startswith('datetime64'):
            df = df.rename(columns={col:'datetime'})
            continue
        elif df[col].dtype.name in non_numeric_columns:
            continue
        df[col] = pd.to_numeric(df[col],errors=errors)
    return df


if __name__=='__main__':
    data_path = r'D:\数据分析软件\datas\1-9处理量小时表.xlsx'
    # data_path = r'C:\Users\precision3630\Desktop\test.csv'
    # data_path = r'C:\Users\precision3630\Desktop\数据\离线测试\球磨数据\2025-6-25.xlsx'
    # data_path = r'D:\数据分析软件\datas\4号球6月-7月数据.xlsx'
    df = transfer_data(data_path)
    # df = transfer_data(data_path,parse_dates=[1],sheet_name='查询')
    # print(df['ID'][0])
    # print(df.loc[0,'给矿量设定值'].dtype)
    # print(df.iloc[0,1].dtype)
    # print(df.iloc[0,1])
    # print(df.iloc[0,2])
    # print(df.iloc[0,1]+df.iloc[0,2])
    # print(df.head())
    
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    ax.plot(df['datetime'],df['1'],linewidth=1)
    ax.set_title('processing_quantity_machine_no1')
    ax.tick_params(labelsize=7)

    plt.show()