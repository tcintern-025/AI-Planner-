"""
main.py
-------
This is the entry point of the app. It is responsible for:
  - showing the menu
  - collecting the user's answers for whichever mode they pick
  - running the core LangChain workflow:

        User Input
            |
        PromptTemplate.invoke(user_data)   -> builds the formatted prompt
            |
        chat_model.invoke(formatted_prompt) -> sends it to the LLM
            |
        response.content                    -> the AI's reply
            |
        print it to the user

  - looping so the user can ask for help multiple times before exiting

Nothing about OpenAI's raw API is used here directly. Everything goes
through LangChain's PromptTemplate and Chat Model interfaces so you can
see exactly how the two pieces connect.
"""

from chains import run_chain


MENU = """
========================================
      AI PERSONAL GROWTH COACH
========================================

What would you like help with?

1. Daily Planning
2. Habit Building
3. Goal Setting
4. Study Planning
5. Deen & Life Balance
6. Routine Building
7. Daily Reflection
8. Weekly Reflection

0. Exit
"""


def ask(question: str) -> str:
    """Small helper so every question is asked the same way."""
    return input(question + "\n> ").strip()


def collect_habit_inputs() -> dict:
    return {
        "habit": ask("What habit do you want to build?"),
        "reason": ask("Why is it important?"),
        "obstacle": ask("What is currently stopping you?"),
        "available_time": ask("How much time can you realistically give it?"),
    }


def collect_daily_planner_inputs() -> dict:
    return {
        "responsibilities": ask("What are today's responsibilities?"),
        "priorities": ask("What are your priorities?"),
        "fixed_commitments": ask("What fixed commitments do you have?"),
        "available_time": ask("How much free time do you have?"),
    }


def collect_goal_inputs() -> dict:
    return {
        "goal": ask("What is your goal?"),
        "reason": ask("Why does this goal matter to you?"),
        "problem": ask("What's getting in the way?"),
        "available_time": ask("How much time/resources do you realistically have?"),
    }


def collect_study_inputs() -> dict:
    return {
        "study_subject": ask("What are you studying?"),
        "current_level": ask("What is your current level?"),
        "goal": ask("What is your goal?"),
        "available_time": ask("How much time do you have per day?"),
    }


def collect_deen_inputs() -> dict:
    return {
        "goal": ask("What religious/personal goals are you trying to maintain?"),
        "responsibilities": ask("What other responsibilities do you have?"),
        "problem": ask("What is currently difficult to balance?"),
    }


def collect_routine_inputs() -> dict:
    return {
        "current_habits": ask("What do you want your routine to include? (list everything)"),
        "problem": ask("Why do you keep failing to follow it?"),
        "available_time": ask("How much time do you realistically have per day?"),
    }


def collect_reflection_inputs(period: str) -> dict:
    return {
        "period": period,
        "went_well": ask("What went well?"),
        "went_badly": ask("What went badly?"),
        "accomplished": ask("What did you accomplish?"),
        "improve": ask("What do you want to improve?"),
    }


# Maps a menu choice to (prompt_key, function that collects the inputs)
MODE_MAP = {
    "1": ("daily_planner", collect_daily_planner_inputs),
    "2": ("habit", collect_habit_inputs),
    "3": ("goal", collect_goal_inputs),
    "4": ("study", collect_study_inputs),
    "5": ("deen", collect_deen_inputs),
    "6": ("routine", collect_routine_inputs),
    "7": ("reflection", lambda: collect_reflection_inputs("day")),
    "8": ("reflection", lambda: collect_reflection_inputs("week")),
}


def print_response(text: str) -> None:
    print("\n========================================")
    print("           YOUR AI COACH")
    print("========================================\n")
    print(text)
    print()


def main():
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()

        if choice == "0":
            print("Take care. Small consistent steps beat big inconsistent ones.")
            break

        if choice not in MODE_MAP:
            print("Please choose a valid option from the menu.\n")
            continue

        prompt_key, collect_inputs = MODE_MAP[choice]
        user_data = collect_inputs()

        print("\nThinking through your situation...\n")
        try:
            ai_response = run_chain(prompt_key, user_data)
            print_response(ai_response)
        except Exception as error:
            print(f"\nSomething went wrong calling the model: {error}\n")


if __name__ == "__main__":
    main()