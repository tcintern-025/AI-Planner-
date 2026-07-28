# AI Personal Growth Planner & Coach

A beginner-friendly LangChain project: a CLI-based AI coach that helps you
plan your day, build habits, set goals, study, balance Deen with life, build
routines, and reflect — with practical, personalized advice instead of
generic motivational quotes.

This project was built specifically to learn and demonstrate **core
LangChain concepts**: Chat Models, Prompt Templates, and `.invoke()`.

---

## Purpose

Most "AI motivation" tools just spit out generic quotes. This one is
different: it asks you real questions about your situation (your goals,
your obstacles, your available time) and uses that context to give
realistic, personalized suggestions — including telling you when your plan
is overloaded and needs to be simplified.

---

## Features

- Simple terminal menu with 8 coaching modes:
  1. Daily Planning
  2. Habit Building
  3. Goal Setting
  4. Study Planning
  5. Deen & Life Balance
  6. Routine Building
  7. Daily Reflection
  8. Weekly Reflection
- Each mode asks a short set of relevant questions.
- Your answers are passed into a dedicated LangChain `PromptTemplate`.
- The formatted prompt is sent to a LangChain Chat Model via `.invoke()`.
- The AI's response is printed clearly in the terminal.
- A loop lets you use multiple modes in one session until you choose `0` to exit.

---

## LangChain Concepts Demonstrated

### 1. Chat Models
A **Chat Model** is LangChain's standard interface for talking to an LLM
(OpenAI, in this case). Instead of learning OpenAI's raw API shape, you
learn one interface — `model.invoke(prompt)` — that would work the same
way even if you swapped in a different provider later. This project
initializes its Chat Model once, in `model.py`.

### 2. Prompt Templates
A **PromptTemplate** (here, `ChatPromptTemplate`) is a reusable "fill in
the blanks" prompt. Rather than gluing strings together with f-strings,
you define placeholders like `{goal}` and `{problem}` once, then plug in
real values every time a user runs the app. This project defines 7
separate templates in `prompts.py` — one per coaching mode — each with
clear instructions for how the AI should behave.

### 3. `.invoke()`
`.invoke()` is called twice in this app's workflow, and both times it
means "run this step and give me the result":

```python
# Step 1: fill the template's placeholders with the user's answers
formatted_prompt = prompt_template.invoke(user_data)

# Step 2: send the formatted prompt to the LLM and get a response back
response = chat_model.invoke(formatted_prompt)

print(response.content)
```

- `prompt_template.invoke(user_data)` takes a dictionary of your answers
  and returns a fully formatted prompt (ready-to-send chat messages).
- `chat_model.invoke(formatted_prompt)` takes that formatted prompt,
  sends it to the LLM, and returns an `AIMessage` object. `.content` is
  the actual text reply.

### 4. Basic LangChain Workflow

```
User Input
    ↓
PromptTemplate
    ↓
Formatted Prompt
    ↓
Chat Model
    ↓
.invoke()
    ↓
AI Response
```

This exact flow happens in `run_coaching_workflow()` inside `main.py`.

---

## Architecture / Project Structure

```
personal-growth-coach/
├── main.py            # CLI menu, input collection, runs the workflow
├── model.py            # Loads .env and creates the LangChain Chat Model
├── prompts.py          # All PromptTemplates, one per coaching mode
├── .env                # Your API key (never commit this)
├── .gitignore          # Keeps .env and Python junk out of git
├── requirements.txt    # Dependencies
└── README.md
```

**File responsibilities:**

- **`model.py`** — Loads `OPENAI_API_KEY` from `.env` and creates one
  shared `ChatOpenAI` instance. This is the only file that knows how the
  model is configured.
- **`prompts.py`** — Defines every `ChatPromptTemplate` (Habit Coach,
  Daily Planner, Goal Coach, Study Coach, Deen & Life Balance Coach,
  Routine Builder, Reflection Coach) and exposes them through a `PROMPTS`
  dictionary.
- **`main.py`** — Shows the menu, asks mode-specific questions, and runs
  the `PromptTemplate → Chat Model → invoke()` workflow, then prints the
  result. Loops until the user exits.

---

## Direct API vs LangChain

**Direct API approach:**
```
User → API call (provider-specific format) → Model → Response
```
Every prompt is a raw string you build by hand, tied to one provider's
exact request/response shape.

**LangChain approach:**
```
User
 ↓
PromptTemplate   (reusable, variable-based, provider-agnostic)
 ↓
Chat Model       (a consistent interface across providers)
 ↓
invoke()
 ↓
Response
```

Prompt Templates make it trivial to support 7 different coaching modes
without duplicating string-building logic, and the Chat Model interface
means switching providers later wouldn't require rewriting `main.py`.

---

## Installation

```bash
# 1. Clone or download the project, then move into it
cd personal-growth-coach

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Environment Variable Setup

Open `.env` and replace the placeholder with your real OpenAI API key:

```
OPENAI_API_KEY=your_api_key_here
```

`.env` is already listed in `.gitignore`, so it will never be committed.

## How to Run

```bash
python main.py
```

## Example Interaction

```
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

Choose an option: 6
What do you want your routine to include? (list everything)
> Study 4 hours, read Quran, exercise, learn AI engineering, attend university, read books
Why do you keep failing to follow it?
> I keep burning out after 2-3 days
How much time do you realistically have per day?
> Maybe 2-3 hours outside university

Thinking through your situation...

========================================
           YOUR AI COACH
========================================

Your current routine is overloaded for the time you actually have.
Trying to run six new commitments alongside university is why it keeps
collapsing after a few days.

Recommended priorities (start here):
1. AI Engineering — 60 minutes
2. Quran reading — 15 minutes
3. Exercise — 20 minutes

Everything else (extra study, extra books) can return gradually once
these three are consistent for two weeks straight.

Your minimum habit on a bad day: study for at least 20 minutes.

If you miss a day: resume the next day. Don't try to "make up" for it —
just continue the routine as if nothing happened.
```

---

## How Each Requirement Is Satisfied

| Requirement | Where it's satisfied |
|---|---|
| Accept user input from CLI | `main.py` — menu + `ask()` prompts |
| Prompt Templates with variables | `prompts.py` — 7 `ChatPromptTemplate`s using `{goal}`, `{problem}`, etc. |
| No hardcoded user input in prompts | All answers are collected into dicts and passed to `.invoke(user_data)` |
| LangChain Chat Model | `model.py` — `ChatOpenAI` instance |
| API key via `.env`, never hardcoded | `.env` + `load_dotenv()` in `model.py` |
| Explicit `.invoke()` workflow | `run_coaching_workflow()` in `main.py` shows both invoke calls |
| AI response printed clearly | `print_response()` in `main.py` |
| Deen mode doesn't act as a scholar | `deen_prompt` in `prompts.py` explicitly instructs the AI to defer rulings to a qualified scholar |
| Simple, beginner-friendly structure | Only 3 Python files, no frameworks, no database, no agents |

---

## Git Commands to Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: AI Personal Growth Planner & Coach"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/personal-growth-coach.git
git push -u origin main
```

(`.env` will not be pushed — it's excluded via `.gitignore`.)

---

## Future Improvements

- Save reflections/habits to a local file or database to track progress over time
- Add memory so the coach remembers past sessions
- Add a simple web frontend
- Turn coaching modes into LangChain Agents for more dynamic conversations
- Add retrieval (RAG) over personal notes or Islamic study material (with proper scholarly sourcing)