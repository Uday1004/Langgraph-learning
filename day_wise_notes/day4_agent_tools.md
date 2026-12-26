# Day 4: Agent + Tools

## Setup

**1. Doosra laptop on karo** (Ollama wahi chalta hai). Phir apne laptop se check karo:

```powershell
curl.exe http://100.66.38.105:11434/api/tags
```

List mein `qwen2.5:3b` (sochne wala model) aur `nomic-embed-text` (embedding wala model) dono hone chahiye. `ConnectTimeout` aaye toh doosra laptop band hai ya so raha hai.

**2. Folder aur venv:**

```powershell
cd D:\Uday\Learning\practice\langgraph
venv\Scripts\activate
```

**3. Libraries** (aaj sirf `numpy` nayi hai, baaki pehle se install hain):

```powershell
# langgraph → graph banane ke liye. ToolNode, tools_condition aur MessagesState bhi isi se aate hain
pip install langgraph

# langchain-ollama → Python se Ollama ke model ko call karne ke liye (ChatOllama)
pip install langchain-ollama

# langchain-core → @tool decorator isi mein hai. langchain-ollama ke saath apne aap aata hai
pip install langchain-core

# numpy → InMemoryVectorStore isse vectors compare karta hai (kaunsa text sawaal se milta-julta hai)
pip install numpy
```

---

## 1. Agent

**Definition:** Agent wo graph hai jisme **LLM khud decide karta hai** ki agla step kya hoga: koi tool chalana hai ya seedha jawab dena hai.

Workflow (Day 3) mein LLM sirf category batata tha, aur raasta tumhara `if` chunta tha. Agent mein tum sirf tools dete ho. Kaunsa tool, kitni baar, aur kab rukna hai, ye LLM chunta hai.

```
Workflow:  LLM → "complaint"            → tumhara if → node
Agent:     LLM → "multiply chalao"      → tool chala → LLM → jawab
```

**Kab kya lein:** steps pehle se pata hain toh workflow (zyada bharosemand). Steps sawaal ke hisaab se badalte hain toh agent.

---

## 2. Tool

**Definition:** Tool ek normal Python function hai jise LLM naam aur arguments dekar **maang** sakta hai.

LLM sirf text banata hai. Use aaj ki date nahi pata, wo database nahi padh sakta, aur bade calculation mein galti karta hai. Ye kaam tool karta hai.

---

## 3. @tool

**Definition:** `@tool` ek decorator hai jo normal function ko LangChain tool bana deta hai. Decorator matlab function ke upar lagne wala wrapper (JS mein `const multiply = tool(fn)` jaisa).

```python
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b
```

LLM ko function ke andar ka code **nahi dikhta**. Use sirf teen cheezein dikhti hain:

- **Naam:** `multiply`
- **Docstring:** `"""Multiply two numbers."""`, yaani tool kya karta hai. Ye na ho toh `@tool` error deta hai.
- **Arguments aur unke type:** `a: int, b: int`

Isliye naam aur docstring saaf likho. LLM inhi ko padhkar tool chunta hai.

---

## 4. Tool Calling

**Definition:** Tool calling wo tareeka hai jisme LLM text ki jagah ek **request** lautata hai: kaunsa tool chalana hai aur kis argument ke saath.

**Sabse zaroori baat:** LLM tool khud nahi chalata. Wo sirf maangta hai. Chalata tumhara Python code hai.

```
1. Tum   → LLM : sawaal + tools ki list
2. LLM   → Tum : "multiply chalao, a=12, b=7"      (tool_calls)
3. Python      : multiply chala, 84 mila
4. Tum   → LLM : "result 84 hai"                   (tool message)
5. LLM   → Tum : "12 multiplied by 7 is 84."       (final jawab)
```

---

## 5. bind_tools() aur .tool_calls

**Definition:** `llm.bind_tools(tools)` LLM ka naya roop deta hai, jisme har call ke saath tools ki list bhi jaati hai.

```python
llm_with_tools = llm.bind_tools(tools)
result = llm_with_tools.invoke("What is 12 multiplied by 7?")

print(result.content)       # ''  (khaali, kyunki abhi jawab nahi hai)
print(result.tool_calls)    # [{'name': 'multiply', 'args': {'a': 12, 'b': 7}, 'id': '...', 'type': 'tool_call'}]
```

- Tool chahiye toh `.tool_calls` bhari hoti hai.
- Tool nahi chahiye toh `.tool_calls` khaali list hoti hai, aur jawab `.content` mein hota hai.

---

## 6. Tool Message

**Definition:** Tool message wo message hai jisme tool ka result LLM ko wapas bheja jaata hai. Iska role `tool` hota hai.

Day 3 mein 3 role the: `system`, `user`, `assistant`. Ye chautha hai. Isme `tool_call_id` bhi hota hai, jisse pata chalta hai ki ye kis request ka result hai.

---

## 7. MessagesState

**Definition:** `MessagesState` LangGraph ki bani-banayi state hai, jisme ek `messages` list hoti hai aur us par reducer pehle se laga hota hai.

Lagbhag aisi (Day 2 wala reducer yaad karo):

```python
class MessagesState(TypedDict):
    messages: Annotated[list, add_messages]
```

`add_messages` naye message ko list ke end mein jodta hai, purane nahi hatata. Agent ko ye chahiye, kyunki LLM ko har baar poori baatcheet dikhni chahiye: sawaal, apni request, aur tool ka result.

---

## 8. ToolNode

**Definition:** `ToolNode` bana-banaya node hai, jo last message ki `tool_calls` padhta hai, wo tools chalata hai, aur result ko tool message banakar state mein jodta hai.

```python
builder.add_node("tools", ToolNode(tools))
```

---

## 9. tools_condition

**Definition:** `tools_condition` bana-banaya routing function hai. Last message mein tool call hai toh `"tools"` lautata hai, warna `END`.

Khud likhte toh aisa hota:

```python
def choose_path(state):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END
```

Ye `"tools"` naam lautata hai, isliye node ka naam bhi **`"tools"` hi** rakhna hai.

---

## 10. Agent Loop

**Definition:** Agent loop wo chakkar hai jisme LLM decide karta hai, tool chalta hai, result LLM ko wapas jaata hai, aur LLM phir decide karta hai, jab tak final jawab na ban jaye.

- **Decide:** LLM tool maangta hai
- **Act:** ToolNode tool chalata hai
- **Observe:** LLM result padhta hai

---

## 11. recursion_limit

**Definition:** `recursion_limit` batata hai ki graph zyada se zyada kitne steps chal sakta hai. Limit paar hui toh `GraphRecursionError` aata hai.

Day 2 mein loop `tries` counter se roka tha. Agent mein loop kab rukega ye LLM decide karta hai, isliye ye safety limit zaroori hai.

```python
graph.invoke(start, {"recursion_limit": 10})
```

---

## 12. Agentic RAG (search ek tool ban jaata hai)

**Definition:** Agentic RAG mein document search ek tool hota hai, aur LLM decide karta hai ki search karna hai ya nahi, aur kya search karna hai.

- **Normal RAG:** har sawaal par search hota hai, "Hi" par bhi.
- **Agentic RAG:** policy ka sawaal ho toh search, order ka sawaal ho toh database, "Hi" ho toh seedha jawab.

---

## 13. Embeddings aur Vector Store

**Definition (Embedding):** text ko numbers ki list (vector) mein badalna, taaki milte-julte matlab wale text ke numbers bhi paas-paas hon.

**Definition (Vector Store):** wo jagah jahan text apne vector ke saath save hota hai, aur sawaal se sabse milta-julta text dhoonda jaata hai.

Aaj `InMemoryVectorStore` use karenge. Ye RAM mein save karta hai, program band toh data gaya. Seekhne ke liye theek hai.

---

## 14. Hisaab aur rules code mein rakho

**Main baat:** LLM se **tool chunwao**, hisaab aur business rule **Python code** mein rakho.

Pehle refund tool aisa tha: `calculate_refund(price, deduction_percent)`. Yaani dono numbers LLM ko bharne the. Test mein ye hua:

- Pehli baar LLM ne policy search hi nahi ki, aur `deduction_percent=70` khud se bana liya. Refund aaya 6000.
- Prompt mein steps likhe, toh usne `price=20000` ki jagah `2000` bhej diya. Refund aaya 1800.
- Sahi jawab 18000 tha.

Isliye ab tool sirf `order_id` leta hai. Price aur 10% code khud nikaalta hai. LLM jitne kam arguments bharega, utni kam galti hogi.

---

## Aaj ka flow

```
START → llm ─┬─ tool chahiye ──▶ tools ──┐
         ▲   │                           │
         └───┼───────────────────────────┘
             └─ jawab ready ───▶ END

tools = search_policy, get_order, calculate_refund
```

## Yaad rakho

- LLM tool maangta hai, chalata Python hai.
- LLM tool ko naam, docstring aur arguments se samajhta hai, code se nahi.
- `tools → llm` wali edge mat bhoolna, warna LLM ko result nahi milega.
- RAG ka search bhi bas ek tool hai.
- Paise ka hisaab LLM par mat chhodo.

---

## Practical: `day4_shop_agent.py`

**Kahan:** `D:\Uday\Learning\practice\langgraph\day4_shop_agent.py`

**Kya banega:** mobile shop ka support agent. Uske paas 3 tools hain, aur har sawaal par LLM khud chunta hai ki kaunsa chalana hai.

- `search_policy`: policy mein dhoondhta hai (RAG)
- `get_order`: order ki jaankari deta hai (database ki jagah dict)
- `calculate_refund`: refund ka hisaab karta hai

Neeche ke saare steps **ek hi file** mein, isi order mein type karo.

### Step 1: Imports

**Kyun:** har cheez ka apna kaam hai.

```python
from langchain_core.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

OLLAMA_URL = "http://100.66.38.105:11434"
```

- `tool`: function ko tool banata hai
- `InMemoryVectorStore`: policy save aur search karne ke liye
- `ChatOllama`: sochne aur jawab likhne wala model
- `OllamaEmbeddings`: text ko vector banane wala model
- `StateGraph, MessagesState, START`: graph banane ke liye
- `ToolNode, tools_condition`: tool chalane aur raasta chunne ke liye

### Step 2: Data

**Kyun:** agent ko jawab dene ke liye jaankari chahiye. Asli project mein policy PDF se aur orders database se aate.

```python
policies = [
    "Return policy: A phone can be returned within 7 days of delivery. 10 percent of the price is deducted.",
    "Warranty policy: Every phone has a 1 year warranty. Water damage is not covered.",
    "Delivery policy: Delivery takes 3 to 5 days. Delivery is free above 500 rupees.",
]

orders = {
    45: {"item": "Samsung phone", "price": 20000, "status": "delivered 5 days ago"},
    46: {"item": "Phone cover", "price": 300, "status": "on the way"},
}
```

### Step 3: RAG taiyaar karo

**Kyun:** policy ko search karne layak banana hai.

```python
embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_URL)
vector_store = InMemoryVectorStore(embeddings)
vector_store.add_texts(policies)
```

`add_texts` har policy ka vector banakar save karta hai. Policy chhoti hain, isliye splitter ki zaroorat nahi.

### Step 4: Tools banao

**Kyun:** yahi wo kaam hain jo LLM maang sakta hai.

```python
@tool
def search_policy(query: str) -> str:
    """Search the shop policy for return, warranty and delivery rules."""
    docs = vector_store.similarity_search(query, k=1)
    return docs[0].page_content


@tool
def get_order(order_id: int) -> str:
    """Get the item, price and status of an order by its order id."""
    if order_id not in orders:
        return "Order not found"
    order = orders[order_id]
    return f"Item: {order['item']}, Price: {order['price']}, Status: {order['status']}"


@tool
def calculate_refund(order_id: int) -> str:
    """Calculate how much money the customer gets back if they return an order."""
    if order_id not in orders:
        return "Order not found"
    price = orders[order_id]["price"]
    deduction = price * 10 // 100
    refund = price - deduction
    return f"Price: {price}, Deduction: {deduction}, Refund: {refund} rupees"


tools = [search_policy, get_order, calculate_refund]
```

- `k=1`: sabse milta-julta 1 text lao. `page_content` us text ka content hai.
- `f"...{price}"`: JS ke `` `...${price}` `` jaisa.
- `//`: bhaag dekar poora number deta hai (JS ka `Math.floor(a / b)`).
- Order na mile toh error ki jagah text lautao, taaki LLM customer ko bata sake.

### Step 5: LLM ko tools aur rules do

**Kyun:** LLM ko pata hona chahiye ki kaunse tools hain aur kab use karne hain.

```python
llm = ChatOllama(model="qwen2.5:3b", base_url=OLLAMA_URL, temperature=0)
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """You are a mobile shop assistant.
Use search_policy for return, warranty and delivery rules.
Use get_order when the customer gives an order id.
Use calculate_refund when the customer asks how much money they will get back.
Never guess. Answer only from tool results, in one or two short sentences."""
```

### Step 6: LLM node (yahin tool chuna jaata hai)

**Kyun:** ye agent ka dimaag hai. Yahin LLM tool maangta hai ya final jawab deta hai.

```python
def llm_node(state):
    system_message = {"role": "system", "content": SYSTEM_PROMPT}
    messages = [system_message] + state["messages"]
    reply = llm_with_tools.invoke(messages)
    return {"messages": [reply]}
```

`+` do lists ko jodta hai (JS ka `[a, ...messages]`). Rules har baar sabse upar jaate hain, uske baad baatcheet.

### Step 7: Graph jodo

**Kyun:** LLM aur tools ke beech loop banana hai.

```python
builder = StateGraph(MessagesState)
builder.add_node("llm", llm_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", tools_condition)
builder.add_edge("tools", "llm")
graph = builder.compile()
```

- `ToolNode(tools)`: LLM ne jo maanga, wo function chalata hai.
- `tools_condition`: tool maanga toh `"tools"`, warna END.
- `add_edge("tools", "llm")`: result wapas LLM ko.

**Dhyan do:** kahin bhi `if question about order` nahi likha. Tool LLM chunta hai.

### Step 8: Terminal se chat karo

**Kyun:** khud sawaal pooch kar dekhna hai ki LLM kis sawaal par kaunsa tool chunta hai.

```python
if __name__ == "__main__":
    while True:
        question = input("\nYou: ")
        if question == "exit":
            break

        start = {"messages": [{"role": "user", "content": question}]}
        result = graph.invoke(start, {"recursion_limit": 10})

        for message in result["messages"]:
            message.pretty_print()
```

- `input(...)`: terminal se sawaal leta hai. `exit` likhne par chat band.
- `for` loop: saare messages dikhata hai, tool call bhi. Tool fail hua ya LLM ne galti ki, ye isi se pata chalta hai.
- Sirf final jawab chahiye toh loop ki jagah `print(result["messages"][-1].content)`. `[-1]` matlab list ka aakhri item.

### Run

```powershell
python day4_shop_agent.py
```

Har sawaal mein 10-20 second lag sakte hain.

### Ye sawaal poocho

- `Hi`: koi tool nahi
- `Does the warranty cover water damage?`: `search_policy`
- `Where is my order 46?`: `get_order`
- `What is the price of order 45, and what is the return policy?`: dono tools
- `I want to return order 45. How much money will I get back?`: `calculate_refund`, jawab 18000

Order id har sawaal mein likhna. Bot ko pichla sawaal yaad nahi rehta, wo Day 5 mein aayega.

### Output kuch aisa aayega

`Where is my order 46?` par (chhota karke likha hai, shabd alag ho sakte hain):

```
Human Message : Where is my order 46?
Ai Message    : Tool Calls: get_order, Args: order_id: 46
Tool Message  : Item: Phone cover, Price: 300, Status: on the way
Ai Message    : Your order 46 for the Phone cover is on the way. The price is Rs. 300.
```

### Tasks

1. Output mein Decide, Act aur Observe wali lines pehchano.
2. Order `99` ke baare mein poocho, jo hai hi nahi. LLM kya jawab deta hai?
3. Naya tool `cancel_order(order_id)` banao: status "on the way" ho toh cancel karo, warna mana karo. Phir "Cancel my order 46" poocho.
4. **Break:** `builder.add_edge("tools", "llm")` hata do. Refund ke sawaal par aakhri message kaunsa aata hai?
5. **Break:** `recursion_limit` ko `2` karo. Kaunsa error aata hai, aur kyun?

## Mere observations:

-
