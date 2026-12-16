from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_async_session
from app.crypto import decrypt, encrypt
from app.schemas import ChatRequest, ApiKeyCreate, ApiKeyRead
from app.users import current_active_user
from app.models import User, ApiKey
from app.providers import chat_message


PROVIDERS = {
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "openai": "https://api.openai.com/v1",
    "grok": "https://api.x.ai/v1",
}

MODELS = {
    "gemini-3.5-flash-lite": "gemini",
    "gemini-3.8-flash": "gemini",
    # modele OpenAI i Groka: nazwy z ich dokumentacji
}

router = APIRouter()

@router.post("/chat")
async def chat(
    request: ChatRequest,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    if request.model not in MODELS:
        raise HTTPException(status_code=422, detail="Nieznany model")

    provider = MODELS[request.model]
    api_key = await session.scalar(
        select(ApiKey).where(
            ApiKey.user_id == user.id, ApiKey.provider == provider
        )
    )
    if api_key is None:
        raise HTTPException(
            status_code=400, detail="Dodaj klucz API dla tego dostawcy"
        )

    return StreamingResponse(
        chat_message(
            request.message,
            request.model,
            decrypt(api_key.encrypted_key),
            PROVIDERS[provider],
        ),
        media_type="text/plain",
    )

@router.get("/models")
async def get_models(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    providers = set(
        await session.scalars(
            select(ApiKey.provider).where(ApiKey.user_id == user.id)
        )
    )
    return [
        {"model": model, "provider": provider}
        for model, provider in MODELS.items()
        if provider in providers
    ]

@router.post("/api-keys", response_model=ApiKeyRead)
async def create_api_key(
    api_key: ApiKeyCreate,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    provider = api_key.provider.lower()
    if provider not in PROVIDERS:
        raise HTTPException(status_code=422, detail="Nieznany provider")
    
    last4 = api_key.key.get_secret_value()[-4:]

    encrypted_key = encrypt(api_key.key.get_secret_value())

    existing = await session.scalar(
        select(ApiKey).where(
            ApiKey.user_id == user.id, ApiKey.provider == provider
        )
    )
    if existing:
        existing.encrypted_key = encrypted_key
        existing.last4 = last4
    else:
        existing = ApiKey(
            user_id=user.id,
            provider=provider,
            encrypted_key=encrypted_key,
            last4=last4
        )
        session.add(existing)
    await session.commit()
    return existing

