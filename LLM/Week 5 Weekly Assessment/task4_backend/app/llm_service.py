import asyncio

from task4_backend.app.config import MODEL, client


class LLMService:
    async def generate_response(self, messages: list[dict]) -> str:
        conversation = "\n".join(
            f"{message['role']}: {message['content']}" for message in messages
        )

        prompt = (
            "You are a helpful AI assistant. "
            "Answer the user's latest message clearly.\n\n"
            f"{conversation}\n\nassistant:"
        )

        response = await asyncio.to_thread(
            client.models.generate_content,
            model=MODEL,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()


llm_service = LLMService()
