from aiogram.enums import ParseMode
from handlers.main import DBCommands
from sql import DataBase
import asyncio

db = DBCommands()

async def trans_apteka():
    workers_list = await DataBase.execute("SELECT * FROM workers", fetch=True)
    for worker in workers_list:
        if worker[2] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 1)", worker[0], execute=True)
        if worker[3] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 5)", worker[0], execute=True)
        if worker[4] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 2)", worker[0], execute=True)
        if worker[5] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 3)", worker[0], execute=True)
        if worker[6] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 4)", worker[0], execute=True)
        if worker[7] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 6)", worker[0], execute=True)
        if worker[8] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 8)", worker[0], execute=True)
        if worker[9] == True:
            await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 9)", worker[0], execute=True)
        #if worker[13] == True:
        #    await DataBase.execute("INSERT INTO access_info_sys (worker_id, is_id)VALUES ($1, 7)", worker[0], execute=True)

if __name__ == '__main__':
    asyncio.run(trans_apteka())