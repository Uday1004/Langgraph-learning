from typing import Literal, TypedDict
from pydantic import BaseModel
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://100.66.38.105:11434",
    temperature=0,
)


# LLM ko isi shape mein jawab dena hai
class Category(BaseModel):
    category: Literal["complaint", "question", "greeting"]


category_llm = llm.with_structured_output(Category)


class State(TypedDict):
    message: str
    category: str
    answer: str


def classify_node(state):
    result = category_llm.invoke([
        {"role": "system", "content": "Classify the customer message as complaint or question or greeting."},
        {"role": "user", "content": state["message"]},
    ])
    return {"category": result.category}


def complaint_node(state):
    result = llm.invoke([
        {"role": "system", "content": "Apologize to the customer in one short sentence. Reply in the same language as the customer."},
        {"role": "user", "content": state["message"]},
    ])
    return {"answer": result.content}


def question_node(state):
    result = llm.invoke([
        {"role": "system", "content": "Answer the question in one short sentence."},
        {"role": "user", "content": state["message"]},
    ])
    return {"answer": result.content}

def greeting_node(state):
    result = llm.invoke([
        {"role": "system", "content": "Give a polite response to the customer."},
        {"role": "user", "content": state["message"]},
    ])
    return {"answer": result.content}


def choose_path(state):
    if state["category"] == "complaint":
        return "complaint_reply"
    if state["category"] == "greeting":
        return "greeting_reply"
    return "question_reply"


builder = StateGraph(State)
builder.add_node("classify", classify_node)
builder.add_node("complaint_reply", complaint_node)
builder.add_node("question_reply", question_node)
builder.add_node("greeting_reply", greeting_node)

builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", choose_path, ["complaint_reply", "question_reply", "greeting_reply"])
builder.add_edge("complaint_reply", END)
builder.add_edge("question_reply", END)
builder.add_edge("greeting_reply", END)
graph = builder.compile()


if __name__ == "__main__":
    for message in ["mera order abhi tak nahi aaya?", "Hello my name is uday"]:
        result = graph.invoke({"message": message})
        print("\n>>>", message)
        print("category:", result["category"])
        print("answer:", result["answer"])
