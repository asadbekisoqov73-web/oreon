from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy import select
from config import settings
from database.models import Base, Product
url = settings.DATABASE_URL
if url.startswith("sqlite:///") and not url.startswith("sqlite+aiosqlite:///"):
    url = url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
engine = create_async_engine(url, pool_pre_ping=True)
Session = async_sessionmaker(engine, expire_on_commit=False)
SEED = [("OREON Original", "Qarsildoq kakao pechenyesi, nafis krem bilan.", "Хрустящее какао-печенье с нежным кремом.", 24000, "120 g", "original"), ("OREON Chocolate", "Boy shokolad ta’mi va ipakdek krem.", "Насыщенный шоколадный вкус и нежный крем.", 28000, "130 g", "chocolate"), ("OREON Strawberry", "Qulupnay notali yengil desert.", "Лёгкий десерт с нотами клубники.", 27000, "120 g", "strawberry"), ("OREON Vanilla", "Vanil iforidagi klassik ta’m.", "Классический вкус ванили.", 26000, "120 g", "vanilla"), ("OREON Double Creme", "Ikki karra krem — ikki karra zavq.", "Вдвое больше крема — вдвое больше удовольствия.", 30000, "140 g", "double"), ("OREON Cakesters", "Yumshoq kakao biskviti va qaymoq.", "Мягкий какао-бисквит со сливочной начинкой.", 32000, "180 g", "cakesters"), ("OREON Mini", "Kichik format, katta quvonch.", "Маленький формат — большое удовольствие.", 18000, "80 g", "mini"), ("OREON Thins", "Nozik va nafis qarsildoq.", "Тонкое и изящное хрустящее печенье.", 25000, "96 g", "thins")]
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with Session() as db:
        if await db.scalar(select(Product.id).limit(1)) is None:
            db.add_all([Product(name=n, description_uz=uz, description_ru=ru, price=price, weight=weight, category=cat, image=f"assets/products/{cat}.png") for n, uz, ru, price, weight, cat in SEED])
            await db.commit()
