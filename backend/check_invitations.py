import asyncio
from sqlalchemy import select
from app.database import SessionLocal
from app.models.invitation import Invitation

async def check_invitations():
    async with SessionLocal() as db:
        print("Checking invitations...")
        result = await db.execute(select(Invitation))
        invitations = result.scalars().all()
        
        print(f"Found {len(invitations)} invitations:")
        for inv in invitations:
            print(f"ID: {inv.id}, Email: {inv.email}, Status: {inv.status}, Token: {inv.token}")

if __name__ == "__main__":
    asyncio.run(check_invitations())
