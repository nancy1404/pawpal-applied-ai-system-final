# Model Card: PawPal+ CarePlan Agent

## 1. System Overview

**PawPal+ CarePlan Agent** is an applied AI system that extends the original PawPal+ pet care scheduler.

The original PawPal+ project helped a pet owner create pets, add care tasks, sort a daily schedule, detect task conflicts, handle recurring tasks, and save/load data with JSON. This final version adds an agentic planning workflow that turns a structured pet care request into a scheduled task.

The agent validates the request, checks whether the pet exists, creates a candidate task, detects conflicts with the current schedule, moves the task to the next available slot when needed, and returns a trace explaining what happened.

## 2. Intended Use

This system is intended for classroom demonstration and portfolio use. It shows how an AI-style planning workflow can improve a practical scheduling tool.

The intended user is a pet owner who wants help organizing care tasks such as walks, feeding, medication, grooming, enrichment, or training.

The system is not intended to replace professional veterinary advice, emergency care, or medical decision-making. It only helps organize task timing.

## 3. Inputs and Outputs

### Inputs

The main input is a structured `CareRequest`:

```text
pet_name
care_goal
preferred_time
duration
priority
frequency
```

### Outputs

The system returns a `CarePlanResult`:

```text
success
task
message
warnings
trace
```

The trace shows the agent's planning steps, such as validation, pet matching, conflict checking, and task scheduling.

## 4. How the Agent Works

The CarePlan Agent follows this workflow:

1. Receive a care request
2. Validate required fields and safe values
3. Match the request to an existing pet
4. Create a candidate task
5. Check whether the candidate task overlaps with existing tasks
6. Move the task to the next available slot if needed
7. Add the task to the pet schedule
8. Return a message, warnings, and planning trace

The agent uses the original PawPal+ `Scheduler` logic for time conversion, conflict checking, and finding the next available slot.

## 5. Reliability and Evaluation

The project includes an evaluation harness in `evaluate_care_agent.py`.

The evaluator runs four predefined cases:

| Case | Expected Behavior | Result |
|---|---|---|
| Conflict request moves to next available slot | The task should move from 08:00 to 08:30 | Pass |
| Clean request keeps preferred time | The task should stay at 19:00 | Pass |
| Invalid request is blocked by guardrails | The system should reject invalid fields | Pass |
| Unknown pet request is rejected | The system should reject pets not in the owner profile | Pass |

Evaluation result:

```text
=== CarePlan Agent Evaluation ===
Passed 4/4 cases
```

This testing helped confirm that the agent does not only work in the happy path. It also handles conflicts, invalid inputs, and unknown pets.

## 6. Guardrails

The system includes the following guardrails:

- Pet name is required
- Care goal is required
- Preferred time must use valid `HH:MM` 24-hour format
- Duration must be greater than 0 minutes
- Duration above 240 minutes is rejected as too long
- Priority must be `low`, `medium`, or `high`
- Frequency must be `once`, `daily`, or `weekly`
- Unknown pets are rejected
- Conflicting tasks are moved to the next available time slot when possible

These guardrails make the system more reliable because invalid requests are stopped before they become schedule entries.

## 7. Limitations and Biases

The system has several limitations:

- It only works with structured inputs, not natural language.
- It does not understand medical urgency or veterinary context.
- It does not know species-specific care needs.
- It assumes that moving a task later is acceptable when there is a conflict.
- It does not ask follow-up questions when information is missing.
- It does not account for owner availability beyond existing task conflicts.
- It does not yet save new agent-created tasks back to JSON automatically.
- It may over-prioritize schedule cleanliness over real-world pet needs.

Bias can appear if the system assumes all pets can be handled with the same scheduling rules. For example, a medication task may be more time-sensitive than a grooming task, but the current system only uses basic priority labels and does not deeply understand medical consequences.

## 8. Possible Misuse and Prevention

This system could be misused if someone treats it as veterinary or medical advice. To prevent that, the project should clearly state that it is only a scheduling assistant.

The system should not make claims about diagnosis, treatment, medication safety, or emergency care. Future versions should add warnings for medical tasks and encourage users to follow veterinarian instructions for time-sensitive care.

## 9. What Surprised Me During Reliability Testing

The most surprising issue appeared during conflict testing. An early version of the agent used the full schedule conflict detector on the entire schedule, including conflicts that already existed before the new task was added.

This caused the agent to move a clean 19:00 request even though the new task did not overlap with anything. The bug showed that reliability testing needs to check not only whether the system detects problems, but whether it detects the correct problem.

After testing, I fixed the agent so it only checks conflicts between the candidate task and existing tasks.

## 10. AI Collaboration Reflection

I used AI assistance to brainstorm the final project direction, design the CarePlan Agent workflow, draft the evaluation harness, and debug the conflict-checking behavior.

A helpful AI suggestion was to separate the new agent into `care_plan_agent.py` instead of rewriting the original PawPal+ classes. This made the final extension easier to understand, test, and document.

A flawed AI suggestion appeared in the first conflict-checking design. The first version treated existing schedule conflicts as if they were caused by the new task. This led to a bad behavior where a clean request was unnecessarily "moved" from 19:00 to 19:00. Running the demo exposed the flaw, and I corrected the logic by checking only candidate-task conflicts.

This project helped me understand that AI-assisted development still requires careful verification. The AI was useful for scaffolding and debugging, but the system became reliable only after I tested its behavior against concrete examples.

## 11. Future Improvements

Future improvements could include:

- Add natural language parsing to turn user text into `CareRequest` objects
- Connect the CarePlan Agent directly to the Streamlit UI
- Save agent-created tasks automatically to JSON
- Add species-specific and age-specific care rules
- Add medical-task warnings for medication or urgent care
- Add owner availability windows
- Improve conflict resolution when no later slot is available
- Expand evaluation cases with more edge cases