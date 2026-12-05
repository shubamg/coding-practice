import asyncio
import time


def schedule_asyncio_periodically(delay_in_seconds, periodic_coroutine):
    # https://stackoverflow.com/a/37512537
    async def periodic():
        count = 0
        while True:
            count += 1
            print('{} run of periodic fn begins at {}. Delay in seconds = {}'.format(count, time.ctime(),
                                                                                     delay_in_seconds))
            # print(type(periodic_coroutine))
            await periodic_coroutine()
            print('{} run of periodic fn ends at {}. Will sleep for {} seconds'.format(count, time.ctime(),
                                                                                       delay_in_seconds))
            await asyncio.sleep(delay_in_seconds)
            print('{} run of periodic fn including sleep ends at {}'.format(count, time.ctime()))

    loop = asyncio.get_event_loop()
    loop.create_task(periodic())

    # task = loop.create_task(periodic())
    # try:
    #     loop.run_until_complete(task)
    # except asyncio.CancelledError:
    #     pass

# schedule_asyncio_periodically(2, f)
asyncio.run(None)