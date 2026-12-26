# Day 1: State, Node, Edge

## Setup (ek baar, Day 1 par)

**Folder structure:**

```
D:\Uday\Learning\practice\langgraph\
├── venv\                 ← virtual environment
├── day_wise_notes\       ← ye notes
└── day1_hello.py         ← aaj ka practical (yahin banana hai)
```

**Commands (PowerShell):**

```powershell
cd D:\Uday\Learning\practice\langgraph
python -m venv venv              # venv banao (ho chuka hai)
venv\Scripts\activate            # venv on karo (har baar terminal kholne par)
# langgraph        → graph (state, node, edge) banane aur chalane ke liye
# langchain-ollama → Python code se Ollama model (LLM) ko call karne ke liye (Day 3 se)
pip install langgraph langchain-ollama
pip show langgraph               # install hua ya nahi, version dikhega
```

**Libraries:**

| Library            | Kyun                                                                            |
| ------------------ | ------------------------------------------------------------------------------- |
| `langgraph`        | graph banane aur chalane ke liye. Iske saath `langchain-core` apne aap aata hai |
| `langchain-ollama` | Ollama model se baat karne ke liye. Day 3 se kaam aayegi, abhi install kar lo   |

**Venv kyun?** Is folder ke packages RAG project ke packages se alag rehte hain, ek ka asar doosre par nahi padta.

---

## 1. LangGraph

**Definition:** LangGraph ek Python library hai jisse AI application ko **graph** ki tarah banaya jaata hai. Graph mein har step ek node hota hai, aur steps ke beech ke raaste edges hote hain.

**Kyun bani?** Normal code mein steps ek seedhi line mein chalte hain (A → B → C). Asli AI apps mein decision lene padte hain, kabhi peeche jaana padta hai (loop), aur pichli baat yaad rakhni padti hai (memory). LangGraph ye sab saaf tareeke se karne deta hai.

---

## 2. Graph

**Definition:** Graph nodes aur edges ka ek set hai, jo batata hai ki kaunsa kaam kis order mein hoga.

Simple shabdon mein: ek flowchart jo code ki tarah chalta hai.

---

## 3. StateGraph

**Definition:** `StateGraph` LangGraph ki class hai jisse graph banaya jaata hai. Banate waqt use batana padta hai ki graph ki state kaisi dikhegi.

```python
builder = StateGraph(State)
```

---

## 4. State

**Definition:** State wo shared data hai jo poore graph mein ek node se doosre node tak jaata hai. Har node state padhta hai aur use update kar sakta hai.

- Python mein ye ek **dict** hoti hai.
- JS mein socho: Express ka `req` object, jo har middleware ke paas jaata hai.

---

## 5. TypedDict

| col1 | col2 | col3 |
| ---- | ---- | ---- |
|      |      |      |
|      |      |      |

**Definition:** `TypedDict` Python ka ek tareeka hai jisse batate hain ki dict mein **kaunsi keys** hongi aur unka **type** kya hoga.

- JS mein socho: TypeScript ka `interface`.

```python
class State(TypedDict):
    text: str
    reply: str
```

---

## 6. Node

**Definition:** Node ek Python function hai jo graph ka ek step hota hai. Ye state leta hai, apna kaam karta hai, aur **sirf badli hui keys** ek dict mein lautata hai.

- Jo key node ne nahi lautayi, wo state mein waisi hi rehti hai.
- JS mein socho: middleware.

```python
def clean_node(state):
    text = state["text"].strip().lower()
    return {"text": text}
```

---

## 7. Edge

**Definition:** Edge do nodes ke beech ka raasta hai. Ye batata hai ki ek node khatam hone ke baad **kaunsa node chalega**.

- JS mein socho: `next()`.

```python
builder.add_edge("clean", "reply_step")
```

---

## 8. START aur END

**Definition:** `START` aur `END` LangGraph ke do khaas nodes hain. `START` batata hai ki graph kahan se shuru hoga, aur `END` batata hai ki kahan khatam hoga.

```python
builder.add_edge(START, "clean")
builder.add_edge("reply_step", END)
```

---

## 9. compile()

**Definition:** `compile()` graph ko check karta hai (jaise saare nodes jude hain ya nahi), aur use **chalne layak** bana deta hai.

```python
graph = builder.compile()
```

---

## 10. invoke()

**Definition:** `invoke()` graph ko shuru ki state dekar chalata hai, aur saare nodes chalne ke baad **aakhri state** lautata hai.

```python
result = graph.invoke({"text": "  HELLO  "})
```

---

## Graph banane ke 4 steps

1. State banao (`TypedDict`)
2. Nodes jodo (`add_node`)
3. Edges jodo (`add_edge`)
4. `compile()` karo, phir `invoke()` se chalao

## Yaad rakho

- Node ka naam aur state ki key ka naam alag rakho.
- `graph.get_graph().draw_mermaid()` ka output mermaid.live par paste karo, flowchart dikhega.

---

## Practical: `day1_hello.py`

**Kahan:** `D:\Uday\Learning\practice\langgraph\day1_hello.py`

**Kya banega:** text lo → `clean` node use saaf kare → `reply_step` node jawab banaye.

```
START → clean → reply_step → END
```

**Code (khud type karo):**

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    text: str
    reply: str


def clean_node(state):
    text = state["text"].strip().lower()
    return {"text": text}            # sirf badli hui key


def reply_node(state):
    reply = "Tumne likha: " + state["text"]
    return {"reply": reply}


builder = StateGraph(State)

# 1. Nodes jodo
builder.add_node("clean", clean_node)
builder.add_node("reply_step", reply_node)

# 2. Raasta batao
builder.add_edge(START, "clean")
builder.add_edge("clean", "reply_step")
builder.add_edge("reply_step", END)

# 3. graphTaiyaar karo
graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({"text": "   HELLO LangGraph  "})
    print(result)
    print(graph.get_graph().draw_mermaid())
```

**Run (venv on karke, `langgraph` folder mein):**

```powershell
python day1_hello.py
```

**Output aisa aana chahiye:**

```
{'text': 'hello langgraph', 'reply': 'Tumne likha: hello langgraph'}
```

Iske neeche mermaid ka text aayega (`graph TD; ...`).

**State ka safar:**

```
{text: "   HELLO LangGraph  "}
  → clean      → {text: "hello langgraph"}
  → reply_step → {text: "hello langgraph", reply: "Tumne likha: hello langgraph"}
```

**Tasks:**

1. Teesra node `shout` jodo jo `reply` ko `.upper()` kare: `reply_step → shout → END`.
2. Mermaid wala output mermaid.live par paste karke flowchart dekho.
3. **Break:** `add_edge("clean", "reply_step")` wali line hata do aur chalao. Output mein `reply` aaya? Kyun nahi?

## **Mere observations (practical ke baad yahan likho):**
