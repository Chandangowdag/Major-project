from agents.user_profiling_agent import UserProfilingAgent
from agents.enterprise_skill_agent import EnterpriseSkillAgent
from agents.curriculum_planner_agent import CurriculumPlannerAgent
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from orchestrator.state import GraphState
from agents.skill_gap_agent import SkillGapAgent
from agents.tutor_agent import TutorAgent
from agents.socratic_tutor_agent import SocraticTutorAgent
from agents.analytics_agent import AnalyticsAgent
from agents.assessment_agent import AssessmentAgent

def create_graph():
    builder = StateGraph(GraphState)

    profiling_agent = UserProfilingAgent()
    enterprise_agent = EnterpriseSkillAgent()
    skill_gap_agent = SkillGapAgent()
    curriculum_agent = CurriculumPlannerAgent()
    tutor_agent = TutorAgent()
    socratic_agent = SocraticTutorAgent()
    analytics_agent = AnalyticsAgent()
    assessment_agent = AssessmentAgent()

    def profiling_node(state: GraphState):
        return profiling_agent.run(state)

    def enterprise_node(state: GraphState):
        return enterprise_agent.run(state)

    def skill_gap_node(state: GraphState):
        return skill_gap_agent.run(state)

    def curriculum_planner_node(state: GraphState):
        return curriculum_agent.run(state)

    def tutor_node(state: GraphState):
        return tutor_agent.run(state)

    def socratic_node(state: GraphState):
        return socratic_agent.run(state)

    def evaluation_node(state: GraphState):
        return assessment_agent.run(state)

    def behavior_analysis_node(state: GraphState):
        behavior = analytics_agent.analyze_behavior(state.user_id)
        state.behavior_report = behavior
        # Adjust difficulty/pedagogy based on behavior
        if behavior == "confused":
            state.preferred_pedagogy = "Socratic (High Support)"
        elif behavior == "advanced":
            state.preferred_pedagogy = "Dense/Fast-paced"
        return state

    def tutor_router(state: GraphState):
        # Route to Socratic if pedagogy suggests it or user is confused
        if state.preferred_pedagogy and "Socratic" in state.preferred_pedagogy:
            return "socratic_tutoring"
        return "tutoring"

    builder.add_node("user_profiling", profiling_node)
    builder.add_node("enterprise_skill_mapping", enterprise_node)
    builder.add_node("skill_gap_analysis", skill_gap_node)
    builder.add_node("curriculum_planning", curriculum_planner_node)
    builder.add_node("tutoring", tutor_node)
    builder.add_node("socratic_tutoring", socratic_node)
    builder.add_node("evaluation", evaluation_node)
    builder.add_node("behavior_analysis", behavior_analysis_node)

    builder.set_entry_point("user_profiling")

    builder.add_edge("user_profiling", "enterprise_skill_mapping")
    builder.add_edge("enterprise_skill_mapping", "skill_gap_analysis")
    builder.add_edge("skill_gap_analysis", "curriculum_planning")
    
    # Conditional edge for tutoring mode
    builder.add_conditional_edges(
        "curriculum_planning",
        tutor_router,
        {
            "tutoring": "tutoring",
            "socratic_tutoring": "socratic_tutoring"
        }
    )

    # Both tutoring nodes go to evaluation
    builder.add_edge("tutoring", "evaluation")
    builder.add_edge("socratic_tutoring", "evaluation")
    
    # After evaluation, analyze behavior
    builder.add_edge("evaluation", "behavior_analysis")
    
    # Behavior analysis can loop back or end
    builder.add_edge("behavior_analysis", END)

    # Add checkpointer for state persistence via thread_id
    checkpointer = MemorySaver()
    return builder.compile(checkpointer=checkpointer)
