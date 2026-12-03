"""Inline keyboard builders using the blue-and-white cookie demo identity."""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def home(lang="uz", admin=False):
    labels={"uz":["🍪 Mahsulotlar","🛒 Savatcha","⭐ Maxsus takliflar","🎁 Aksiyalar","📦 Buyurtmalarim","🧠 OREO Quiz","ℹ️ Biz haqimizda","📞 Aloqa"],"ru":["🍪 Продукты","🛒 Корзина","⭐ Спецпредложения","🎁 Акции","📦 Мои заказы","🧠 OREO Quiz","ℹ️ О проекте","📞 Контакты"]}[lang]
    data=["catalog","cart","offers","promos","history","quiz","about","help"]
    b=InlineKeyboardBuilder()
    for text,cb in zip(labels,data): b.button(text=text,callback_data=cb)
    if admin: b.button(text="⚙️ Admin",callback_data="admin")
    b.adjust(2,2,2,2,1)
    return b.as_markup()

def product_card(product, lang, favorite=False):
    b=InlineKeyboardBuilder()
    b.button(text="➕ Savatga" if lang=="uz" else "➕ В корзину",callback_data=f"add:{product.id}")
    b.button(text=("⭐ Saqlangan" if favorite else "☆ Sevimli") if lang=="uz" else ("⭐ В избранном" if favorite else "☆ В избранное"),callback_data=f"fav:{product.id}")
    b.button(text="◀️ Mahsulotlar" if lang=="uz" else "◀️ Продукты",callback_data="catalog")
    b.adjust(2,1); return b.as_markup()

def cart_keyboard(items, lang):
    b=InlineKeyboardBuilder()
    for item in items:
        b.button(text=f"➖ {item.product_id}",callback_data=f"qty:{item.product_id}:-1")
        b.button(text=f"{item.quantity}  ➕",callback_data=f"qty:{item.product_id}:1")
        b.button(text="🗑",callback_data=f"remove:{item.product_id}")
    if items: b.button(text="💳 Demo to‘lov" if lang=="uz" else "💳 Демо-оплата",callback_data="checkout")
    b.button(text="🍪 Mahsulotlar" if lang=="uz" else "🍪 Продукты",callback_data="catalog")
    b.button(text="🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная",callback_data="home")
    b.adjust(*([3]*len(items)),1,2); return b.as_markup()

def back(target="home", label="◀️ Orqaga"):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=label,callback_data=target)]])
