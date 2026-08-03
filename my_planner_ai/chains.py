"""
chains.py
---------
This file demonstrates LangChain Expression Language (LCEL).

WHAT CHANGED FROM THE OLD APPROACH?
Before (in main.py), we called .invoke() twice, manually:

    formatted_prompt = prompt_template.invoke(user_data)
    response = chat_model.invoke(formatted_prompt)
    text = response.content

With LCEL, we build ONE object that represents that entire pipeline using
the `|` (pipe) operator, then call .invoke() ONCE on the whole thing:

    chain = prompt_template | chat_model | StrOutputParser()
    text = chain.invoke(user_data)

WHY IS THIS BETTER?
- Less boilerplate: one .invoke() call instead of two, and no manual
  ".content" extraction.
- Every chain is itself a Runnable, so it automatically gets .stream()
  (token-by-token output) and .batch() (run many inputs at once) for
  free, without extra code.
- Chains compose: you can pipe a chain into ANOTHER Runnable (a second
  prompt, a router, a formatter) just as easily as you piped the first
  two pieces together.

WHAT IS StrOutputParser()?
Ordinarily chat_model.invoke() returns an AIMessage object, and you have
to read .content to get the actual text. StrOutputParser() is a small
Runnable that sits at the end of the chain and automatically extracts
that string for you, so chain.invoke() returns plain text directly.
"""

from langchain_core.output_parsers import StrOutputParser
from prompts import PROMPTS
from model import chat_model

output_parser = StrOutputParser()

# Build one LCEL chain per coaching mode by piping:
#   PromptTemplate -> Chat Model -> StrOutputParser
#
# `template | chat_model | output_parser` reads left-to-right:
# the user's dict of answers flows into `template`, the formatted
# prompt that comes out flows into `chat_model`, and the AIMessage
# that comes out of that flows into `output_parser`, which hands back
# a plain string.
CHAINS = {
    prompt_key: template | chat_model | output_parser
    for prompt_key, template in PROMPTS.items()
}


def run_chain(prompt_key: str, user_data: dict) -> str:
    """
    Looks up the right LCEL chain and runs it in a single .invoke() call.
    This replaces the old two-step run_coaching_workflow() function.
    """
    chain = CHAINS[prompt_key]
    return chain.invoke(user_data)