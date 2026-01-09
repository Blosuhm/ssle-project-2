from app.dependencies.db import DBDep


async def setup_db(db: DBDep):
    async with db.cursor() as cur:
        await cur.execute(
            """
            CREATE TABLE IF NOT EXISTS creds (
                username VARCHAR(64) PRIMARY KEY,
                pw_hash  VARCHAR(64),
                salt     VARCHAR(32)
            );
        """
        )
