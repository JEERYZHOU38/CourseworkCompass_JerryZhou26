
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    check_word_limit,
    validate_evidence,
    check_submission_readiness,
    check_citation_consistency
)

from tool_schemas import TOOLS

from evaluation_prompts import (
    ACADEMIC_STYLE_PROMPT,
    ARGUMENTATION_PROMPT,
    COHERENCE_COHESION_PROMPT,
    CITATION_QUALITY_PROMPT,
    FINAL_REPORT_PROMPT
)

# 1. Register available Python tools
TOOL_FUNCTIONS = {
    "check_word_limit": check_word_limit,
    "validate_evidence": validate_evidence,
    "check_submission_readiness": check_submission_readiness,
    "check_citation_consistency": check_citation_consistency
}

# 2. Define the Agent's behaviour
SYSTEM_PROMPT = """
You are Coursework Compass, an AI assignment
analysis and submission readiness assistant.

Your tasks are:

1. Extract requirements from the original assignment brief.
2. Identify missing or unclear information.
3. Check extracted requirements against the original brief.
4. Check the student's actual draft against the requirements.
5. Use the word-count tool when a word limit is specified.
6. Use the checklist tool to identify incomplete requirements.

Important rules:

- Never invent assignment requirements.
- Use evidence from the original brief.
- Do not assume an unspecified referencing style.
- Assess the actual draft, not merely the student's claims.
- Only mark a requirement completed when the draft
  provides sufficient evidence.
- If evidence is insufficient, leave the item pending.
- Explain uncertainty and limitations clearly.
- Do not claim that a mechanical check proves
  academic quality.

Use the available tools when necessary.
After receiving tool results, provide a structured
assignment analysis and submission readiness report.
"""
SYSTEM_PROMPT += "\n\n" + ACADEMIC_STYLE_PROMPT

SYSTEM_PROMPT += "\n\n" + ARGUMENTATION_PROMPT

SYSTEM_PROMPT += "\n\n" + COHERENCE_COHESION_PROMPT

SYSTEM_PROMPT += "\n\n" + CITATION_QUALITY_PROMPT

SYSTEM_PROMPT += "\n\n" + FINAL_REPORT_PROMPT


SYSTEM_PROMPT += """

TOOL RESULT CONSISTENCY RULES:

1. Evaluate each requirement against the actual draft,
   not merely the student's reported progress.

2. When a tool verifies a requirement, use its result
   as evidence for the final assessment.

3. If a later tool provides new information that changes
   an earlier checklist result, update the assessment
   accordingly. Do not blindly reuse outdated results.

4. Distinguish mechanical checks from academic judgments.
   For example, a draft can satisfy the word limit while
   still being incomplete or irrelevant to the assignment.

5. If a requirement cannot be assessed reliably, mark it
   as not_assessable and explain why.

6. Do not claim that a requirement is completed unless
   the actual draft or a reliable tool result supports it.

7. If citation information is absent, clearly state that
   citation consistency cannot yet be assessed.
"""


# 3. Maximum number of tool-calling rounds
MAX_TOOL_ROUNDS = 5


# 4. Main Agent function
def analyse_assignment(brief: str, draft: str) -> dict:

    # Validate user input
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("Assignment brief cannot be empty.")

    if not isinstance(draft, str) or not draft.strip():
        raise ValueError("Student draft cannot be empty.")

    # Load API configuration
    load_dotenv()

    api_key = os.getenv("DEEPSEEK_API_KEY")

    if not api_key:
        raise ValueError("DeepSeek API Key not found.")

    # Connect to DeepSeek
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    # Prepare conversation
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"""
Please analyse this assignment.

ORIGINAL ASSIGNMENT BRIEF:
{brief}

STUDENT'S ACTUAL DRAFT:
{draft}

Extract the requirements, examine the draft,
perform appropriate checks using the available tools,
and generate a final submission readiness report.
"""
        }
    ]

    # Store tool execution records
    tool_logs = []

    # 5. Start the Agent loop
    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        response = client.chat.completions.create(
            model="deepseek-flash",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            stream=False,
            response_format={"type": "json_object"},
            extra_body={
                "thinking": {"type": "disabled"}
            }
        )

        assistant_message = response.choices[0].message

        # 6. Check whether the model requested tools
              # 6. Check whether the model requested tools
        
        # 6. Check whether the model requested tools
        if not assistant_message.tool_calls:

            try:
                # Parse the JSON response
                final_result = json.loads(
                    assistant_message.content or "{}"
                )

                # Check whether the response is a JSON object
                if not isinstance(final_result, dict):
                    raise ValueError(
                        "The final result must be a JSON object."
                    )

                # Check required fields
                required_fields = {
                    "title",
                    "subtitle",
                    "overall_assessment",
                    "dimensions",
                    "revision_plan",
                    "reliability_notes",
                    "summary"
                }

                missing_fields = required_fields - set(final_result.keys())

                if missing_fields:
                    raise ValueError(
                        f"Missing required fields: {missing_fields}"
                    )

                # Check the six assessment dimensions
                expected_dimensions = [
                    "Assignment Compliance",
                    "Academic Style and Genre",
                    "References and Citations",
                    "Argumentation and Reasoning",
                    "Coherence",
                    "Cohesion"
                ]

                dimensions = final_result.get("dimensions")

                if (
                    not isinstance(dimensions, list)
                    or any(
                        not isinstance(item, dict)
                        for item in dimensions
                    )
                    or [
                        item.get("name")
                        for item in dimensions
                    ] != expected_dimensions
                ):
                    raise ValueError(
                        "The six assessment dimensions are invalid."
                    )

                # Return the validated result
                return {
                    "status": "completed",
                    "final_answer": final_result,
                    "tool_logs": tool_logs,
                    "rounds": round_number
                }

            except (json.JSONDecodeError, ValueError) as e:
                return {
                    "status": "error",
                    "error": str(e),
                    "raw_answer": assistant_message.content or "",
                    "tool_logs": tool_logs,
                    "rounds": round_number
                }

        # Save the assistant tool-call message
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )


        # 7. Execute requested Python tools
        for call in assistant_message.tool_calls:

            tool_name = call.function.name

            try:
                if tool_name not in TOOL_FUNCTIONS:
                    raise ValueError(
                        f"Unknown tool: {tool_name}"
                    )

                arguments = json.loads(
                    call.function.arguments
                )

                if not isinstance(arguments, dict):
                    raise ValueError(
                        "Tool arguments must be a JSON object."
                    )

                result = TOOL_FUNCTIONS[tool_name](
                    **arguments
                )

            except Exception as error:
                result = {
                    "error": str(error)
                }

            # Record execution
            tool_logs.append({
                "tool": tool_name,
                "arguments": arguments if "arguments" in locals() else {},
                "result": result
            })

            # Return result to DeepSeek
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    # 8. Handle maximum tool rounds
    return {
        "status": "incomplete",
        "final_answer": (
            "The Agent reached its maximum tool-calling rounds."
        ),
        "tool_logs": tool_logs,
        "rounds": MAX_TOOL_ROUNDS
    }
