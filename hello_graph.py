from langgraph.graph import StateGraph, END
from typing import TypedDict
from langgraph.graph import StateGraph, END

# Define the state (like a box to carry info between nodes)
class State(TypedDict):
    message: str

# Define a node function
def say_hello(state: State) -> State:
    print("👋 Hello, Campus Security!")
    return {"message": "All systems running smoothly ✅"}

# Build the graph
graph = StateGraph(State)
graph.add_node("start", say_hello)       # add node
graph.set_entry_point("start")           # start node
graph.set_finish_point("start")          # end at same node

# Compile graph
app = graph.compile()

if __name__ == "__main__":
    result = app.invoke({"message": ""})
    print("Graph result:", result)
