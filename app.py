import streamlit as st
from main import run_workflow
import asyncio

st.set_page_config(
    page_title="Preply",
    layout="wide"
)

st.markdown(
    """
    <style>
    .agent-output{
        font-size: 18px;
        line-height: 1.5;
    }

    .agent-output h1{
        font-size: 24px;
    }

    .agent-output h2{
        font-size: 20px;
    }

    .agent-output p, .agent-output li{
        font-size: 18px;
    }
    </style>
    """,
    # allowing HTML in Streamlit markdown to style the agent outputs 
    unsafe_allow_html=True
)
st.title("Preply – Agentic AI Interview Assistant", width="content", text_alignment="center")
st.header("_Get personalized internship interview preparation plans with Preply!_", width="content", text_alignment="center")
st.divider()


cont1 = st.container(border=True, horizontal_alignment="center")
cont2 = st.container(border=True, horizontal_alignment="center")


with cont1:
    st.header("Internship Details")

    field = st.text_input("What field is your internship in?",
        placeholder="e.g., Software Engineering, Marketing, Data Science"
    )

    interviewType = st.text_input("What type of interview are you preparing for?",
        placeholder="e.g., Behavioral, Technical, Case Study"
    )

    topics = st.text_input("What specific topics do you want to focus on?",
        placeholder="e.g., Algorithms, Entire Ecosystems, Communication Skills"
    )

    experienceLevel = st.text_input("What is your experience level?",
        placeholder="e.g., Beginner, Intermediate, Advanced"
    )

    generate_button = st.button("Generate Interview Prep Plan", type="secondary")

    


with cont2:
    st.header("Your Interview Prep Plan", text_alignment="center")

    if generate_button:
        if not field or not interviewType or not topics or not experienceLevel:
            st.error("Please fill in all the fields to generate your interview prep plan.")
        else:
            st.write("Generating your personalized interview preparation plan...")

            st.subheader("Research Agent Output:")
            #create empty placeholders for the agent outputs so we can stream the responses in real time
            research_placeholder = st.empty()

            st.subheader("Planner Agent Output:")
            #create empty placeholders for the agent outputs so we can stream the responses in real time
            planner_placeholder = st.empty()

            research_output, planner_output = asyncio.run(
                run_workflow(
                    field,  
                    interviewType,
                    topics,
                    experienceLevel,
                    research_placeholder,
                    planner_placeholder
                )
            )
            #store the outputs in session state for later use (like downloading)
            st.session_state["research_output"] = research_output
            st.session_state["planner_output"] = planner_output

            #combine the outputs into a single markdown string for download
            final_output = f"""
            # Internship Interview Preparation Plan

            ## Research Agent Output
            {st.session_state["research_output"]}

            ## Planner Agent Output
            {st.session_state["planner_output"]}
            """

            #download button for the final output (markdown file)
            st.download_button(
                label="Download Prep Plan",
                data=final_output,
                file_name="interview_prep_plan.md",
                mime="text/markdown"
            )

    # if the user has already generated a plan and is returning to the page, show the outputs and download button again
    elif "planner_output" in st.session_state:
        st.subheader("Research Agent Output:")
        st.markdown(st.session_state["research_output"])

        st.subheader("Planner Agent Output:")
        st.markdown(st.session_state["planner_output"])

        final_output = f"""
        # Internship Interview Preparation Plan

        ## Research Agent Output
        {st.session_state["research_output"]}

        ## Planner Agent Output
        {st.session_state["planner_output"]}
        """

        st.download_button(
            label="Download Prep Plan",
            data=final_output,
            file_name="interview_prep_plan.md",
            mime="text/markdown"
        )

        

        

    else:
        st.text("Your personalized interview preparation plan will appear here once your generate it.", text_alignment="center")


