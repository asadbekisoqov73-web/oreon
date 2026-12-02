"""Admin-only dashboard, product/stock editing, order status and consent-aware broadcast."""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func
from database.db import Session
from database.models import User, Product, Order
from config import settings
router=Router()
class AdminFlow(StatesGroup):
    price=State(); stock=State(); broadcast=State(); confirm=State()
def allowed(uid): return uid in settings.ADMIN_IDS
async def panel(target, edit=False):
    kb=InlineKeyboardMarkup(inline_keyboard=[
      [InlineKeyboardButton(text="📊 Dashboard",callback_data="adm:stats"),InlineKeyboardButton(text="📦 Orders",callback_data="adm:orders")],
      [InlineKeyboardButton(text="🍪 Products / price & stock",callback_data="adm:products")],
      [InlineKeyboardButton(text="📣 Compose broadcast",callback_data="adm:broadcast")],
      [InlineKeyboardButton(text="🏠 Customer home",callback_data="home")]])
    if edit: await target.message.answer("⚙️ <b>OREON ADMIN</b>\nChoose a workspace:",reply_markup=kb)
    else: await target.answer("⚙️ <b>OREON ADMIN</b>\nChoose a workspace:",reply_markup=kb)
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
        users=await s.scalar(select(func.count(User.id))); orders=await s.scalar(select(func.count(Order.id))); revenue=await s.scalar(select(func.coalesce(func.sum(Order.total),0)))
        pending=await s.scalar(select(func.count(Order.id)).where(Order.status=="new"))
    await c.answer(); await c.message.answer(f"📊 <b>OREON DASHBOARD</b>\n\nUsers: {users}\nOrders: {orders} · New: {pending}\nDemo order value: {revenue:,} UZS",reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]]))
@router.callback_query(F.data=="adm:products")
async def products(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    async with Session() as s: ps=(await s.scalars(select(Product).order_by(Product.id))).all()
    rows=[[InlineKeyboardButton(text=f"{p.name_uz} · {p.price:,} UZS · stock {p.stock}",callback_data=f"adm:edit:{p.id}")] for p in ps]
    rows.append([InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]); await c.answer(); await c.message.answer("Choose product to edit:",reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
@router.callback_query(F.data.startswith("adm:edit:"))
async def edit_product(c:CallbackQuery,state:FSMContext):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    pid=c.data.split(":",2)[2]; await state.update_data(pid=pid)
    await c.answer(); await c.message.answer("Send new price in UZS, or /cancel:"); await state.set_state(AdminFlow.price)
@router.message(AdminFlow.price)
async def save_price(m:Message,state:FSMContext):
    if not allowed(m.from_user.id): return
    try: value=int(m.text.strip())
    except (ValueError,AttributeError): return await m.answer("Enter a whole number in UZS.")
    if value<1: return await m.answer("Price must be positive.")
    data=await state.get_data()
    async with Session() as s: p=await s.get(Product,data["pid"]); p.price=value; await s.commit()
    await state.set_state(AdminFlow.stock); await m.answer("Price saved. Now send new stock quantity:")
@router.message(AdminFlow.stock)
async def save_stock(m:Message,state:FSMContext):
    if not allowed(m.from_user.id): return
    try: value=int(m.text.strip())
    except (ValueError,AttributeError): return await m.answer("Enter stock as a whole number.")
    if value<0: return await m.answer("Stock cannot be negative.")
    data=await state.get_data()
    async with Session() as s: p=await s.get(Product,data["pid"]); p.stock=value; await s.commit()
    await state.clear(); await m.answer("✅ Price and stock updated.")
@router.message(Command("cancel"))
async def cancel(m:Message,state:FSMContext): await state.clear(); await m.answer("Cancelled.")
@router.callback_query(F.data=="adm:orders")
async def orders(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    async with Session() as s: os=(await s.scalars(select(Order).order_by(Order.id.desc()).limit(15))).all()
    if not os: return await c.answer("No orders yet",show_alert=True)
    rows=[[InlineKeyboardButton(text=f"#{o.id} · {o.total:,} · {o.status}",callback_data=f"adm:status:{o.id}")] for o in os]
    rows.append([InlineKeyboardButton(text="◀️ Admin",callback_data="admin")]); await c.answer(); await c.message.answer("Tap an order to advance status:",reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
@router.callback_query(F.data.startswith("adm:status:"))
async def status(c:CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    oid=int(c.data.rsplit(":",1)[1]); states=["new","confirmed","preparing","completed","cancelled"]
    async with Session() as s:
        o=await s.get(Order,oid)
        if not o: return await c.answer("Not found",show_alert=True)
        o.status=states[(states.index(o.status)+1)%len(states)] if o.status in states else "confirmed"; now=o.status; await s.commit()
    await c.answer(f"Order #{oid}: {now}",show_alert=True)
@router.callback_query(F.data=="adm:broadcast")
async def broadcast_start(c:CallbackQuery,state:FSMContext):
    if not allowed(c.from_user.id): return await c.answer("Denied",show_alert=True)
    await state.set_state(AdminFlow.broadcast); await c.answer(); await c.message.answer("Send campaign text or a photo with caption. It will be previewed; nothing sends until you confirm. Only users with promotional notifications enabled receive it. /cancel to stop.")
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
    sent=0; failed=0
    for uid in ids:
        try:
            if data.get("photo"): await c.bot.send_photo(uid,data["photo"],caption=data.get("text") or "")
            else: await c.bot.send_message(uid,data["text"])
            sent+=1
        except Exception: failed+=1
    await state.clear(); await c.answer("Campaign sent",show_alert=True); await c.message.answer(f"✅ Broadcast complete. Delivered: {sent}; unavailable: {failed}.")
