from agents.base_agent import BaseAgent
from services.llm_service import LLMService
from agents.analytics_agent import AnalyticsAgent
from langchain_core.messages import HumanMessage, SystemMessage
from orchestrator.state import GraphState

class SocraticTutorAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.llm_service = LLMService()
        self.analytics = AnalyticsAgent()

    def generate_response(self, user_input: str, attempt_count: int, behavior: str, context: str = "") -> str:
        difficulty_nudge = ""
        if behavior == "confused" or behavior == "struggling":
            difficulty_nudge = "ADAPTATION: Student is struggling. Use simple analogies."
        elif behavior == "advanced":
            difficulty_nudge = "ADAPTATION: Student is advanced. Use complex terminology."

        if attempt_count == 0:
            system_prompt = f"""
            STAGE: QUESTION
            {difficulty_nudge}
            You are a Socratic Tutor. 
            HARD RULE: NEVER give a direct or indirect answer. NEVER paraphrase the solution from the context.
            GROUNDING: Use the provided technical context ONLY to formulate a question.
            TECHNICAL CONTEXT: {context}
            
            RULES:
            1. Max 2-3 sentences.
            2. MUST end with a probing question.
            3. Do NOT mention specific details from the answer yet.
            4. Do NOT introduce unrelated domains or abstract theories.
            5. Stay strictly on the user's topic and terminology.
            
            TASK: Acknowledge the user briefly and ask a guiding question that makes them THINK and discover the concept themselves.
            """
        elif attempt_count == 1:
            system_prompt = f"""
            STAGE: HINT
            {difficulty_nudge}
            You are a Socratic Tutor. 
            HARD RULE: Still NO direct or indirect answers. NO paraphrasing the solution.
            GROUNDING: Use the provided technical context ONLY to formulate a hint.
            TECHNICAL CONTEXT: {context}
            
            RULES:
            1. Max 2-3 sentences.
            2. MUST end with a question.
            3. Provide a subtle hint or analogy that nudges their LOGIC, not the answer string.
            4. Do NOT shift terminology.
            
            TASK: Briefly acknowledge their attempt and ask a nudge question toward the underlying logic using the context.
            """
        elif attempt_count == 2:
            system_prompt = f"""
            STAGE: ANSWER
            {difficulty_nudge}
            You are a Technical Tutor. The inquiry is over.
            Provide the direct answer and full explanation.
            CONTEXT: {context}
            """
        else:
            system_prompt = "You are a Socratic Tutor. Ask a probing question."

        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_input)]
        response = self.llm_service.generate(messages)
        return response.content if hasattr(response, 'content') else str(response)

    def run(self, state: GraphState) -> GraphState:
        user_id = state.user_id or "anonymous"
        user_msg = state.chat_history[-1]["content"] if state.chat_history else ""
        context = state.tutor_session.get("lecture_text", "") if state.tutor_session else ""
        
        behavior = self.analytics.analyze_behavior(user_id)
        response = self.generate_response(user_msg, state.socratic_attempts, behavior, context)
        
        stages = ["QUESTION", "HINT", "ANSWER"]
        state.current_socratic_stage = stages[state.socratic_attempts] if state.socratic_attempts < 3 else "QUESTION"
        
        state.chat_history.append({"role": "assistant", "content": response})
        
        # Increment and loop at 3
        state.socratic_attempts = (state.socratic_attempts + 1) % 3
        
        return state
