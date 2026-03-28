from pydantic import BaseModel


class Action(BaseModel):
    action_type: str


class Observation(BaseModel):
    text: str
    metadata: dict
    previous_actions: list[str]


class State(BaseModel):
    ticket_id: str
    content: str
    threat_type: str
    history: list[str]
    step_count: int
