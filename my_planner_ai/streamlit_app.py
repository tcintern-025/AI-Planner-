"""
streamlit_app.py
----------------
A simple Streamlit frontend for the same AI Personal Growth Coach.

IMPORTANT: this file does NOT duplicate any LangChain logic. It imports
the exact same `PROMPTS` dict and `chat_model` from prompts.py/model.py
that main.py (the CLI version) uses. Only the way we COLLECT input and
DISPLAY output changes (text boxes instead of terminal input()).

The LangChain workflow is identical to the CLI version:

    formatted_prompt = prompt_template.invoke(user_data)
    response = chat_model.invoke(formatted_prompt)
    st.write(response.content)
"""

import streamlit as st
from chains import CHAINS


# Each mode maps to:
#   - the prompt_key used to look up the right PromptTemplate
#   - a list of (field_key, label) pairs to render as text inputs
#   - any extra fixed values to merge in (e.g. "period" for reflection)
MODES = {
    "Daily Planning": {
        "prompt_key": "daily_planner",
        "fields": [
            ("responsibilities", "What are today's responsibilities?"),
            ("priorities", "What are your priorities?"),
            ("fixed_commitments", "What fixed commitments do you have?"),
            ("available_time", "How much free time do you have?"),
        ],
        "extra": {},
    },
    "Habit Building": {
        "prompt_key": "habit",
        "fields": [
            ("habit", "What habit do you want to build?"),
            ("reason", "Why is it important?"),
            ("obstacle", "What is currently stopping you?"),
            ("available_time", "How much time can you realistically give it?"),
        ],
        "extra": {},
    },
    "Goal Setting": {
        "prompt_key": "goal",
        "fields": [
            ("goal", "What is your goal?"),
            ("reason", "Why does this goal matter to you?"),
            ("problem", "What's getting in the way?"),
            ("available_time", "How much time/resources do you realistically have?"),
        ],
        "extra": {},
    },
    "Study Planning": {
        "prompt_key": "study",
        "fields": [
            ("study_subject", "What are you studying?"),
            ("current_level", "What is your current level?"),
            ("goal", "What is your goal?"),
            ("available_time", "How much time do you have per day?"),
        ],
        "extra": {},
    },
    "Deen & Life Balance": {
        "prompt_key": "deen",
        "fields": [
            ("goal", "What religious/personal goals are you trying to maintain?"),
            ("responsibilities", "What other responsibilities do you have?"),
            ("problem", "What is currently difficult to balance?"),
        ],
        "extra": {},
    },
    "Routine Building": {
        "prompt_key": "routine",
        "fields": [
            ("current_habits", "What do you want your routine to include? (list everything)"),
            ("problem", "Why do you keep failing to follow it?"),
            ("available_time", "How much time do you realistically have per day?"),
        ],
        "extra": {},
    },
    "Daily Reflection": {
        "prompt_key": "reflection",
        "fields": [
            ("went_well", "What went well?"),
            ("went_badly", "What went badly?"),
            ("accomplished", "What did you accomplish?"),
            ("improve", "What do you want to improve?"),
        ],
        "extra": {"period": "day"},
    },
    "Weekly Reflection": {
        "prompt_key": "reflection",
        "fields": [
            ("went_well", "What went well?"),
            ("went_badly", "What went badly?"),
            ("accomplished", "What did you accomplish?"),
            ("improve", "What do you want to improve?"),
        ],
        "extra": {"period": "week"},
    },
}


def stream_chain(prompt_key: str, user_data: dict):
    """
    Runs the LCEL chain with .stream() instead of .invoke().

    .invoke() waits for the FULL response before returning anything.
    .stream() yields the response piece by piece as the model generates
    it, which is why chat apps feel like they're "typing" the answer.
    Every LCEL chain gets this for free - no extra code needed beyond
    building the chain with `|` in chains.py.
    """
    chain = CHAINS[prompt_key]
    for chunk in chain.stream(user_data):
        yield chunk


def main():
    st.set_page_config(page_title="AI Personal Growth Coach", page_icon="🌱")

    st.title("🌱 AI Personal Growth Coach")
    st.caption(
        "Practical, personalized planning — powered by LangChain "
        "(PromptTemplate + Chat Model + invoke())."
    )

    mode_name = st.sidebar.radio("What would you like help with?", list(MODES.keys()))
    mode = MODES[mode_name]

    st.subheader(mode_name)

    # Render one text area per field, remembering the answer in a dict
    user_data = dict(mode["extra"])  # start with any fixed extra values
    with st.form(key=f"form_{mode_name}"):
        for field_key, label in mode["fields"]:
            user_data[field_key] = st.text_area(label, key=f"{mode_name}_{field_key}")
        submitted = st.form_submit_button("Get coaching")

    if submitted:
        if not any(user_data.get(k, "").strip() for k, _ in mode["fields"]):
            st.warning("Please fill in at least one field before submitting.")
            return

        st.markdown("### Your AI Coach")
        try:
            # st.write_stream consumes our generator chunk by chunk and
            # renders it live, word by word, as it arrives.
            st.write_stream(stream_chain(mode["prompt_key"], user_data))
        except Exception as error:
            st.error(f"Something went wrong calling the model: {error}")


if __name__ == "__main__":
    main()