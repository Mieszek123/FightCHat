from collections.abc import AsyncGenerator

from openai import AsyncOpenAI


async def chat_message(
    message: str, model: str, api_key: str, base_url: str
) -> AsyncGenerator[str, None]:
    async with AsyncOpenAI(
        api_key=api_key, base_url=base_url, timeout=30, max_retries=1
    ) as client:
        stream = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": message}],
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content