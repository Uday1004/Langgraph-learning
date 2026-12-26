from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
import operator

STOCK = {'pizza':3, 'coke':5, 'fries':2}

class State(TypedDict):
    order_item: list
    tries:int
    paid:bool
    max_tries:int
    worked_at:int
    logs: Annotated[list,operator.add]

def add_to_cart(state):
    names = []
    for item in state['order_item']:
        names.append(f"{item['count']} {item['name']}")
    return {"logs": ["cart mein add hua: " + ", ".join(names)]}


def check_inventory(state):
    for item in state['order_item']:
        if item['name'] not in STOCK:
            return 'out_of_stock'
        if STOCK[item['name']] < item['count']:
            return 'out_of_stock'
    return 'stock_reserve'


def stock_reserve(state):
    new_logs = []
    for item in state['order_item']:
        STOCK[item['name']] = STOCK[item['name']] - item['count']
        new_logs.append(f"{item['count']} {item['name']} reserve hua, bacha: {STOCK[item['name']]}")
    return {"logs": new_logs}


def payment(state):
    tries = state['tries'] + 1
    paid = False
    if tries >= state['worked_at']:
        paid = True
    return {"tries": tries, "paid": paid, "logs": [f"payment koshish {tries}: paid={paid}"]}

def check_payment(state):
    if state['paid']:
        return 'payment_success'
    if state['tries'] < state['max_tries']:
        return 'payment'
    return 'payment_failed'

def payment_success(state):
    return {"logs": [f"payment has completed and order - {state['order_item']} will be ready soon !"]}

def payment_failed(state):
    for item in state['order_item']:
        STOCK[item['name']] = STOCK[item['name']] + item['count']
    return {"logs": [f"payment has failed and order - {state['order_item']} has been canceled, please try again !"]}

def out_of_stock(state):
    return{"logs": [f"out of stock - {state['order_item']} is not available, please try again !"]}


builder = StateGraph(State)

builder.add_node('add_to_cart', add_to_cart)
builder.add_node('stock_reserve', stock_reserve)
builder.add_node('payment', payment)
builder.add_node('payment_success', payment_success)
builder.add_node('payment_failed', payment_failed)
builder.add_node('out_of_stock', out_of_stock)


builder.add_edge(START,"add_to_cart")
builder.add_conditional_edges("add_to_cart",check_inventory, ["out_of_stock","stock_reserve"])
builder.add_edge('stock_reserve', "payment")
builder.add_conditional_edges('payment',check_payment,['payment_failed',"payment_success","payment"])
builder.add_edge('payment_success',END)
builder.add_edge('payment_failed',END)
builder.add_edge('out_of_stock',END)

graph = builder.compile()

if __name__=="__main__":
    # graph ka flowchart PNG file mein save karo
    png_bytes = graph.get_graph().draw_mermaid_png()
    with open("food_order_graph.png", "wb") as file:
        file.write(png_bytes)

    tests = [
        # success: pehli koshish mein payment
        {"order": [{"name": "pizza", "count": 2}, {"name": "coke", "count": 1}], "worked_at": 1},
        # out of stock: pasta hai hi nahi
        {"order": [{"name": "pizza", "count": 1}, {"name": "pasta", "count": 1}], "worked_at": 1},
        # payment failed: 3 koshish ke baad bhi nahi hua
        {"order": [{"name": "fries", "count": 2}], "worked_at": 5},
    ]

    for test in tests:
        print("\n========== order:", test["order"], "| worked_at:", test["worked_at"])
        result = graph.invoke({
            "order_item": test["order"],
            "tries": 0,
            "paid": False,
            "max_tries": 3,
            "worked_at": test["worked_at"],
            "logs": [],
        })
        for line in result['logs']:
            print("  ", line)
        print("   STOCK ab:", STOCK)
