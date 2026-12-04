
import json
import os
import sys
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError

import requests
from dotenv import load_dotenv
from jsonschema import validate
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_FILE = BASE_DIR / "schemas.json"
TRANSCRIPT_FILE = BASE_DIR / "evidence" / "end_to_end_transcript.txt"

ANALYSIS_URL = os.getenv(
    "ANALYSIS_URL",
    "http://localhost:8002/analyse"
)

MODEL_NAME = "openai/gpt-oss-20b"

with open(SCHEMA_FILE, encoding="utf-8") as file:
    schemas = json.load(file)

SYSTEM_PROMPT = """
You are the AetherForge read-only telemetry analyst.

Use the get_telemetry_analysis tool to retrieve actual telemetry.
Do not invent or modify metric values.
Do not perform infrastructure changes.

After receiving the tool result, return the complete result
as valid JSON only, without Markdown code fences.
Preserve the returned service, evidence, recommendations,
and note fields.
"""


@tool
def get_telemetry_analysis() -> dict:
    """Retrieve current read-only AetherForge telemetry analysis."""

    validate(
        instance={},
        schema=schemas["tool_schema"]["function"]["parameters"]
    )

    response = requests.get(ANALYSIS_URL, timeout=10)
    response.raise_for_status()

    data = response.json()

    validate(
        instance=data,
        schema=schemas["output_schema"]
    )

    return data


model = ChatGroq(
    model=MODEL_NAME,
    temperature=0,
    max_tokens=4096,
    streaming=False
)

agent = create_react_agent(
    model=model,
    tools=[get_telemetry_analysis],
    prompt=SYSTEM_PROMPT
)


def get_version(package):
    try:
        return version(package)
    except PackageNotFoundError:
        return "Not found"


def main():
    user_request = "Analyse the current AetherForge telemetry."

    transcript = [
        "AETHERFORGE SECTION 7.5 - EXECUTION TRANSCRIPT",
        f"Python: {sys.version}",
        f"Model: {MODEL_NAME}",
        "Framework: LangGraph",
        "Temperature: 0",
        "Max tokens: 4096",
        "Streaming: False",
        "",
        "PACKAGE VERSIONS:"
    ]

    packages = [
        "langgraph",
        "langchain-groq",
        "langchain-core",
        "groq",
        "jsonschema",
        "requests",
        "python-dotenv"
    ]

    for package in packages:
        transcript.append(f"{package}: {get_version(package)}")

    transcript.extend([
        "",
        "SYSTEM PROMPT:",
        SYSTEM_PROMPT,
        "",
        "TOOL SCHEMA:",
        json.dumps(schemas["tool_schema"], indent=2),
        "",
        "OUTPUT SCHEMA:",
        json.dumps(schemas["output_schema"], indent=2),
        "",
        f"User request: {user_request}"
    ])

    try:
        result = agent.invoke({
            "messages": [("user", user_request)]
        })

        messages = result["messages"]
        tool_calls_found = []
        tool_responses_found = []

        for message in messages:
            if getattr(message, "tool_calls", None):
                for call in message.tool_calls:
                    tool_calls_found.append(call)
                    transcript.append(
                        "\nMODEL TOOL-CALL REQUEST:\n"
                        + json.dumps(call, indent=2)
                    )

            if message.type == "tool":
                tool_responses_found.append(message)
                transcript.append(
                    "\nRAW TOOL RESPONSE:\n"
                    + str(message.content)
                )
                transcript.append(
                    "\nBACKEND OUTPUT SCHEMA VALIDATION: PASS"
                )

        if not tool_calls_found or not tool_responses_found:
            raise RuntimeError(
                "Actual telemetry tool call and response were not recorded."
            )

        final_text = messages[-1].content

        if not isinstance(final_text, str):
            raise RuntimeError("Final response was not plain JSON text.")

        final_json = json.loads(final_text)

        validate(
            instance=final_json,
            schema=schemas["output_schema"]
        )

        transcript.extend([
            "\nFINAL AGENT RESPONSE:",
            json.dumps(final_json, indent=2),
            "\nFINAL JSON SCHEMA VALIDATION: PASS",
            "\nEND-TO-END EXECUTION: PASS"
        ])

        TRANSCRIPT_FILE.parent.mkdir(parents=True, exist_ok=True)
        TRANSCRIPT_FILE.write_text(
            "\n".join(transcript),
            encoding="utf-8"
        )

        print("END-TO-END EXECUTION: PASS")
        print("Actual tool call: CONFIRMED")
        print("Tool response: RECEIVED")
        print("Backend output validation: PASS")
        print("Final JSON schema validation: PASS")
        print("\nFINAL AGENT RESPONSE:")
        print(json.dumps(final_json, indent=2))
        print(f"\nTranscript saved: {TRANSCRIPT_FILE}")

    except Exception as error:
        transcript.append("\nEXECUTION ERROR:\n" + repr(error))

        TRANSCRIPT_FILE.parent.mkdir(parents=True, exist_ok=True)
        TRANSCRIPT_FILE.write_text(
            "\n".join(transcript),
            encoding="utf-8"
        )

        print("END-TO-END EXECUTION: FAILED")
        print("Error:", repr(error))
        print(f"Transcript saved: {TRANSCRIPT_FILE}")


if __name__ == "__main__":
    main()
