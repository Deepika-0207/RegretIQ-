# Temporary memory storage
memory_store = []


# Function 1: Retrieve previous memories
def retrieve_memories(query):

    results = []

    for memory in memory_store:
        if query.lower() in str(memory).lower():
            results.append(memory)

    return results


# Function 2: Store new experience
def store_experience(experience):

    memory_store.append(experience)

    return {
        "success": True,
        "message": "Experience stored successfully"
    }


# Function 3: Get all memories
def get_all_memories():

    return memory_store
