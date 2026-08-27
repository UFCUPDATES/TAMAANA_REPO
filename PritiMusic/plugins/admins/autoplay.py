from pyrogram import filters
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from PritiMusic import app
from PritiMusic.utils.database import autoplay_off, autoplay_on, is_autoplay
from PritiMusic.utils.decorators import ActualAdminCB, AdminRightsCheck
from config import BANNED_USERS

AUTOPLAY_TEXT = (
    "<b>🔄 Autoplay Control</b>\n\n"
    "When autoplay is enabled, the bot will automatically play a recommended "
    "song when the queue is empty, instead of leaving the voice chat."
)


def autoplay_markup(state: bool) -> InlineKeyboardMarkup:
    text = "Autoplay: ON ✅" if state else "Autoplay: OFF ❌"
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(text=text, callback_data="autoplay_toggle")]]
    )


@app.on_message(filters.command(["autoplay"]) & filters.group & ~BANNED_USERS)
@AdminRightsCheck
async def autoplay_cmd(client, message: Message, _, chat_id):
    state = await is_autoplay(chat_id)
    await message.reply_text(AUTOPLAY_TEXT, reply_markup=autoplay_markup(state))


@app.on_callback_query(filters.regex(r"^autoplay_toggle$") & ~BANNED_USERS)
@ActualAdminCB
async def autoplay_toggle_cb(client, callback_query: CallbackQuery, _):
    chat_id = callback_query.message.chat.id
    state = await is_autoplay(chat_id)
    new_state = not state

    if new_state:
        await autoplay_on(chat_id)
    else:
        await autoplay_off(chat_id)

    try:
        await callback_query.message.edit_reply_markup(autoplay_markup(new_state))
    except Exception:
        pass

    await callback_query.answer(
        f"Autoplay has been {'enabled' if new_state else 'disabled'}.",
        show_alert=False,
    )
