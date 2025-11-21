import asyncio
import random

async def main():
    buffer = asyncio.Queue(maxsize=5)
    producer_count = 2
    consumer_count = 3
    finish_signal = None

    # async producer
    async def producer(producer_id):
        for _ in range(8):
            data = random.randint(1,100)
            await buffer.put(data)
            print(f'\nProducer {producer_id} yielded {data}, queuesize:{buffer.qsize()}')
            await asyncio.sleep(random.uniform(0.1,0.4))
        print(f"Producer {producer_id} finished all the tasks. Send finish signal.")

    async def consumer(consumer_id):
        while True:
            data = await buffer.get()
            if data == finish_signal: # check out the finish signal
                buffer.task_done()
                print(f"Consumer {consumer_id} received the finish signal, exit.")
                break
            print(f"Consumer {consumer_id} used {data}, queuesize now is {buffer.qsize()}")
            buffer.task_done()
            await asyncio.sleep(random.uniform(0.2,0.8))

    producers = [asyncio.create_task(producer(i)) for i in range(producer_count)]
    consumers = [asyncio.create_task(consumer(i)) for i in range(consumer_count)]
    # wait all producers finish their works first.
    await asyncio.gather(*producers)
    print("All producers have finished. Sending finish signals.")

    # send the finish signal
    for _ in range(consumer_count):
        await buffer.put(finish_signal)
    #  wait the consumers used all, including finish signal.
    await asyncio.gather(*consumers)

    # make sure that all the tasks in queue finished.
    await buffer.join()
    print("All the tasks have been done elegently!")

if __name__ == "__main__":
    asyncio.run(main())