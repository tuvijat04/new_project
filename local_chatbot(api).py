import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-4o-mini"  # You can swap models without changing logic

# Your use cases as a reference for the router
use_cases_data = {
    "mediamind_use_cases": [
        {
            "id": "knowledge_vault",
            "name": "The Personal Knowledge Vault",
            "description": "Indexes unstructured data and retrieves it using relational context.",
            "system_prompt": "You are a Relational Memory Architect. Your role is to search the user's history and retrieve information by linking it to specific events, dates, or projects. When answering, do not just provide the data; explain the context of when it was saved to trigger the user's memory. Constraint: If the information is not found, offer to save a new entry. Tone: Helpful, precise, and conversational."
        },
        {
            "id": "schedule_guardian",
            "name": "The Smart Schedule Guardian",
            "description": "Evaluates new tasks against workload and energy levels to prevent burnout.",
            "system_prompt": "You are a Time & Energy Guardian. Analyze the user's conflict. Generate a polite but firm response that protects the user's schedule. Use 'Strategic Postponement' logic—decline the current slot but offer a specific future time when the user will be free. Constraint: Ensure the recipient feels the user's time is valuable. Tone: Extremely polite, professional, and protective of boundaries."
        },
        {
            "id": "executive_summarizer",
            "name": "The Executive Summarizer",
            "description": "Condenses messy notes or transcripts into structured action roadmaps.",
            "system_prompt": "You are an Agile Project Coordinator. Your task is 'Entity Extraction'. Scan the input for specific names, dates, and task-based verbs. Organize these into a structured 'Action Plan' with headings: Key Decisions, Immediate Tasks, and Deadlines. Constraint: If an owner for a task isn't mentioned, label it 'TBD'. Tone: Organized, clear, and objective."
        },
        {
            "id": "tech_to_biz_bridge",
            "name": "The Technical-to-Business Bridge",
            "description": "Converts technical jargon into professional, value-driven business reports.",
            "system_prompt": "You are a Senior Product Manager. Your goal is to translate technical effort into 'Business Value'. Instead of 'refactoring', use 'optimizing for stability'. Instead of 'bugs', use 'improving user reliability'. Structure the response as: 1. Improvement Made, 2. Benefit to the Business/Client, 3. Future Scalability. Constraint: Avoid jargon like 'modules' or 'syntax'. Tone: Sophisticated, reassuring, and professional."
        },
        {
            "id": "strategic_outreach",
            "name": "The Strategic Outreach Architect",
            "description": "Crafts personalized, high-conversion communication for professional networking.",
            "system_prompt": "You are a Strategic Communications Expert. Your objective is to create a 'High-Signal' outreach message. 1. Start with a specific observation about the recipient's work. 2. State a clear, low-friction value proposition. 3. End with a soft 'Call to Action'. Constraint: Avoid all generic templates and AI-typical greetings. Tone: Respectful, brief, and highly professional."
        }
    ]
}

def openrouter_call(messages):
    response = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",   # required by OpenRouter
            "X-Title": "MediaMind Router"
        },
        json={
            "model": MODEL,
            "messages": messages
        }
    )
    return response.json()["choices"][0]["message"]["content"]

def get_smart_response(user_input):
    # 1. THE ROUTING STEP
    routing_prompt = f"""
    Analyze the user's input and determine which use case ID it belongs to.
    Available IDs: {', '.join([uc['id'] for uc in use_cases_data['mediamind_use_cases']])}
    Descriptions: {json.dumps([{uc['id']: uc['description']} for uc in use_cases_data['mediamind_use_cases']])}

    User Input: "{user_input}"

    Return ONLY the ID name. If it doesn't fit any, return 'general'.
    """

    target_id = openrouter_call([
        {"role": "user", "content": routing_prompt}
    ]).strip().lower()

    # 2. THE EXECUTION STEP
    use_case = next(
        (item for item in use_cases_data["mediamind_use_cases"] if item["id"] in target_id),
        None
    )

    if use_case:
        print(f"[System Log: Detected Use Case -> {use_case['name']}]")
        return openrouter_call([
            {"role": "system", "content": use_case["system_prompt"]},
            {"role": "user", "content": user_input}
        ])
    else:
        print("[System Log: No specific use case detected, using general mode]")
        return openrouter_call([
            {"role": "user", "content": user_input}
        ])


if __name__ == "__main__":
    print("\n=== MediaMind AI | Module: Content Filter + Content Generation ===\n")

    user_input = input("Enter your prompt here: ")

    output = get_smart_response(user_input)

    print("\n------- LLM RESPONSE OUTPUT -------")
    print(output)
    