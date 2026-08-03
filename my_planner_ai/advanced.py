"""
advanced.py
-----------
Two "advanced" LCEL patterns, built on top of your existing chains.py:

1. MODEL FALLBACKS
   If your primary model (Groq) fails - rate limit, outage, bad key -
   LangChain can automatically retry the same request on a backup model
   instead of crashing. This is done with `.with_fallbacks([...])`, and
   it works on ANY Runnable, including a Chat Model.

2. RunnableParallel - RUNNING THINGS SIDE BY SIDE
   RunnableParallel lets you run multiple Runnables against the SAME
   input at the same time, and get all their outputs back together as a
   dict. Here we use it to run the same coaching prompt through two
   different models and compare the answers - useful for judging which
   model gives better advice for your use case.

Both patterns are just more Runnables being combined with the same `|`
and dict-based composition you already used in chains.py. Nothing here
is a new mental model - it's the same LCEL building blocks.
"""

import os
from dotenv import load_dotenv
from langchain_core.runnables import RunnableParallel
from langchain_core.output_parsers import StrOutputParser

from prompts import PROMPTS
from model import chat_model  # your existing Groq chat model

load_dotenv()

output_parser = StrOutputParser()


# ---------------------------------------------------------------------
# 1. FALLBACKS
# ---------------------------------------------------------------------
# We only wire up a fallback if a Gemini key is actually available, so
# this file doesn't break for anyone who hasn't set one up yet.
_google_key = os.getenv("GOOGLE_API_KEY")

if _google_key:
    from langchain_google_genai import ChatGoogleGenerativeAI

    backup_model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.4,
    )

    # If chat_model (Groq) raises an error, LangChain automatically
    # retries the exact same call on backup_model (Gemini) instead of
    # letting the exception bubble up to the user.
    resilient_chat_model = chat_model.with_fallbacks([backup_model])
else:
    # No backup configured - just use the primary model as-is.
    resilient_chat_model = chat_model


def get_resilient_chain(prompt_key: str):
    """
    Same idea as chains.py's CHAINS dict, but built on the model that
    has a fallback attached. Use this instead of chains.CHAINS when you
    want automatic failover.
    """
    template = PROMPTS[prompt_key]
    return template | resilient_chat_model | output_parser


# ---------------------------------------------------------------------
# 2. RunnableParallel - compare the SAME prompt across two models
# ---------------------------------------------------------------------
def compare_across_models(prompt_key: str, user_data: dict) -> dict:
    """
    Runs the same coaching prompt through Groq and Gemini at the same
    time (LangChain sends both requests concurrently, not one after
    the other), and returns both answers together.

    Returns a dict like:
        {"groq": "...advice...", "gemini": "...advice..."}

    If GOOGLE_API_KEY isn't set, only "groq" will be present.
    """
    template = PROMPTS[prompt_key]

    branches = {
        "groq": template | chat_model | output_parser,
    }

    if _google_key:
        branches["gemini"] = template | backup_model | output_parser

    # RunnableParallel takes a dict of Runnables. Calling .invoke() on it
    # runs every branch against the SAME input and returns a dict of
    # their individual outputs, keyed the same way.
    comparison_chain = RunnableParallel(**branches)

    return comparison_chain.invoke(user_data)


# ---------------------------------------------------------------------
# Demo - run this file directly to see both patterns in action:
#   python advanced.py
# ---------------------------------------------------------------------
if __name__ == "__main__":
    sample_input = {
        "habit": "reading Quran daily",
        "reason": "I want consistency in my worship",
        "obstacle": "I forget after a busy day",
        "available_time": "15 minutes",
    }

    print("Comparing 'habit' coaching across models...\n")
    results = compare_across_models("habit", sample_input)

    for model_name, advice in results.items():
        print(f"--- {model_name.upper()} ---")
        print(advice)
        print()