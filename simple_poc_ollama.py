import time
from langchain_ollama import ChatOllama

llm = ChatOllama(model="qwen2.5:3b", base_url="http://100.66.38.105:11434", temperature=0)

start = time.time()
result = llm.invoke([{"role": "user", "content": "what is the laadli bahna yojna run by MP govt in india"}])
print("jawab:", result.content)
print("time:", round(time.time() - start, 1), "second")