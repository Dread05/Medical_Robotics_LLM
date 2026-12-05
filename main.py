
from agent import run_agent

# Conversation history
conversation_history = []
conversation_questions = []

print("\n" + "=" * 50)
print("       MEDICAL ROBOTICS AGENTIC AI")
print("=" * 50)

print("\nSupported domains:")
print("- Robotics")
print("- Medical Knowledge")
print("- Medical Robotics")

print("\nType 'exit' to close the chatbot.")
print("Type 'history' to view your questions.")
print("=" * 50)


def show_history():

    if not conversation_questions:
        print("\nYou haven't asked any questions yet.\n")
        return

    print("\nYour conversation questions:")

    for index, question in enumerate(conversation_questions, start=1):
        print(f"{index}. {question}")

    print()


while True:

    try:

        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        # Exit chatbot
        if user_input.lower() == "exit":
            print("\nAgent: Goodbye!")
            break

        # Display conversation history
        if user_input.lower() == "history":
            show_history()
            continue

        # Basic first-question recall
        history_question = user_input.lower().strip(" ?.!")

        first_question_phrases = [
            "what did i ask first",
            "what was my first question",
            "which question did i ask first",
            "what was my first instrument question"
        ]

        if any(
            phrase in history_question
            for phrase in first_question_phrases
        ):

            if conversation_questions:
                print(
                    "\nAgent: Your first question was:",
                    conversation_questions[0]
                )
            else:
                print("\nAgent: You haven't asked anything yet.")

            continue

        print("\n[AGENT] Processing your request...")

        # Execute the complete agent workflow
        result = run_agent(
            user_input,
            history=conversation_history
        )

        print("\nAgent:", result["answer"])

        # Save conversation
        conversation_questions.append(user_input)

        conversation_history.append({
            "role": "user",
            "content": user_input
        })

        conversation_history.append({
            "role": "assistant",
            "content": result["answer"]
        })

        # Keep recent conversation context
        if len(conversation_history) > 20:
            conversation_history = conversation_history[-20:]

    except KeyboardInterrupt:

        print("\n\nAgent: Chatbot stopped.")
        break

    except Exception as error:

        print("\nAn unexpected error occurred:", error)

