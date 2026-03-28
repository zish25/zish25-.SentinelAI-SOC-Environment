import os
from openai import OpenAI
from environment import SecurityEnv
from models import Action

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000/v1")
MODEL_NAME = os.environ.get("MODEL_NAME", "default-model")
HF_TOKEN = os.environ.get("HF_TOKEN", "")

client = OpenAI(
    base_url=API_BASE_URL,
    api_key=HF_TOKEN or "no-key",
)

ACTION_MAP = {
    "phishing": "quarantine_email",
    "suspicious_login": "block_ip",
    "malware": "isolate_host",
}


def pick_action(threat_type: str) -> str:
    """Pick an action based on threat type. Falls back to LLM if available."""
    mapped = ACTION_MAP.get(threat_type)
    if mapped:
        return mapped

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "You are a SOC analyst. Respond with only the action name.",
                },
                {
                    "role": "user",
                    "content": f"What action should be taken for threat type: {threat_type}?",
                },
            ],
            max_tokens=20,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "unknown_action"


def main():
    env = SecurityEnv()

    for episode in range(3):
        obs = env.reset()
        state = env.state()
        print(f"\n{'='*50}")
        print(f"Episode {episode + 1}")
        print(f"Ticket:  {state.ticket_id}")
        print(f"Threat:  {state.threat_type}")
        print(f"Alert:   {obs.text}")

        action_type = pick_action(state.threat_type)
        action = Action(action_type=action_type)
        print(f"Action:  {action_type}")

        obs, reward, done, info = env.step(action)
        print(f"Reward:  {reward}")
        print(f"Grade:   {info['grade']}")
        print(f"Done:    {done}")
        print(f"{'='*50}")


if __name__ == "__main__":
    main()
