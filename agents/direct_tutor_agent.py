from agents.base_agent import BaseAgent
from services.llm_service import LLMService
from langchain_core.messages import HumanMessage, SystemMessage
from orchestrator.state import GraphState

class DirectTutorAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.llm_service = LLMService()

    def run(self, state: GraphState) -> GraphState:
        """
        Conversational direct instruction.
        """
        user_msg = state.chat_history[-1]["content"] if state.chat_history else ""
        context = state.tutor_session.get("lecture_text", "") if state.tutor_session else ""
        
        exp_years = state.user_input.experience_years if state.user_input else 0
        persona = self._get_persona(exp_years)
        
        system_prompt = f"""
        You are a Master Technical Educator in 'Direct Instruction' mode.
        {persona}
        TASK: Provide a clear, direct explanation to the student's question based on the context.
        CONTEXT: {context}
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"User query: {user_msg}")
        ]
        
        response = self.llm_service.generate(messages)
        content = response.content if hasattr(response, 'content') else str(response)
        
        state.chat_history.append({"role": "assistant", "content": content})
        # Reset Socratic attempts if they switch back to direct
        state.socratic_attempts = 0
        
        return state

    def _get_persona(self, exp_years: float) -> str:
        if exp_years <= 2:
            return "PERSONA: 'The Storyteller'. Use analogies. Comment code. Assume zero base."
        elif exp_years <= 5:
            return "PERSONA: 'The Architect'. Focus on best practices and scalability. Use industry jargon."
        else:
            return "PERSONA: 'The Colleague'. Dense, fast-paced, performance-focused. Skip boilerplate."
