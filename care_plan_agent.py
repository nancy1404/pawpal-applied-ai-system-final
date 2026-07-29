from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

from pawpal_system import Owner, Pet, Task, Scheduler


@dataclass
class CareRequest:
    """Structured input for a pet care planning request."""
    pet_name: str
    care_goal: str
    preferred_time: str
    duration: int
    priority: str = "medium"
    frequency: str = "once"


@dataclass
class CarePlanResult:
    """Output from the CarePlanAgent."""
    success: bool
    task: Optional[Task]
    message: str
    warnings: List[str] = field(default_factory=list)
    trace: List[str] = field(default_factory=list)


class CarePlanAgent:
    """
    Agentic workflow for turning a pet care request into a scheduled PawPal task.

    The agent follows a simple plan:
    1. Validate the request.
    2. Find the matching pet.
    3. Create a candidate task.
    4. Check for conflicts.
    5. Move the task to the next available slot if needed.
    6. Add the task and return an explanation.
    """

    VALID_PRIORITIES = {"low", "medium", "high"}
    VALID_FREQUENCIES = {"once", "daily", "weekly"}

    def __init__(self, owner: Owner):
        self.owner = owner
        self.scheduler = Scheduler(owner)

    def create_care_plan(self, request: CareRequest) -> CarePlanResult:
        trace = []
        warnings = []

        trace.append("Step 1: Received care request.")
        validation_errors = self._validate_request(request)

        if validation_errors:
            trace.append("Step 2: Request failed validation.")
            return CarePlanResult(
                success=False,
                task=None,
                message="Care plan could not be created because the request was incomplete or unsafe.",
                warnings=validation_errors,
                trace=trace,
            )

        trace.append("Step 2: Request passed validation.")

        pet = self._find_pet(request.pet_name)
        if pet is None:
            trace.append("Step 3: No matching pet found.")
            return CarePlanResult(
                success=False,
                task=None,
                message=f"No pet named '{request.pet_name}' was found.",
                warnings=[f"Available pets: {', '.join(p.name for p in self.owner.pets)}"],
                trace=trace,
            )

        trace.append(f"Step 3: Matched request to pet '{pet.name}'.")

        candidate_task = Task(
            description=request.care_goal,
            time=request.preferred_time,
            duration=request.duration,
            priority=request.priority,
            frequency=request.frequency,
            pet_name=pet.name,
            due_date=date.today(),
        )

        trace.append("Step 4: Created candidate task.")

        existing_tasks = self.owner.get_all_tasks()
        conflicts = self._find_candidate_conflicts(candidate_task, existing_tasks)

        if conflicts:
            trace.append("Step 5: Conflict detected. Searching for next available slot.")
            warnings.extend(conflicts)

            next_slot = self.scheduler.find_next_available_slot(
                existing_tasks,
                request.preferred_time,
                request.duration,
            )

            if next_slot is None:
                trace.append("Step 6: No available slot found.")
                return CarePlanResult(
                    success=False,
                    task=None,
                    message="Care plan could not be created because no available time slot was found.",
                    warnings=warnings,
                    trace=trace,
                )

            candidate_task.time = next_slot
            warnings.append(f"Task moved from {request.preferred_time} to {next_slot} to avoid a conflict.")
            trace.append(f"Step 6: Task moved to {next_slot}.")
        else:
            trace.append("Step 5: No conflict detected.")

        pet.add_task(candidate_task)
        trace.append("Step 7: Task added to PawPal schedule.")

        return CarePlanResult(
            success=True,
            task=candidate_task,
            message=(
                f"Created care task for {pet.name}: '{candidate_task.description}' "
                f"at {candidate_task.time} for {candidate_task.duration} minutes."
            ),
            warnings=warnings,
            trace=trace,
        )

    def _find_candidate_conflicts(self, candidate_task: Task, existing_tasks: List[Task]) -> List[str]:

        """Return conflicts only between the candidate task and existing tasks. """
        conflicts = []

        candidate_start = self.scheduler._time_to_minutes(candidate_task.time)
        candidate_end = candidate_start + candidate_task.duration

        for task in existing_tasks:
            task_start = self.scheduler._time_to_minutes(task.time)
            task_end = task_start + task.duration

            if candidate_start < task_end and task_start < candidate_end:
                conflicts.append(
                    f"Conflict: new task '{candidate_task.description}' "
                    f"({candidate_task.time}, {candidate_task.duration} min) overlaps with "
                    f"{task.pet_name}'s task '{task.description}' "
                    f"({task.time}, {task.duration} min)"
                )

        return conflicts
    
    def _find_pet(self, pet_name: str) -> Optional[Pet]:
        for pet in self.owner.pets:
            if pet.name.lower() == pet_name.lower():
                return pet
        return None

    def _validate_request(self, request: CareRequest) -> List[str]:
        errors = []

        if not request.pet_name.strip():
            errors.append("Pet name is required.")

        if not request.care_goal.strip():
            errors.append("Care goal is required.")

        if not self._is_valid_time(request.preferred_time):
            errors.append("Preferred time must use HH:MM 24-hour format.")

        if request.duration <= 0:
            errors.append("Duration must be greater than 0 minutes.")

        if request.duration > 240:
            errors.append("Duration is unusually long. Please split care into smaller tasks.")

        if request.priority not in self.VALID_PRIORITIES:
            errors.append("Priority must be low, medium, or high.")

        if request.frequency not in self.VALID_FREQUENCIES:
            errors.append("Frequency must be once, daily, or weekly.")

        return errors

    def _is_valid_time(self, time_text: str) -> bool:
        try:
            parts = time_text.split(":")
            if len(parts) != 2:
                return False

            hours = int(parts[0])
            minutes = int(parts[1])

            return 0 <= hours <= 23 and 0 <= minutes <= 59
        except ValueError:
            return False