"""
model.py
--------
This file is responsible for ONE thing: giving the rest of the app
a ready-to-use LangChain Chat Model.

WHAT IS A "CHAT MODEL" IN LANGCHAIN?
LangChain wraps different AI providers (OpenAI, Groq, Anthropic, etc.)
behind a common interface called a "Chat Model". Instead of learning the
exact request format for every provider's raw API, you learn ONE
interface:

    model.invoke(some_prompt)  -> returns an AIMessage with .content

Today it's Groq. Tomorrow you could switch to a different provider by
changing a few lines here, and every other file (main.py, prompts.py,
streamlit_app.py) would not need to change at all. That's the whole
point of the abstraction.
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# load_dotenv() reads the .env file in this folder and copies its
# variables (like GROQ_API_KEY) into the environment, so we never
# have to write the key directly in Python code.
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
print("DEBUG - key loaded:", api_key)
if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Make sure you created a .env file "
        "with GROQ_API_KEY=your_key_here"
    )

# This is the actual LangChain Chat Model object.
# - model: which Groq-hosted model to use
# - temperature: 0 = focused/consistent, 1 = more creative/random
chat_model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.4,
)
