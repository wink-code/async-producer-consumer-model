from table_reader import transfer_data
import asyncio
import sys
sys.path.insert(0,'.')
from influxdb_data import InfluxdbData
import time

class DataYield:
    """ A class that is made for produce data periodically. """
    def __init__(self, data_path:str):
        self.data_path = data_path
        # self.load_data()

    def load_data(self, sheet_name:str|int, parse_dates:list[int|str], header:int):
        print(f"loading data: {self.data_path}...")
        try:
            self.datas = transfer_data(self.data_path,header,parse_dates=parse_dates,sheet_name=sheet_name)
        except Exception as e:
            raise Exception(f"data loading error:{str(e)}")
        else:
            print("Loading successfully!")

    async def sub_data_yield(self, measurement:str, field:str, delay:int, buffer:asyncio.Queue, start_index:int=0):
        """ an corotine that yield datas asynchronously (producer)"""
        origin_data = self.datas[field][start_index:]
        print(f'field:{field}, start at: {start_index}')
        for data in origin_data:
            data_transfered = InfluxdbData(measurement=measurement,fields={field:data},time=time.time())
            await buffer.put(data_transfered)
            # print(f"producer yeild data: data {data_transfered} is added to queue, qeuesize:{buffer.qsize()}.")
            await asyncio.sleep(delay)
        print(f'All data in {field} has been yielded.')
    