import asyncio
from influxdb_client.client import write_api
# from influxdb_client import exceptions
from datetime import datetime,timezone
import emoji

import sys
sys.path.insert(0,'.')
from influxdb_data import InfluxdbData

async def write_data(buffer:asyncio.Queue, org:str, write_client:write_api, bucket:str, consumer_id:int, delay:float):
    """default write precision is `ns`, here we need to change it into `s`."""
    finish_signal = "FINISH"
    while True:
        data = await buffer.get()
        if data == finish_signal:
            buffer.task_done()
            print(f'finish signal received!exit.')
            break
        try:
            await asyncio.to_thread(write_client.write,
                            bucket=bucket,
                            org=org,
                            record=data.to_line_protocol(),
                            write_precision=data.time_precision
                            )
            print(f"write data successfully into bucket:<{bucket}>, queuesize:{buffer.qsize()} :<{data}>")

        except Exception as e:
            print(f"{emoji.emojize(':red_circle: ')} fail to write {data}, time:{datetime.now()}, errors:{str(e)}")
            # point here needed to handle the exception more suttle

        # else:
        finally:
            buffer.task_done()
            # print(f"conusmer{consumer_id} used {data}, queuesize={buffer.qsize()}")
            await asyncio.sleep(delay)
        
