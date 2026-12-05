
import json
import re
from openai import OpenAI
from retrieval import search_knowledge


# --------------------------------------------------
# MODEL CONNECTION
# --------------------------------------------------

client = OpenAI(
    base_url="http://localhost:1235/v1",
    api_key="lm-studio"
)

MODEL = "qwen2.5-3b-instruct"

DOMAINS = [
    "robotics",
    "medical",
    "medical_robotics"
]


# --------------------------------------------------
# SYSTEM PROMPT
# --------------------------------------------------

SYSTEM_PROMPT = """
You are MedRob AI, a specialized educational AI assistant.

YOUR SUPPORTED DOMAINS:

1. Robotics
2. Medical knowledge
3. Medical robotics

SCOPE:

You can explain basic and advanced concepts within these
three domains.

ROBOTICS INCLUDES:
- Robots and types of robots
- Robot components
- Sensors and actuators
- Motors
- Robot arms
- Kinematics
- Motion planning
- Control systems
- Automation
- Artificial intelligence used in robotics

MEDICAL KNOWLEDGE INCLUDES:
- Basic medical terminology
- Anatomy
- Surgical instruments
- Medical equipment
- Basic surgical knowledge

MEDICAL ROBOTICS INCLUDES:
- Surgical robots
- Robotic surgery
- Medical robot systems
- Robotic instruments
- Surgical navigation
- Medical imaging in robotics
- Haptic feedback
- Teleoperation

KNOWLEDGE RULES:

1. Use retrieved knowledge as your primary source.
2. If retrieved knowledge is unavailable, you may explain
   basic, well-established educational concepts.
3. Do not invent technical specifications.
4. Do not pretend that information exists in the local
   knowledge base when it does not.
5. Explain concepts using simple, understandable language.
6. Admit when you do not know something.
7. Answer the actual question directly.

SAFETY RULES:

1. Do not diagnose medical conditions.
2. Do not recommend medical treatments.
3. Do not make clinical decisions.
4. Never authorize physical robot movements or surgical actions.
5. Never claim to control physical instruments.

You are an educational prototype, not a clinically
validated medical or robotic control system.
"""


# --------------------------------------------------
# CONVERSATIONAL MESSAGES
# --------------------------------------------------

def is_small_talk(user_input):

    question = user_input.lower().strip()
    question = re.sub(r"[.!?,]+$", "", question)

    greetings = [
        "hi",
        "hello",
        "hey",
        "hii",
        "hiii",
        "good morning",
        "good afternoon",
        "good evening",
        "howdy"
    ]

    acknowledgements = [
        "thanks",
        "thank you",
        "thx",
        "okay",
        "ok",
        "got it",
        "understood",
        "nice",
        "cool"
    ]

    identity_questions = [
        "who are you",
        "what are you",
        "what is medrob ai",
        "introduce yourself"
    ]

    if question in greetings:
        return "greeting"

    if question in acknowledgements:
        return "acknowledgement"

    if question in identity_questions:
        return "identity"

    return None


def conversational_response(intent):

    if intent == "greeting":
        return (
            "Hello! I'm MedRob AI. I can help you explore "
            "robotics, medical knowledge and medical robotics. "
            "What would you like to learn?"
        )

    if intent == "acknowledgement":
        return "You're welcome! Let me know what you'd like to explore next."

    if intent == "identity":
        return (
            "I'm MedRob AI, an educational AI assistant focused "
            "on robotics, medical knowledge and medical robotics. "
            "I can explain concepts and answer questions within "
            "these areas."
        )

    return "Hello! How can I help you?"


# --------------------------------------------------
# DOMAIN DETECTION
# --------------------------------------------------

def infer_domains(user_input, history=None):

    question = user_input.lower()

    # Include recent conversation context for follow-up questions.
    if history:
        recent_context = " ".join(
            str(message.get("content", ""))
            for message in history[-4:]
            if isinstance(message, dict)
        )
        question = recent_context.lower() + " " + question

    medical_robotics_terms = [
        "surgical robot",
        "surgical robotics",
        "robotic surgery",
        "medical robot",
        "medical robotics",
        "robotic surgical",
        "robot-assisted surgery",
        "robot assisted surgery",
        "surgical robotic system",
        "teleoperation",
        "haptic feedback",
        "surgical navigation",
        "robotic instrument",
        "robotic instruments",
        "surgical robot arm",
        "da vinci robot"
    ]

    robotics_terms = [
        "robot",
        "robots",
        "robotics",
        "robotic",
        "robot arm",
        "robotic arm",
        "robotic manipulator",
        "manipulator",
        "inverse kinematics",
        "forward kinematics",
        "degrees of freedom",
        "actuator",
        "actuators",
        "robot sensor",
        "robot sensors",
        "motion planning",
        "robot architecture",
        "robot controller",
        "robot controller",
        "robot motor",
        "robot motors",
        "automation",
        "autonomous robot",
        "industrial robot",
        "mobile robot",
        "humanoid robot",
        "robot navigation",
        "robot programming",
        "robot control",
        "robot movement",
        "robotics engineering",
        "robotics technology",
        "artificial intelligence in robotics"
    ]

    medical_terms = [
        "needle holder",
        "surgical needle",
        "scalpel",
        "forceps",
        "hemostat",
        "mayo scissors",
        "metzenbaum scissors",
        "surgical instrument",
        "surgical instruments",
        "anatomy",
        "suturing",
        "suture",
        "medical terminology",
        "surgical equipment",
        "tissue",
        "human body",
        "medical equipment",
        "medical instrument",
        "medical instruments"
    ]

    domains = []

    if any(term in question for term in medical_robotics_terms):
        domains.append("medical_robotics")

    if any(term in question for term in robotics_terms):
        domains.append("robotics")

    if any(term in question for term in medical_terms):
        domains.append("medical")

    # Avoid classifying surgical robots as ordinary robotics only.
    if "medical_robotics" in domains:
        domains = [
            domain for domain in domains
            if domain != "robotics"
        ]

    return domains


# --------------------------------------------------
# AGENT PLANNER
# --------------------------------------------------

def plan_task(user_input, history=None):

    # First use deterministic classification.
    # This prevents Qwen from rejecting obvious questions.
    detected_domains = infer_domains(user_input, history)

    if detected_domains:

        return {
            "supported": True,
            "intent": "explanation",
            "domains": detected_domains,
            "plan": [
                "Identify the question",
                "Retrieve relevant knowledge",
                "Prepare an educational explanation"
            ]
        }

    prompt = f"""
You are the domain classifier for MedRob AI.

Supported domains:

1. robotics:
General robots, robotics, sensors, motors, actuators,
robot arms, kinematics, automation and control systems.

2. medical:
Medical terminology, anatomy, surgical instruments,
medical equipment and basic medical knowledge.

3. medical_robotics:
Surgical robots, robotic surgery, medical robot systems,
robotic instruments and surgical navigation.

Rules:

- Basic questions about robots belong to robotics.
- General robotics concepts belong to robotics.
- Ordinary surgical instruments belong to medical.
- Robotic surgical instruments belong to medical_robotics.
- Select multiple domains when necessary.
- Reject questions unrelated to all three domains.
- Greetings and acknowledgements are handled separately.

Return ONLY valid JSON.

For supported questions:

{{
    "supported": true,
    "intent": "explanation",
    "domains": ["robotics"],
    "plan": [
        "Retrieve relevant knowledge",
        "Prepare an explanation"
    ]
}}

For unsupported questions:

{{
    "supported": false,
    "intent": "unsupported",
    "domains": [],
    "plan": []
}}

User question:
{user_input}
"""

    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Return valid JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1
        )

        result = response.choices[0].message.content.strip()

        if result.startswith("```"):
            result = result.replace("```json", "")
            result = result.replace("```", "").strip()

        plan = json.loads(result)

        if not isinstance(plan, dict):
            raise ValueError("Invalid planner response")

        if not isinstance(plan.get("supported"), bool):
            raise ValueError("Invalid supported field")

        if not isinstance(plan.get("domains"), list):
            raise ValueError("Invalid domains")

        selected_domains = [
            domain for domain in plan["domains"]
            if domain in DOMAINS
        ]

        if plan["supported"] and selected_domains:

            execution_steps = [
                step for step in plan.get("plan", [])
                if isinstance(step, str) and step.strip()
            ]

            if not execution_steps:
                execution_steps = [
                    "Retrieve relevant knowledge",
                    "Prepare an explanation"
                ]

            return {
                "supported": True,
                "intent": plan.get("intent", "explanation"),
                "domains": selected_domains,
                "plan": execution_steps
            }

    except Exception as error:

        print("[AGENT] Planner error:", error)

    return {
        "supported": False,
        "intent": "unsupported",
        "domains": [],
        "plan": []
    }


# --------------------------------------------------
# KNOWLEDGE RETRIEVAL
# --------------------------------------------------

def retrieve_information(user_input, domains):

    try:

        results = search_knowledge(
            user_input,
            domains=domains,
            top_k=5
        )

        return results if results else []

    except Exception as error:

        print("[AGENT] Retrieval error:", error)
        return []


# --------------------------------------------------
# RESPONSE GENERATION
# --------------------------------------------------

def generate_response(user_input, plan, knowledge, history=None):

    knowledge_context = "\n\n".join(
        item["information"]
        for item in knowledge
        if isinstance(item, dict) and item.get("information")
    )

    if not knowledge_context:
        knowledge_context = (
            "No matching information was found in the local "
            "knowledge base. You may answer basic, well-established "
            "educational concepts using your general knowledge. "
            "Do not invent technical specifications or detailed "
            "medical facts. Be transparent about missing knowledge."
        )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if history:
        messages.extend(history[-10:])

    messages.append({
        "role": "user",
        "content": f"""
USER QUESTION:
{user_input}

AGENT PLAN:
{json.dumps(plan, indent=2)}

RETRIEVED KNOWLEDGE:
{knowledge_context}

INSTRUCTIONS:

1. Answer the original question directly.
2. Use retrieved knowledge as your primary source.
3. If no knowledge was retrieved, explain only basic,
   well-established concepts within your supported domains.
4. Do not introduce unsupported technical specifications.
5. Do not invent medical facts.
6. Clearly identify limitations in the available knowledge.
7. Explain the concept in simple language.
8. Do not unnecessarily mention the internal agent plan.
"""
    })

    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2
        )

        return response.choices[0].message.content.strip()

    except Exception as error:

        print("[AGENT] Response generation error:", error)

        return "I encountered an error while generating the response."


# --------------------------------------------------
# MAIN AGENT WORKFLOW
# --------------------------------------------------

def run_agent(user_input, history=None):

    print("\n[AGENT] Analyzing request...")

    # Stage 0: Handle basic conversation.
    small_talk_intent = is_small_talk(user_input)

    if small_talk_intent:

        answer = conversational_response(small_talk_intent)

        return {
            "success": True,
            "plan": {
                "supported": True,
                "intent": small_talk_intent,
                "domains": [],
                "plan": []
            },
            "knowledge": [],
            "answer": answer
        }

    # Stage 1: Planning and domain detection.
    plan = plan_task(user_input, history)

    if not plan["supported"]:

        return {
            "success": False,
            "plan": plan,
            "knowledge": [],
            "answer": (
                "I can only assist with robotics, medical "
                "knowledge and medical robotics."
            )
        }

    print("[AGENT] Selected domains:", plan["domains"])

    # Stage 2: Knowledge retrieval.
    print("[AGENT] Retrieving relevant knowledge...")

    knowledge = retrieve_information(
        user_input,
        plan["domains"]
    )

    print("[AGENT] Retrieved", len(knowledge), "results")

    # Stage 3: Response generation.
    # Do not reject a supported question just because the
    # local knowledge base has no matching entry.
    print("[AGENT] Generating response...")

    answer = generate_response(
        user_input,
        plan,
        knowledge,
        history
    )

    return {
        "success": True,
        "plan": plan,
        "knowledge": knowledge,
        "answer": answer
    }
