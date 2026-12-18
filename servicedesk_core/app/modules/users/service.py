from datetime import datetime, timedelta, timezone
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserLogin, UserRead, TokenResponse

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:
    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)
    async def register_user(self, data: UserCreate):
        if await self.repo.get_by_email(data.email):
            raise HTTPException(status_code=400, detail="Email already registered")
        user = await self.repo.create(data.email, pwd_context.hash(data.password), data.full_name, data.role)
        return UserRead.model_validate(user)
    async def authenticate(self, data: UserLogin):
        user = await self.repo.get_by_email(data.email)
        if not user or not pwd_context.verify(data.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        exp = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        token = jwt.encode({"sub": str(user.id), "role": user.role, "exp": exp}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return TokenResponse(access_token=token)
    async def get_user_by_id(self, user_id: int):
        u = await self.repo.get_by_id(user_id)
        return UserRead.model_validate(u) if u else None

async def get_user_by_id(db: AsyncSession, user_id: int):
    return await UserService(db).get_user_by_id(user_id)
