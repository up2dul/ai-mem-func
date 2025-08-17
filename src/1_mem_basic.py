from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

# sliding window
# def main():
#   messages = []

#   while True:
#     user_input = input("User: ")

#     if len(messages) > 3:
#       messages = messages[-3:] # only keep the last 3 messages

#     messages.append({"role": "user", "content": user_input})

#     response = client.chat.completions.create(
#       model="gpt-4o-mini",
#       messages=messages,
#     )
#     answer = response.choices[0].message
#     messages.append(answer)
#     print(answer.content)

#     print("===" * 20)
#     print(messages)
#     print("===" * 20)


# Summarizing
def main():
    messages = []

    while True:
        user_input = input("User: ")

        messages.append({"role": "user", "content": user_input})
        if len(messages) > 3:
            messages_summary = [
                {
                    "role": "system",
                    "content": "You are a conversation summarizer, please summarize the following conversation context for future references:",
                },
                # unpack the list, so we can use it as a single message. Similar to the `*args` in Python or spread operator in JavaScript
                *messages,
                {"role": "user", "content": "Summarize the conversation so far."},
            ]
            response_summary = client.chat.completions.create(
                model="gpt-4.1",
                messages=messages_summary,
            )
            summary = response_summary.choices[0].message
            messages = [
                {
                    "role": "system",
                    "content": f"You are a helpful assistant. Please summarize the following conversation context for future references: {summary}",
                }
            ] + messages[-3:]

        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=messages,
        )
        answer = response.choices[0].message
        messages.append(answer)
        print(answer.content)

        print("===" * 20)
        print(messages)
        print("===" * 20)


if __name__ == "__main__":
    main()
