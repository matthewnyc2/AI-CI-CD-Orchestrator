import asyncio
import os
import sys
import argparse
import logging
from typing import List, Dict
from anthropic import AsyncAnthropic

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ParallelSolver")

class JulesSession:
    """
    Represents a simulated Jules session (an AI agent) that handles a specific aspect of the task.
    """
    def __init__(self, session_id: int, angle: str, client: AsyncAnthropic, model: str = "claude-3-5-sonnet-20241022"):
        self.session_id = session_id
        self.angle = angle
        self.client = client
        self.model = model
        self.output = ""

    async def run(self, task: str):
        """
        Runs the session for the given task from the specific angle.
        """
        logger.info(f"[Session {self.session_id}] Starting analysis from angle: {self.angle}")

        system_prompt = (
            f"You are Jules, an expert AI engineer and problem solver. "
            f"You are participating in a parallel problem-solving swarm. "
            f"Your specific role is to approach the following task from this perspective: {self.angle}. "
            f"Provide a detailed analysis and solution based solely on this perspective. "
            f"Do not try to solve the whole problem generally; focus deeply on your assigned angle."
        )

        try:
            message = await self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": f"Task: {task}"}
                ]
            )
            self.output = message.content[0].text
            logger.info(f"[Session {self.session_id}] Finished analysis.")
        except Exception as e:
            logger.error(f"[Session {self.session_id}] Error: {e}")
            self.output = f"Error processing angle {self.angle}: {str(e)}"

        return self.output

class MonitorSession:
    """
    Represents the monitor session that synthesizes the results.
    """
    def __init__(self, client: AsyncAnthropic, model: str = "claude-3-5-sonnet-20241022"):
        self.client = client
        self.model = model

    async def generate_angles(self, task: str) -> List[str]:
        """
        Generates 12 distinct angles/perspectives for the task.
        """
        logger.info("Generating 12 distinct perspectives...")
        system_prompt = (
            "You are the Lead Orchestrator Jules. Your job is to decompose a complex task into 12 distinct, "
            "non-overlapping, and comprehensive perspectives or 'angles' for analysis. "
            "Return ONLY a numbered list of the 12 angles."
        )

        try:
            message = await self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": f"Task: {task}\n\nGenerate 12 distinct angles."}
                ]
            )
            content = message.content[0].text
            # Parse the list (simple heuristic)
            lines = [line.strip() for line in content.split('\n') if line.strip() and (line[0].isdigit() or line.startswith('-'))]
            # Ensure we have at least 12, if not, fill with generic ones (fallback)
            angles = lines[:12]
            while len(angles) < 12:
                angles.append(f"Angle {len(angles) + 1}: General Analysis")

            return angles
        except Exception as e:
            logger.error(f"Error generating angles: {e}")
            # Fallback
            return [f"Perspective {i+1}" for i in range(12)]

    async def synthesize(self, task: str, results: Dict[str, str]) -> str:
        """
        Compiles the results from all sessions into a final document.
        """
        logger.info("Synthesizing final document...")

        combined_input = f"Task: {task}\n\n"
        for angle, output in results.items():
            combined_input += f"--- Report from Angle: {angle} ---\n{output}\n\n"

        system_prompt = (
            "You are the Lead Orchestrator Jules. You have received reports from 12 different experts "
            "who analyzed the task from different angles. "
            "Your job is to synthesize these reports into a single, comprehensive, cohesive, and high-quality document. "
            "Resolve any conflicts, merge insights, and structure the final output professionally."
        )

        try:
            message = await self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": combined_input}
                ]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Error synthesizing: {e}")
            return "Error generating final document."

async def main():
    parser = argparse.ArgumentParser(description="Parallel Problem Solver Swarm")
    parser.add_argument("task", help="The task description")
    parser.add_argument("--api-key", help="Anthropic API Key", default=os.environ.get("ANTHROPIC_API_KEY"))
    args = parser.parse_args()

    if not args.api_key:
        print("Error: ANTHROPIC_API_KEY is not set and not provided as argument.")
        sys.exit(1)

    client = AsyncAnthropic(api_key=args.api_key)
    monitor = MonitorSession(client)

    # Step 1: Generate Angles
    angles = await monitor.generate_angles(args.task)
    logger.info(f"Generated angles: {angles}")

    # Step 2: Launch 12 Parallel Sessions
    sessions = [JulesSession(i, angle, client) for i, angle in enumerate(angles)]
    tasks = [session.run(args.task) for session in sessions]

    logger.info("Launching 12 parallel sessions...")
    results_list = await asyncio.gather(*tasks)

    # Map results
    results_map = {angle: result for angle, result in zip(angles, results_list)}

    # Step 3: Monitor/Synthesize
    final_document = await monitor.synthesize(args.task, results_map)

    print("\n\n" + "="*40 + " FINAL DOCUMENT " + "="*40 + "\n")
    print(final_document)
    print("\n" + "="*96 + "\n")

    # Save to file
    with open("final_solution.md", "w") as f:
        f.write(final_document)
    logger.info("Final document saved to 'final_solution.md'")

if __name__ == "__main__":
    asyncio.run(main())
