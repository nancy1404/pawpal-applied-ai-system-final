from care_plan_agent import CarePlanAgent, CareRequest
from pawpal_system import Owner, Pet, Task, Scheduler


def print_result(title, result):
    print(f"\n=== {title} ===")
    print(f"Success: {result.success}")
    print(f"Message: {result.message}")

    if result.warnings:
        print("Warnings:")
        for warning in result.warnings:
            print(f"- {warning}")

    print("Agent Trace:")
    for step in result.trace:
        print(f"- {step}")


def build_sample_owner():
    owner = Owner("Nancy")

    milo = Pet("Milo", "Dog")
    luna = Pet("Luna", "Cat")

    owner.add_pet(milo)
    owner.add_pet(luna)

    milo.add_task(Task("Morning walk", "08:00", 30, "high", "daily"))
    luna.add_task(Task("Breakfast feeding", "07:30", 10, "high", "daily"))
    luna.add_task(Task("Medication", "08:00", 5, "high", "daily"))

    return owner


def main():
    owner = build_sample_owner()
    agent = CarePlanAgent(owner)

    requests = [
        (
            "Conflict-aware request",
            CareRequest(
                pet_name="Milo",
                care_goal="Training practice",
                preferred_time="08:00",
                duration=20,
                priority="medium",
                frequency="weekly",
            ),
        ),
        (
            "Clean request",
            CareRequest(
                pet_name="Luna",
                care_goal="Evening play session",
                preferred_time="19:00",
                duration=25,
                priority="low",
                frequency="daily",
            ),
        ),
        (
            "Invalid request",
            CareRequest(
                pet_name="Milo",
                care_goal="",
                preferred_time="25:99",
                duration=0,
                priority="urgent",
                frequency="sometimes",
            ),
        ),
    ]

    for title, request in requests:
        result = agent.create_care_plan(request)
        print_result(title, result)

    print("\n=== Final Schedule ===")
    scheduler = Scheduler(owner)
    for task in scheduler.get_daily_schedule():
        print(
            f"- {task.time} — {task.pet_name}: {task.description} "
            f"({task.duration} min) [priority: {task.priority}, frequency: {task.frequency}]"
        )


if __name__ == "__main__":
    main()