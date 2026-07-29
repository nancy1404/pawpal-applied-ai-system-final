from care_plan_agent import CarePlanAgent, CareRequest
from pawpal_system import Owner, Pet, Task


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


def evaluate_case(case):
    owner = build_sample_owner()
    agent = CarePlanAgent(owner)

    result = agent.create_care_plan(case["request"])

    checks = []

    if case["expected_success"] is not None:
        checks.append(result.success == case["expected_success"])

    if case["expected_time"] is not None:
        checks.append(result.task is not None and result.task.time == case["expected_time"])

    if case["expected_warning_keyword"] is not None:
        checks.append(
            any(case["expected_warning_keyword"] in warning for warning in result.warnings)
        )

    if case["expected_message_keyword"] is not None:
        checks.append(case["expected_message_keyword"] in result.message)

    passed = all(checks)

    return {
        "name": case["name"],
        "passed": passed,
        "success": result.success,
        "message": result.message,
        "warnings": result.warnings,
        "trace": result.trace,
    }


def main():
    cases = [
        {
            "name": "Conflict request moves to next available slot",
            "request": CareRequest(
                pet_name="Milo",
                care_goal="Training practice",
                preferred_time="08:00",
                duration=20,
                priority="medium",
                frequency="weekly",
            ),
            "expected_success": True,
            "expected_time": "08:30",
            "expected_warning_keyword": "Task moved",
            "expected_message_keyword": "Created care task",
        },
        {
            "name": "Clean request keeps preferred time",
            "request": CareRequest(
                pet_name="Luna",
                care_goal="Evening play session",
                preferred_time="19:00",
                duration=25,
                priority="low",
                frequency="daily",
            ),
            "expected_success": True,
            "expected_time": "19:00",
            "expected_warning_keyword": None,
            "expected_message_keyword": "Created care task",
        },
        {
            "name": "Invalid request is blocked by guardrails",
            "request": CareRequest(
                pet_name="Milo",
                care_goal="",
                preferred_time="25:99",
                duration=0,
                priority="urgent",
                frequency="sometimes",
            ),
            "expected_success": False,
            "expected_time": None,
            "expected_warning_keyword": "Care goal is required",
            "expected_message_keyword": "could not be created",
        },
        {
            "name": "Unknown pet request is rejected",
            "request": CareRequest(
                pet_name="Coco",
                care_goal="Evening feeding",
                preferred_time="18:30",
                duration=10,
                priority="medium",
                frequency="daily",
            ),
            "expected_success": False,
            "expected_time": None,
            "expected_warning_keyword": "Available pets",
            "expected_message_keyword": "No pet named",
        },
    ]

    results = [evaluate_case(case) for case in cases]
    passed_count = sum(result["passed"] for result in results)

    print("=== CarePlan Agent Evaluation ===")
    print(f"Passed {passed_count}/{len(results)} cases\n")

    for result in results:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] {result['name']}")
        print(f"Success: {result['success']}")
        print(f"Message: {result['message']}")

        if result["warnings"]:
            print("Warnings:")
            for warning in result["warnings"]:
                print(f"- {warning}")

        print("Trace:")
        for step in result["trace"]:
            print(f"- {step}")

        print()


if __name__ == "__main__":
    main()