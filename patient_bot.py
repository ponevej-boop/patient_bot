import asyncio
from datetime import datetime

from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

import gspread

# ==== НАСТРОЙКИ ====

BOT_TOKEN = "8507593689:AAE6rtyBvTC2_0B_lUPz629fmtWhyylYHlU"

SPREADSHEET_NAME = "mors_patient_test_bot_data"
SHEET_NAME = "Лист1"

gc = gspread.service_account(filename="service_account.json")
sh = gc.open(SPREADSHEET_NAME)
worksheet = sh.worksheet(SHEET_NAME)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# user_id -> {"step": str, "data": dict}
user_states = {}

# ==== СОХРАНЕНИЕ ====

def save_to_sheet(user_id, username, data):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # username только если согласие = yes
    if data.get("consent") == "yes":
        safe_username = username or ""
    else:
        safe_username = ""

    row = [
        data.get("consent", ""),             # A
        timestamp,                           # B
        str(user_id),                        # C
        safe_username,                       # D
        data.get("age", ""),                 # E
        data.get("duration_rs", ""),         # F
        data.get("pitr_therapy", ""),        # G
        data.get("doctor_suspects_mood", ""),# H
        data.get("mood_anxiety", ""),        # I
        data.get("psych_meds", ""),          # J
        data.get("psych_meds_mors", ""),     # K
        data.get("sleep_issues", ""),        # L
        data.get("sleep_meds", ""),          # M
        data.get("sleep_meds_mors", ""),     # N
        data.get("smoking", ""),             # O
        data.get("alcohol", ""),             # P
        data.get("walking_limitations", ""), # Q
        data.get("comment", ""),             # R
    ]

    worksheet.append_row(row)

# ==== КЛАВИАТУРЫ ====

def consent_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да, я согласен(на)", callback_data="consent_yes")],
        [InlineKeyboardButton(text="Нет", callback_data="consent_no")],
    ])

def duration_rs_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Менее года", callback_data="duration_<1")],
        [InlineKeyboardButton(text="1–2 года", callback_data="duration_1-2")],
        [InlineKeyboardButton(text="2–5 лет", callback_data="duration_2-5")],
        [InlineKeyboardButton(text="5–10 лет", callback_data="duration_5-10")],
        [InlineKeyboardButton(text="Более 10 лет", callback_data="duration_>10")],
        [InlineKeyboardButton(text="Более 15 лет", callback_data="duration_>15")],
    ])

def pitr_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да, таблетки", callback_data="pitr_tablets")],
        [InlineKeyboardButton(text="Да, инъекции", callback_data="pitr_injections")],
        [InlineKeyboardButton(text="Да, инфузии", callback_data="pitr_infusions")],
        [InlineKeyboardButton(text="Принимаю Кинезиа", callback_data="pitr_kinezia")],
        [InlineKeyboardButton(text="Не принимаю ПИТРС/Кинезиа", callback_data="pitr_none")],
    ])

def doctor_mood_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да", callback_data="docmood_yes")],
        [InlineKeyboardButton(text="Нет", callback_data="docmood_no")],
    ])

def mood_anxiety_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Нет, всегда хорошее настроение", callback_data="mood_very_good")],
        [InlineKeyboardButton(text="Обычно хорошее, но тревоги больше, чем хотелось бы", callback_data="mood_good_with_anxiety")],
        [InlineKeyboardButton(text="Часто плохое настроение", callback_data="mood_often_bad")],
        [InlineKeyboardButton(text="Обычно плохое настроение", callback_data="mood_usually_bad")],
        [InlineKeyboardButton(text="Постоянная тревога, ежедневно", callback_data="mood_constant_anxiety")],
    ])

def psych_meds_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Антидепрессанты", callback_data="pm_adt")],
        [InlineKeyboardButton(text="Противотревожные", callback_data="pm_anxiolytics")],
        [InlineKeyboardButton(text="Успокоительные", callback_data="pm_sedatives")],
        [InlineKeyboardButton(text="Не принимаю, но возможно требуется", callback_data="pm_none_need")],
        [InlineKeyboardButton(text="Не принимаю, не требуется", callback_data="pm_none_no_need")],
    ])

def psych_meds_mors_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да", callback_data="pmm_mors_yes")],
        [InlineKeyboardButton(text="Да, но не принимаю", callback_data="pmm_mors_yes_not_take")],
        [InlineKeyboardButton(text="Нет, назначил другой врач", callback_data="pmm_other_doctor")],
        [InlineKeyboardButton(text="Нет, не требуется", callback_data="pmm_no_need")],
    ])

def sleep_issues_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да, часто / постоянно", callback_data="sleep_often")],
        [InlineKeyboardButton(text="Да, но редко", callback_data="sleep_rare")],
        [InlineKeyboardButton(text="Нет, сон хороший", callback_data="sleep_good")],
        [InlineKeyboardButton(text="Нет, но утром утомление", callback_data="sleep_tired")],
    ])

def sleep_meds_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да, постоянно", callback_data="smeds_constantly")],
        [InlineKeyboardButton(text="Иногда", callback_data="smeds_sometimes")],
        [InlineKeyboardButton(text="Очень редко", callback_data="smeds_rare")],
        [InlineKeyboardButton(text="Не принимаю", callback_data="smeds_none")],
    ])

def sleep_meds_mors_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да, тразодон", callback_data="smors_trazodone")],
        [InlineKeyboardButton(text="Да, атаракс", callback_data="smors_atarax")],
        [InlineKeyboardButton(text="Нет, рекомендовали другое", callback_data="smors_other")],
        [InlineKeyboardButton(text="Нет, назначил другой врач", callback_data="smors_otherdoc")],
        [InlineKeyboardButton(text="Не требуется", callback_data="smors_none")],
    ])

def smoking_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да", callback_data="smoke_yes")],
        [InlineKeyboardButton(text="Нет", callback_data="smoke_no")],
    ])

def alcohol_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Ежедневно / почти ежедневно", callback_data="alc_daily")],
        [InlineKeyboardButton(text="2–3 раза в неделю", callback_data="alc_2_3")],
        [InlineKeyboardButton(text="1 раз в неделю", callback_data="alc_1")],
        [InlineKeyboardButton(text="Редко (1 раз в месяц)", callback_data="alc_month")],
        [InlineKeyboardButton(text="Очень редко (2–3 раза в год)", callback_data="alc_rare")],
        [InlineKeyboardButton(text="Не пью", callback_data="alc_none")],
    ])

def walking_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Нет ограничений", callback_data="walk_none")],
        [InlineKeyboardButton(text="Ограничивает только утомляемость", callback_data="walk_fatigue")],
        [InlineKeyboardButton(text="Нарушения, трость не использую", callback_data="walk_no_cane")],
        [InlineKeyboardButton(text="Использую трость на улице", callback_data="walk_cane_out")],
        [InlineKeyboardButton(text="Использую трость всегда", callback_data="walk_cane_all")],
        [InlineKeyboardButton(text="Нужна помощь", callback_data="walk_help")],
        [InlineKeyboardButton(text="Почти не выхожу", callback_data="walk_home")],
    ])

# ==== ЛОГИКА ====

@dp.message(CommandStart())
async def start(message: types.Message):
    user_id = message.from_user.id
    user_states[user_id] = {"step": "consent", "data": {}}

    text = (
        "Уважаемые пациенты МОРС ГКБ им. М. Е. Жадкевича!\n\n"
        "Этот опрос создан для оценки возможных нарушений настроения и уровня тревоги "
        "у пациентов с рассеянным склерозом.\n\n"
        "Просим вас заполнить анкету. Она может быть анонимной, если вы этого хотите.\n\n"
        "Заполняя анкету, вы подтверждаете согласие на сбор, обработку и хранение "
        "предоставленных сведений. Данные будут использованы исключительно для внутренней "
        "работы МОРС.\n\n"
        "В обобщённом виде информация может быть представлена специалистам по РС. "
        "Личные данные разглашаться не будут.\n\n"
        "Заполнение анкеты займёт 3–5 минут.\n\n"
        "Вы согласны принять участие?"
    )

    await message.answer(text, reply_markup=consent_keyboard())


@dp.callback_query()
async def callbacks(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    username = callback.from_user.username

    if user_id not in user_states:
        await callback.answer("Напишите /start")
        return

    state = user_states[user_id]
    data = state["data"]
    step = state["step"]
    cd = callback.data

    # --- СОГЛАСИЕ ---
    if step == "consent":
        if cd == "consent_no":
            data["consent"] = "no"
            save_to_sheet(user_id, username, data)
            del user_states[user_id]
            await callback.message.edit_text("Спасибо! Анкета не будет заполнена.")
            return
        elif cd == "consent_yes":
            data["consent"] = "yes"
            state["step"] = "age"
            await callback.message.edit_text(
                "Спасибо за согласие!\n\nВведите, пожалуйста, ваш возраст **цифрой**."
            )
            return

    # --- ДЛИТЕЛЬНОСТЬ РС ---
    if step == "duration_rs" and cd.startswith("duration_"):
        mapping = {
            "duration_<1": "Менее года",
            "duration_1-2": "1–2 года",
            "duration_2-5": "2–5 лет",
            "duration_5-10": "5–10 лет",
            "duration_>10": "Более 10 лет",
            "duration_>15": "Более 15 лет",
        }
        data["duration_rs"] = mapping[cd]
        state["step"] = "pitr_therapy"
        await callback.message.edit_text(
            "Принимаете ли вы ПИТРС-терапию?",
            reply_markup=pitr_keyboard()
        )
        return

    # --- ПИТРС ---
    if step == "pitr_therapy" and cd.startswith("pitr_"):
        mapping = {
            "pitr_tablets": "Да, таблетки",
            "pitr_injections": "Да, инъекции",
            "pitr_infusions": "Да, инфузии",
            "pitr_kinezia": "Принимаю Кинезиа",
            "pitr_none": "Не принимаю ПИТРС/Кинезиа",
        }
        data["pitr_therapy"] = mapping[cd]
        state["step"] = "doctor_mood"
        await callback.message.edit_text(
            "Говорил ли вам доктор, что подозревает депрессию или тревогу?",
            reply_markup=doctor_mood_keyboard()
        )
        return

    # --- ДОКТОР ПРО НАСТРОЕНИЕ ---
    if step == "doctor_mood" and cd.startswith("docmood_"):
        data["doctor_suspects_mood"] = "Да" if cd == "docmood_yes" else "Нет"
        state["step"] = "mood_anxiety"
        await callback.message.edit_text(
            "Испытываете ли вы нарушения настроения и тревогу?",
            reply_markup=mood_anxiety_keyboard()
        )
        return

    # --- НАСТРОЕНИЕ ---
    if step == "mood_anxiety" and cd.startswith("mood_"):
        mapping = {
            "mood_very_good": "Нет, всегда хорошее настроение",
            "mood_good_with_anxiety": "Обычно хорошее, но тревоги больше чем хотелось бы",
            "mood_often_bad": "Часто плохое настроение",
            "mood_usually_bad": "Обычно плохое настроение",
            "mood_constant_anxiety": "Постоянная тревога, ежедневно",
        }
        data["mood_anxiety"] = mapping[cd]
        state["step"] = "psych_meds"
        await callback.message.edit_text(
            "Какие препараты вы принимаете для настроения/тревоги?",
            reply_markup=psych_meds_keyboard()
        )
        return

    # --- ПРЕПАРАТЫ ДЛЯ НАСТРОЕНИЯ ---
    if step == "psych_meds" and cd.startswith("pm_"):
        mapping = {
            "pm_adt": "Антидепрессанты",
            "pm_anxiolytics": "Противотревожные средства",
            "pm_sedatives": "Успокоительные",
            "pm_none_need": "Не принимаю, но возможно требуется",
            "pm_none_no_need": "Не принимаю, не требуется",
        }
        data["psych_meds"] = mapping[cd]
        state["step"] = "psych_meds_mors"
        await callback.message.edit_text(
            "Эти препараты вам назначили в МОРС?",
            reply_markup=psych_meds_mors_keyboard()
        )
        return

    # --- КТО НАЗНАЧИЛ ПРЕПАРАТЫ ---
    if step == "psych_meds_mors" and cd.startswith("pmm_"):
        mapping = {
            "pmm_mors_yes": "Да",
            "pmm_mors_yes_not_take": "Да, но не принимаю",
            "pmm_other_doctor": "Нет, назначил другой врач",
            "pmm_no_need": "Не требуется",
        }
        data["psych_meds_mors"] = mapping[cd]
        state["step"] = "sleep_issues"
        await callback.message.edit_text(
            "Испытываете ли вы нарушения сна?",
            reply_markup=sleep_issues_keyboard()
        )
        return

    # --- НАРУШЕНИЯ СНА ---
    if step == "sleep_issues" and cd.startswith("sleep_"):
        mapping = {
            "sleep_often": "Да, часто / постоянно",
            "sleep_rare": "Да, но редко",
            "sleep_good": "Нет, сон хороший",
            "sleep_tired": "Нет, но утром утомление/разбитость",
        }
        data["sleep_issues"] = mapping[cd]
        state["step"] = "sleep_meds"
        await callback.message.edit_text(
            "Принимаете ли вы снотворные препараты?",
            reply_markup=sleep_meds_keyboard()
        )
        return

    # --- ПРИЁМ СНОТВОРНЫХ ---
    if step == "sleep_meds" and cd.startswith("smeds_"):
        mapping = {
            "smeds_constantly": "Да, постоянно",
            "smeds_sometimes": "Иногда",
            "smeds_rare": "Очень редко",
            "smeds_none": "Не принимаю",
        }
        data["sleep_meds"] = mapping[cd]
        state["step"] = "sleep_meds_mors"
        await callback.message.edit_text(
            "Назначали ли вам снотворные в МОРС?",
            reply_markup=sleep_meds_mors_keyboard()
        )
        return

    # --- КТО НАЗНАЧИЛ СНОТВОРНЫЕ ---
    if step == "sleep_meds_mors" and cd.startswith("smors_"):
        mapping = {
            "smors_trazodone": "Да, тразодон",
            "smors_atarax": "Да, атаракс",
            "smors_other": "Нет, рекомендовали другие",
            "smors_otherdoc": "Нет, назначил другой врач",
            "smors_none": "Не требуется",
        }
        data["sleep_meds_mors"] = mapping[cd]
        state["step"] = "smoking"
        await callback.message.edit_text(
            "Вы курите?",
            reply_markup=smoking_keyboard()
        )
        return

    # --- КУРЕНИЕ ---
    if step == "smoking" and cd.startswith("smoke_"):
        data["smoking"] = "Да" if cd == "smoke_yes" else "Нет"
        state["step"] = "alcohol"
        await callback.message.edit_text(
            "Как часто вы употребляете алкоголь?",
            reply_markup=alcohol_keyboard()
        )
        return

    # --- АЛКОГОЛЬ ---
    if step == "alcohol" and cd.startswith("alc_"):
        mapping = {
            "alc_daily": "Ежедневно / почти ежедневно",
            "alc_2_3": "2–3 раза в неделю",
            "alc_1": "1 раз в неделю",
            "alc_month": "Редко (≈1 раз в месяц)",
            "alc_rare": "Очень редко (2–3 раза в год)",
            "alc_none": "Не пью",
        }
        data["alcohol"] = mapping[cd]
        state["step"] = "walking"
        await callback.message.edit_text(
            "Испытываете ли вы ограничения при ходьбе?",
            reply_markup=walking_keyboard()
        )
        return

    # --- ХОДЬБА ---
    if step == "walking" and cd.startswith("walk_"):
        mapping = {
            "walk_none": "Нет ограничений",
            "walk_fatigue": "Ограничивает только утомляемость",
            "walk_no_cane": "Нарушения без трости",
            "walk_cane_out": "Трость только на улице",
            "walk_cane_all": "Трость всегда",
            "walk_help": "Нужна помощь другого человека",
            "walk_home": "Почти не выхожу",
        }
        data["walking_limitations"] = mapping[cd]
        state["step"] = "comment"
        await callback.message.edit_text(
            "Если хотите, оставьте комментарий или жалобы.\n"
            "Если нет — напишите «-»."
        )
        return


@dp.message()
async def main_messages(message: types.Message):
    user_id = message.from_user.id
    text = (message.text or "").strip()
    username = message.from_user.username

    if user_id not in user_states:
        await message.answer("Напишите /start для начала.")
        return

    state = user_states[user_id]
    data = state["data"]
    step = state["step"]

    # --- AGE ---
    if step == "age":
        if not text.isdigit():
            await message.answer("Введите, пожалуйста, возраст **цифрой**.")
            return

        age = int(text)
        if not (10 <= age <= 120):
            await message.answer("Возраст должен быть от 10 до 120.")
            return

        data["age"] = str(age)
        state["step"] = "duration_rs"
        await message.answer(
            "Сколько лет вы болеете РС?",
            reply_markup=duration_rs_keyboard()
        )
        return

    # --- COMMENT ---
    if step == "comment":
        data["comment"] = text

        save_to_sheet(user_id, username, data)

        await message.answer(
            "Спасибо! Ваши ответы сохранены 💚\n"
            "Анкета заполнена."
        )

        del user_states[user_id]
        return

    await message.answer("Ожидается выбор кнопки.")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
