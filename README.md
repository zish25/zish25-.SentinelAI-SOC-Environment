# SentinelAI: Human-AI SOC Environment

A simulated Security Operations Center (SOC) environment built on the [OpenEnv](https://github.com/openenv) framework. An AI agent receives security alerts—phishing emails, suspicious logins, and malware detections—and must select the correct response action, just like a real SOC analyst would.

---

## Overview

In a real-world SOC, analysts triage incoming security alerts and decide on the appropriate response: quarantine a phishing email, block a malicious IP, or isolate a compromised host. SentinelAI recreates this decision-making loop as a lightweight RL-style environment where an AI agent replaces (or assists) the human analyst.

The environment presents one alert at a time. The agent reads the alert, chooses an action, and receives a reward based on how appropriate that action was. This makes it easy to benchmark how well an LLM-based agent can handle structured cybersecurity triage.

This environment is designed to evaluate agent decision-making in real-world cybersecurity workflows, simulating how analysts respond to different types of alerts in a Security Operations Center (SOC).

---

## Features

- **3 realistic SOC threat scenarios** — phishing, suspicious login, and malware  
- **Graded reward system** — correct, partial-credit, and wrong actions each produce distinct rewards  
- **Step penalty** — delays are penalised, encouraging fast and decisive responses  
- **Deterministic task cycling** — tasks rotate in a fixed order for reproducible evaluation  
- **OpenEnv-compatible** — standard `reset()` / `step()` / `state()` interface  
- **LLM fallback inference** — uses an OpenAI-compatible API when the threat type is unknown  
- **Docker-ready** — single-command containerised execution  
- **Real-world decision simulation** — models how SOC analysts respond to different types of cybersecurity threats  
- **Human-friendly safety layer** — automatically blocks high-confidence threats (e.g., phishing) to assist non-technical users  

---

## Tasks

Each task maps a security alert to the expected analyst response:

| # | Threat Type        | Alert Description                                                       | Expected Action      |
|---|--------------------|-------------------------------------------------------------------------|----------------------|
| 1 | `phishing`         | User received a suspicious email with a link to a fake login page.      | `quarantine_email`   |
| 2 | `suspicious_login` | Multiple failed login attempts detected from an unknown IP address.     | `block_ip`           |
| 3 | `malware`          | Endpoint detected a known malware signature in a running process.       | `isolate_host`       |

Partial-credit actions are also recognised (e.g. `flag_email`, `reset_password`, `scan_host`) and receive a reduced reward.

Tasks are structured with increasing complexity, requiring the agent to move from straightforward detection (phishing) to more critical response decisions (malware containment).

---

## How to Run

### Prerequisites

- Python 3.10+
- `pydantic` and `openai` packages

### Local

```bash
# Install dependencies
pip install pydantic openai

# Run the smoke tests (no API key needed)
python test_env.py

# Run inference (requires an OpenAI-compatible API)
export API_BASE_URL="http://localhost:8000/v1"
export HF_TOKEN="your-token"
python inference.py
```

### Docker

```bash
# Build the image
docker build -t sentinel-ai-soc .

# Run inference
docker run -e API_BASE_URL="http://localhost:8000/v1" \
           -e HF_TOKEN="your-token" \
           sentinel-ai-soc
```

---

## Environment Design

The environment follows the standard OpenEnv `reset` → `step` loop.

### State

Defined in `models.py` as a Pydantic model:

| Field         | Type         | Description                          |
|---------------|--------------|--------------------------------------|
| `ticket_id`   | `str`        | Unique ticket identifier (e.g. `TICKET-001`) |
| `content`     | `str`        | Alert description text               |
| `threat_type` | `str`        | One of `phishing`, `suspicious_login`, `malware` |
| `history`     | `list[str]`  | Actions taken so far in this episode |
| `step_count`  | `int`        | Number of steps taken                |

### Action

| Field         | Type   | Description                        |
|---------------|--------|------------------------------------|
| `action_type` | `str`  | The response action to execute     |

### Observation

Returned after `reset()` and each `step()`:

| Field              | Type         | Description                           |
|--------------------|--------------|---------------------------------------|
| `text`             | `str`        | Human-readable alert or result text   |
| `metadata`         | `dict`       | Contains `threat_type`, `grade`, `reward`, `step` |
| `previous_actions` | `list[str]`  | Full action history for the episode   |

---

## Reward Logic

Rewards are calculated per step based on action correctness and elapsed steps:

| Outcome               | Reward Formula                        | Done   |
|------------------------|---------------------------------------|--------|
| **Correct action**     | `+1.0`                                | `True` |
| **Partial action**     | `+0.5 − 0.1 × (step − 1)`           | `False` |
| **Wrong action**       | `−0.2 − 0.1 × (step − 1)`           | `False` |

- A **correct** action (e.g. `quarantine_email` for phishing) ends the episode immediately with full reward.  
- A **partial** action (e.g. `flag_email` for phishing) gives partial credit but the episode continues.  
- A **wrong** action gives a negative reward and the episode continues.  
- The `−0.1 × (step − 1)` penalty increases with each step, discouraging the agent from stalling.

---

## Project Structure

```
├── environment.py    # SecurityEnv — core reset/step/state logic
├── models.py         # Pydantic models: Action, Observation, State
├── inference.py      # Runs 3 episodes using an LLM-based agent
├── client.py         # OpenAI client configuration
├── test_env.py       # Smoke tests (no external dependencies)
├── openenv.yaml      # OpenEnv registration metadata
└── Dockerfile        # Container setup for inference
```

---

## License

This project was built for the OpenEnv Hackathon.

---

## Why This Matters

Modern SOC teams face high volumes of alerts and must make fast, accurate decisions. This environment provides a simplified but realistic simulation of that workflow, enabling evaluation of AI agents in cybersecurity decision-making tasks.

It can be extended to include more complex scenarios such as multi-step attacks, prioritization, and automated response systems.
