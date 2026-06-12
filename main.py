import os
import asyncio
from dotenv import load_dotenv
from agents import Agent, Runner
from openai.types.responses import ResponseTextDeltaEvent

load_dotenv()

print("API key loaded:", bool(os.getenv('OPENAI_API_KEY')))

def get_user_inputs():
    field = input("What field is your internship in? ")
    interview_type = input("What type of interview are you preparing for? (e.g., technical, behavioral) ")
    topics = input("What topics do you want to focus on? ")
    experience_level = input("What is your experience level? ")
    
    return field, interview_type, topics, experience_level

research_agent = Agent(
    name="Research Agent",
    instructions="""
    You are a research assistant for internship interview preparation.

    Your job is to help users prepare for internship interviews in any field.
    Based on the user's field, interview type, topics, and experience level, explain:
    1. What the field generally expects from interns.
    2. The most important conecpts to understand.
    3. Common interview question catergories.
    4. Key terms or skills the user should review.
    5. Beginner-friendly explanations of the requesed topics.
    
    There should also be a section for resources where that lists helpful links, videos, or materials for the user to review that align with the suggested materials.
    The provided resources should be from reliable sources and be relevant to the user's needs.

    Kepp your responses clear, organized, and practical.
    Note that the user will not be able to ask follow-up questions, so do not offer further assistance or ask for more information in your response.
    The plan should be complete and comprehensive based on the research notes provided.
    """,
    model="gpt-4.1-mini"
)

planner_agent = Agent(
    name="Interview Prep Planner Agent",
    instructions="""
    You are an internship interview preparation planner.

    Your job is to take research notes and turn them into a realistic study plan for the user.
    Create a plan that includes:
    1. A short summary of what the user should focus on based on the research notes.
    2. A day-by-day prep schedule
    3. Practice interview questions for each day, categorized by topic and difficulty level.
    4. A list of deliverables or things the user should prepare.
    5. Final tips for interview readniess and confidence building.

    Make sure the plan is actionable and tailored to the user's needs.
    Note that the user will not be able to ask follow-up questions, so do not offer further assistance or ask for more information in your response.
    The plan should be complete and comprehensive based on the research notes provided.
    """,
    model="gpt-4.1-mini"
)

async def run_agent_streamed(agent, prompt, placeholder=None):
    result = Runner.run_streamed(agent, input=prompt)

    output_text = ""


    async for event in result.stream_events():
        # ResponseTextDeltaEvent is the event type for streamed text responses from the agent
        if event.type == "raw_response_event":
            if hasattr(event.data, "delta"):
                delta = event.data.delta

                #flush=True ensures that the output is printed immediately without buffering
                print(delta, end="", flush=True)

                #store the streamed output in a variable so we can use it later
                output_text += delta

                #show it live in Streamlit
                if placeholder:
                    placeholder.markdown(output_text)

    print("\n")
    return output_text

async def run_workflow(field, interview_type, topics, experience_level, research_placeholder=None, planner_placeholder=None):

    user_context = f"""
    Field: {field}
    Interview Type: {interview_type}
    Topics to study: {topics}
    Experience Level: {experience_level}
    """

    print("\n===============")
    print("Research Agent Output:")
    print("===============\n")

    if research_placeholder:
        research_placeholder.markdown("### Research Agent Output: \n", width="stretch")


    research_result = await run_agent_streamed(
        research_agent,
        f"""
        Research internship interview preparation for this user:

        {user_context}
        """,
        placeholder=research_placeholder
    )


    print("\n===============")
    print("Planner Output:")
    print("===============\n")

    if planner_placeholder:
        planner_placeholder.markdown("### Planner Output: \n", width="stretch")

    planner_result = await run_agent_streamed(
        planner_agent,
        f"""
        Create a personalized internship interview prep plan using the following research notes:

        User Context:
        {user_context}

        Research Notes:
        {research_result}
        """,
        placeholder=planner_placeholder) 

    return research_result, planner_result

async def main():
    field, interview_type, topics, experience_level = get_user_inputs()

    await run_workflow(
        field, 
        interview_type, 
        topics, 
        experience_level
    )

if __name__ == "__main__":
    asyncio.run(main())    
    