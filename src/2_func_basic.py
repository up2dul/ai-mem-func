import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

# Tools - Function Calls


# Define an exponent function
def exponent(x: float, y: float) -> float:
    return x**y


# 1. Define a list of callable tools for the model
tools = [
    {
        "type": "function",
        "function": {
            "name": "exponent",
            "description": "Calculates the exponent of a number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {
                        "type": "number",
                        "description": "The base of the exponent.",
                    },
                    "y": {
                        "type": "number",
                        "description": "The exponent.",
                    },
                },
                "required": ["x", "y"],
            },
        },
    }
]


def main():
    base_input = input("Input base number: ")
    exponent_input = input("Input exponent number: ")
    # Create a running input list we will add to over time
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {
            "role": "user",
            "content": f"Calculate the exponent of {base_input} to the power of {exponent_input}.",
        },
    ]

    # 2. Prompt the model with the tools defined
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )

    # 3. Extract the result from the response
    answer = response.choices[0].message
    messages.append(answer)

    # If the model has used a tool
    if answer.tool_calls:
        for tool in answer.tool_calls:
            func_name = tool.function.name
            func_args = json.loads(tool.function.arguments)

            # 4. Call the tool function with the arguments
            if func_name == "exponent":
                result = exponent(float(func_args["x"]), float(func_args["y"]))
                messages.append(
                    {
                        "role": "tool",
                        "content": str(result),
                        "tool_call_id": tool.id,
                    }
                )

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        answer = response.choices[0].message
        print(answer.content)


if __name__ == "__main__":
    main()
