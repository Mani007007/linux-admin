from google import genai
from app.core.settings import settings
from app.agent.tools import TOOLS
from app.agent.prompts import system_prompt


class GeminiClient:

    def __init__(self):
        self.client = genai.Client(api_key=settings.API_KEY)

        self.config = genai.types.GenerateContentConfig(
            tools=TOOLS,
            system_instruction=system_prompt(),
            automatic_function_calling=genai.types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        )

    def create_function_response(self, tool_results: list) -> genai.types.Content:
        parts = []

        for res in tool_results:

            if res.get("error") is not None:
                function_response = {
                    "error": res["error"]
                }
            else:
                function_response = {
                    "result": res.get("function_response")
                }

            part = genai.types.Part.from_function_response(
                name=res["function_name"],
                response=function_response,
            )

            parts.append(part)

        return genai.types.Content(
            role="user",
            parts=parts
        )

    def generate_response(self, contents):
        response = self.client.models.generate_content(
            model=settings.MODEL, contents=contents, config=self.config
        )

        return response


client = GeminiClient()
# if __name__ == "__main__":
#     client = GeminiClient()
#     response = client.generate_response(
#         user_question="Show me the top 5 CPU-consuming processes from my system.",
#         system_data=[],
#     )

#     print("TEXT:", response.text)
#     print("FUNCTION CALLS:", response.function_calls)
