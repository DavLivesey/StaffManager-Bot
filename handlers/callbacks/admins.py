from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
import logging
from config import ADMIN_CHAT
from states import Worker, Record_to_delete, Workplace, Service_record
from aiogram.types.inline_keyboard_button import InlineKeyboardButton
from aiogram.types.inline_keyboard_markup import InlineKeyboardMarkup
from keyboards.admins_keys import admin_keyboard, AdminCallback, \
        AdminDeleteCallback, edit_keyboard, cancel_keyboard, \
            cancel_button, one_plus_keuboard, security_keyboard, \
            edit_dep_keyboard, edit_mailbox, edit_phone
from keyboards.users_keys import user_keyboard
from handlers.main import DBCommands
from loader import bot
from aiogram.enums import ParseMode
from answers import answer_incorrect_role, answer_none_registration

database = DBCommands()

items = {
    'yes': "✅ ",
    'no': "🚫 "
}

calls = {
    'rm': "rm_",
    'plus': "plus_"
}

logging.basicConfig(format=u'%(filename)s [LINE:%(lineНет)d] #%(levelname)-8s'
                           u'[%(asctime)s]  %(message)s',
                    level=logging.INFO)



admins_router = Router(name=__name__)
admins_del_router = Router(name=__name__)


@admins_router.callback_query((AdminCallback.filter(F.text == "cancel")))
async def cancel_handler(call: types.CallbackQuery, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        return
    await state.clear()
    user = call.message.chat
    is_user = await database.check_user(user.id)
    if is_user:
        role = await database.check_user_role(user.id)
        text='Данные внесены, дальнейшая работа над пользователем остановлена'
        if role == 'admin':
            await call.message.answer(
                text=text, reply_markup=admin_keyboard)
        elif role == 'one_s':
            await call.message.answer(
                text=text, reply_markup=one_plus_keuboard)
        elif role == 'security':
            await call.message.answer(
                text=text, reply_markup=security_keyboard)
        else:
            await call.message.answer(
                text=text, reply_markup=user_keyboard)
    

@admins_router.callback_query(AdminCallback.filter(F.text == "add_sr"))
async def create_new_worker(call: types.CallbackQuery, state: FSMContext):
    await state.clear()
    user = call.message.chat
    is_user = await database.check_user(user.id)
    if is_user:
        role = await database.check_user_role(user.id)
        if role == 'admin':
            await state.set_state(Service_record.name)
            await call.message.answer(text="Введите название",
                                 reply_markup=types.ReplyKeyboardRemove()
                                 )
        else:
            await answer_incorrect_role(user.id)
    else:
        await answer_none_registration(user.id)

@admins_router.message(Service_record.name)
async def add_info_sys(message: types.Message, state: FSMContext):
    id = await database.add_new_sr(message.text, message.from_user.id)
    await state.update_data(id=id)
    autor = message.from_user
    await bot.send_message(chat_id=ADMIN_CHAT, text=f"Пользователь {autor.first_name} "\
                            f"{autor.last_name} под ником @{autor.username} создал служебную запись {message.text}",
                              parse_mode=ParseMode.HTML)
    await state.set_state(Service_record.dep)
    await message.answer(text="К какому подразделению прикрепить?",
                             reply_markup=types.ReplyKeyboardRemove()
                             )

@admins_router.message(Service_record.dep)
async def add_info_sys(message: types.Message, state: FSMContext):
    dep_id = await database.get_dep_id(message.text)
    if dep_id != False:
        await state.update_data(dep_id=dep_id)
        await state.set_state(Service_record.phone)
        await message.answer(text="Какой номер телефона?",
                             reply_markup=types.ReplyKeyboardRemove()
                             )
    else:
        await message.answer(text="Такого подразделения не найдено, повторите ввод, либо нажмите отмену",
                         reply_markup=cancel_keyboard)

@admins_router.message(Service_record.phone)
async def add_info_sys(message: types.Message, state: FSMContext):
    phone_id = await database.get_phone_id(message.text)
    data = await state.get_data()
    await database.add_new_sr_deps(data["id"], data["dep_id"], phone_id)
    await message.answer(
                text="Запись и ее связи созданы", reply_markup=admin_keyboard)

@admins_router.callback_query(AdminCallback.filter(F.text == "edit_fio"))
async def edit_fio(call: types.CallbackQuery, state: FSMContext):
    user = call.message.chat
    is_user = await database.check_user(user.id)
    if is_user:       
        role = await database.check_user_role(call.message.chat.id)
        if role == 'admin':
                await state.set_state(Worker.new_name)
                await call.message.answer(text="Введите новые ФИО пользователя",
                                     reply_markup=types.ReplyKeyboardRemove()
                                     )
        else:
            await answer_incorrect_role(user.id)
    else:
        await answer_none_registration(user.id)

@admins_router.message(Worker.new_name)
async def update_fio(message: types.Message, state: FSMContext):    
    data = await state.get_data()
    worker_id = data['id']
    result = await database.view_worker_for_edition(worker_id)
    old_fio = result['name']
    await database.edit_fio(worker_id, message.text)
    await message.answer(
                text=f'ФИО изменено с {old_fio} на {message.text}', reply_markup=admin_keyboard)


@admins_del_router.callback_query(AdminDeleteCallback.filter(F.text == "delete_sr"))
async def check_sr_exists(call: types.CallbackQuery, state: FSMContext):
    await state.clear()
    user = call.message.chat
    is_user = await database.check_user(user.id)
    if is_user:
        role = await database.check_user_role(user.id)
        if role == 'admin':
            await state.set_state(Record_to_delete.name)
            await call.message.answer(text="Введите полностью или частично удаляемую запись или нажмите отмену",
                                 reply_markup=cancel_keyboard)
        else:
            await answer_incorrect_role(user.id)
    else:
        await answer_none_registration(user.id)
    

@admins_del_router.message(Record_to_delete.name)
async def get_id_for_names(message: types.Message, state: FSMContext):
    chat_id = message.from_user.id
    buttons = []
    role = await database.check_user_role(chat_id)
    list_sr= await database.view_sr(message.text, chat_id)
    if role == 'admin':
        if list_sr != False:
            for sr_id in list_sr:
                buttons.append(InlineKeyboardButton(text=f"{sr_id}",callback_data=AdminCallback(text=f"{sr_id}").pack()))
            await state.set_state(Record_to_delete.id)
            await message.answer(
                text='Нажмите ID выбранной записи',
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                                                                       buttons,
                                                                   [
                                                                       cancel_button
                                                                   ]]
                                                                   )
                                                                   )
        else:
            await message.answer(text="Такой записи не найдено, повторите ввод, либо нажмите отмену",
                         reply_markup=cancel_keyboard)
    else:
            await answer_incorrect_role(chat_id)

@admins_del_router.callback_query(Record_to_delete.id)
async def get_id_for_names(call: types.CallbackQuery, state: FSMContext):
    id=call.data.replace("admin:", "")  
    await database.deactivate_service_record(int(id))
    await call.message.answer(text='✅ Запись аннулирована', reply_markup=admin_keyboard)
    await state.clear()

@admins_router.callback_query(AdminCallback.filter(F.text == 'edit_dep'))
async def choise_dep_edit(call: types.CallbackQuery):
    await call.message.answer(text="Добавляем или удаляем?",
                     reply_markup=edit_dep_keyboard)
    
@admins_router.callback_query(AdminCallback.filter(F.text == 'add_position'))
async def get_dep_name(call: types.CallbackQuery, state:FSMContext):
    await state.set_state(Workplace.department)
    await call.message.answer(text="Введите название подразделения или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Workplace.department)
async def get_position(message: types.Message, state:FSMContext):
    await state.update_data(department=message.text)
    await state.set_state(Workplace.position)
    await message.answer(text="Введите название должности или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Workplace.position)
async def add_dep_pos(message: types.Message, state:FSMContext):
    await state.update_data(position=message.text)
    data = await state.get_data()
    result = await database.join_position(data['id'], data['position'], data['department'])
    if result == 1:
        await message.answer(text="Такого подразделения не существует, попробуйте снова",
                     reply_markup=edit_keyboard)
    elif result == 2:
        await message.answer(text="Такой специальности не существует, попробуйте снова",
                     reply_markup=edit_keyboard)
    else:
        await message.answer(text="Пользователю добавлены должность и подразделение",
                         reply_markup=edit_keyboard)

@admins_router.callback_query(AdminCallback.filter(F.text == 'del_position'))
async def get_dep(call: types.CallbackQuery, state:FSMContext):
    await state.set_state(Workplace.old_dep)
    await call.message.answer(text="Введите название бывшего подразделения или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Workplace.old_dep)
async def get_position(message: types.Message, state:FSMContext):
    await state.update_data(old_dep=message.text)
    await state.set_state(Workplace.old_pos)
    await message.answer(text="Введите название бывшей должности или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Workplace.old_pos)
async def add_dep_pos(message: types.Message, state:FSMContext):
    await state.update_data(old_pos=message.text)
    data = await state.get_data()
    result = await database.leave_position(data['id'], data['old_pos'], data['old_dep'])
    if result == 1:
        await message.answer(text="Такого подразделения не существует, попробуйте снова",
                     reply_markup=edit_keyboard)
    elif result == 2:
        await message.answer(text="Такой специальности не существует, попробуйте снова",
                     reply_markup=edit_keyboard)
    else:
        await message.answer(text=f"Пользователь удален с должности {data['old_pos']} в {data['old_dep']}",
                         reply_markup=edit_keyboard)

@admins_router.callback_query(AdminCallback.filter(F.text == 'edit_phone'))
async def choise_phone(call: types.CallbackQuery):
    await call.message.answer(text="Добавляем или удаляем?",
                     reply_markup=edit_phone)

@admins_router.callback_query(AdminCallback.filter(F.text == 'add_phone'))
async def get_phone_number(call: types.CallbackQuery, state:FSMContext):
    await state.set_state(Worker.phone)
    await call.message.answer(text="Введите номер телефона или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Worker.phone)
async def add_phone(message: types.Message, state:FSMContext):
    data = await state.get_data()
    worker_id = data['id']
    worker_phone = message.text
    result = await database.add_telephone(worker_id, worker_phone)
    if result:
        await message.answer(text='Телефон обновлен', reply_markup=edit_keyboard)
    else:
        await message.answer(text=f'Телефон {worker_phone} имеет некорректный формат, попробуйте снова ии нажмите отмену', 
                        reply_markup=cancel_keyboard)

@admins_router.callback_query(AdminCallback.filter(F.text == 'del_phone'))
async def get_name_ex_phone(call: types.CallbackQuery, state:FSMContext):
    await state.set_state(Worker.ex_phone)
    await call.message.answer(text="Введите номер телефона или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Worker.ex_phone)
async def remove_phone(message: types.Message, state:FSMContext):
    data = await state.get_data()
    worker_id = data['id']
    ex_phone = message.text
    success = await database.remove_telephone(worker_id, ex_phone)
    if success:
        await message.answer(text='Телефон удален', reply_markup=edit_keyboard)
    else:
        await message.answer(text='Что-то пошло не так, попробуйте ещё раз или нажмите отмену',
                             reply_markup=cancel_keyboard)

@admins_router.callback_query(AdminCallback.filter(F.text == 'mailbox'))
async def choise_mailbox(call: types.CallbackQuery):
    await call.message.answer(text="Добавляем или удаляем?",
                     reply_markup=edit_mailbox)

@admins_router.callback_query(AdminCallback.filter(F.text == 'add_mailbox'))
async def get_name_mailbox(call: types.CallbackQuery, state:FSMContext):
    await state.set_state(Worker.mailbox)
    await call.message.answer(text="Введите название рассылки или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Worker.mailbox)
async def push_mailbox(message: types.Message, state:FSMContext):
    data = await state.get_data()
    worker_id = data['id']
    mailbox = message.text
    await database.add_mailbox(worker_id, mailbox)
    await message.answer(text='Рассылка добавлена', reply_markup=edit_keyboard)

@admins_router.callback_query(AdminCallback.filter(F.text == 'del_mailbox'))
async def get_name_ex_mailbox(call: types.CallbackQuery, state:FSMContext):
    await state.set_state(Worker.ex_mailbox)
    await call.message.answer(text="Введите название рассылки или нажмите отмену",
                     reply_markup=cancel_keyboard)

@admins_router.message(Worker.ex_mailbox)
async def remove_mailbox(message: types.Message, state:FSMContext):
    data = await state.get_data()
    worker_id = data['id']
    ex_mailbox = message.text
    await database.remove_mailbox(worker_id, ex_mailbox)
    await message.answer(text='Рассылка удалена', reply_markup=edit_keyboard)


