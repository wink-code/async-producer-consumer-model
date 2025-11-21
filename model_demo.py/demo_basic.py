import asyncio
import random

async def main():
    buffer = asyncio.Queue(maxsize=5)

    async def producer(producer_id):
        for _ in range(10):
            data = random.randint(1,100)
            await buffer.put(data)
            print(f"\nProducer {producer_id} yielded: {data}, queuesize currently is {buffer.qsize()}.")
            await asyncio.sleep(random.uniform(0.1,0.5)) # simulate asynchronous production time

    async def consumer(consumer_id):
        while True:
            data = await buffer.get() # pended while the queue is empty
            print(f"Consumer {consumer_id} used: {data}, queuesize now is {buffer.qsize()}")
            buffer.task_done() # mark task done
            await asyncio.sleep(random.uniform(0.2,0.8)) # simulate asynchronous consumption time

    # create two asynchronous producer tasks    
    producers = [asyncio.create_task(producer(i)) for i in range(2)]
    # create two asynchronous consumer tasks
    consumers = [asyncio.create_task(consumer(i)) for i in range(3)]

    # wait all producers finish production
    await asyncio.gather(*producers)
    # wait all the datas in queue used
    await buffer.join()
    # cancel all the `while` loop manually
    for consumer_task in consumers:
        consumer_task.cancel()
    await asyncio.gather(*consumers, return_exceptions=True)

    print("All the productions and consumptions tasks done!")

if __name__ == '__main__':
    asyncio.run(main())