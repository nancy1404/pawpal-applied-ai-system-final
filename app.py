import streamlit as st

from care_plan_agent import CarePlanAgent, CareRequest
from pawpal_system import Owner, Pet, Task, Scheduler


st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")

st.markdown(
    """
PawPal+ helps a pet owner plan daily care tasks for their pets.
Add an owner, add a pet, schedule tasks, and generate a sorted daily plan.
"""
)

if "owner" not in st.session_state:
    st.session_state.owner = Owner("Jordan")

st.divider()

st.subheader("Owner and Pet")

owner_name = st.text_input("Owner name", value=st.session_state.owner.name)
st.session_state.owner.name = owner_name

pet_name = st.text_input("Pet name", value="Mochi")
species = st.selectbox("Species", ["dog", "cat", "other"])

if st.button("Add pet"):
    new_pet = Pet(pet_name, species)
    st.session_state.owner.add_pet(new_pet)
    st.success(f"Added {pet_name} the {species}.")

if st.session_state.owner.pets:
    st.write("Current pets:")
    st.table(
        [
            {"name": pet.name, "species": pet.species}
            for pet in st.session_state.owner.pets
        ]
    )
else:
    st.info("No pets yet. Add one above.")

st.divider()

st.subheader("Add Care Task")

if st.session_state.owner.pets:
    selected_pet_name = st.selectbox(
        "Choose pet",
        [pet.name for pet in st.session_state.owner.pets],
    )

    task_title = st.text_input("Task title", value="Morning walk")
    task_time = st.text_input("Time (HH:MM)", value="08:00")
    duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)
    frequency = st.selectbox("Frequency", ["once", "daily", "weekly"])

    if st.button("Add task"):
        for pet in st.session_state.owner.pets:
            if pet.name == selected_pet_name:
                pet.add_task(
                    Task(
                        task_title,
                        task_time,
                        int(duration),
                        priority,
                        frequency,
                    )
                )
                st.success(f"Added task for {selected_pet_name}.")
else:
    st.info("Add a pet before creating tasks.")

st.divider()

st.divider()

st.subheader("🤖 CarePlan Agent")

st.markdown(
    """
Use the CarePlan Agent to create a task with validation, conflict checking,
automatic time adjustment, and an explainable planning trace.
"""
)

if st.session_state.owner.pets:
    agent_pet_name = st.selectbox(
        "Choose pet for agent",
        [pet.name for pet in st.session_state.owner.pets],
        key="agent_pet_name",
    )

    care_goal = st.text_input(
        "Care goal",
        value="Training practice",
        key="agent_care_goal",
    )

    preferred_time = st.text_input(
        "Preferred time (HH:MM)",
        value="08:00",
        key="agent_preferred_time",
    )

    agent_duration = st.number_input(
        "Agent task duration (minutes)",
        min_value=1,
        max_value=240,
        value=20,
        key="agent_duration",
    )

    agent_priority = st.selectbox(
        "Agent priority",
        ["low", "medium", "high"],
        index=1,
        key="agent_priority",
    )

    agent_frequency = st.selectbox(
        "Agent frequency",
        ["once", "daily", "weekly"],
        key="agent_frequency",
    )

    if st.button("Create task with CarePlan Agent"):
        agent = CarePlanAgent(st.session_state.owner)
        request = CareRequest(
            pet_name=agent_pet_name,
            care_goal=care_goal,
            preferred_time=preferred_time,
            duration=int(agent_duration),
            priority=agent_priority,
            frequency=agent_frequency,
        )

        result = agent.create_care_plan(request)

        if result.success:
            st.success(result.message)
        else:
            st.error(result.message)

        if result.warnings:
            st.write("Warnings")
            for warning in result.warnings:
                st.warning(warning)

        st.write("Agent Trace")
        for step in result.trace:
            st.write(f"- {step}")
else:
    st.info("Add a pet before using the CarePlan Agent.")

st.subheader("Build Schedule")

scheduler = Scheduler(st.session_state.owner)

show_pending_only = st.checkbox("Show pending tasks only", value=False)

if st.button("Generate schedule"):
    if show_pending_only:
        schedule = scheduler.sort_by_time(scheduler.filter_by_status(False))
    else:
        schedule = scheduler.get_daily_schedule()

    if schedule:
        st.write("Today's Schedule")
        st.table(
            [
                {
                    "time": task.time,
                    "pet": task.pet_name,
                    "task": task.description,
                    "duration": task.duration,
                    "priority": task.priority,
                    "frequency": task.frequency,
                    "completed": task.completed,
                }
                for task in schedule
            ]
        )

        conflicts = scheduler.detect_conflicts(schedule)
        if conflicts:
            for conflict in conflicts:
                st.warning(conflict)
    else:
        st.info("No tasks scheduled yet.")