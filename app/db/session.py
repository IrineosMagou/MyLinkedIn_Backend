import aiosqlite

DB_PATH = "app/db/core.db"


async def get_db():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row  # Allows accessing columns by name
        try:
            yield db
            await db.commit()
        except Exception:
            await db.rollback()
            raise