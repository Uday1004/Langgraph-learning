import operator
# operator: Python ka built-in module, jisme +, - jaise operators function ke roop mein milte hain. operator.add(a, b) ka matlab a + b, aur do lists ke liye iska matlab dono ko jodna.
from typing import TypedDict, Annotated
# Annotated: kisi type ke saath extra jaankari (label) chipkaane ka Python tareeka. Python is label ko ignore karta hai, par LangGraph ise reducer ki tarah padhta hai.
from langgraph.graph import StateGraph,START,END

MAX_TRIES = 3

class State(TypedDict):
    works_on_try: int                        # kaunsi koshish mein payment hoga (testing ke liye)
    tries: int
    paid: bool
    logs: Annotated[list, operator.add] 
    # logs: list
    #insted of annoted list of logs, just apply list, state will clear previous logs and attach new

def pay_node(state):
    tries = state['tries'] + 1
    # if we do not add the +1 then graphRecusion error occure because stop condition does not matching
    # tries = state['tries']
    paid = False
    if tries >= state['works_on_try']:
        paid = True
    return {"paid":paid, "tries":tries, "logs": [f"try {tries}: paid={paid}"]}

def success_node(state):
    return {"logs": ["payment ho gaya"]}


def failed_node(state):
    return {"logs": ["payment nahi hua"]}

# this is the routing function who takes the decision which node will pick/run
def check_payment(state):
    if state["paid"]:
        return "success"
    if state["tries"] < MAX_TRIES:
        return "pay"                         # LOOP: wapas pay par
    return "failed"


builder = StateGraph(State)

# add node 
builder.add_node("pay",pay_node)
builder.add_node("success",success_node)
builder.add_node("failed",failed_node)

# add edges

builder.add_edge(START, "pay")
#conditional edge - iske 3 parameter hote: source node (kis node ke bad condition check karni he), condition path/function (konsa function bethega condition handle karne ko), path_map (agle nodes, wo node jaha graph ja sakta he) 
builder.add_conditional_edges("pay", check_payment, ["success", "pay", "failed"]) 
builder.add_edge("success", END)
builder.add_edge("failed", END)

graph = builder.compile()

if __name__ == "__main__":
    for number in [1, 2, 5]:
        print("\nworks_on_try =", number)
        result = graph.invoke({"works_on_try": number, "tries": 0, "paid": False, "logs": []})
        for line in result["logs"]:
            print("  ", line)
        graph_png = graph.get_graph().draw_mermaid_png()
        with open('day2_graph.png', "wb") as f:
            f.write(graph_png)
        print(graph.get_graph().draw_mermaid())