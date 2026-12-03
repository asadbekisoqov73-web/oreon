"""Admin dashboard: statistics, products, prices, stock, order status and consent-aware campaigns."""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func
from database.db import Session
from database.models import User, Product, Order
from catalog import PRODUCT_IDS
from config import settings
router=Router()
class AdminFlow(StatesGroup):
    price=State(); stock=State(); broadcast=State(); confirm=State()
def allowed(uid): return uid in settings.ADMIN_IDS
async def panel(target):
    kb=InlineKeyboardMarkup(inline_keyboard=[
      [InlineKeyboardButton(text="📊 Dashboard",callback_data="adm:stats"),InlineKeyboardButton(text="📦 Orders",callback_data="adm:orders")],
      [InlineKeyboardButton(text="🍪 Products / price & stock",callback_data="adm:products")],
      [InlineKeyboardButton(text="👥 Customers",callback_data="adm:customers")],
      [InlineKeyboardButton(text="📣 Compose campaign",callback_data="adm:broadcast")],
      [InlineKeyboardButton(text="🏠 Customer home",callback_data="home")]])
    await target.answer("⚙️ <b>OREO DEMO ADMIN</b>\nIndependent demo controls:",reply_markup=kb)
@router.message(Command("admin"))
async def admin_cmd(m:Message):
    if not allowed(m.from_user.id): return await m.answer("⛔ Admin access only.")
    await panel(m)
@router.callback_query(F.data=="admin")
async def admin_cb(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Admin access only",show_alert=True)
    await c.answer(); await panel(c)
@router.callback_query(F.data=="adm:stats")
async def stats(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    async with Session() as s:
        users=await s.scalar(select(func.count(User.id))); orders=await s.scalar(select(func.count(Order.id))); revenue=await s.scalar(select(func.coalesce(func.sum(Order.total),0))); pending=await s.scalar(select(func.count(Order.id)).where(Order.status=="new"))
    await c.answer(); await c.message.answer(f"📊 <b>DEMO DASHBOARD</b>\n\nCustomers: {users}\nOrders: {orders} · New: {pending}\nIllustrative order total: {revenue:,} UZS",reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]]))
@router.callback_query(F.data=="adm:customers")
async def customers(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    async with Session() as s: users=(await s.scalars(select(User).order_by(User.joined_at.desc()).limit(20))).all()
    text="👥 <b>Recent demo customers</b>\n\n"+("\n".join(f"{u.id} · @{u.username or 'no username'} · {u.language}" for u in users) if users else "No customers yet.")
    await c.answer(); await c.message.answer(text,reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]]))
@router.callback_query(F.data=="adm:products")
async def products(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    async with Session() as s: ps=(await s.scalars(select(Product).where(Product.id.in_(PRODUCT_IDS)).order_by(Product.id))).all()
    rows=[[InlineKeyboardButton(text=f"{p.name_uz} · {p.price:,} UZS · stock {p.stock}",callback_data=f"adm:edit:{p.id}")] for p in ps]
    rows.append([InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]); await c.answer(); await c.message.answer("Select product; set price then stock:",reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
@router.callback_query(F.data.startswith("adm:edit:"))
async def edit_product(c:CallbackQuery,state:FSMContext):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    pid=c.data.split(":",2)[2]; await state.update_data(pid=pid); await state.set_state(AdminFlow.price); await c.answer(); await c.message.answer("Send new demo price in UZS, or /cancel:")
@router.message(AdminFlow.price)
async def save_price(m:Message,state:FSMContext):
    if not allowed(m.from_user.id): return
    try: value=int(m.text.strip())
    except (ValueError,AttributeError): return await m.answer("Enter a whole number in UZS.")
    if value<1: return await m.answer("Price must be positive.")
    data=await state.get_data()
    async with Session() as s: p=await s.get(Product,data["pid"]); p.price=value; await s.commit()
    await state.set_state(AdminFlow.stock); await m.answer("Price saved. Send stock quantity:")
@router.message(AdminFlow.stock)
async def save_stock(m:Message,state:FSMContext):
    if not allowed(m.from_user.id): return
    try: value=int(m.text.strip())
    except (ValueError,AttributeError): return await m.answer("Enter stock as a whole number.")
    if value<0: return await m.answer("Stock cannot be negative.")
    data=await state.get_data()
    async with Session() as s: p=await s.get(Product,data["pid"]); p.stock=value; await s.commit()
    await state.clear(); await m.answer("✅ Product demo data updated.")
@router.message(Command("cancel"))
async def cancel(m:Message,state:FSMContext): await state.clear(); await m.answer("Cancelled.")
@router.callback_query(F.data=="adm:orders")
async def orders(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    async with Session() as s: records=(await s.scalars(select(Order).order_by(Order.id.desc()).limit(15))).all()
    if not records: return await c.answer("No orders yet",show_alert=True)
    rows=[[InlineKeyboardButton(text=f"#{o.id} · {o.total:,} · {o.status}",callback_data=f"adm:status:{o.id}")] for o in records]
    rows.append([InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]); await c.answer(); await c.message.answer("Tap an order to advance its demo status:",reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
@router.callback_query(F.data.startswith("adm:status:"))
async def status(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    oid=int(c.data.rsplit(":",1)[1]); states=["new","confirmed","preparing","completed","cancelled","demo_paid"]
    async with Session() as s:
        o=await s.get(Order,oid)
        if not o: return await c.answer("Not found",show_alert=True)
        o.status=states[(states.index(o.status)+1)%len(states)] if o.status in states else "confirmed"; now=o.status; await s.commit()
    await c.answer(f"Order #{oid}: {now}",show_alert=True)
@router.callback_query(F.data=="adm:broadcast")
async def broadcast_start(c:CallbackQuery,state:FSMContext):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    await state.set_state(AdminFlow.broadcast); await c.answer(); await c.message.answer("Send demo campaign text or a photo with caption. It will be previewed; nothing sends until you confirm. Only users with promo notifications enabled receive it. /cancel to stop.")
@router.message(AdminFlow.broadcast)
async def broadcast_preview(m:Message,state:FSMContext):
    if not allowed(m.from_user.id): return
    photo=m.photo[-1].file_id if m.photo else None; text=m.caption or m.text or ""
    if not text and not photo: return await m.answer("Please send text or a photo with caption.")
    await state.update_data(text=text,photo=photo); await state.set_state(AdminFlow.confirm)
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ CONFIRM SEND",callback_data="adm:send"),InlineKeyboardButton(text="❌ Cancel",callback_data="adm:cancel")]])
    if photo: await m.answer_photo(photo,caption=text or "—",reply_markup=kb)
    else: await m.answer(f"<b>Preview</b>\n\n{text}",reply_markup=kb)
@router.callback_query(F.data=="adm:cancel")
async def broadcast_cancel(c:CallbackQuery,state:FSMContext):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    await state.clear(); await c.answer("Campaign cancelled"); await c.message.answer("Campaign cancelled; no messages sent.")
@router.callback_query(F.data=="adm:send")
async def broadcast_send(c:CallbackQuery,state:FSMContext):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    data=await state.get_data()
    if not data.get("text") and not data.get("photo"): return await c.answer("Preview expired",show_alert=True)
    async with Session() as s: ids=list((await s.scalars(select(User.id).where(User.promo_enabled.is_(True)))).all())
    sent=failed=0
    for uid in ids:
        try:
            if data.get("photo"): await c.bot.send_photo(uid,data["photo"],caption=data.get("text") or "")
            else: await c.bot.send_message(uid,data["text"])
            sent+=1
        except Exception: failed+=1
    await state.clear(); await c.answer("Campaign sent",show_alert=True); await c.message.answer(f"✅ Demo campaign complete. Delivered: {sent}; unavailable: {failed}.")
