import logging
import threading
import uuid
import os
from src.core.agent import Agent
from src.core.config import Config
from src.core.tools import Tools
from src.core.database import Database

logger = logging.getLogger("Orchestrator")

class Orchestrator:
    def __init__(self):
        self.config = Config()
        self.tools = Tools()
        self.db = Database()

        # Load Agents
        self.orchestrator_agent = Agent("src/core/agents/json/orchestrator.json")
        self.prompt_engineer = Agent("src/core/agents/json/prompt_engineer.json")
        self.researcher = Agent("src/core/agents/json/researcher.json")
        self.qa_agent = Agent("src/core/agents/json/qa.json")

        self.reports = [] # Store UI Observation Reports

    def process_user_input(self, user_input, client_socket_callback=None):
        """
        Main entry point for user input.
        client_socket_callback: function to send messages back to the user.
        """
        self.send_update = client_socket_callback if client_socket_callback else lambda x: print(x)

        self.report_event("Orchestrator", "Parsed request", "Intake")

        # 1. Word Count Gate
        word_count = len(user_input.split())
        refined_prompt = user_input

        if word_count > 7:
            self.report_event("Orchestrator", "Input > 7 words. Sending to Prompt Engineer.", "Refinement")
            refined_prompt = self.prompt_engineer.execute(user_input, context="Refine this into a structured prompt.", callback=self.send_update)
            self.send_update(f"\\n[Prompt Engineer] Refined prompt: {refined_prompt}\\n")
        else:
            self.report_event("Orchestrator", "Input <= 7 words. Proceeding directly.", "Intake")

        # 2. Classification
        classification = self.orchestrator_agent.execute(
            f"Classify this request: '{refined_prompt}'",
            context="Categories: CONVERSATION, BUILD, HYBRID. Return only the category name.",
            callback=self.send_update
        ).strip().upper()

        self.report_event("Orchestrator", f"Classified as {classification}", "Classification")

        # 3. Execution Flow
        if "CONVERSATION" in classification:
            self.handle_conversation(refined_prompt)
        elif "BUILD" in classification:
            self.handle_build(refined_prompt)
        else:
            self.handle_conversation(refined_prompt) # Default/Hybrid

    def handle_conversation(self, prompt):
        # Research First
        self.report_event("Researcher", "Searching web sources...", "Research")
        research_data = self.researcher.execute(prompt, context="Find up-to-date facts.", callback=self.send_update)

        # Save to DB
        self.db.save_research(prompt, research_data)

        self.send_update(f"\\n[Researcher] Findings: {research_data[:100]}...\\n")

        # Synthesize Answer
        answer = self.orchestrator_agent.execute(prompt, context=f"Context from research: {research_data}", callback=self.send_update)
        self.send_update(f"\\n[Orchestrator] Answer: {answer}\\n")

        self.report_event("System", "Request Completed", "Completion")

    def handle_build(self, prompt):
        self.send_update("\\n[Orchestrator] Starting Build Workflow...\\n")

        # Phase 4: Brainstorming & Planning
        self.report_event("Orchestrator", "Brainstorming ideas...", "Brainstorming")
        ideas = self.orchestrator_agent.execute(prompt, context="Generate 3 distinct architectural ideas for this.", callback=self.send_update)
        self.send_update(f"\\n[Brainstorm] Ideas generated.\\n")

        # (Simplified Voting - Orchestrator picks best)
        best_idea = self.orchestrator_agent.execute(ideas, context="Select the best idea and create a detailed plan.", callback=self.send_update)
        self.report_event("Orchestrator", "Plan Selected", "Planning")

        # Phase 5: Task Breakdown
        # For this demo, we treat the plan as a single task for the builder

        # Phase 6: QA Workflow (Iterative)
        self.report_event("QA", "Reviewing Plan...", "QA")
        qa_feedback = self.qa_agent.execute(best_idea, context="Review this plan. Is it safe and complete? If yes, say 'APPROVED'. Else list issues.", callback=self.send_update)

        if "APPROVED" not in qa_feedback:
             self.report_event("QA", "Issues found, refining...", "QA")
             best_idea = self.orchestrator_agent.execute(best_idea, context=f"Refine plan based on feedback: {qa_feedback}", callback=self.send_update)

        # Phase 7: Execution (Run in Terminal)
        self.report_event("Builder", "Writing Code...", "Execution")
        code_prompt = f"Write the Python code for this plan: {best_idea}"
        # We need a builder agent, but we can use Orchestrator/Generic agent for now or load a Builder
        builder = Agent("src/core/agents/json/orchestrator.json") # Reuse for simplicity or load dedicated
        code_response = builder.execute(code_prompt, context="Output only valid python code in a block.", callback=self.send_update)

        code = self.extract_code(code_response)
        if not code:
            code = "print('Hello from the generated script! (LLM failed to output code)')"

        filename = f"generated_script_{uuid.uuid4().hex}.py"
        with open(filename, "w") as f:
            f.write(code)

        self.report_event("Builder", f"Code written to {filename}", "Execution")

        self.report_event("System", "Running in Terminal...", "Execution")
        try:
            import subprocess
            result = subprocess.run(["python3", filename], capture_output=True, text=True, timeout=10)
            output = result.stdout + result.stderr
            self.send_update(f"\\n[Terminal Output]\\n{output}\\n")
            self.report_event("System", "Execution Finished", "Completion")
        except Exception as e:
             self.report_event("System", f"Execution Failed: {e}", "Completion")
        finally:
             if os.path.exists(filename):
                 os.remove(filename)

    def extract_code(self, text):
        if "```python" in text:
            return text.split("```python")[1].split("```")[0].strip()
        if "```" in text:
            return text.split("```")[1].split("```")[0].strip()
        return None

    def report_event(self, agent, action, phase):
        entry = f"[{agent}] {action} -> {phase}"
        self.reports.append(entry)
        self.db.log_event(phase, agent, action)
        self.send_update(f"\\n[UI Report] {entry}\\n")
