import math
from agents.base_agent import BaseAgent
from orchestrator.state import GraphState
from pydantic import BaseModel, Field
from typing import List, Dict
from services.llm_service import LLMService
from langchain_core.messages import HumanMessage
from prompts.curriculum_planner_prompt import CURRICULUM_PLANNER_PROMPT

class SkillContent(BaseModel):
    skill_name: str = Field(..., description="Name of the skill")
    topics: List[str] = Field(..., description="4 to 6 core topics")
    learning_outcomes: List[str] = Field(..., description="4 measurable learning outcomes")

class FullCurriculumOutput(BaseModel):
    skills_content: List[SkillContent]

class CurriculumPlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.llm_service = LLMService()

    def run(self, state: GraphState) -> GraphState:
        skill_gap = state.skill_gap
        if not skill_gap or "skills" not in skill_gap or not skill_gap["skills"]:
            state.curriculum_plan = {"phases": [], "error": "No skills identified"}
            return state

        # 1. Prepare ordered skill list
        skills_to_generate = []
        for s in skill_gap["skills"]:
            skills_to_generate.append({
                "name": s["skill"],
                "gap": s["gap"]
            })

        # 2. LLM generates content
        target_role = state.enterprise_skill_map.get("matched_target_role", state.user_input.target_role)
        llm_output = self._generate_batch_content(skills_to_generate, target_role)
        content_map = {c.skill_name: c for c in llm_output.skills_content}

        # 3. Deterministic Forced 3-Phase Split
        n = len(skills_to_generate)
        # Ensure at least 1 skill per phase if total >= 3
        # Logic to split n into 3 chunks as equally as possible
        k1 = math.ceil(n / 3)
        n_rem = n - k1
        k2 = math.ceil(n_rem / 2) if n_rem > 0 else 0
        k3 = n - k1 - k2

        # Assign chunks
        phase_chunks = [
            skills_to_generate[0:k1],
            skills_to_generate[k1:k1+k2],
            skills_to_generate[k1+k2:n]
        ]

        phase_defs = [
            {"id": "phase_1", "name": "Foundation"},
            {"id": "phase_2", "name": "Core"},
            {"id": "phase_3", "name": "Advanced"}
        ]

        structured_phases = []
        total_weeks = 0

        for idx, chunk in enumerate(phase_chunks):
            # If a phase would be empty but we have enough skills, this logic prevents it
            # If total skills < 3, some phases might still be empty - we'll handle by 
            # ensuring the phases exist even if skills list is empty, per requested format.
            
            phase_skills = []
            for s in chunk:
                name = s["name"]
                content = content_map.get(name)
                est_weeks = max(1, s["gap"])
                total_weeks += est_weeks
                
                phase_skills.append({
                    "skill": name,
                    "estimated_weeks": est_weeks,
                    "topics": content.topics if content else ["General concepts"],
                    "learning_outcomes": content.learning_outcomes if content else ["Understand core principles"]
                })
            
            structured_phases.append({
                "id": phase_defs[idx]["id"],
                "name": phase_defs[idx]["name"],
                "skills": phase_skills
            })

        state.curriculum_plan = {
            "phases": structured_phases,
            "total_estimated_duration_weeks": total_weeks
        }
        state.current_step = "curriculum_planning_completed"
        return state

    def _generate_batch_content(self, skills: List[Dict], target_role: str) -> FullCurriculumOutput:
        skill_list_str = "\n".join([f"- {s['name']}" for s in skills])
        mandate = f"\n\nCONTEXT: Aiming for '{target_role}'. Generate relevant topics and outcomes."
        prompt = CURRICULUM_PLANNER_PROMPT.format(skill_list_str=skill_list_str) + mandate

        return self.llm_service.generate_structured([HumanMessage(content=prompt)], FullCurriculumOutput)
