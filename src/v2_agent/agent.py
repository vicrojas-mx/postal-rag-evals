from anthropic import Anthropic
import anthropic
from dotenv import load_dotenv
from typing import Any
from v2_agent.tools import SEARCH_TOOL_PARMS, get_context_from_query_string

from ingest.embeddings import LocalEmbedder
from ingest.vectorstore import restore_vector_store, EMBEDDING_MODEL, INDEX_PATH


SYSTEM_PROMPT = ("You are a helpful assistant. "
                 "You should call the required tools to answer questions about  usps retail store operations, services and policies, the tool may be called many times as required "
                 "Your answer should come ONLY from the provided context of the tools, Cite the section number (e.g. 'per 7-14.2'), "
                 "If it's not in the search results of po-209_-_2023.pdf usps Retail Operations Handbook, answer exactly: 'I don't know.', answer in the same language as the question. "
                 "Responsibilities must be clearly defined on who does activities and who supervises, 'must' is not the same as 'may' or 'should' don't append information not contained in the operations book "
                 "Information not relevant and not directly related to the question asked should be left out even if its true ")

ANSWER_MODEL = "claude-opus-5-5"

def run_agent(question:str, client: Anthropic, store: Any, model:str, max_turns=5) -> str:
    messages=[{"role":"user", "content": question}]

    response_content_list = []
    current_turn = 0
    while current_turn < max_turns:
        current_turn += 1
        response = client.beta.messages.create(
                model = model,
                max_tokens = 16000,
                output_config={"effort": "low"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                system=SYSTEM_PROMPT,
                tools=[SEARCH_TOOL_PARMS],
                messages=messages
            )

        if response.stop_reason == "refusal":
            response_content_list.append(f"Question: {question} was rejected.")
            break
        elif response.stop_reason == "end_turn":
            for block in response.content:
                  if block.type == "text":
                      response_content_list.append(block.text)
            break
        elif response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tools_output_results = []
            for block in response.content:
                  if block.type == "tool_use":
                    try:
                        print(f"Tool input block: {block.input}")
                        tool_context = get_context_from_query_string(block.input, store)
                        tool_result = {
                            "type": "tool_result", 
                            "tool_use_id": block.id, 
                            "content": tool_context
                            }
                        tools_output_results.append(tool_result)
                    except Exception as e:
                        tool_result = {
                            "type": "tool_result", 
                            "tool_use_id": block.id, 
                            "content": str(e),
                            "is_error": True
                        }
                        tools_output_results.append(tool_result)

            messages.append({"role": "user", "content": tools_output_results})
        else:
            for block in response.content:
                    if block.type == "text":
                        response_content_list.append(block.text)
            break
    else:
        response_content_list.append(f"Agent executed more times than the maximum allowed, Maximum allowed: {max_turns}, Calls Made: {current_turn}")

    response_content = "\n".join(response_content_list)
    return response_content


if __name__ == "__main__":
    question = "¿dónde pido más rollos pa' la máquina self-serve, carnal?"
    load_dotenv(override=True)
    client = anthropic.Anthropic()
    embedder = LocalEmbedder(EMBEDDING_MODEL)
    store = restore_vector_store(INDEX_PATH, embedder=embedder)

    print("Before calling the super agent ********")
    print(run_agent(question=question, client=client, store=store, model=ANSWER_MODEL, max_turns=5))
    print("super agent ended********")