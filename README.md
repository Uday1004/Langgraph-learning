# LangGraph in 5 Days

A hands-on LangGraph learning project. It starts with a two-line graph and ends with a mobile shop support agent that picks its own tools, searches shop policies (agentic RAG) and remembers the conversation.

Everything runs on a local model through [Ollama](https://ollama.com), so no API key is needed.

## The shop agent

The agent has three tools, and the LLM decides which one to call:

| Tool | What it does |
| --- | --- |
| `search_policy` | Finds the matching return, warranty or delivery rule with a vector search |
| `get_order` | Looks up an order by its id |
| `calculate_refund` | Works out the refund for an order |

```mermaid
graph LR
    START([START]) --> llm
    llm -->|tool requested| tools
    tools -->|result| llm
    llm -->|answer ready| END([END])
```

Example chat (from `day5_memory.py`):

```
You: my order id is 45
Bot: Your order of the Samsung phone has been delivered for 5 days. The price of the item was Rs. 20000.

You: i want to refund it
Bot: You will get a refund of Rs. 18000 as the deduction for the item is Rs. 2000.
```

"it" works because the agent remembers order 45 from the previous message.

## What each file covers

| File | Topic | Needs Ollama |
| --- | --- | --- |
| `day1_hello.py` | State, nodes, edges, compiling and drawing a graph | No |
| `day2_routing.py` | Conditional edges, a retry loop, reducers | No |
| `food_order.py` | Mini project: cart, stock check, payment retries, stock returned on failure | No |
| `simple_poc_ollama.py` | A single call to the local model, with timing | Yes |
| `day3_llm.py` | LLM inside a node, structured output, routing by message category | Yes |
| `day4_shop_agent.py` | Tools, tool calling, the agent loop, agentic RAG | Yes |
| `day5_memory.py` | The Day 4 agent with memory, one history per chat id | Yes |

Detailed notes for each day are in [`day_wise_notes/`](day_wise_notes/), written in Hinglish.

## Setup

You need Python and [Ollama](https://ollama.com). The project was built with Python 3.14 on Windows.

**1. Download the models**

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

`qwen2.5:3b` chats and picks tools. `nomic-embed-text` creates the embeddings for the policy search.

**2. Install the packages** (from this folder)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate with `source venv/bin/activate`.

**3. Set your Ollama address**

The address is written directly in `simple_poc_ollama.py`, `day3_llm.py` and `day4_shop_agent.py`. If Ollama runs on the same machine, change it to:

```
http://localhost:11434
```

## Run

```powershell
python day5_memory.py
```

Enter any chat id, then ask questions such as:

- `Does the warranty cover water damage?`
- `Where is my order 46?`
- `I want to return order 45. How much money will I get back?`

Type `new` to switch to another chat id, or `exit` to quit. Each chat id has its own memory.

The other files run the same way, for example `python day1_hello.py`. Days 1 and 2 and `food_order.py` also save a picture of their graph, which needs an internet connection.

## What I learned

- **The LLM only asks for a tool.** Python code runs it and sends the result back.
- **Keep calculations in code.** When the LLM filled in the price and deduction itself, the refund came out wrong. The tool now takes only the order id.
- **Docstrings matter.** The model sent an empty search query until the docstring explained what the query should be.
- **A prompt is not a guarantee.** The model sometimes made up an order id even after being told not to.

## Known limitations

- Orders and policies are sample data inside the code, not a real database.
- Memory is kept in RAM, so it is lost when the program stops.
- `calculate_refund` does not check whether an order was delivered or is still within the 7-day return limit.
- A 3B model makes mistakes, such as adding two refunds incorrectly. A larger model should do better.
