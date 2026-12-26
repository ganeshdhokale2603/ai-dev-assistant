from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

def create_plan(ticket):

    prompt = f"""
    You are a senior software architect.

    Analyze this ticket and provide:

    1. Summary
    2. Impacted areas
    3. Development tasks
    4. Test cases

    Ticket:
    {ticket}
    """

    response = llm.invoke(prompt)

    return response.content