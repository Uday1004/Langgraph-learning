# Day 3: LLM ko Node mein lagana

## Setup

**1. VM on karo**, phir uske terminal mein model download karo:

```bash
# qwen2.5:3b → text ke liye chhota LLM, structured output aur tools (Day 4) support karta hai
ollama pull qwen2.5:3b
```

**2. Apne laptop se check karo ki VM mil raha hai** (PowerShell):

```powershell
curl.exe http://100.66.38.105:11434/api/tags
```

Jawab mein models ki list aani chahiye, aur usme `qwen2.5:3b` hona chahiye.

**3. Library:** `langchain-ollama` Day 1 mein install ho chuki hai. Nayi install nahi karni.

```powershell
cd D:\Uday\Learning\practice\langgraph
venv\Scripts\activate
```

---

## 1. LLM (Large Language Model)

**Definition:** LLM ek AI model hai jo bahut saare text par train hota hai, aur diye gaye text ke aage ka text bana sakta hai: jawab dena, summary banana, classify karna, wagairah.

Hamara LLM: `qwen2.5:3b`, jo Ollama par VM mein chalta hai. `3b` ka matlab hai 3 billion parameters, yaani chhota aur tez, par kabhi-kabhi galti karta hai.

---

## 2. LangGraph mein LLM kahan aata hai?

**Main baat:** LangGraph mein LLM ke liye kuch alag nahi hai. **Node ke andar model call karo**, bas. Node ab bhi wahi hai: state lo, kaam karo, dict lautao. Fark itna hai ki kaam ab LLM karta hai.

---

## 3. ChatOllama

**Definition:** `ChatOllama` `langchain-ollama` library ki class hai, jo Python code se Ollama model ko messages bhejti hai aur jawab laati hai.

- Andar ye wahi `POST /api/chat` karti hai jo `requests` se karte.
- LangGraph ke prebuilt tools (Day 4) isi ke message format par chalte hain.

```python
llm = ChatOllama(
    model="qwen2.5:3b",                       # kaunsa model
    base_url="http://100.66.38.105:11434",    # Ollama kahan chal raha hai
    temperature=0,
)
```

---

## 4. Messages

**Definition:** Messages LLM ko bheji jaane wali baatcheet ki list hai. Har message mein ek **role** (kisne bola) aur **content** (kya bola) hota hai.

| Role        | Kaun      | Kaam                               |
| ----------- | --------- | ---------------------------------- |
| `system`    | developer | LLM ke rules: kaise jawab dena hai |
| `user`      | user      | sawaal                             |
| `assistant` | LLM       | LLM ka jawab                       |

```python
messages = [
    {"role": "system", "content": "Answer in one short sentence."},
    {"role": "user", "content": "What is Python?"},
]
```

---

## 5. invoke() aur .content

**Definition:** `llm.invoke(messages)` messages LLM ko bhejta hai aur jawab ka **message object** lautata hai. Jawab ka text uske `.content` mein hota hai.

```python
result = llm.invoke(messages)
print(result.content)          # "Python is a programming language."
```

Graph bhi `.invoke()` se chalta hai aur LLM bhi. LangChain/LangGraph mein har chalne wali cheez `.invoke()` se hi chalti hai.

---

## 6. Temperature

**Definition:** Temperature batata hai ki LLM ka jawab kitna **random (creative)** hoga. `0` = har baar lagbhag same aur seedha jawab, `1` = zyada alag aur creative.

Classify karne ya facts batane ke liye `0` rakho.

---

## 7. Structured Output

**Definition:** Structured output ka matlab hai LLM se khula text nahi, balki **tay fields wala data** maangna, taaki code us par `if` laga sake.

| Khula text                               | Structured                  |
| ---------------------------------------- | --------------------------- |
| "I think this is a complaint because..." | `{"category": "complaint"}` |
| code ke liye padhna mushkil              | `result.category` seedha    |

```python
class Category(BaseModel):
    category: Literal["complaint", "question"]

category_llm = llm.with_structured_output(Category)
result = category_llm.invoke(messages)
result.category                # "complaint"
```

- **`BaseModel`** (Pydantic): data ka dhaancha batane wali class. `TypedDict` jaisa, par ye value check bhi karta hai.
- **`Literal["complaint", "question"]`**: is field mein sirf ye do values aa sakti hain.
- **`with_structured_output(Category)`**: LLM ka naya roop, jo hamesha `Category` ke shape mein jawab deta hai.

---

## 8. LLM-based Routing

**Definition:** LLM-based routing mein **LLM category batata hai**, aur routing function us category ko dekhkar agla node chunta hai.

Day 2 mein faisla `if state["paid"]` se hota tha. Aaj faisla LLM ke jawab par hoga.

---

## 9. Workflow

**Definition:** Workflow wo graph hai jisme raaste **developer ne pehle se tay** kiye hain. LLM kaam karta hai (jaise classify karna ya jawab likhna), par agla raasta tumhara `if` chunta hai.

Day 4 mein **agent** aayega, jahan agla step LLM khud chunega.

---

## Aaj ka flow

```
START → classify ─┬─ complaint ─▶ complaint_reply → END
                  └─ question ──▶ question_reply  → END
```

## Yaad rakho

- LLM node ke andar hai, node ka niyam wahi hai: dict lautao.
- Code ko LLM ke jawab par `if` lagana ho toh structured output lo, khula text nahi.
- VM band hai toh code `ConnectError` dega. Pehle `curl.exe` se check karo.

---

## Practical: `day3_llm.py`

**Kahan:** `D:\Uday\Learning\practice\langgraph\day3_llm.py`

**Kya banega:** customer ka message aaye → LLM bataye ki complaint hai ya question → uske hisaab se alag node jawab likhe.

**Code (khud type karo):**

```python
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
    category: Literal["complaint", "question"]


category_llm = llm.with_structured_output(Category)


class State(TypedDict):
    message: str
    category: str
    answer: str


def classify_node(state):
    result = category_llm.invoke([
        {"role": "system", "content": "Classify the customer message as complaint or question."},
        {"role": "user", "content": state["message"]},
    ])
    return {"category": result.category}


def complaint_node(state):
    result = llm.invoke([
        {"role": "system", "content": "Apologize to the customer in one short sentence."},
        {"role": "user", "content": state["message"]},
    ])
    return {"answer": result.content}


def question_node(state):
    result = llm.invoke([
        {"role": "system", "content": "Answer the question in one short sentence."},
        {"role": "user", "content": state["message"]},
    ])
    return {"answer": result.content}


def choose_path(state):
    if state["category"] == "complaint":
        return "complaint_reply"
    return "question_reply"


builder = StateGraph(State)
builder.add_node("classify", classify_node)
builder.add_node("complaint_reply", complaint_node)
builder.add_node("question_reply", question_node)

builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", choose_path, ["complaint_reply", "question_reply"])
builder.add_edge("complaint_reply", END)
builder.add_edge("question_reply", END)
graph = builder.compile()


if __name__ == "__main__":
    for message in ["My order is late and the box is broken!", "What is the capital of France?"]:
        result = graph.invoke({"message": message})
        print("\n>>>", message)
        print("category:", result["category"])
        print("answer:", result["answer"])
```

**Code samjho:**

- `llm` ek baar upar banaya, aur saare nodes wahi use karte hain.
- `category_llm` classify ke liye hai (structured output), aur `llm` jawab likhne ke liye (khula text).
- `classify_node` LLM se category leta hai aur state mein likhta hai.
- `choose_path` routing function hai. Wo LLM ki likhi `category` padhta hai.
- Node ke naam (`complaint_reply`) state ki key (`category`, `answer`) se alag rakhe hain.

**Run:**

```powershell
python day3_llm.py
```

**Output kuch aisa aayega** (LLM ke shabd thode alag ho sakte hain):

```
>>> My order is late and the box is broken!
category: complaint
answer: We sincerely apologize for the delay and the damaged box.

>>> What is the capital of France?
category: question
answer: The capital of France is Paris.
```

**Tasks:**

1. Teesri category `greeting` jodo ("Hi, good morning"): `Literal`, ek naya node, aur routing.
2. Hinglish message bhejo ("mera order abhi tak nahi aaya"). Category sahi aayi?
3. **Break:** system message mein "complaint or question" hata do. Category par kya asar pada?
4. `temperature=0` ko `1` karo aur ek hi sawaal 3 baar chalao. Jawab badle?

## **Mere observations:**
