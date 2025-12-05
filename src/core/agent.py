import json
import logging
from src.core.ai import AIClient
from src.core.config import Config
from src.core.tools import Tools

logger = logging.getLogger("Agent")

class Agent:
    def __init__(self, role_json_path):
        with open(role_json_path, 'r') as f:
            self.definition = json.load(f)

        self.role = self.definition.get("role")
        self.system_prompt = self.definition.get("system_prompt")
        self.capabilities = self.definition.get("capabilities", [])
        self.tools_list = self.definition.get("tools", [])

        # Determine model
        self.config = Config()
        self.model = self.config.get_model_for_role(self.role.lower().replace(" ", "_"))

        self.ai = AIClient()
        self.tools = Tools() # Access to tools implementation

    def execute(self, task, context="", callback=None):
        """
        Executes a task given the context. Supports Tool calling loop.
        callback: function to report thoughts/actions to UI.
        """
        # Enhance system prompt to instruct on tool usage if tools are available
        system_instruction = self.system_prompt
        if self.tools_list:
            system_instruction += (
                "\\n\\nYou have access to the following tools: " + ", ".join(self.tools_list) +
                ".\\nTo use a tool, output a JSON block ONLY: "
                "```json\\n{\"tool\": \"tool_name\", \"args\": \"query_or_args\"}\\n```\\n"
                "If no tool is needed, just provide the answer."
            )

        messages = [{"role": "user", "content": f"Task: {task}\\nContext: {context}"}]

        max_turns = 5
        current_turn = 0

        while current_turn < max_turns:
            # Reconstruct conversation history for prompt
            full_prompt = "\\n".join([f"{m['role']}: {m['content']}" for m in messages])

            if callback:
                callback(f"\\n[{self.role}] Thinking...\\n")

            response = self.ai.generate_response(full_prompt, self.model, system_instruction)

            # Check for tool call
            tool_call = self._parse_tool_call(response)

            if tool_call:
                tool_name = tool_call.get("tool")
                tool_args = tool_call.get("args")

                msg = f"[{self.role}] calling tool {tool_name} with {tool_args}"
                logger.info(msg)
                if callback:
                    callback(f"\\n{msg}\\n")

                result = "Tool not found."
                if tool_name == "web_search":
                    result = self.tools.web_search(tool_args)
                elif tool_name == "calculate_metrics":
                    result = self.tools.calculate_financial_metrics(tool_args)

                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "system", "content": f"Tool Output: {result}"})
                current_turn += 1
            else:
                return response

        return "Max turns reached."

    def _parse_tool_call(self, text):
        try:
            if "```json" in text:
                block = text.split("```json")[1].split("```")[0].strip()
                return json.loads(block)
        except:
            pass
        return None
