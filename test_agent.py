
from agent import run_agent

questions = [
    "What is inverse kinematics?",
    "What is a surgical needle holder?",
    "How does a surgical robot use robotic arms?",
    "How do sensors work in robotics?",
    "What is the capital of India?"
]

for question in questions:

    print("\n" + "=" * 55)
    print("USER:", question)

    result = run_agent(question)

    print("\nAGENT PLAN:")
    print(result["plan"])

    print("\nFINAL ANSWER:")
    print(result["answer"])

    print("=" * 55)
