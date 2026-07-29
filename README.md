# PawPal+ CarePlan Agent

## Project Summary

**PawPal+ CarePlan Agent** is an applied AI system that extends my earlier **PawPal+ Module 2 Project** into a more reliable pet-care planning assistant.

The original PawPal+ system helped a pet owner manage pets, care tasks, daily schedules, recurring tasks, schedule conflicts, and JSON persistence. This final version adds a new agentic workflow called `CarePlanAgent`, which turns a structured pet care request into a scheduled task while validating inputs, checking conflicts, moving tasks to safer time slots when needed, and returning an explainable planning trace.

## Base Project and Original Scope

This project extends **PawPal+**, my Module 2 pet care scheduling system.

Original PawPal+ capabilities included:

- Creating owners and pets
- Adding pet care tasks with time, duration, priority, frequency, and due date
- Sorting tasks into a daily schedule
- Filtering tasks by pet or completion status
- Detecting overlapping tasks
- Completing recurring tasks and creating the next daily or weekly occurrence
- Saving and loading owner, pet, and task data with JSON
- Demonstrating the system through a CLI script and Streamlit UI
- Testing core scheduling behavior with `pytest`

The original system was useful for organizing pet care tasks, but it required the user to manually choose safe times. The final project adds an agent layer that helps reason through whether a new task is valid, whether it conflicts with the existing schedule, and where it should be placed.

## New AI Feature: CarePlan Agent

The new feature is an **agentic planning workflow** implemented in `care_plan_agent.py`.

The agent follows this workflow:

1. Receive a structured `CareRequest`
2. Validate required fields and safe values
3. Find the matching pet
4. Create a candidate task
5. Check whether the new task conflicts with existing tasks
6. Move the task to the next available slot when a conflict is detected
7. Add the task to the PawPal schedule
8. Return a `CarePlanResult` containing:
   - success status
   - scheduled task
   - user-facing message
   - warnings
   - planning trace

This is not an isolated demo. The agent directly uses the original PawPal+ classes: `Owner`, `Pet`, `Task`, and `Scheduler`.

## System Architecture

The system architecture is documented as Mermaid source in:

```text
diagrams/architecture.mmd
```

Architecture overview:

```text
User Care Request
→ CareRequest object
→ CarePlanAgent
→ input validation guardrails
→ pet lookup
→ candidate task creation
→ Scheduler conflict check
→ next available slot search if needed
→ task added to pet schedule
→ CarePlanResult with message, warnings, and trace
→ demo output and evaluation harness
```

The diagram source file is included in the `diagrams/` folder so the system flow can be read directly without relying on a screenshot.

## Project Structure

```text
pawpal-applied-ai-system-final/
├── pawpal_system.py          # Original PawPal+ backend classes
├── care_plan_agent.py        # New CarePlan Agent workflow
├── demo_care_agent.py        # End-to-end demo script
├── evaluate_care_agent.py    # Reliability / evaluation harness
├── app.py                    # Streamlit UI from original PawPal+
├── main.py                   # Original backend demo
├── tests/                    # Original pytest tests
├── diagrams/
│   └── architecture.mmd      # Mermaid architecture diagram
├── ai_interactions.md        # Agent traces and AI collaboration notes
├── model_card.md             # Responsible AI reflection
└── README.md
```

## Setup Instructions

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Original PawPal+ Demo

```bash
python3 main.py
```

This shows the original scheduling system, including daily schedule output, conflict warnings, recurring tasks, next available slot logic, and JSON persistence.

## Run the CarePlan Agent Demo

```bash
python3 demo_care_agent.py
```

The demo runs three example requests:

1. A conflict-aware request that must be moved to a safer time
2. A clean request that keeps the preferred time
3. An invalid request that is blocked by guardrails

## Run the Streamlit App

The CarePlan Agent is also integrated into the Streamlit interface.

```bash
streamlit run app.py
```

In the app, a user can:

- add an owner and pet
- manually add care tasks
- use the CarePlan Agent to create a task
- see validation errors, conflict warnings, automatic time adjustment, and the agent trace
- generate the updated schedule

### Example 1: Conflict-Aware Request

Input:

```text
pet_name="Milo"
care_goal="Training practice"
preferred_time="08:00"
duration=20
priority="medium"
frequency="weekly"
```

Output:

```text
=== Conflict-aware request ===
Success: True
Message: Created care task for Milo: 'Training practice' at 08:30 for 20 minutes.
Warnings:
- Conflict: new task 'Training practice' (08:00, 20 min) overlaps with Milo's task 'Morning walk' (08:00, 30 min)
- Conflict: new task 'Training practice' (08:00, 20 min) overlaps with Luna's task 'Medication' (08:00, 5 min)
- Task moved from 08:00 to 08:30 to avoid a conflict.
Agent Trace:
- Step 1: Received care request.
- Step 2: Request passed validation.
- Step 3: Matched request to pet 'Milo'.
- Step 4: Created candidate task.
- Step 5: Conflict detected. Searching for next available slot.
- Step 6: Task moved to 08:30.
- Step 7: Task added to PawPal schedule.
```

### Example 2: Clean Request

Input:

```text
pet_name="Luna"
care_goal="Evening play session"
preferred_time="19:00"
duration=25
priority="low"
frequency="daily"
```

Output:

```text
=== Clean request ===
Success: True
Message: Created care task for Luna: 'Evening play session' at 19:00 for 25 minutes.
Agent Trace:
- Step 1: Received care request.
- Step 2: Request passed validation.
- Step 3: Matched request to pet 'Luna'.
- Step 4: Created candidate task.
- Step 5: No conflict detected.
- Step 7: Task added to PawPal schedule.
```

### Example 3: Invalid Request Guardrail

Input:

```text
pet_name="Milo"
care_goal=""
preferred_time="25:99"
duration=0
priority="urgent"
frequency="sometimes"
```

Output:

```text
=== Invalid request ===
Success: False
Message: Care plan could not be created because the request was incomplete or unsafe.
Warnings:
- Care goal is required.
- Preferred time must use HH:MM 24-hour format.
- Duration must be greater than 0 minutes.
- Priority must be low, medium, or high.
- Frequency must be once, daily, or weekly.
Agent Trace:
- Step 1: Received care request.
- Step 2: Request failed validation.
```

## Reliability and Evaluation

This project includes a reliability harness in:

```text
evaluate_care_agent.py
```

Run it with:

```bash
python3 evaluate_care_agent.py
```

The evaluation script checks four predefined cases:

| Case | What It Tests | Expected Result |
|---|---|---|
| Conflict request moves to next available slot | Conflict detection and automatic rescheduling | Pass |
| Clean request keeps preferred time | No unnecessary schedule movement | Pass |
| Invalid request is blocked by guardrails | Input validation | Pass |
| Unknown pet request is rejected | Pet lookup guardrail | Pass |

Sample evaluation output:

```text
=== CarePlan Agent Evaluation ===
Passed 4/4 cases

[PASS] Conflict request moves to next available slot
Success: True
Message: Created care task for Milo: 'Training practice' at 08:30 for 20 minutes.

[PASS] Clean request keeps preferred time
Success: True
Message: Created care task for Luna: 'Evening play session' at 19:00 for 25 minutes.

[PASS] Invalid request is blocked by guardrails
Success: False
Message: Care plan could not be created because the request was incomplete or unsafe.

[PASS] Unknown pet request is rejected
Success: False
Message: No pet named 'Coco' was found.
```

## Guardrails

The CarePlan Agent includes several guardrails:

- Pet name is required
- Care goal is required
- Time must use valid `HH:MM` 24-hour format
- Duration must be greater than 0 minutes
- Duration above 240 minutes is rejected as too long
- Priority must be `low`, `medium`, or `high`
- Frequency must be `once`, `daily`, or `weekly`
- Unknown pets are rejected with a list of available pets
- Conflicting tasks are moved to the next available slot when possible

These guardrails improve reliability because the system avoids silently creating invalid, unsafe, or confusing schedule entries.

## Design Decisions

I kept the original PawPal+ backend classes and added the agent as a separate module. This made the extension easier to understand and reduced the risk of breaking the original scheduling system.

The agent uses a structured planning workflow instead of free-form text generation. This makes the system more predictable and easier to test. The tradeoff is that the agent is less flexible than a natural language assistant, but it is safer for a scheduling task because every request must pass validation before a task is created.

I also separated the demo script from the evaluation harness:

- `demo_care_agent.py` shows the end-to-end user workflow.
- `evaluate_care_agent.py` checks reliability across predefined cases and prints a pass/fail summary.

## Testing

Run the original PawPal+ tests:

```bash
python3 -m pytest
```

Run the CarePlan Agent evaluation harness:

```bash
python3 evaluate_care_agent.py
```

The original test suite verifies the core PawPal+ scheduling classes. The new evaluation harness verifies the final project’s agent behavior, including conflict handling, clean scheduling, invalid request guardrails, and unknown-pet rejection.

## AI Collaboration and Responsible Design

Detailed AI collaboration notes, agent traces, limitations, and responsible AI reflection are documented in:

```text
ai_interactions.md
model_card.md
```

During development, AI assistance helped brainstorm the agent workflow and identify a bug in the first conflict-checking approach. The flawed version treated existing schedule conflicts as if they were caused by the new task, which incorrectly moved a clean 19:00 request. Testing exposed the issue, and the logic was corrected so the agent only checks conflicts between the candidate task and existing tasks.

## Future Improvements

Future improvements could include:

- Connecting the CarePlan Agent directly into the Streamlit UI
- Supporting natural language input and converting it into structured `CareRequest` objects
- Adding pet-specific care rules by species, age, or medical need
- Saving generated care plans automatically to JSON
- Adding stronger conflict resolution when no open time slot exists
- Expanding evaluation cases with more edge cases and longer schedules