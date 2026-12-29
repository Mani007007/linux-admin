import httpx, json
from app.agent.tools import TOOLS, TOOL_REGISTRY
from app.core.gemini_client import client as gemini_client
from google import genai


class AgentOrchestrator:

    def __init__(self):
        self.sessions = {}

    def create_session(self, session_id: str):

        if session_id not in self.sessions:
            self.sessions[session_id] = []

    def call_llm(self, messages: list) -> dict:
        response = httpx.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "qwen3:4b",
                "messages": messages,
                "tools": TOOLS,
                "stream": False,
            },
            timeout=60.0,
        )

        response.raise_for_status()
        return response.json()

    def execute_tool(self, function_calls: list) -> list:
        results = []

        for fun_calls in function_calls:
            function_name = fun_calls.name
            function_args = fun_calls.args
            function_id = fun_calls.id

            try:
                # 1. Validate function registration
                if function_name not in TOOL_REGISTRY:
                    results.append(
                        {
                            "function_name": function_name,
                            "function_id": function_id,
                            "error": "This function is not registered in the registry",
                        }
                    )
                    continue

                # 2. Retrieve the actual Python function
                execute_function = TOOL_REGISTRY[function_name]

                # 3. Execute the function with supplied arguments
                function_response = execute_function(**function_args)

                # 4. Store the execution result
                results.append(
                    {
                        "function_name": function_name,
                        "function_id": function_id,
                        "arguments": function_args,
                        "function_response": function_response,
                    }
                )

            except Exception as exc:
                results.append(
                    {
                        "function_name": function_name,
                        "function_id": function_id,
                        "arguments": function_args,
                        "error": str(exc),
                    }
                )

        return results

    def append_tool_results(self, messages: list, tool_results: list):
        for tool_result in tool_results:
            content = tool_result.get("error", {"error": tool_result.get("error")})

            messages.append(
                {
                    "role": "tool",
                    "content": json.dumps(content),
                    "tool_name": tool_result["tool_name"],
                }
            )

    def add_user_message(self, session_id: str, user_question: str):
        content = genai.types.Content(
            role="user", parts=[genai.types.Part.from_text(text=user_question)]
        )
        self.sessions[session_id].append(content)
        return content

    def add_model_response(self, session_id: str, response):
        model_content = response.candidates[0].content
        self.sessions[session_id].append(model_content)
        return model_content

    def append_tool_results(self, session_id: str, tool_results: list):
        if session_id not in self.sessions:
            raise KeyError(f"Session '{session_id}' does not exist")

        # Convert Python execution results into Gemini Content
        tool_content = gemini_client.create_function_response(tool_results)

        # Append tool response to the corresponding conversation
        self.sessions[session_id].append(tool_content)

        return tool_content

    def run(self, session_id: str, user_question: str, max_tool_rounds: int = 5):
        if session_id not in self.sessions:
            raise KeyError(f"Session '{session_id}' does not exist")

        # 1. Add the user's questionss to conversation history
        self.add_user_message(session_id, user_question)

        tool_rounds = 0

        while True:

            # 2. Send complete conversation history to Gemini
            response = gemini_client.generate_response(
                contents=self.sessions[session_id]
            )

            # 3. Check whether Gemini requested any functions
            function_calls = response.function_calls or []

            # 4. Stop if the tool execution limit is reached
            if function_calls and tool_rounds >= max_tool_rounds:
                return "Maximum tool execution limit reached."

            # 5. Preserve Gemini's complete response
            self.add_model_response(session_id, response)

            # 6. If no function call exists, return the final answer
            if not function_calls:
                return response.text or "Gemini returned no text response."

            # 7. Execute the requested Python functions
            tool_results = self.execute_tool(function_calls)

            # 8. Append the execution results to conversation history
            self.append_tool_results(session_id, tool_results)

            tool_rounds += 1


