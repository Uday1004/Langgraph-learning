# Day 2: Conditional Edge, Loop, Reducer

## Setup

Aaj koi nayi library nahi. Day 1 wala venv hi chalega:

```powershell
cd D:\Uday\Learning\practice\langgraph
venv\Scripts\activate            # venv on karo
```

---

## 1. Normal Edge

**Definition:** Normal edge do nodes ke beech ka **fixed raasta** hai. Pehla node khatam hote hi doosra node hamesha chalega, koi condition nahi dekhi jaati.

```python
builder.add_edge("clean", "reply_step")      # clean ke baad hamesha reply_step
```

---

## 2. Conditional Edge

**Definition:** Conditional edge wo raasta hai jo **state dekhkar tay karta hai** ki agla node kaunsa chalega. Ek node ke baad kai raaste ho sakte hain, aur unme se ek chuna jaata hai.

Simple shabdon mein: graph ka `if / else`.

```python
builder.add_conditional_edges("pay", check_payment, ["success", "pay", "failed"])
#                            kahan se  routing function   kahan-kahan ja sakte hain
```

---

## 3. Routing Function

**Definition:** Routing function ek Python function hai jo state padhkar **agle node ka naam (string)** lautata hai. Ye node nahi hai. Ye state ko badalta nahi, sirf raasta batata hai.

```python
def check_payment(state):
    if state["paid"]:
        return "success"
    return "failed"
```

|                    | Node              | Routing function           |
| ------------------ | ----------------- | -------------------------- |
| Kya lautata hai    | dict (badli keys) | string (agle node ka naam) |
| State badalta hai? | haan              | nahi                       |
| Kaise jodte hain   | `add_node`        | `add_conditional_edges`    |

---

## 4. Loop

**Definition:** Loop tab banta hai jab koi edge **peeche wale node par wapas** jaati hai, aur wahi step dobara chalta hai.

Example: payment fail hua → dobara `pay` node chalao.

**Zaroori:** loop ko rokne ki shart (jaise `tries < 3`) hamesha rakho. Na rukne par LangGraph kuch steps ke baad `GraphRecursionError` dekar band kar deta hai.

---

## 5. Reducer

**Definition:** Reducer wo niyam hai jo batata hai ki node ki **nayi value** state ki **purani value** ke saath kaise milegi.

| Kaise likha                           | Kya hota hai                                               |
| ------------------------------------- | ---------------------------------------------------------- |
| `logs: list`                          | default: purani value **mit** jaati hai, nayi aa jaati hai |
| `logs: Annotated[list, operator.add]` | nayi list purani list ke **peeche jud** jaati hai          |

JS mein socho: `[...old, ...new]`

- **`Annotated`**: kisi type ke saath extra jaankari jodne ka Python tareeka. Yahan wo jaankari reducer hai.
- **`operator.add`**: Python ka `+` function. Do lists par `+` lagane se dono jud jaati hain.

Day 1 mein `shout` ne `reply` ko mita diya tha. Wo default reducer tha.

---

## Aaj ka flow

```
START → pay ─┬─ paid hua ──────────▶ success → END
             ├─ nahi hua, tries < 3 ─▶ pay (loop)
             └─ nahi hua, tries = 3 ─▶ failed  → END
```

## Yaad rakho

- Routing function ka lautaya naam `add_conditional_edges` ki list mein hona chahiye.
- Har loop mein ek ginti rakho jo badhti rahe.
- List judni chahiye toh reducer lagao, warna har node purani list mita dega.

---

## Practical: `day2_routing.py`

**Kahan:** `D:\Uday\Learning\practice\langgraph\day2_routing.py`

**Kya banega:** payment ki koshish karo. Fail ho toh dobara karo, 3 baar ke baad haar maan lo. Har koshish ka log ek list mein judta jaaye.

**Code (khud type karo):**

```python
import operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END

MAX_TRIES = 3


class State(TypedDict):
    works_on_try: int                        # kaunsi koshish mein payment hoga (testing ke liye)
    tries: int
    paid: bool
    logs: Annotated[list, operator.add]      # reducer: list judti rahegi


def pay_node(state):
    tries = state["tries"] + 1
    paid = False
    if tries >= state["works_on_try"]:
        paid = True
    return {"tries": tries, "paid": paid, "logs": [f"koshish {tries}: paid={paid}"]}


def success_node(state):
    return {"logs": ["payment ho gaya"]}


def failed_node(state):
    return {"logs": ["payment nahi hua"]}


# Ye node nahi hai, sirf raasta batata hai
def check_payment(state):
    if state["paid"]:
        return "success"
    if state["tries"] < MAX_TRIES:
        return "pay"                         # LOOP: wapas pay par
    return "failed"


builder = StateGraph(State)
builder.add_node("pay", pay_node)
builder.add_node("success", success_node)
builder.add_node("failed", failed_node)

builder.add_edge(START, "pay")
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
```

**Code samjho:**

- `works_on_try`: asli payment nahi hai, isliye hum batate hain ki kaunsi koshish pass hogi. `5` ka matlab hai 3 koshish mein kabhi pass nahi hoga.
- `pay_node` har baar `tries` 1 badhata hai aur ek log line lautata hai.
- `check_payment` routing function hai: paid hua toh `success`, warna `tries` bache hain toh wapas `pay`, warna `failed`.
- `for number in [1, 2, 5]`: ek hi graph ko 3 alag shuruaati states se chalata hai.

**Run:**

```powershell
python day2_routing.py
```

**Output aisa aana chahiye:**

```
works_on_try = 1
   koshish 1: paid=True
   payment ho gaya

works_on_try = 2
   koshish 1: paid=False
   koshish 2: paid=True
   payment ho gaya

works_on_try = 5
   koshish 1: paid=False
   koshish 2: paid=False
   koshish 3: paid=False
   payment nahi hua
```

**Tasks:**

1. PNG banao (Day 1 wala tareeka) aur loop wala teer dhoondho.
2. **Break (reducer):** `Annotated[list, operator.add]` ki jagah sirf `list` likho. `logs` mein kya bacha? Kyun?
3. **Break (loop):** `pay_node` mein `+ 1` hata do. Kaunsa error aaya?
4. **Food order app (khud banao, file `day2_food_order.py`):** order → stock check → stock hai toh `payment`, nahi hai toh `sorry`. State mein kya hoga, khud socho.

## **Mere observations:**
