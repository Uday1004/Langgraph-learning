from langchain_core.tools import tool
# @tool, it converts a python function into a tool that can be used by LLM 
from langchain_core.vectorstores import InMemoryVectorStore
# for now use, store the policy data in RAM location for search, emmbenidng store in vector. in the actual project pgvector,chroma use
from langchain_ollama import ChatOllama, OllamaEmbeddings
# chatOllama - call the ollama model, OllamaEmbeddings - nomic-embed-text se text ko vector banata hai 
from langgraph.graph import StateGraph, MessagesState, START
# graph, uski state (ab tak humne state hath se likhi this ab hum state MessageState me define karege taki annoted ki jarurat na pade), aur shuruaat
from langgraph.prebuilt import ToolNode, tools_condition
# ToolNode - run the tool that asked from LLM, tools_condition - check whether tool is asked or not, 
# we did not import END because tools_condition return itself


OLLAMA_URL = "http://100.66.38.105:11434"
# ollama call url


policies = [
    "Return policy: A phone can be returned within 7 days of delivery. 10 percent of the price is deducted.",
    "Warranty policy: Every phone has a 1 year warranty. Water damage is not covered.",
    "Delivery policy: Delivery takes 3 to 5 days. Delivery is free above 500 rupees.",
]
# Policy ka data - dummy

orders = {
    45: {"item": "Samsung phone", "price": 20000, "status": "delivered 5 days ago"},
    46: {"item": "Phone cover", "price": 300, "status": "on the way"},
}
# kinhi 2 order ki details jo maybe db me retrieve hogi

embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_URL)
# embeding ke liye ollama ke model ko call karna

vector_store = InMemoryVectorStore(embeddings)
# khaali store banaya, aur use embedding model de diya. Ab vector wo khud banwa lega.

vector_store.add_texts(policies)
# teeno policies ke vector banakar RAM mein save karta hai.


#Har tool normal Python function hai, bas upar @tool laga hai. LLM ko andar ka code nahi dikhta, sirf naam, docstring aur arguments dikhte hain.
@tool
#@tool lagane ke bad functino ab function nahi rhta he, wo object ban jata he or hum isse .name, .description, .args nikal skte he jo is object ke jese function ka nam, docstring, arguments. for ex. print(get_order.name)
def search_policy(query: str) -> str:
    """Search the shop policy for return, warranty and delivery rules.
    query is required. It is a short search text, for example: return policy"""
    #Docstring ("""..."""): function ki pehli line mein likha text, jo batata hai ki tool kya karta hai. LLM ise padhkar decide karta hai ki ye tool kab chahiye.
    docs = vector_store.similarity_search(query, k=1)
    # user ke puche gaye sawaal ke words ko vector kakrke, yaha policies ka vector he waha se match karta he or answer uthata he
    return docs[0].page_content
# policy search ka tool function

@tool
def get_order(order_id:int) -> str:
    """Get the item, price and status of an order by its order id."""
    if order_id not in orders:
        return "order not found"
    order = orders[order_id]
    return f"Item: {order['item']}, Price: {order['price']}, Status: {order['status']}"

@tool
def calculate_refund(order_id:int)->str:
    """Calculate how much money the customer gets back if they return an order."""
    if order_id not in orders:
        return "Order not found"
    price = orders[order_id]["price"]
    deduction = price * 10 // 100
    refund = price - deduction
    return f"Price: {price}, Deduction: {deduction}, Refund: {refund} rupees"

tools = [search_policy, get_order, calculate_refund]


#ab llm ko 2 cheezei deni he, tools ki list and system prompt

llm = ChatOllama(model="qwen2.5:3b", base_url=OLLAMA_URL, temperature=0)
# LLM model call, day3 wala

llm_with_tools = llm.bind_tools(tools)
# bind_tools(tools): har call ke saath teeno tools ke naam, docstring aur args bhi bhejta hai. llm khud nahi badalta, naya llm_with_tools milta hai.

SYSTEM_PROMPT = """You are a friendly mobile shop assistant.

Tools:
Use search_policy for return, warranty and delivery rules.
Use get_order when the customer gives an order id.
Use calculate_refund when the customer asks how much money they will get back.
Never guess. Answer only from tool results. If the customer does not give an order id, ask for it. Never make up an order id.

Reply style:
Talk directly to the customer in a warm and polite tone.
Answer only what the customer asked. Do not add extra details.
Keep it to one or two short sentences.
Write prices like Rs. 300.

Example:
Customer: Where is my order 12?
Reply: Your charger order is on the way! It will reach you soon."""

# reply = llm_with_tools.invoke([
#     {"role":"system", "content":SYSTEM_PROMPT},
#     {'role':"user", "content":"what is 7 days refund policy?"}
# ])
#llm se sirf tool choose karne ko poocha kyu ki wo abhi tak orders ya policy ko nahi padh raha he isiliye reply.content khali aata he

# print("content:", reply.content)
# print("tool_calls:", reply.tool_calls)

def llm_node(state):
    system_msg = {'role':"system","content":SYSTEM_PROMPT}
    messages = [system_msg] + state["messages"]
    reply = llm_with_tools.invoke(messages)
    return {"messages": [reply]}
# ek fixed structure de diya, system_msg ne rule set kr diya tool chunne ke liye prompt and user se puche sawal state ke message me bana  rakh diye


# test_state = {"messages": [{"role": "user", "content": "Where is my order 46?"}]}
# result = llm_node(test_state)
# print(result["messages"][0].tool_calls)


# START → llm ─┬─ tool maanga ──▶ tools ──┐
#          ▲   │                          │
#          └───┼──────────────────────────┘
#              └─ nahi maanga ──▶ END

builder = StateGraph(MessagesState)
# bani banayi State class, hath se message: argument nahi dena or nahi annoted laga kar use karna taki pchle message ki copy ho, messageState ye sb khud dekh leta he

builder.add_node('llm', llm_node)
builder.add_node("tools", ToolNode(tools))
#ToolNode LLM ki request padhkar asli Python function chalata hai, aur result ko message banakar messages mein jodne ke liye lautata hai.


builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", tools_condition)
# tools_condition: tool maanga toh "tools", warna END. Isliye node ka naam "tools" hi rakhna hai.
builder.add_edge("tools", "llm")
# result wapas LLM ko. Loop isi line se banta hai.

graph = builder.compile()

# start = {"messages": [{"role": "user", "content": "Let me know the status of my order"}]}
# result = graph.invoke(start, {"recursion_limit": 10})
# recursion_limit: 10 steps mein khatam na ho toh error dekar rok deta hai.
# print(result["messages"])
# print(result['messages'][-1].content)

# ----------------------------------------------------------------------------------

if __name__=="__main__":
     
    question = input("\nYou: ")
    
    
    start = {"messages": {"role":"user", "content":question}}
    result = graph.invoke(start, {'recursion_limit':10})

    # msg = result['messages']
    # for msg in result["messages"]:
    #     msg.pretty_print()
        
            
                

    print(result['messages'][-1].content)