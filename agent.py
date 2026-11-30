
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
def analyse_assignment(
    brief: str,
    draft: str,
    progress_callback=None
) -> dict:

    # Report progress to the frontend
    def report_progress(percent: int, message: str) -> None:
        if progress_callback is not None:
            progress_callback(percent, message)

    report_progress(5, "Validating your inputs...")

    # Validate user input
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("Assignment brief cannot be empty.")

    if not isinstance(draft, str) or not draft.strip():
        raise ValueError("Student draft cannot be empty.")

    report_progress(12, "Input validation completed. Loading API configuration...")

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

    report_progress(22, "Connected to DeepSeek. Preparing analysis...")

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
                # Report the current analysis round
        round_progress = min(
            35 + (round_number - 1) * 10,
            70
        )

        report_progress(
            round_progress,
            f"AI analysis in progress — round {round_number}/{MAX_TOOL_ROUNDS}"
        )
        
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
                # Report the current processing stage
        if assistant_message.tool_calls:
            report_progress(
                min(round_progress + 8, 78),
                f"Preparing {len(assistant_message.tool_calls)} analysis tool(s)..."
            )
        else:
            report_progress(
                88,
                "Preparing the final six-dimensional assessment..."
            )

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

                if not isinstance(dimensions, list):
                    raise ValueError(
                        f"Dimensions must be a list. "
                        f"Received type: {type(dimensions).__name__}"
                    )

                if len(dimensions) != 6:
                    raise ValueError(
                        f"Expected 6 dimensions, but received {len(dimensions)}."
                    )

                if any(
                    not isinstance(item, dict)
                    for item in dimensions
                ):
                    raise ValueError(
                        "Every assessment dimension must be a dictionary."
                    )

                received_dimensions = [
                    item.get("name") for item in dimensions
                ]

                if received_dimensions != expected_dimensions:
                    raise ValueError(
                        "The six assessment dimensions are invalid.\n"
                        f"Expected: {expected_dimensions}\n"
                        f"Received: {received_dimensions}"
                    )

                # Return the validated result
                report_progress(
                    100,
                    "Coursework analysis completed successfully."
                )
                return {
                    "status": "completed",
                    "final_answer": final_result,
                    "tool_logs": tool_logs,
                    "rounds": round_number
                }

            except json.JSONDecodeError as e:

                raw_answer = assistant_message.content or ""

                start = max(0, e.pos - 150)
                end = min(len(raw_answer), e.pos + 150)

                error_context = raw_answer[start:end]

                return {
                    "status": "error",
                    "error": e.msg,
                    "error_position": e.pos,
                    "error_line": e.lineno,
                    "error_column": e.colno,
                    "error_context": error_context,
                    "tool_logs": tool_logs,
                    "rounds": round_number
                }

            except ValueError as e:

                return {
                    "status": "error",
                    "error": str(e),
                    "tool_logs": tool_logs,
                    "rounds": round_number
                }


        # Save the assistant tool-call message
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )


                # 7. Execute requested Python tools
        total_tool_calls = len(assistant_message.tool_calls)

        for call_index, call in enumerate(
            assistant_message.tool_calls,
            start=1
        ):

            tool_name = call.function.name

            # Calculate the current tool progress
            tool_progress = min(
                round_progress + 8 + int(
                    10 * call_index / total_tool_calls
                ),
                78
            )

            # Display a readable tool name
            tool_labels = {
                "validate_evidence": "Validating assignment evidence",
                "check_word_limit": "Checking word count",
                "check_submission_readiness": "Checking submission readiness",
                "check_citation_consistency": "Checking citation consistency"
            }

            tool_label = tool_labels.get(
                tool_name,
                "Executing analysis tool"
            )

            report_progress(
                tool_progress,
                f"{tool_label} ({call_index}/{total_tool_calls})..."
            )

               # Execute the requested Python tool
            arguments = {}
            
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
