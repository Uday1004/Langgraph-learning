# Day 5: Memory

## Setup

**1. Doosra laptop on karo** (Ollama wahi chalta hai), phir check karo:

```powershell
curl.exe http://100.66.38.105:11434/api/tags
```

**2. Folder aur venv:**

```powershell
cd D:\Uday\Learning\practice\langgraph
venv\Scripts\activate
```

**3. Libraries** (sab pehle se install hain, aaj kuch naya nahi):

```powershell
# langgraph → InMemorySaver (memory) isi ke saath aata hai
pip install langgraph

# langchain-ollama → Day 4 ka agent isi se model ko call karta hai
pip install langchain-ollama

# numpy → Day 4 ke agent ka policy search isse vectors compare karta hai
pip install numpy
```

---

## 1. Memory ki zaroorat

**Definition:** Memory matlab agent ka pichli baatein agle sawaal mein use kar paana.

LLM khud kuch yaad nahi rakhta. Day 4 mein har `invoke()` naye sire se chalta tha:

```
You: Let me know the status of my order
Bot: Order ID?
You: 46
Bot: 46 kya?            ← pichla sawaal use mila hi nahi
```

---

## 2. Checkpointer

**Definition:** Checkpointer graph ki state ko har step ke baad save karta hai, aur agle `invoke()` par wapas load karta hai.

```python
memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)
```

Memory LLM mein nahi, **graph** mein lagti hai. Nodes aur edges mein kuch nahi badalta.

---

## 3. InMemorySaver

**Definition:** `InMemorySaver` wo checkpointer hai jo state ko RAM mein save karta hai.

Program band toh memory gayi. Seekhne ke liye theek hai. Production mein SQLite ya Postgres wala checkpointer lagate hain, baaki code wahi rehta hai.

---

## 4. thread_id

**Definition:** `thread_id` ek chat ki ID hai. Har ID ki memory alag hoti hai.

```python
config = {"configurable": {"thread_id": "chat-1"}}
graph.invoke(start, config)
```

- Same ID: purani baat yaad
- Nayi ID: nayi chat, kuch yaad nahi

WhatsApp jaisa: har contact ki chat alag. Asli app mein har user ki har chat ki apni ID hoti hai.

---

## 5. Yaad kaise rehta hai (reducer ka kaam)

**Main baat:** checkpointer purane messages laata hai, reducer (`add_messages`) naya message unme jodta hai, aur **poori list** LLM ko jaati hai.

```
1. Tum          : sirf naya message "46" bhejte ho
2. Checkpointer : chat-1 ke purane messages laata hai
3. Reducer      : purane + "46"
4. LLM          : poori list padhkar jawab deta hai
5. Checkpointer : nayi list save karta hai
```

---

## 6. get_state()

**Definition:** `graph.get_state(config)` us chat ki save hui state dikhata hai.

```python
state = graph.get_state(config)
print(len(state.values["messages"]))
```

---

## 7. Short-term vs Long-term memory

**Definition (Short-term):** ek chat ke andar ki yaad. `thread_id` + checkpointer se milti hai. Aaj yahi banayenge.

**Definition (Long-term):** alag-alag chats ke beech bhi rehne wali yaad, jaise "is customer ko Hindi pasand hai". LangGraph mein iske liye `Store` hota hai. Abhi sirf naam pata hona kaafi hai.

---

## 8. Lambi chat ki problem

**Main baat:** har baar poori chat LLM ko jaati hai, isliye chat jitni lambi, utna slow aur mehenga. Ek limit ke baad model mein fit bhi nahi hoti.

- **Trim:** sirf aakhri kuch messages bhejo
- **Summary:** purani baaton ka chhota saar banakar bhejo

---

## Yaad rakho

- Memory graph mein lagti hai (`checkpointer`), LLM mein nahi.
- Checkpointer lagaya toh `thread_id` dena zaroori hai, warna `ValueError`.
- `invoke` mein sirf naya message bhejo, purane khud jud jaate hain.
- Memory hone ka matlab ye nahi ki jawab hamesha sahi hoga. 3b model purani baat dekhkar bhi galti kar sakta hai.

---

## Practical: `day5_memory.py`

**Kahan:** `D:\Uday\Learning\practice\langgraph\day5_memory.py`

**Kya banega:** Day 4 ka shop agent, ab memory ke saath. Agent dobara nahi likhna, uska `builder` import karenge.

### Step 1: Memory lagao

```python
from langgraph.checkpoint.memory import InMemorySaver
from day4_shop_agent import builder

memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)
```

- `builder` mein Day 4 ke nodes, edges aur tools sab hain. Yahan bas dobara compile kiya, memory ke saath.
- Day 4 ka chat wala code nahi chalega, kyunki wo `if __name__ == "__main__":` ke andar hai.

### Step 2: Chat loop

```python
if __name__ == "__main__":
    chat_id = input("Chat id: ")

    while True:
        question = input("\nYou: ")
        if question == "exit":
            break
        if question == "new":
            chat_id = input("Chat id: ")
            continue

        config = {"configurable": {"thread_id": chat_id}, "recursion_limit": 10}
        start = {"messages": [{"role": "user", "content": question}]}
        result = graph.invoke(start, config)
        print("Bot:", result["messages"][-1].content)

        state = graph.get_state(config)
        print("Memory mein messages:", len(state.values["messages"]))
```

- `exit`: program band. `new`: doosri chat mein jao.
- `continue`: loop ke shuru mein wapas jao, neeche ka code chhod do.
- `start` mein sirf naya sawaal hai, purane checkpointer laata hai.

### Run

```powershell
python day5_memory.py
```

### Output kuch aisa aayega

```
Chat id: chat-1

You: Let me know the status of my order
Bot: Could you please provide me with your order ID?
Memory mein messages: 2

You: 46
Bot: Your order with ID 46 is a Phone cover. It's currently on the way.
Memory mein messages: 6

You: new
Chat id: chat-2

You: What is its price?
Bot: Could you please provide me with the order ID?
Memory mein messages: 2

You: new
Chat id: chat-1

You: What is its price?
Bot: The price of your order with ID 46 is Rs. 300.
Memory mein messages: 8

You: exit
```

- `46` akela samajh gaya, kyunki pichla sawaal yaad tha.
- `chat-2` ko order 46 ka pata nahi, kyunki uski memory alag hai.
- `chat-1` mein wapas aaye toh sab yaad tha.
- Messages 2 se 6 hue, kyunki tool wale sawaal mein 4 messages judte hain: sawaal, tool request, tool result, jawab.

### Tasks

1. `46` ke baad program band karo, dobara chalao, `chat-1` hi do, aur "What is its price?" poocho. Yaad raha? Kyun?
2. **Break:** `config` se `"configurable"` wala hissa hata do. Kaunsa error aata hai?
3. **Break:** `checkpointer=memory` hata do. Kya error aata hai, aur kis line par?

## Mere observations:

-
