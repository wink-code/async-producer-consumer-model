import sys
sys.path.insert(0,'.')
from consumer import write_data
from producer import DataYield
import asyncio
from influxdb_data import InfluxdbClientConfig

buffer = asyncio.Queue(maxsize=100)

finish_signal = "FINISH"

consumer_count = 20

data_path = r'D:\workspace\producer-consumer-model\data\4号球7月-8月数据.xlsx'

data_yield = DataYield(data_path)

data_yield.load_data(sheet_name=3,parse_dates=[1],header=0)

async def main(client_config:InfluxdbClientConfig):

    client = client_config.get_client()

    write_api = client.write_api()

    data_yield_tasks = [asyncio.create_task(data_yield.sub_data_yield('4号球6-7月数据',
                                            field,delay=3,buffer=buffer,start_index=0))
                                            for field in data_yield.datas.columns[2:]]
    # create 3 consumer tasks
    data_consumer_tasks = [asyncio.create_task(write_data(buffer,org=client_config.org,bucket='test',write_client=write_api,consumer_id=consumer_id,delay=3))
                                                 for consumer_id in range(consumer_count)]
    
    await asyncio.gather(*data_yield_tasks)

    print(f'All producer tasks done. Send finish signal.')

    for _ in range(consumer_count):
        await buffer.put(finish_signal)
    
    await asyncio.gather(*data_consumer_tasks)

    await buffer.join()

    print(f'All tasks have been finished!')



if __name__ == '__main__':
    import os
    client_config = InfluxdbClientConfig(
                                url = 'http://localhost:8086',
                                org = 'DFMC',
                                token = os.getenv('INFLUXDB_TOKEN')
                                        )
    asyncio.run(main(client_config))