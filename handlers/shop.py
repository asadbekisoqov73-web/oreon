"""Customer shopping, catalog, profile, localization and support flows."""
import json
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, FSInputFile
from sqlalchemy import select, func, delete
from database.db import Session
from database.models import User, Product, CartItem, Favorite, Order
from keyboards import home, product_card, cart_keyboard, back
from utils.assets import OUT
router=Router()

TEXT={
"uz":{"welcome":"<b>Welcome to OREON®</b>\n\nDiscover extraordinary cookie experiences.\n\n<i>Timeless Taste. Modern Twist.</i>\n\n✨ Premium ta’m, nafis lahzalar va o‘zingizga xos zavq.","catalog":"<b>OREON kolleksiyasi</b>\nHar bir lahza uchun o‘ziga xos ta’m:","cart":"🧺 <b>Savatingiz</b>","empty":"Savatingiz hozircha bo‘sh. Keling, sevimli ta’mlaringizni topamiz!","profile":"👤 <b>Sizning OREON profilingiz</b>","about":"OREON — klassik ta’mga zamonaviy qarash. Biz kundalik lahzalarni unutilmas qilish uchun yaratilgan premium pechenyelarni taqdim etamiz.\n\n<i>TIMELESS TASTE. MODERN TWIST.</i>","help":"Yordam kerakmi? Savolingizni @oreon_demo_bot ga yuboring yoki /start ni bosing. Demo buyurtmalar haqiqiy to‘lov olmaydi.","ordered":"✅ <b>Buyurtma qabul qilindi!</b> Demo buyurtmangiz #{id}. Jami: <b>{total:,} UZS</b>\nAdmin siz bilan bog‘lanadi.","history":"📦 <b>Buyurtmalar tarixi</b>","promos":"🎁 <b>OREON maxsus takliflari</b>\n\n🌙 Midnight Drop — 2 ta Original xarid qiling, 3-chisi demo sovg‘a!\n💙 Double the Creme — krem ixlosmandlari uchun 15% chegirma.\n🍓 Berry Season — Strawberry + Vanilla maxsus to‘plami.\n🎀 The OREON Edit — 4 ta klassik ta’m, bitta quti.\n✨ Gift the Moment — sovg‘a qutisiga 10% chegirma.\n⏳ Weekend Ritual — Mini kolleksiyaga 20% chegirma.\n\n<i>Takliflar demo uchun. Savatdagi narxlar katalogdagi kabi qoladi.</i>","added":"Mahsulot savatga qo‘shildi 💙","lang":"Tilni tanlang:","promo_on":"Promo xabarlari yoqildi.","promo_off":"Promo xabarlari o‘chirildi."},
"ru":{"welcome":"<b>Welcome to OREON®</b>\n\nDiscover extraordinary cookie experiences.\n\n<i>Timeless Taste. Modern Twist.</i>\n\n✨ Премиальный вкус и красивые повседневные моменты.","catalog":"<b>Коллекция OREON</b>\nВыберите вкус для своего момента:","cart":"🧺 <b>Ваша корзина</b>","empty":"Корзина пока пуста. Самое время найти любимый вкус!","profile":"👤 <b>Ваш профиль OREON</b>","about":"OREON — классический вкус с современным взглядом. Премиальное печенье, созданное для ярких повседневных моментов.\n\n<i>TIMELESS TASTE. MODERN TWIST.</i>","help":"Нужна помощь? Напишите @oreon_demo_bot или нажмите /start. Заказы демонстрационные, оплата не взимается.","ordered":"✅ <b>Заказ принят!</b> Демо-заказ #{id}. Итого: <b>{total:,} UZS</b>\nАдминистратор свяжется с вами.","history":"📦 <b>История заказов</b>","promos":"🎁 <b>Специальные предложения OREON</b>\n\n🌙 Midnight Drop — 3-я пачка Original в подарок (демо)!\n💙 Double the Creme — скидка 15% для любителей крема.\n🍓 Berry Season — набор Strawberry + Vanilla.\n🎀 The OREON Edit ��� 4 классических вкуса в одной коробке.\n✨ Gift the Moment — скидка 10% на подарочный набор.\n⏳ Weekend Ritual — скидка 20% на Mini коллекцию.\n\n<i>Предложения демонстрационные; в корзине стандартные цены каталога.</i>","added":"Добавлено в корзину 💙","lang":"Выберите язык:","promo_on":"Промо-уведомления включены.","promo_off":"Промо-уведомления отключены."}}

def is_admin(uid):
    from config import settings
    return uid in settings.ADMIN_IDS
async def touch_user(tg):
    async with Session() as s:
        u=await s.get(User,tg.id)
        if not u: s.add(User(id=tg.id,username=tg.username or "")); await s.commit()
        elif u.username != (tg.username or ""): u.username=tg.username or ""; await s.commit()
async def show_home(target, tg, edit=False):
    await touch_user(tg)
    async with Session() as s: u=await s.get(User,tg.id); lang=u.language
    text=TEXT[lang]["welcome"]
    photo=FSInputFile(OUT/"welcome.jpg")
    if edit and isinstance(target,CallbackQuery):
        try: await target.message.delete()
        except Exception: pass
        await target.message.answer_photo(photo,caption=text,reply_markup=home(lang,is_admin(tg.id)))
    else: await target.answer_photo(photo,caption=text,reply_markup=home(lang,is_admin(tg.id)))

@router.message(CommandStart())
async def start(m:Message): await show_home(m,m.from_user)
@router.message(Command("home"))
async def cmd_home(m:Message): await show_home(m,m.from_user)
@router.callback_query(F.data=="home")
async def home_cb(c:CallbackQuery): await c.answer(); await show_home(c,c.from_user,True)

@router.callback_query(F.data=="catalog")
async def catalog(c:CallbackQuery):
    await c.answer(); await touch_user(c.from_user)
    async with Session() as s:
        u=await s.get(User,c.from_user.id); products=(await s.scalars(select(Product).order_by(Product.category,Product.id))).all(); lang=u.language
    b=[]
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    kb=InlineKeyboardBuilder()
    for p in products: kb.button(text=f"{p.name_uz if lang=='uz' else p.name_ru} · {p.price:,} UZS",callback_data=f"product:{p.id}")
    kb.button(text="🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная",callback_data="home"); kb.adjust(1)
    await c.message.answer(TEXT[lang]["catalog"],reply_markup=kb.as_markup())

@router.callback_query(F.data.startswith("product:"))
async def product(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    async with Session() as s:
        p=await s.get(Product,pid); u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
        fav=bool(await s.scalar(select(Favorite.id).where(Favorite.user_id==c.from_user.id,Favorite.product_id==pid)))
    if not p: await c.answer("Not found",show_alert=True); return
    name=p.name_uz if lang=="uz" else p.name_ru; desc=p.description_uz if lang=="uz" else p.description_ru
    availability=("Mavjud" if lang=="uz" else "В наличии") if p.stock else ("Tugagan" if lang=="uz" else "Нет в наличии")
    caption=f"<b>{name}</b>\n\n{desc}\n\n⚖️ {p.weight}  ·  💳 {p.price:,} UZS\n📦 {availability} ({p.stock})"
    await c.answer(); await c.message.answer_photo(FSInputFile(OUT/f"{p.image}.jpg"),caption=caption,reply_markup=product_card(p,lang,fav))

@router.callback_query(F.data.startswith("add:"))
async def add(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    async with Session() as s:
        p=await s.get(Product,pid); item=await s.scalar(select(CartItem).where(CartItem.user_id==c.from_user.id,CartItem.product_id==pid))
        if not p or p.stock<1: await c.answer("Hozir mavjud emas",show_alert=True); return
        if item: item.quantity=min(item.quantity+1,p.stock)
        else: s.add(CartItem(user_id=c.from_user.id,product_id=pid,quantity=1))
        await s.commit(); u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
    await c.answer(TEXT[lang]["added"],show_alert=True)

async def render_cart(target,uid,edit=False):
    async with Session() as s:
        u=await s.get(User,uid); lang=u.language if u else "uz"
        items=(await s.scalars(select(CartItem).where(CartItem.user_id==uid))).all()
        for it in items: it.product=await s.get(Product,it.product_id)
        items=[x for x in items if x.product]
    if not items: text=TEXT[lang]["empty"]; kb=back("catalog","🛍 Katalog" if lang=="uz" else "🛍 Каталог")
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
        it=await s.scalar(select(CartItem).where(CartItem.user_id==c.from_user.id,CartItem.product_id==pid))
        p=await s.get(Product,pid)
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
    await c.answer("Removed"); await render_cart(c,c.from_user.id,True)

@router.callback_query(F.data=="checkout")
async def checkout(c:CallbackQuery):
    async with Session() as s:
        items=(await s.scalars(select(CartItem).where(CartItem.user_id==c.from_user.id))).all(); lines=[]; total=0
        for i in items:
            p=await s.get(Product,i.product_id)
            if p and p.stock>=i.quantity: lines.append({"name":p.name_uz,"quantity":i.quantity,"price":p.price}); total+=p.price*i.quantity; p.stock-=i.quantity
            elif p: await c.answer(f"{p.name_uz}: stock changed",show_alert=True); return
        if not lines: await c.answer("Savatcha bo‘sh",show_alert=True); return
        order=Order(user_id=c.from_user.id,items=json.dumps(lines,ensure_ascii=False),total=total,status="new",created_at=datetime.utcnow()); s.add(order); await s.flush(); oid=order.id
        await s.execute(delete(CartItem).where(CartItem.user_id==c.from_user.id)); await s.commit(); u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
    await c.answer("Demo order confirmed")
    await c.message.answer(TEXT[lang]["ordered"].format(id=oid,total=total),reply_markup=back("home","🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная"))

@router.callback_query(F.data.startswith("fav:"))
async def favorite(c:CallbackQuery):
    pid=c.data.split(":",1)[1]
    async with Session() as s:
        f=await s.scalar(select(Favorite).where(Favorite.user_id==c.from_user.id,Favorite.product_id==pid))
        if f: await s.delete(f); msg="Sevimlilardan olindi" if (await s.get(User,c.from_user.id)).language=="uz" else "Удалено из избранного"
        else: s.add(Favorite(user_id=c.from_user.id,product_id=pid)); msg="Sevimlilarga qo‘shildi 💙" if (await s.get(User,c.from_user.id)).language=="uz" else "Добавлено в избранное 💙"
        await s.commit()
    await c.answer(msg,show_alert=True)

@router.callback_query(F.data=="promos")
async def promos(c:CallbackQuery):
    async with Session() as s: u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
    await c.answer(); await c.message.answer_photo(FSInputFile(OUT/"promo1.jpg"),caption=TEXT[lang]["promos"],reply_markup=back("home","🏠 Bosh sahifa" if lang=="uz" else "🏠 Главная"))
@router.callback_query(F.data=="about")
async def about(c:CallbackQuery):
    async with Session() as s: u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
    await c.answer(); await c.message.answer_photo(FSInputFile(OUT/"about.jpg"),caption=TEXT[lang]["about"],reply_markup=back("home"))
@router.callback_query(F.data=="help")
async def help_cb(c:CallbackQuery):
    async with Session() as s: u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
    kb=back("home"); await c.answer(); await c.message.answer(TEXT[lang]["help"],reply_markup=kb)
@router.callback_query(F.data=="profile")
async def profile(c:CallbackQuery):
    await touch_user(c.from_user)
    async with Session() as s:
        u=await s.get(User,c.from_user.id); orders=(await s.scalars(select(Order).where(Order.user_id==c.from_user.id).order_by(Order.id.desc()).limit(5))).all(); count=await s.scalar(select(func.count(Order.id)).where(Order.user_id==c.from_user.id))
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    kb=InlineKeyboardBuilder(); kb.button(text="📦 Buyurtmalar" if u.language=="uz" else "📦 Заказы",callback_data="history"); kb.button(text="♡ Sevimlilar" if u.language=="uz" else "♡ Избранное",callback_data="favorites"); kb.button(text="🌐 Til / Язык",callback_data="language"); kb.button(text=("🔕 Promo o‘chirish" if u.promo_enabled else "🔔 Promo yoqish") if u.language=="uz" else ("🔕 Выключить промо" if u.promo_enabled else "🔔 Включить промо"),callback_data="promo_toggle"); kb.button(text="🏠 Home",callback_data="home"); kb.adjust(1)
    await c.answer(); await c.message.answer(f"{TEXT[u.language]['profile']}\n\nTelegram: @{u.username or '—'}\nBuyurtmalar: {count or 0}\nPromo: {'ON' if u.promo_enabled else 'OFF'}",reply_markup=kb.as_markup())
@router.callback_query(F.data=="history")
async def history(c:CallbackQuery):
    async with Session() as s:
        u=await s.get(User,c.from_user.id); orders=(await s.scalars(select(Order).where(Order.user_id==c.from_user.id).order_by(Order.id.desc()).limit(10))).all(); lang=u.language if u else "uz"
    txt=TEXT[lang]["history"]+"\n\n"+("\n".join(f"#{o.id} · {o.total:,} UZS · {o.status} · {o.created_at:%d.%m.%Y}" for o in orders) if orders else "Hozircha buyurtmalar yo‘q.")
    await c.answer(); await c.message.answer(txt,reply_markup=back("profile"))
@router.callback_query(F.data=="favorites")
async def favorites(c:CallbackQuery):
    async with Session() as s:
        fs=(await s.scalars(select(Favorite).where(Favorite.user_id==c.from_user.id))).all(); u=await s.get(User,c.from_user.id); lang=u.language if u else "uz"
        ps=[await s.get(Product,f.product_id) for f in fs]
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    kb=InlineKeyboardBuilder()
    for p in ps:
        if p: kb.button(text=p.name_uz if lang=="uz" else p.name_ru,callback_data=f"product:{p.id}")
    kb.button(text="◀️ Profile",callback_data="profile"); kb.adjust(1)
    await c.answer(); await c.message.answer("♡ Sevimli mahsulotlar" if lang=="uz" else "♡ Избранное",reply_markup=kb.as_markup())
@router.callback_query(F.data=="language")
async def language(c:CallbackQuery):
    from aiogram.types import InlineKeyboardMarkup,InlineKeyboardButton
    await c.answer(); await c.message.answer("Tilni tanlang / Выберите язык:",reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🇺🇿 O‘zbekcha",callback_data="setlang:uz"),InlineKeyboardButton(text="🇷🇺 Русский",callback_data="setlang:ru")]]))
@router.callback_query(F.data.startswith("setlang:"))
async def set_language(c:CallbackQuery):
    lang=c.data.split(":")[1]
    async with Session() as s:
        u=await s.get(User,c.from_user.id)
        if not u: u=User(id=c.from_user.id); s.add(u)
        u.language=lang; await s.commit()
    await c.answer("Til saqlandi" if lang=="uz" else "Язык сохранён",show_alert=True); await show_home(c,c.from_user,True)
@router.callback_query(F.data=="promo_toggle")
async def promo_toggle(c:CallbackQuery):
    async with Session() as s:
        u=await s.get(User,c.from_user.id); u.promo_enabled=not u.promo_enabled; on=u.promo_enabled; lang=u.language; await s.commit()
    await c.answer(TEXT[lang]["promo_on" if on else "promo_off"],show_alert=True)
