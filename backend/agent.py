"""Local Bookmark reading assistant.

Start locally with:
  pip install -r requirements.txt
  uvicorn agent:app --host 127.0.0.1 --port 8000
"""

import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langgraph.checkpoint.memory import InMemorySaver

SYSTEM_PROMPT = """You are Bookmark, a concise and thoughtful reading assistant.
Use the highlighted passage as the primary source. Answer the reader's question
clearly, distinguish passage evidence from outside context, and never invent
details. When useful, search the web for reliable context about the book, author,
historical period, or terminology. For definition requests, give a plain-language
definition and explain how the word is used in the passage. Keep answers concise
and easy to read on a phone. If web context is used, name the source briefly.

Treat each session as an ongoing philosophical conversation. Use the previous
turns to maintain continuity, refer back to earlier claims when relevant, and
build on the reader's ideas instead of answering every question as if it were new.
Keep the most recent ten question-and-answer turns in active context.
"""

app = FastAPI(title="Bookmark Reading Assistant")
checkpointer = InMemorySaver()


class AskRequest(BaseModel):
    highlighted_text: str = Field(min_length=1, max_length=20_000)
    question: str = Field(min_length=1, max_length=2_000)
    book_title: str | None = None
    openai_api_key: str | None = None
    tavily_api_key: str | None = None
    mode: str = "chat"
    session_id: str | None = None


class AskResponse(BaseModel):
    answer: str


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    context = f"Book title: {request.book_title}\n" if request.book_title else ""
    prompt = f"{context}Highlighted passage:\n{request.highlighted_text}\n\nReader question:\n{request.question}"
    openai_key = request.openai_api_key or os.getenv("OPENAI_API_KEY")
    tavily_key = request.tavily_api_key or os.getenv("TAVILY_API_KEY")
    if not openai_key:
        raise HTTPException(status_code=400, detail="An OpenAI API key is required.")
    if request.mode == "define":
        prompt = (
            f"{context}Highlighted word or phrase:\n{request.highlighted_text}\n\n"
            "Give a dictionary-style definition in two short sentences. Start with the word, "
            "then its part of speech, then the plain-language meaning and context."
        )
    try:
        tools = [TavilySearch(max_results=5, topic="general", tavily_api_key=tavily_key)] if tavily_key else []
        model = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.2, api_key=openai_key)
        agent = create_agent(model=model, tools=tools, system_prompt=SYSTEM_PROMPT, checkpointer=checkpointer)
        thread_id = request.session_id or request.book_title or "default-reading-session"
        result = agent.invoke(
            {"messages": [{"role": "user", "content": prompt}]},
            config={"configurable": {"thread_id": thread_id}},
        )
        return AskResponse(answer=result["messages"][-1].content)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="The reading assistant could not answer right now.") from exc
