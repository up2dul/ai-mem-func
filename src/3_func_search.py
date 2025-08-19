import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

client = OpenAI()
tavily_client = TavilyClient(os.getenv("TAVILY_API_KEY"))


def search_internet(query: str) -> str:
    """Search the internet for the given query"""
    response = tavily_client.search(query, include_raw_content="markdown")
    return json.dumps(response.get("results"))


tools = [
    {
        "type": "function",
        "function": {
            "name": "search_internet",
            "description": "Search the internet for the given query",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The query to search for.",
                    },
                },
                "required": ["query"],
            },
        },
    }
]

SYSTEM_PROMPT = """
You are a helpful assistant, you can help user to search the internet for the given query!
"""


def main():
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    while True:
        print("Type 'exit' to exit the program.")
        query = input("Enter a query to search for: ")

        if query.lower() == "exit":
            break

        messages.append({"role": "user", "content": query})
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        answer = response.choices[0].message
        messages.append(answer)

        if answer.tool_calls:
            for tool in answer.tool_calls:
                func_name = tool.function.name
                func_args = json.loads(tool.function.arguments)

                if func_name == "search_internet":
                    search_result = search_internet(func_args["query"])
                    messages.append(
                        {
                            "role": "tool",
                            "content": search_result,
                            "tool_call_id": tool.id,
                        }
                    )

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=tools,
                tool_choice="auto",
            )
            answer = response.choices[0].message
            messages.append(answer)
            print(answer.content)
        else:
            print(answer.content)


if __name__ == "__main__":
    main()
