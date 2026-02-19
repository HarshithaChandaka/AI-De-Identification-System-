import asyncio
from sqlalchemy import select
from app.database import SessionLocal
from app.models.invitation import Invitation
from app.models.user import User

async def debug_invitations():
    async with SessionLocal() as db:
        print("--- DEBUGGING INVITATIONS ---")
        
        # Get admin user
        result = await db.execute(select(User).where(User.email == 'admin@example.com'))
        admin = result.scalars().first()
        print(f"Admin User: {admin.email} (ID: {admin.id}, Role: {admin.role})")
        
        # Get all invitations
        result = await db.execute(select(Invitation))
        invitations = result.scalars().all()
        
        print(f"\nFound {len(invitations)} invitations:")
        for inv in invitations:
            print(f"Inv ID: {inv.id}")
            print(f"  Email: {inv.email}")
            print(f"  Status: {inv.status}")
            print(f"  Created By: {inv.created_by}")
            print(f"  Match?: {inv.created_by == admin.id}")

if __name__ == "__main__":
    asyncio.run(debug_invitations())
