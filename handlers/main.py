#Здесь код взаимодействия непосредственно с БД
from loader import bot
from sql import DataBase
from logging import getLogger
from aiogram.enums import ParseMode
from config import ADMIN_CHAT
import datetime as dt

LOG = getLogger()

items = {
    'yes': "✅ ",
    'no': "🚫 ",
    'baby': "🤱"
}

switch_dict = {
    "q": "й",
    "w": "ц",
    "e": "у",
    "r": "к",
    "t": "е",
    "y": "н",
    "u": "г",
    "i": "ш",
    "o": "щ",
    "p": "з",
    "[": "х",
    "]": "ъ",
    "a": "ф",
    "s": "ы",
    "d": "в",
    "f": "а",
    "g": "п",
    "h": "р",
    "j": "о",
    "k": "л",
    "l": "д",
    ";": "ж",
    "'": "э",
    "z": "я",
    "x": "ч",
    "c": "с",
    "v": "м",
    "b": "и",
    "n": "т",
    "m": "ь",
    ",": "б",
    ".": "ю"
    }

class DBCommands:
    #There should be a block of sql queries here, which I deleted for security reasons.
    
    
    async def get_all_workers(self):
        workers_list = await DataBase.execute(self.GET_ALL_WORKERS, fetch=True)
        return workers_list
    
    async def get_old_mailbox(self, fullname):
        command = self.CHECK_OLD_MAILBOXES
        arg = fullname
        mailbox = await DataBase.execute(command, arg, fetch=True)
        if mailbox[0][0] != None:
            for mail in mailbox:
                result_mail = mail[0].split("\n")
                if len(result_mail) > 1:
                    for result in result_mail:
                        args = (fullname, result)
                        command = self.ADD_MAILBOX_OLD
                        await DataBase.execute(command, *args, execute=True)
                args = (fullname, result_mail[0])
                command = self.ADD_MAILBOX_OLD
                await DataBase.execute(command, *args, execute=True)

    async def read_worker(self, person):
        #The function receives a sheet of information about the employee and generates several lists:
        #1. person is the same list that is included in the function
        #2.list_person - list of employee access rights
        #3.list_sert - list of employee certificates
        #4.contacts_list - Open access contact list (phone, email)
        #5.sec_list - a list of closed contacts (computer registration, participation in mailing lists)
            phone_arg = person["snils"]
            phone_command = self.GET_PHONE
            phone_list = []
            telephones = await DataBase.execute(phone_command, phone_arg, fetch=True)
            mailbox_arg = person["snils"]
            mailbox_command = self.GET_MAILBOX
            mailbox_list = []
            mailboxes = await DataBase.execute(mailbox_command, mailbox_arg, fetch=True)
            if len(telephones) == 1:
                phone_list.append(f'телефон:')
            elif len(telephones) > 1:
                phone_list.append(f'телефоны:')
            for phone in telephones:
                phone_list.append(phone[0])
            if len(mailboxes) == 1:
                mailbox_list.append(f'почтовая рассылка:')
            elif len(mailboxes) > 1:
                mailbox_list.append(f'почтовые рассылки:')
            for mail in mailboxes:
                mailbox_list.append(mail[0])
            person_list = []
            list_sert = []
            list_person = []
            arg_sert = int(person["id"])
            command_sert = self.CHECK_SERT
            worker_sert = await DataBase.execute(command_sert, arg_sert, fetch=True)                    #Check employee certificates
            sert_list = []                                                                              #List of employee certificates
            contacts_list = []                                                                          #List of employee's publicly available contacts
            sec_list = []                                                                               #Employee's contact list hidden from regular users
            sert_num = 1
            for sert in worker_sert:                                                                    #Create a separate readable card for each certificate
                if sert[6]==True:
                    date_start = dt.datetime.strftime(sert[4], '%d-%m-%Y')
                    date_finish = dt.datetime.strftime(sert[5], '%d-%m-%Y')
                    if sert[5] < dt.datetime.today().date():
                        date_item = '❌'
                    else:
                        date_item = '✅'
                    sert_list.append(f'{date_item}№{sert_num}')
                    sert_list.append(f'УЦ - {sert[2]}')
                    sert_list.append(f'серийный номер - {sert[3]}')
                    sert_list.append(f'Начало действия - {date_start}')
                    sert_list.append(f"Окончание действия - {date_finish}\n")
                    sert_num += 1
            if person['email'] !='':
                contacts_list.append(f'email -  {person["email"]}')
            if person["ad"] != '':
                sec_list.append(f'AD: <code>{person["ad"]}</code>')
            for system in person["name_is"]:
                person_list.append(system)
            list_sert = '\n'.join(sert_list)
            list_person = '\n'.join(''.join(person_list).split(','))
            return person, list_person, list_sert, contacts_list, sec_list, phone_list, mailbox_list
            
    async def make_answer(self, person, list_person, list_sert, contacts_list, sec_list, phone_list,\
                           mailbox_list, role, position, items_list):
        #Creating a response card for an employee
        full_roles = ['admin', 'security', 'superuser']
        result_contacts = ''
        result_sec = ''
        result_positions = ''
        result_phones = ''
        result_mailboxes = ''
        for mail in mailbox_list:
            result_mailboxes +=f'{mail}\n'
        for phone in phone_list:
            result_phones += f'{phone}\n'
        for contact in contacts_list:
            result_contacts += f'{contact}\n'
        for sec in sec_list:
            result_sec += f'{sec}\n'
        items_index = 0
        for pos in position:
            try:
                date_start = dt.datetime.strftime(pos["date_start"], '%d-%m-%Y')
                employment = pos["employment"]
            except TypeError:
                date_start = 'не указано'
                date_expire = 'не указано'
                employment = 'Вид занятости не указан'
            if pos["expired"] == True:
                date_expire = dt.datetime.strftime(pos["date_expire"], '%d-%m-%Y')
                reason_expire = f'{items_list[items_index]} Уволился с {date_expire}'
                result_positions += f'{pos["dep_name"]}\n<i>{pos["pos_name"]}</i>\n{employment}\nТрудоустройство: {date_start}\n{reason_expire}\n\n'
            elif pos["dekret"] ==True:
                date_expire = dt.datetime.strftime(pos["date_expire"], '%d-%m-%Y')
                reason_expire = f'{items_list[items_index]} Ушла в декрет c {date_expire}'
                result_positions += f'{pos["dep_name"]}\n<i>{pos["pos_name"]}</i>\n{employment}\nТрудоустройство: {date_start}\n{reason_expire}\n\n'
            else:
                result_positions += f'{pos["dep_name"]}\n<i>{pos["pos_name"]}</i>\nТрудоустройство: {date_start}\n{employment}\n\n'
            items_index +=1
        if role in full_roles:
            message = f'{person[1]}\n\nКомпьютер: {person["computer"]}\n\n{result_positions}\n{result_contacts}\n{result_phones}\n{result_mailboxes}\n'\
                                            f'{result_sec}\n\n<b>Доступы:</b>\n{list_person}\n\n' \
                                           f'Сертификаты:\n{list_sert}'
        elif role =='one_s':
            message = f'{person[1]}\n\nКомпьютер: {person["computer"]}\n\n{result_positions}\n{result_contacts}\n{result_phones}\n{result_sec}\n\n<b>Доступы:</b>\n' \
                                             f'{list_person}\n\n'
        else:
            message = f'{person[1]}\n{result_positions}\n{result_contacts}\n{result_phones}'
        return message

    async def add_new_sr(self, name, user_id):
        #Create a service record
        sr_exists = await DataBase.execute(self.CHECK_SR, name, fetchval=True)
        if not sr_exists:
            await DataBase.execute(self.ADD_NEW_SR, name, execute=True)
        id = await DataBase.execute(self.GET_SR_ID, name, fetchval=True)
        return id

    async def view_sr(self, name, user):
        arg = f"%{name}%"
        sr_data = await DataBase.execute(self.CHECK_SR_DATA, arg, fetch=True)
        sr_id_list = []
        if len(sr_data) > 0:
            for sr in sr_data:
                await bot.send_message(chat_id=user, text=f'ID = {sr["id"]}\n\n{sr["name_sr"]}\n'\
                                                            f'{sr["dep_name"]}\n{sr["phone_number"]}')
                sr_id_list.append(sr["id"])
            return sr_id_list
        else:
            return False
    
    async def add_new_sr_deps(self, sr_id, dep_id, phone_id):
        args = (sr_id, dep_id, phone_id)
        await DataBase.execute(self.INSERT_SR_DATA, *args, execute=True)
        

    async def check_worker(self, fullname, user):
        #Checking for an employee record by fullname
        arg = fullname
        command = self.VIEW_WORKER_FOR_ADDING
        result = await DataBase.execute(command, arg, fetch=True)
        if len(result) == 1:
            await bot.send_message(chat_id=user, text='Пользователь с такими ФИО уже существует')
        elif len(result) > 1:
            await bot.send_message(chat_id=user, text='Пользователей с такими ФИО слишком много, уточните данные')
        return result[0]

    async def view_worker(self, fullname, user, role):
        #Viewing an employee's card without an ID
        arg = f"%{fullname}%"
        view_command = self.VIEW_WORKER
        position_command = self.VIEW_WORKER_POSITIONS
        worker = await DataBase.execute(view_command, arg, fetch=True)
        if len(worker) == 0:
            arg = f"%{fullname.lower()}%"
            worker = await DataBase.execute(view_command, arg, fetch=True)
            if len(worker) == 0:
                try:
                    switched_name = ''
                    for letter in fullname:
                            switched_name += switch_dict[letter.lower()]
                    arg = f"%{switched_name.title()}%"
                    worker = await DataBase.execute(view_command, arg, fetch=True)
                except KeyError as mistake:
                        print(mistake)
        if len(worker) > 0:         
            for work in worker:
                print(worker)
                position = await DataBase.execute(position_command, work["snils"], fetch=True)
                list_of_positions = []
                items_list = []
                for pos in position:
                    if pos["dekret"] == True:
                        list_of_positions.append(pos)
                        items_list.append(items['baby'])
                    elif pos["expired"] == False or dt.datetime.combine(pos["date_expire"], dt.datetime.min.time()) >= dt.datetime.now():
                       list_of_positions.append(pos)
                       items_list.append(items['yes'])
                    else:
                        list_of_positions.append(pos)
                        items_list.append(items['no'])
                reading_result = await self.read_worker(work)
                message = await self.make_answer(reading_result[0], reading_result[1], reading_result[2], \
                                                 reading_result[3], reading_result[4], reading_result[5], \
                                                reading_result[6], role, list_of_positions, items_list)                
                await bot.send_message(chat_id=user, text=message, parse_mode=ParseMode.HTML)
            return True
        else:
            last_fio_com = self.CHANGE_FIO_CHECK
            last_fio = await DataBase.execute(last_fio_com, f"%{fullname}%", fetch=True)
            if len(last_fio) == 0:
                await bot.send_message(chat_id=user, text='Такого пользователя нет в базе или ФИО написано неверно, попробуйте еще раз')
            else:
                await self.view_worker(last_fio[0]["fullname"], user, role)
        
    async def view_ex_worker(self, fullname, user, role):
        #Viewing an employee's card without an ID
        arg = f"%{fullname}%"
        view_command = self.VIEW_WORKER
        position_command = self.VIEW_WORKER_POSITIONS
        worker = await DataBase.execute(view_command, arg, fetch=True)
        if len(worker) > 0:         
            for work in worker:
                position = await DataBase.execute(position_command, work["snils"], fetch=True)
                reading_result = await self.read_worker(work)
                message = await self.make_answer(reading_result[0], reading_result[1], reading_result[2], \
                                                 reading_result[3], reading_result[4], reading_result[5], \
                                                reading_result[6], role, position, items_list=[])                
                await bot.send_message(chat_id=user, text=message, parse_mode=ParseMode.HTML)
    
    async def get_worker_card(self, id, user):
        #Viewing a fired employee's card
        arg = id
        command = self.VIEW_WORKER_ON_ID
        worker = await DataBase.execute(command, arg, fetch=True)
        await bot.send_message(chat_id=ADMIN_CHAT, text=f'{user.first_name} {user.last_name} под ником @{user.username} '\
                                                        f'провёл увольнение сотрудника \n\n{worker[0][1]}', \
                                                        parse_mode=ParseMode.HTML)

    async def view_worker_with_id(self, fullname, user, role):
        #View the employee's ID card. Required for editing functions
        arg = f"%{fullname}%"
        view_command = self.VIEW_WORKER
        position_command = self.VIEW_WORKER_POSITIONS
        worker = await DataBase.execute(view_command, arg, fetch=True)  
        if len(worker) > 0:
            await bot.send_message(chat_id=user, text=f'По Вашему запросу найдено {len(worker)} пользователей:')
            persons_id_list = []
            items_list=[]
            for work in worker:
                position = await DataBase.execute(position_command, work["snils"], fetch=True)
                list_of_positions = []
                for pos in position:
                    if pos[5] == False:
                       list_of_positions.append(pos)
                       items_list.append(items['yes'])
                    else:
                        list_of_positions.append(pos)
                        items_list.append(items['no'])
                if list_of_positions == []:
                    continue
                reading_result = await self.read_worker(work)
                message = await self.make_answer(reading_result[0], reading_result[1], reading_result[2], \
                                                 reading_result[3], reading_result[4], reading_result[5],\
                                                     reading_result[6], role, list_of_positions, items_list)
                await bot.send_message(chat_id=user, text=f'ID = {reading_result[0][0]}\n\n{message}', parse_mode=ParseMode.HTML)
                persons_id_list.append(reading_result[0][0])
            return persons_id_list
        else:
            return False
        
    async def view_worker_for_edition(self, id):
        #Viewing an employee's card by ID
        arg = int(id)
        command = self.VIEW_WORKER_ON_ID
        worker = await DataBase.execute(command, arg, fetch=True)
        return worker[0]

    async def get_worker_positions(self, worker_id):
        #Getting a list of employee jobs
        arg = worker_id
        command = self.VIEW_WORKER_POSITIONS_ID
        positions = await DataBase.execute(command, arg, fetch=True)
        return positions
    
    async def recover_workplace(self, workplace_id):
        arg = workplace_id
        command = self.RECOVER_WORKPLACE
        await DataBase.execute(command, arg, execute=True)
    
#Next comes the block for adding/removing information about access to the IP
    async def add_access_sys(self, sys, id):
        args = (int(id), sys)
        command = self.ADD_IS_ACCESS
        check_command = self.CHECK_IS_ACCESS
        exist_access = await DataBase.execute(check_command, *args, fetchval=True)
        if not exist_access:
            await DataBase.execute(command, *args, execute=True)
    
    async def del_access_sys(self, sys, id):
        args = (int(id), sys)
        command = self.DELETE_IS_ACCESS
        await DataBase.execute(command, *args, execute=True)
#End of the IP access block

#A block of work with information about an employee
    async def edit_email(self, id, email):
        args = int(id), email
        command = self.EDIT_EMAIL
        await DataBase.execute(command, *args, execute=True)
    
    async def edit_fio(self, worker_id, fio):
        command = self.EDIT_WORKER_FIO
        args = (int(worker_id), fio)
        await DataBase.execute(command, *args, execute=True)

    async def add_telephone(self, worker_id, telephone):
        try:
            int(telephone)
            check_com = self.CHECK_PHONE_LIST
            check_arg = telephone
            add_com = self.ADD_NEW_PHONE
            add_arg = telephone
            command = self.ADD_PHONE
            args = (int(worker_id), telephone)
            check_result = await DataBase.execute(check_com, check_arg, fetchval=True)
            if check_result == False:
                await DataBase.execute(add_com, add_arg, execute=True)
            check_connect_command = self.CHECK_CONNECTION
            connection_exist = await DataBase.execute(check_connect_command, *args, fetchval=True)
            if not connection_exist:
                await DataBase.execute(command, *args, execute=True)
            return True
        except ValueError:
            return False

    async def get_phone_id(self, phone):
        phone_id = await DataBase.execute(self.GET_PHONE_ID, phone, fetchval=True)
        if phone_id == None:
            await DataBase.execute(self.ADD_NEW_PHONE, phone, fetch=True)            
        phone_id = await DataBase.execute(self.GET_PHONE_ID, phone, fetchval=True)
        return phone_id
    
    async def remove_telephone(self, worker_id, telephone):
        command = self.REMOVE_PHONE
        args = (int(worker_id), telephone)
        await DataBase.execute(command, *args, execute=True)
        return True
        

    async def add_ad(self, worker_id, ad):
        command = self.ADD_AD
        args = (int(worker_id), ad)
        await DataBase.execute(command, *args, execute=True)
    
    async def add_mailbox(self, worker_id, mailbox):
        check_command = self.CHECK_MAILBOX_LIST
        command = self.ADD_MAILBOX
        args = (int(worker_id), mailbox)
        check_arg = (mailbox)
        mail_exist = await DataBase.execute(check_command, check_arg, fetchval=True)
        if not mail_exist:
            await DataBase.execute(self.NEW_MAILBOX, mailbox, execute=True)
        await DataBase.execute(command, *args, execute=True)


    
    async def remove_mailbox(self, worker_id, mailbox):
        command = self.REMOVE_MAILBOX
        args = (int(worker_id), mailbox)
        await DataBase.execute(command, *args, execute=True)
    
    async def deactivate_service_record(self, sd_id):
        today = (dt.datetime.now()).date()
        args = (sd_id, today)
        command = self.DEACTIVATE_SR
        await DataBase.execute(command, *args, execute=True)
    
    async def check_position(self, pos_name):
        arg = pos_name
        command = self.CHECK_IS_POSITION
        result = await DataBase.execute(command, arg, fetchval=True)
        return result
    
    async def check_dep(self, dep_name):
        arg = f"%{dep_name}%"
        command = self.CHECK_IS_DEP
        result = await DataBase.execute(command, arg, fetchval=True)
        return result

    async def join_position(self, worker_id, pos_name, dep_name):
        # The function adds an employee's position in the department, if any
        existing = 0
        pos_exist = await self.check_position(pos_name)
        dep_exist = await self.check_dep(dep_name)
        if pos_exist:
            if dep_exist:
                args = (int(worker_id), pos_name, dep_name)
                command = self.JOIN_POSITION
                await DataBase.execute(command, *args, execute=True)
            else:
                existing = 1    
        else:
            existing = 2
        return existing
    
    async def leave_position(self, worker_id, pos_name, dep_name):
       # The function removes an employee's position in the department, if any
        existing = 0
        pos_exist = await self.check_position(pos_name)
        dep_exist = await self.check_dep(dep_name)
        date_finish = dt.datetime.now()
        if pos_exist:
            if dep_exist:
                args = (int(worker_id), pos_name, dep_name, date_finish)
                command = self.LEAVE_POSITION
                await DataBase.execute(command, *args, execute=True)
            else:
                existing = 1
                return existing
        else:
            existing = 2
        return existing
    
    async def add_new_dep(self, dep_name):
        arg = dep_name
        command = self.ADD_NEW_DEP
        dep_exist = self.check_dep(dep_name)
        if not dep_exist:
            await DataBase.execute(command, arg, execute=True)
            return True
        else:
            return False
    
    async def get_dep_id(self, dep_name):
        dep_id = await DataBase.execute(self.GET_ID_DEP, dep_name, fetchval=True)
        if dep_id != None:
            return dep_id
        else:
            return False
    
    async def add_new_pos(self, pos_name):
        arg = pos_name
        command = self.ADD_NEW_POSITION
        dep_exist = self.check_dep(pos_name)
        if not dep_exist:
            await DataBase.execute(command, arg, execute=True)
            return True
        else:
            return False

#A block of functions for working with certificates
    async def add_new_sert(self, worker_id, center_name, serial_number, date_start, date_finish):
        args = (int(worker_id), center_name, serial_number, date_start, date_finish)
        command = self.ADD_NEW_SERT
        await DataBase.execute(command, *args, execute=True)

    async def sert_ends(self, user):
        worker_command = self.CHECK_SERT_FIN
        sertificates = await DataBase.execute(worker_command, fetch=True)
        await bot.send_message(chat_id=user, text=f'Сертификаты со скорым окончанием сроком действия:')
        for sert in sertificates:
            arg = sert[0]
            command = self.FIND_WORKER
            result = await DataBase.execute(command, arg, fetch=True)
            worker = result
            date_finish = dt.strftime(sert[3], '%d-%m-%Y')
            if sert[3] < dt.today().date():
                date_item = '❌'
            else:
                date_item = '✅'
            await bot.send_message(chat_id=user, text=f'{worker[0][0]}\nЦентр сертификации - {sert[1]} \n' \
                                   f'Серийный номер - {sert[2]}\nДата окончания - {date_item}{date_finish}')

    async def pass_ecp(self, worker_id):
        command = self.PASSED_FLESH
        arg = worker_id
        await DataBase.execute(command, arg, execute=True)

#A block of functions for working with bot users
    async def add_user(self, first_name, last_name, username, user_id, role):
        command = self.ADD_NEW_USER
        args = (first_name, last_name, username, user_id, role)
        await DataBase.execute(command, *args, execute=True)
    
    async def check_user(self, user_id):
        arg = user_id
        command = self.CHECK_USER
        user_boolean = await DataBase.execute(command, arg, fetchval=True)
        if user_boolean:
            return True
    
    async def check_user_role(self, user_id):
        arg = user_id
        command = self.CHECK_USER_ROLE
        role = await DataBase.execute(command, arg, fetchval=True)
        return role
    
    async def ban_user(self, user_id):
        arg = user_id
        command = self.BAN_USER
        await DataBase.execute(command, arg, execute=True)
    
    async def unban_user(self, user_id):
        arg = user_id
        command = self.UNBAN_USER
        await DataBase.execute(command, arg, execute=True)
    
    async def check_ban(self, user_id):
        arg = user_id
        command = self.CHECK_USER_BAN
        return await DataBase.execute(command, arg, fetchval=True)
    
    async def edit_user_role(self, user_id, role):
        args = (user_id, role)
        command = self.UPDATE_USER_ROLE
        await DataBase.execute(command, *args, execute=True)
    
    async def get_worker_by_phone(self, phone, user):
        employer = await DataBase.execute(self.GET_WORKER_BY_PHONE, phone, fetch=True)
        employer_num = 0
        message  = ""
        while employer_num < len(employer):
            if employer[employer_num]["fullname"] != employer[employer_num-1]["fullname"] or employer_num == 0:
                message += f'{employer[employer_num]["fullname"]}\n\n{employer[employer_num]["email"]}\n\n'\
                            f'{employer[employer_num]["position"]}\n{employer[employer_num]["department"]}\n\n'
            else:
                message += f'{employer[employer_num]["position"]}\n{employer[employer_num]["department"]}\n\n'
            employer_num += 1          
        if len(employer) == 0:
            message = "Данных по этому номеру не обнаружено"
        await bot.send_message(chat_id=user, text=message, parse_mode=ParseMode.HTML)