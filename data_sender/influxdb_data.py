from dataclasses import dataclass
from typing import Any, Literal
from influxdb_client import InfluxDBClient


@dataclass
class InfluxdbData:
    measurement: str
    fields: dict[str,Any]
    tags: dict = None
    # bucket: str = None
    time: int = None
    time_precision: Literal['ns','us','ms','s'] = 's'
    def __post_init__(self):
        """ change timestamp according to the time precesion. """
        if self.time:
            process_mapping = {ts:1e3**index for index,ts in enumerate(['s','ms','us','ns'])}
            self.timestamp = int(process_mapping[self.time_precision]*self.time)
        else:
            self.timestamp = None
    def to_line_protocol(self):
        tags = ','+','.join(f"{tag_key}={tag_value}" for tag_key,tag_value in self.tags.items()) if self.tags else ''
        fields = ','.join(f"{field_key}={field_value}" for field_key,field_value in self.fields.items())
        timestamp = f' {self.timestamp}' if self.timestamp else ''
        return f"{self.measurement}{tags} {fields}{timestamp}"

    def __str__(self):
        return f"<{self.__class__.__name__} {self.to_line_protocol()}>"
    

@dataclass
class InfluxdbClientConfig:
    url: str
    org: str
    token: str

    def get_client(self):
        return InfluxDBClient(url=self.url,token=self.token,org=self.org)

if __name__ == '__main__':
    import time
    data = InfluxdbData(
        # bucket='test',
        measurement='measurement1',
        tags={'tag1':'dd','tag2':'ccc'},
        fields={'v':3,'b':4},
        time=time.time(),
        time_precision='ms'
    )
    print(f'{data}')
    # print(data.to_line_protocol())
    # print(InfluxdbData.time_precision)
    from datetime import datetime
    # print(data.timestamp,datetime.fromtimestamp(data.timestamp))
