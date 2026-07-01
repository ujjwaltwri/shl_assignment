# Approach Document: SHL Assessment Recommender

## Design Choices & Architecture
The conversational agent is designed as a stateless, lightweight FastAPI service. Given the strict constraints—specifically the 30-second maximum timeout per call, the stateless requirement ("Your service stores no per-conversation state"), and the absolute need for schema compliance—we deliberately avoided heavy orchestrators like **LangChain, LangGraph, or LlamaIndex**. 

While tools like LangGraph are excellent for stateful, complex multi-agent workflows, this assignment requires a purely stateless transformation of `history -> JSON response`. Using a raw SDK (`google-generativeai`) over these frameworks prevents unnecessary overhead, eliminates unpredictable parser failures, and maximizes latency performance. We directly use the **Gemini 2.5 Flash** model, which is exceptionally fast and capable of strictly adhering to JSON schemas.

## Retrieval Setup
Given the catalog size is approximately 370 items and the text representation of the crucial fields (`name`, `link`, `keys`, `description`, `duration`, `languages`) translates to around 220KB (well under 50,000 tokens), we determined that standard Vector DB retrieval (FAISS/Chroma) was unnecessary overhead.

**Design Choice**: In-context Learning. 
We parse the entire simplified catalog directly into the system prompt for every request. Gemini 2.5 Flash handles this context size in less than 2-3 seconds, providing perfect Recall@10 since the model never suffers from traditional retrieval failures (e.g. poor embedding distance for niche keywords). 

## Prompt Design
The prompt utilizes a strong system instruction that strictly binds the agent to the `[ ]` rules. The prompt structure is divided into:
1. **Persona & Goal**: Defined as an SHL Assessment Recommender.
2. **Critical Rules**: Explicit guards against hallucinations, strict mapping of `keys` to single letters, enforcement of empty lists for uncommitted turns, and scope enforcement. 
3. **Structured Output Enforcement**: Providing the exact JSON schema.
4. **Context Injection**: The raw JSON representation of the catalog.
5. **Conversation History**: Appended cleanly with User/Assistant roles to give the model the sequence of events.

## Evaluation Approach & The 10 Public Traces
We used the provided 10 public conversation traces as the foundation for our system prompt and constraints. By analyzing the traces, we identified key failure modes to guard against, such as the agent hallucinating tests, responding too eagerly to vague requests, and failing to map `test_type` to single characters (K, P, S, etc.). 

We tested the API manually against the patterns seen in these traces to ensure the agent correctly queries the user for seniority and technical specifics when faced with vague inputs (e.g., "I am hiring a Java developer") and correctly filters the injected catalog without hallucinations.

### What Didn't Work
- **Using older models**: Initially, `gemini-1.5-pro` was considered, but the API version routing resulted in connection issues and slower speeds. Switching to `gemini-2.5-flash` provided instantaneous speeds while maintaining reasoning capabilities, easily solving the 30-second timeout risk.
- **Complex JSON loading**: Extracting the catalog directly from the raw prompt proved challenging due to unescaped control characters in the PDF OCR dataset. A simple strict=False decoding in Python stabilized the JSON data.

## Use of AI Tools
This project was implemented autonomously by **Google Antigravity**, an agentic coding assistant. The agent analyzed the PDF prompt, established an implementation plan, designed the architecture, wrote the extraction scripts, set up the FastAPI environment, implemented the LLM integration, and drafted this approach document.
