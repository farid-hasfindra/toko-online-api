import asyncio
from app.core.database import engine, Base
# Impor semua model agar terdaftar oleh Base
from app.modules.auth_service.models import User
from app.modules.product_service.models import Category, Product
from app.modules.order_service.models import Order, OrderItem
from app.modules.payment_service.models import Payment

async def init_models():
    async with engine.begin() as conn:
        print("Meringkas koneksi database...")
        # Aktifkan baris di bawah jika ingin mereset DBL (Hapus data total)
        # await conn.run_sync(Base.metadata.drop_all)
        print("Membuat semua tabel...")
        await conn.run_sync(Base.metadata.create_all)
    print("Inisialisasi Database selesai. Tabel berhasil dibuat!")

if __name__ == "__main__":
    asyncio.run(init_models())
