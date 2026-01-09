from app.dependencies.db import DBDep


async def setup_db(db: DBDep):
    async with db.cursor() as cur:
        await cur.execute(
            """
            CREATE TABLE IF NOT EXISTS quotes (
                id      SERIAL PRIMARY KEY,
                content VARCHAR(512),
                author  VARCHAR(64),
                year    INT
            );
        """
        )
