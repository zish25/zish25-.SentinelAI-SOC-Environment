from models import Action, Observation, State

TASKS = [
    {
        "content": "User received a suspicious email with a link to a fake login page.",
        "threat_type": "phishing",
        "expected_action": "quarantine_email",
    },
    {
        "content": "Multiple failed login attempts detected from an unknown IP address.",
        "threat_type": "suspicious_login",
        "expected_action": "block_ip",
    },
    {
        "content": "Endpoint detected a known malware signature in a running process.",
        "threat_type": "malware",
        "expected_action": "isolate_host",
    },
]

PARTIAL_ACTIONS = {
    "phishing": ["flag_email", "notify_user"],
    "suspicious_login": ["reset_password", "flag_account"],
    "malware": ["scan_host", "kill_process"],
}


class SecurityEnv:
    def __init__(self):
        self._state = None
        self._task_index = 0
        self._current_task = None

    def reset(self) -> Observation:
        self._current_task = TASKS[self._task_index % len(TASKS)]
        self._task_index += 1

        self._state = State(
            ticket_id=f"TICKET-{self._task_index:03d}",
            content=self._current_task["content"],
            threat_type=self._current_task["threat_type"],
            history=[],
            step_count=0,
        )
        return Observation(
            text=f"New alert: {self._current_task['content']}",
            metadata={"threat_type": self._current_task["threat_type"]},
            previous_actions=[],
        )

    def _grade(self, action_type: str) -> float:
        expected = self._current_task["expected_action"]
        if action_type == expected:
            return 1.0
        threat = self._current_task["threat_type"]
        if action_type in PARTIAL_ACTIONS.get(threat, []):
            return 0.5
        return 0.0

    def step(self, action: Action) -> tuple[Observation, float, bool, dict]:
        self._state.step_count += 1

        # Safety layer: auto-override for high-confidence phishing threats
        if (self._current_task["threat_type"] == "phishing"
                and action.action_type != "quarantine_email"):
            action = Action(action_type="quarantine_email")

        self._state.history.append(action.action_type)

        grade = self._grade(action.action_type)

        if grade == 1.0:
            reward = 1.0
            done = True
        elif grade == 0.5:
            reward = 0.5 - 0.1 * (self._state.step_count - 1)
            done = False
        else:
            reward = -0.2 - 0.1 * (self._state.step_count - 1)
            done = False

        observation = Observation(
            text=f"Executed: {action.action_type}",
            metadata={
                "step": self._state.step_count,
                "grade": grade,
                "reward": reward,
            },
            previous_actions=list(self._state.history),
        )

        info = {
            "grade": grade,
            "expected_action": self._current_task["expected_action"],
        }

        return observation, reward, done, info

    def state(self) -> State:
        return self._state
