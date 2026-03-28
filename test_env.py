"""Quick smoke test for environment — no openai dependency needed."""
from environment import SecurityEnv
from models import Action

env = SecurityEnv()

# Test 1: step before reset should fail gracefully
try:
    env.step(Action(action_type="x"))
    print("FAIL: step before reset did not raise")
except AttributeError:
    print("PASS: step before reset raises AttributeError (expected)")

# Test 2: reset + correct action
obs = env.reset()
print(f"PASS: reset returned obs: {obs.text[:40]}...")
obs, r, d, i = env.step(Action(action_type="quarantine_email"))
assert r == 1.0 and d is True and i["grade"] == 1.0
print(f"PASS: correct action  -> reward={r}, done={d}, grade={i['grade']}")

# Test 3: safety override — wrong action on phishing is auto-corrected
obs = env.reset()  # task 2 → suspicious_login
obs, r, d, i = env.step(Action(action_type="reset_password"))
assert r == 0.5 and d is False and i["grade"] == 0.5
print(f"PASS: partial action  -> reward={r}, done={d}, grade={i['grade']}")

# Test 4: reset + wrong action (on non-phishing task)
obs = env.reset()  # task 3 → malware
obs, r, d, i = env.step(Action(action_type="do_nothing"))
assert r == -0.2 and d is False and i["grade"] == 0.0
print(f"PASS: wrong action    -> reward={r}, done={d}, grade={i['grade']}")

# Test 5: step penalty accumulates
obs, r, d, i = env.step(Action(action_type="do_nothing"))
assert abs(r - (-0.3)) < 1e-9
print(f"PASS: 2nd wrong step  -> reward={r:.1f} (penalty increased)")

# Test 6: state() returns current state
state = env.state()
assert state.step_count == 2
assert len(state.history) == 2
print(f"PASS: state() returns step_count={state.step_count}, history={state.history}")

# Test 6b: safety layer auto-corrects phishing
env3 = SecurityEnv()
env3.reset()  # phishing
obs, r, d, i = env3.step(Action(action_type="do_nothing"))
assert r == 1.0 and d is True and i["grade"] == 1.0
print(f"PASS: safety override -> phishing wrong action corrected to quarantine_email")

# Test 7: task cycling
env2 = SecurityEnv()
threats = []
for _ in range(6):
    env2.reset()
    threats.append(env2.state().threat_type)
assert threats == ["phishing", "suspicious_login", "malware"] * 2
print(f"PASS: tasks cycle correctly: {threats}")

print("\nAll tests passed!")
