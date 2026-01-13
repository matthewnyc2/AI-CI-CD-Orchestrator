import pytest
import sys
import os
from unittest.mock import MagicMock, AsyncMock, patch

# Add the repo root to path to allow importing the skill script
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from skills.parallel_problem_solver.solver import JulesSession, MonitorSession

@pytest.mark.asyncio
async def test_jules_session_run_no_questions():
    # Mock the client
    mock_client = MagicMock()
    mock_client.messages.create = AsyncMock()

    # Mock response (immediate final analysis)
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="FINAL ANALYSIS: Analysis Result")]
    mock_client.messages.create.return_value = mock_response

    mock_monitor = MagicMock()

    session = JulesSession(1, "Economic Perspective", mock_client, mock_monitor)
    result = await session.run("Solve world hunger")

    assert result == "Analysis Result"
    mock_client.messages.create.assert_called_once()
    args, kwargs = mock_client.messages.create.call_args
    assert "Economic Perspective" in kwargs['system']
    assert "Solve world hunger" in kwargs['messages'][0]['content']

@pytest.mark.asyncio
async def test_jules_session_run_with_question():
    mock_client = MagicMock()
    mock_client.messages.create = AsyncMock()

    # Sequence of responses: Question -> Final Analysis
    mock_response1 = MagicMock()
    mock_response1.content = [MagicMock(text="QUESTION: What is the budget?")]

    mock_response2 = MagicMock()
    mock_response2.content = [MagicMock(text="FINAL ANALYSIS: The budget is sufficient.")]

    # side_effect allows returning different values for consecutive calls
    mock_client.messages.create.side_effect = [mock_response1, mock_response2]

    # Mock monitor answer
    mock_monitor = AsyncMock()
    mock_monitor.answer_question.return_value = "The budget is unlimited."

    session = JulesSession(1, "Economic Perspective", mock_client, mock_monitor)
    result = await session.run("Solve world hunger")

    assert result == "The budget is sufficient."

    # Check that monitor was asked the question
    mock_monitor.answer_question.assert_called_once_with("What is the budget?", "Economic Perspective")

    # Check that the answer was fed back to the client
    assert mock_client.messages.create.call_count == 2
    second_call_kwargs = mock_client.messages.create.call_args_list[1][1]
    # The history should contain the question and the answer
    messages = second_call_kwargs['messages']
    # The messages list grows during execution. At the end (when asserting), it includes:
    # ... -> [Assistant(Question), User(Answer), Assistant(Final Analysis)]
    # So index -3 is the Question, -2 is the Answer.
    assert messages[-3]['content'] == "QUESTION: What is the budget?"
    assert messages[-2]['content'] == "ANSWER: The budget is unlimited."

@pytest.mark.asyncio
async def test_monitor_generate_angles():
    mock_client = MagicMock()
    mock_client.messages.create = AsyncMock()

    # Return a list of angles
    angles_text = "1. Economic\n2. Social\n3. Political\n4. Technological\n5. Legal\n6. Environmental\n7. Ethical\n8. Historical\n9. Psychological\n10. Scientific\n11. Cultural\n12. Logical"
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text=angles_text)]
    mock_client.messages.create.return_value = mock_response

    monitor = MonitorSession(mock_client)
    angles = await monitor.generate_angles("Test Task")

    assert len(angles) == 12
    assert "Economic" in angles[0]

@pytest.mark.asyncio
async def test_monitor_synthesize():
    mock_client = MagicMock()
    mock_client.messages.create = AsyncMock()

    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Final Document")]
    mock_client.messages.create.return_value = mock_response

    monitor = MonitorSession(mock_client)
    results = {"Angle 1": "Res 1", "Angle 2": "Res 2"}
    doc = await monitor.synthesize("Test Task", results)

    assert doc == "Final Document"
    assert "Res 1" in mock_client.messages.create.call_args[1]['messages'][0]['content']
