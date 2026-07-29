from autonomous_agent import AutonomousAgent, AgentConfig
from autonomous_agent.memory import JsonMemory


def test_agent_writes_file_and_remembers_task(tmp_path):
    memory = JsonMemory(tmp_path / "memory.json")
    agent = AutonomousAgent(config=AgentConfig(max_steps=3), memory=memory)

    results = agent.run("создай файл и запомни это")

    assert all(result.ok for result in results)
    assert memory.recall("last_task") == "создай файл и запомни это"
