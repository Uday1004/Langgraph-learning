# **Kya banega:** text lo → `clean` node use saaf kare → `reply_step` node jawab banaye.

from typing import TypedDict
# Typeddict is a way to define what is the key and what will be the type of key in dict
from langgraph.graph import StateGraph, START,END
# StateGraph is a builder class in LangGraph that lets you make step-by-step AI workflows where every step reads from and updates one shared data box (called state).
# `START` aur `END` LangGraph ke do khaas nodes hain. `START` batata hai ki graph kahan se shuru hoga, aur `END` batata hai ki kahan khatam hoga.

class State(TypedDict):
    text:str
    reply:str


def clean_node(state):
    text = state['text'].strip().lower()
    return {"text":text}

def reply_node(state):
    reply = "you written " + state['text']
    return {'reply':reply}

def shout_node(state):
    reply = state['reply'].upper()
    return {"reply":reply}


builder = StateGraph(State)

# 1. Nodes jodo
builder.add_node('clean', clean_node)
builder.add_node('reply', reply_node)
builder.add_node('shout', shout_node)

# rasta banao (edges se rasta banega)
builder.add_edge(START, 'clean')
builder.add_edge('clean',"reply")
builder.add_edge('reply',"shout")
builder.add_edge("shout", END)

# chalane ke liye taiyyar
graph = builder.compile()

if __name__=="__main__":
    result = graph.invoke({"text": "HeLlO uDAy SLoNKi"})
    # .invoke() method ko run karne ke liye ya graph ko chalane ke liye use hota he
    print(result)
    graph_png = graph.get_graph().draw_mermaid_png()
    with open("day1_graph.png","wb") as file:
        file.write(graph_png)
    # graph ke png ko image me save karo 
    print(graph.get_graph().draw_mermaid())
    # Ye line tumhare graph ka flowchart banane ka text print karti hai. Isse graph chalta nahi, sirf uska naksha banta hai.



