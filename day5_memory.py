# concept - LLM khud kuch yad nahi rakhta he, memory graph mein lagti he. Agent dobara nahi likhna, Day 4 wala import karenge.

# checkpointer (InMemroySaver) - chat ko save karta hai, aur agle sawaal par wapas laata hai
# thread_id: chat ki ID. WhatsApp jaisa, har chat ki baatein alag.

from langgraph.checkpoint.memory import InMemorySaver
# memory ko store karna RAM ke andr

from day4_shop_agent import builder

memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)
# graph ko batata hai ki chat kahan save karni hai. memory upar banaya hua InMemorySaver() hai., graph ab memory wala agent he


#------------------------------------------------------------------

if __name__=="__main__":
    chat_id = input("chat_id: ")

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
        print("Message in Memory:", len(state.values["messages"]))

    # config: batata hai ki kaunsi chat hai.
    # start: sirf naya sawaal, purane checkpointer khud laata hai.
    # new: doosri chat mein jaane ke liye. continue loop ke shuru mein wapas le jaata hai.
    # get_state(config): us chat mein kya save hai, wo dikhata hai.