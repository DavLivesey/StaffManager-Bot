#Файл функций для пользователя (просмотр данных без права редактирования)

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from states import View_Worker
from handlers.main import DBCommands
from keyboards.admins_keys import admin_keyboard, cancel_keyboard, one_plus_keuboard, security_keyboard
from keyboards.users_keys import UserCallback, user_keyboard

database = DBCommands()

users_router = Router(name=__name__)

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

@users_router.callback_query(UserCallback.filter(F.text == "see_worker"))
async def get_info_worker(call: types.CallbackQuery, state: FSMContext):
    user = call.message.chat
    is_user = await database.check_user(user.id)
    if is_user:
        await state.set_state(View_Worker.name)
        await call.message.answer(text="Введите полностью или частично ФИО пользователя или нажмите отмену",
                         reply_markup=cancel_keyboard)
    else:
        await call.message.answer(text=f'Вы - незарегистрированный пользователь, '\
                               f'нажмите /registration для регистрации и получения доступа к матрице')

@users_router.message(View_Worker.name)
async def view_worker(message: types.Message, state: FSMContext):
    user = message.from_user.id
    fullname = message.text
    is_user = await database.check_user(user)
    if is_user:
        role = await database.check_user_role(user)
        result = await database.view_worker(fullname.title(), user, role)
        if result:
            await state.clear()
            if role == 'admin':
                await message.answer(
                    text='Поиск по базе данных окончен', reply_markup=admin_keyboard
                )
            elif role == 'one_s':
                await message.answer(
                    text='Поиск по базе данных окончен', reply_markup=one_plus_keuboard
                )
            elif role == 'security':
                await message.answer(
                    text='Поиск по базе данных окончен', reply_markup=security_keyboard
                )
            else:
                await message.answer(text='Поиск по базе данных окончен', reply_markup=user_keyboard)

@users_router.message(Command("search_phone"))
async def get_info_worker(message: types.Message, state: FSMContext):
    user = message.chat
    is_user = await database.check_user(user.id)
    if is_user:
        await state.set_state(View_Worker.phone)
        await message.answer(text="Введите номер телефона или нажмите отмену",
                         reply_markup=cancel_keyboard)
    else:
        await message.answer(text=f'Вы - незарегистрированный пользователь, '\
                               f'нажмите /registration для регистрации и получения доступа к матрице')

@users_router.message(View_Worker.phone)
async def view_phone(message: types.Message, state: FSMContext):
    user = message.from_user.id
    is_user = await database.check_user(user)
    if is_user:
        role = await database.check_user_role(user)
        await database.get_worker_by_phone(message.text, user)
        await state.clear()
        if role == 'admin':
            await message.answer(
                text='Поиск по базе данных окончен', reply_markup=admin_keyboard
            )
        elif role == 'one_s':
            await message.answer(
                text='Поиск по базе данных окончен', reply_markup=one_plus_keuboard
            )
        elif role == 'security':
            await message.answer(
                text='Поиск по базе данных окончен', reply_markup=security_keyboard
            )
        else:
            await message.answer(text='Поиск по базе данных окончен', reply_markup=user_keyboard)