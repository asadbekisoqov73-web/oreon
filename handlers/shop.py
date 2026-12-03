"""Customer catalog, cart, simulated checkout, orders, quiz and bilingual menu."""
import json
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select, func, delete
from database.db import Session
from database.models import User, Product, CartItem, Favorite, Order
from catalog import PRODUCT_IDS
from keyboards import home, product_card, cart_keyboard, back
from utils.assets import OUT
router=Router()
DISCLAIMER_UZ="Mustaqil demo loyiha. OREO brendi egasi yoki ishlab chiqaruvchisi bilan rasmiy aloqasi yo‘q. Narxlar va takliflar namuna uchun."
DISCLAIMER_RU="Независимый демонстрационный проект. Не является официальным магазином и не связан с владельцем бренда OREO. Цены и предложения — примеры."
TEXT={
"uz":{"welcome":"🍪 <b>Welcome to OREO World!</b>\n\nDunyodagi sevimli OREO ta’mlarini kashf eting!\n\n✨ Kakao pechenyesi, mayin krem va shirin lahzalar.\n\n<i>Mustaqil demo do‘kon · rasmiy brend do‘koni emas</i>","catalog":"🍪 <b>Cookie kolleksiyasi</b>\nMahsulotni tanlab, tafsilotlari va demo narxini ko‘ring.","cart":"🛒 <b>Savatchangiz</b>","empty":"Savatcha hozircha bo‘sh. Mahsulotlar bo‘limidan ta’m tanlang!","about":"🍪 <b>OREO Cookie & Creme Demo</b>\n\nBu mustaqil, namoyish uchun yaratilgan do‘kon loyihasi. Brend egasi yoki ishlab chiqaruvchisi bilan rasmiy aloqasi yo‘q. Tasvirlar original demo illustratsiyalaridir.\n\n"+DISCLAIMER_UZ,"help":"📞 Demo yordam: @oreon_demo_bot\n\nBu demo buyurtmalar haqiqiy xarid yoki to‘lov emas. Savol va fikrlaringizni bot egasiga yuboring.","ordered":"✅ <b>Demo buyurtma yaratildi!</b>\nBuyurtma #{id}\nJami: <b>{total:,} UZS</b>\n\nTo‘lov simulyatsiya qilindi — pul yechilmadi.","history":"📦 <b>Buyurtmalarim</b>","added":"Savatchaga qo‘shildi 🍪","fav_add":"Sevimlilarga qo‘shildi ⭐","fav_remove":"Sevimlilardan olib tashlandi","promo":"🎁 <b>Demo aksiyalar</b>\n\n💙 Classic Pair — Original juftligiga 10% demo chegirma.\n✨ Creme Moment — Double Creme bilan ikki karra zavq.\n🌟 Golden Days — Golden kolleksiyasini kashf eting.\n🍪 Mini Joy — Mini formatni sinab ko‘ring.\n🎉 Birthday Edition — bayramona demo ta’m.\n🎁 Weekend Box — 3 xil ta’mli aralash to‘plam.\n\nTakliflar illustrativ, checkout narxi katalogdagi narx bo‘yicha.","offers":"⭐ <b>Bugungi demo tanlov</b>\n\nClassic Original + Golden — ikki sevimli ta’mni birga kashf eting.\n\n🪙 Bonus: demo buyurtma uchun 100 Cookie Points (namuna).\n🎁 Sovg‘a: Quiz’ni yakunланг ва ta’mingizni bilib oling!","quiz":"🧠 <b>OREO ta’m testi</b>\nQaysi lahza sizga mos? Javobni tanlang:","quiz_result":"✨ Sizning demo ta’bingiz: <b>{flavor}</b>! Katalogdan sinab ko‘ring.","stock":"Hozircha mavjud emas.","language":"Tilni tanlang / Выберите язык:"},
"ru":{"welcome":"🍪 <b>Welcome to OREO World!</b>\n\nОткройте для себя любимые вкусы OREO!\n\n✨ Какао-печенье, нежный крем и сладкие моменты.\n\n<i>Независимый демо-магазин · не официальный магазин бренда</i>","catalog":"🍪 <b>Коллекция печенья</b>\nВыберите продукт, чтобы увидеть описание и демо-цену.","cart":"🛒 <b>Ваша корзина</b>","empty":"Корзина пока пуста. Выберите вкус в каталоге!","about":"🍪 <b>OREO Cookie & Creme Demo</b>\n\nЭто независимый демонстрационный проект. Он не связан с владельцем или производителем бренда. Изображения — оригинальные иллюстрации для демо.\n\n"+DISCLAIMER_RU,"help":"📞 Помощь по демо: @oreon_demo_bot\n\nДемо-заказ не является реальной покупкой, оплата не списывается. Вопросы можно отправить владельцу бота.","ordered":"✅ <b>Демо-заказ создан!</b>\nЗаказ #{id}\nИтого: <b>{total:,} UZS</b>\n\nОплата смоделирована — деньги не списаны.","history":"📦 <b>Мои заказы</b>","added":"Добавлено в корзину 🍪","fav_add":"Добавлено в избранное ⭐","fav_remove":"Удалено из избранного","promo":"🎁 <b>Демо-акции</b>\n\n💙 Classic Pair — демо-скидка 10% на Original.\n✨ Creme Moment — больше удовольствия с Double Creme.\n🌟 Golden Days — откройте коллекцию Golden.\n🍪 Mini Joy — попробуйте формат Mini.\n🎉 Birthday Edition — праздничный демо-вкус.\n🎁 Weekend Box — набор из 3 разных вкусов.\n\nПредложения демонстрационные; в заказе действует цена каталога.","offers":"⭐ <b>Демо-предложение дня</b>\n\nClassic Original + Golden — откройте два любимых вкуса вместе.\n\n🪙 Бонус: 100 Cookie Points за демо-заказ (пример).\n🎁 Подарок: пройдите Quiz и узнайте свой вкус!","quiz":"🧠 <b>Тест вкуса OREO</b>\nКакой момент вам ближе? Выберите ответ:","quiz_result":"✨ Ваш демо-вкус: <b>{flavor}</b>! Найдите его в каталоге.","stock":"Сейчас нет в наличии.","language":"Выберите язык / Tilni tanlang:"}}

def is_admin(uid):
    return uid in __import__("config").settings.ADMIN_IDS
async def touch_user(tg):
    async with Session() as s:
        u=await s.get(User,tg.id)
        if u is None: s.add(User(id=tg.id,username=tg.username or "")); await s.commit()
        elif u.username != (tg.username or ""): u.username=tg.username or ""; await s.commit()
async def get_lang(uid):
    async with Session() as s:
        u=await s.get(User,uid)
        return u.language if u and u.language in TEXT else "uz"
async def show_home(target, tg, edit=False):
    await touch_user(tg); lang=await get_lang(tg.id)
    caption=TEXT[lang]["welcome"]+"\n\n<i>"+(DISCLAIMER_UZ if lang=="uz" else DISCLAIMER_RU)+"</i>"
    photo=FSInputFile(OUT/"welcome.jpg")
    if edit and isinstance(target,CallbackQuery):
        try: await target.message.delete()
        except Exception: pass
        await target.message.answer_photo(photo,caption=caption,reply_markup=home(lang,is_admin(tg.id)))
    else: await target.answer_photo(photo,caption=caption,reply_markup=home(lang,is_admin(tg.id)))

@router.message(CommandStart())
async def start(m:Message): await show_home(m,m.from_user)
@router.message(Command("home"))
async def cmd_home(m:Message): await show_home(m,m.from_user)
@router.callback_query(F.data=="home")
async def home_cb(c:CallbackQuery): await c.answer(); await show_home(c,c.from_user,True)

@router.callback_query(F.data=="catalog")
async def catalog(c:CallbackQuery):
    await c.answer(); await touch_user(c.from_user); lang=await get_lang(c.from_user.id)
    async with Session() as s: products=(await s.scalars(select(Product).where(Product.id.in_(PRODUCT_IDS)).order_by(Product.id))).all()
    kb=InlineKeyboardBuilder()
    for p in products: kb.button(text=f"🍪 {p.name_uz if lang=='uz' else p.name_ru} · {p.price:,} UZS",callback_data=f"product:{p.id}")
    kb.button(text="🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная",callback_data="home"); kb.adjust(1)
    await c.message.answer(TEXT[lang]["catalog"],reply_markup=kb.as_markup())
@router.callback_query(F.data.startswith("product:"))
async def product(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    if pid not in PRODUCT_IDS: return await c.answer("Not found",show_alert=True)
    async with Session() as s:
        p=await s.get(Product,pid); lang=await get_lang(c.from_user.id); fav=bool(await s.scalar(select(Favorite.id).where(Favorite.user_id==c.from_user.id,Favorite.product_id==pid)))
    if not p: return await c.answer("Not found",show_alert=True)
    name=p.name_uz if lang=="uz" else p.name_ru; desc=p.description_uz if lang=="uz" else p.description_ru
    availability=("Mavjud" if lang=="uz" else "В наличии") if p.stock else ("Tugagan" if lang=="uz" else "Нет в наличии")
    caption=f"<b>🍪 {name}</b>\n\n{desc}\n\n⚖️ {p.weight} · 💳 {p.price:,} UZS\n📦 {availability} ({p.stock})\n\n<i>Demo mahsulot. Rasm original illustratsiya.</i>"
    await c.answer(); await c.message.answer_photo(FSInputFile(OUT/f"{p.image}.jpg"),caption=caption,reply_markup=product_card(p,lang,fav))
@router.callback_query(F.data.startswith("add:"))
async def add(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    async with Session() as s:
        p=await s.get(Product,pid)
        if pid not in PRODUCT_IDS or not p or p.stock<1: return await c.answer(TEXT[await get_lang(c.from_user.id)]["stock"],show_alert=True)
        item=await s.scalar(select(CartItem).where(CartItem.user_id==c.from_user.id,CartItem.product_id==pid))
        if item: item.quantity=min(item.quantity+1,p.stock)
        else: s.add(CartItem(user_id=c.from_user.id,product_id=pid,quantity=1))
        await s.commit()
    lang=await get_lang(c.from_user.id); await c.answer(TEXT[lang]["added"],show_alert=True)

async def render_cart(target,uid,edit=False):
    lang=await get_lang(uid)
    async with Session() as s:
        items=(await s.scalars(select(CartItem).where(CartItem.user_id==uid,CartItem.product_id.in_(PRODUCT_IDS)))).all()
        for it in items: it.product=await s.get(Product,it.product_id)
        items=[x for x in items if x.product]
    if not items: text=TEXT[lang]["empty"]; kb=back("catalog","🍪 Mahsulotlar" if lang=="uz" else "🍪 Продукты")
    else:
        total=sum(i.product.price*i.quantity for i in items)
        lines=[f"• {i.product.name_uz if lang=='uz' else i.product.name_ru} × {i.quantity} — {i.product.price*i.quantity:,} UZS" for i in items]
        text=TEXT[lang]["cart"]+"\n\n"+"\n".join(lines)+f"\n\n<b>Jami: {total:,} UZS</b>"; kb=cart_keyboard(items,lang)
    if edit:
        try: await target.message.edit_text(text,reply_markup=kb)
        except Exception: await target.message.answer(text,reply_markup=kb)
    else: await target.answer(text,reply_markup=kb)
@router.callback_query(F.data=="cart")
async def cart(c:CallbackQuery): await c.answer(); await render_cart(c,c.from_user.id)
@router.callback_query(F.data.startswith("qty:"))
async def qty(c:CallbackQuery):
    _,pid,delta=c.data.split(":")
    async with Session() as s:
        it=await s.scalar(select(CartItem).where(CartItem.user_id==c.from_user.id,CartItem.product_id==pid)); p=await s.get(Product,pid)
        if it:
            it.quantity+=int(delta)
            if it.quantity<1: await s.delete(it)
            elif p: it.quantity=min(it.quantity,p.stock)
            await s.commit()
    await c.answer(); await render_cart(c,c.from_user.id,True)
@router.callback_query(F.data.startswith("remove:"))
async def remove(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    async with Session() as s:
        it=await s.scalar(select(CartItem).where(CartItem.user_id==c.from_user.id,CartItem.product_id==pid))
        if it: await s.delete(it); await s.commit()
    await c.answer("Olib tashlandi" if await get_lang(c.from_user.id)=="uz" else "Удалено"); await render_cart(c,c.from_user.id,True)
@router.callback_query(F.data=="checkout")
async def checkout(c:CallbackQuery):
    lang=await get_lang(c.from_user.id)
    async with Session() as s:
        items=(await s.scalars(select(CartItem).where(CartItem.user_id==c.from_user.id,CartItem.product_id.in_(PRODUCT_IDS)))).all(); lines=[]; total=0
        for i in items:
            p=await s.get(Product,i.product_id)
            if p and p.stock>=i.quantity: lines.append({"name":p.name_uz,"quantity":i.quantity,"price":p.price}); total+=p.price*i.quantity; p.stock-=i.quantity
            elif p: return await c.answer(f"{p.name_uz}: stock changed",show_alert=True)
        if not lines: return await c.answer(TEXT[lang]["empty"],show_alert=True)
        order=Order(user_id=c.from_user.id,items=json.dumps(lines,ensure_ascii=False),total=total,status="demo_paid",created_at=datetime.utcnow()); s.add(order); await s.flush(); oid=order.id
        await s.execute(delete(CartItem).where(CartItem.user_id==c.from_user.id)); await s.commit()
    await c.answer("Demo payment complete" if lang=="en" else "Demo to‘lov simulyatsiya qilindi")
    await c.message.answer(TEXT[lang]["ordered"].format(id=oid,total=total),reply_markup=back("home","🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная"))
@router.callback_query(F.data.startswith("fav:"))
async def favorite(c:CallbackQuery):
    pid=c.data.split(":",1)[1]; lang=await get_lang(c.from_user.id)
    async with Session() as s:
        f=await s.scalar(select(Favorite).where(Favorite.user_id==c.from_user.id,Favorite.product_id==pid))
        if f: await s.delete(f); msg=TEXT[lang]["fav_remove"]
        else: s.add(Favorite(user_id=c.from_user.id,product_id=pid)); msg=TEXT[lang]["fav_add"]
        await s.commit()
    await c.answer(msg,show_alert=True)

@router.callback_query(F.data.in_({"promos","offers"}))
async def promos(c:CallbackQuery):
    lang=await get_lang(c.from_user.id); key="promo" if c.data=="promos" else "offers"; art="promo1.jpg" if key=="promo" else "promo5.jpg"
    await c.answer(); await c.message.answer_photo(FSInputFile(OUT/art),caption=TEXT[lang][key],reply_markup=back("home","🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная"))
@router.callback_query(F.data=="quiz")
async def quiz(c:CallbackQuery):
    lang=await get_lang(c.from_user.id); kb=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌙 Klassik / Классика",callback_data="quiz:original")],
        [InlineKeyboardButton(text="✨ Yengil / Лёгкий",callback_data="quiz:thins")],
        [InlineKeyboardButton(text="🎉 Bayram / Праздник",callback_data="quiz:cakesters")]])
    await c.answer(); await c.message.answer(TEXT[lang]["quiz"],reply_markup=kb)
@router.callback_query(F.data.startswith("quiz:"))
async def quiz_result(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    async with Session() as s: p=await s.get(Product,pid)
    if not p: return await c.answer("Not found",show_alert=True)
    lang=await get_lang(c.from_user.id); flavor=p.name_uz if lang=="uz" else p.name_ru
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🍪 Katalog" if lang=="uz" else "🍪 Каталог",callback_data=f"product:{pid}")],[InlineKeyboardButton(text="🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная",callback_data="home")]])
    await c.answer(); await c.message.answer(TEXT[lang]["quiz_result"].format(flavor=flavor),reply_markup=kb)
@router.callback_query(F.data=="about")
async def about(c:CallbackQuery):
    lang=await get_lang(c.from_user.id); await c.answer(); await c.message.answer_photo(FSInputFile(OUT/"about.jpg"),caption=TEXT[lang]["about"],reply_markup=back("home"))
@router.callback_query(F.data=="help")
async def help_cb(c:CallbackQuery):
    lang=await get_lang(c.from_user.id); await c.answer(); await c.message.answer(TEXT[lang]["help"],reply_markup=back("home"))
@router.callback_query(F.data=="history")
async def history(c:CallbackQuery):
    lang=await get_lang(c.from_user.id)
    async with Session() as s: orders=(await s.scalars(select(Order).where(Order.user_id==c.from_user.id).order_by(Order.id.desc()).limit(10))).all()
    text=TEXT[lang]["history"]+"\n\n"+("\n".join(f"#{o.id} · {o.total:,} UZS · {o.status} · {o.created_at:%d.%m.%Y}" for o in orders) if orders else ("Hozircha buyurtmalar yo‘q." if lang=="uz" else "Заказов пока нет."))
    await c.answer(); await c.message.answer(text,reply_markup=back("home"))
@router.callback_query(F.data=="profile")
async def profile(c:CallbackQuery):
    lang=await get_lang(c.from_user.id)
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🌐 Til / Язык",callback_data="language")],[InlineKeyboardButton(text="🏠 Home",callback_data="home")]])
    await c.answer(); await c.message.answer("👤 OREO Demo · "+("profil" if lang=="uz" else "профиль"),reply_markup=kb)
@router.callback_query(F.data=="language")
async def language(c:CallbackQuery):
    await c.answer(); await c.message.answer("Tilni tanlang / Выберите язык:",reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🇺🇿 O‘zbekcha",callback_data="setlang:uz"),InlineKeyboardButton(text="🇷🇺 Русский",callback_data="setlang:ru")]]))
@router.callback_query(F.data.startswith("setlang:"))
async def set_language(c:CallbackQuery):
    lang=c.data.split(":",1)[1]
    if lang not in TEXT: return await c.answer("Unknown language",show_alert=True)
    async with Session() as s:
        u=await s.get(User,c.from_user.id)
        if not u: u=User(id=c.from_user.id); s.add(u)
        u.language=lang; await s.commit()
    await c.answer("Til saqlandi" if lang=="uz" else "Язык сохранён",show_alert=True); await show_home(c,c.from_user,True)
