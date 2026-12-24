"""The AI brain of the app: one agent, one task, one search tool."""

from datetime import date

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
from ddgs import DDGS


@tool("web_search")
def web_search(query: str) -> str:
    """Search the web with DuckDuckGo. Input is a short search query."""
    try:
        results = DDGS(timeout=15).text(query, max_results=4)
    except Exception as error:
        return f"Search failed: {error}. Try a different query."

    if not results:
        return "No results found. Try a different query."

    # Keep results short so we stay inside Groq's free token limit
    return "\n\n".join(
        f"Title: {r['title']}\nLink: {r['href']}\nSummary: {r['body'][:250]}"
        for r in results
    )


def run_research(topic: str, api_key: str) -> str:
    """Research a topic and return a report written in Markdown."""

    # Groq speaks the same "language" as OpenAI, so we use CrewAI's
    # OpenAI connector and point it at Groq's address.
    llm = LLM(
        model="openai/gpt-oss-120b",
        provider="openai",
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
        temperature=0.3,
        max_tokens=2500,
        additional_params={"reasoning_effort": "low"},  # saves free tokens
        max_retries=5,  # waits and retries if we hit a rate limit
    )

    researcher = Agent(
        role="Research Analyst",
        goal="Research a topic on the web and write a clear, accurate report",
        backstory=(
            "You are a careful researcher. You only state facts found in your "
            "search results and you explain them in simple language."
        ),
        tools=[web_search],
        llm=llm,
        max_iter=6,  # stops the agent from looping forever
        allow_delegation=False,
        verbose=True,  # shows the agent's steps in the Streamlit logs
    )

    task = Task(
        description=(
            "Today's date is {today}. Research this topic: {topic}\n"
            "Use the web_search tool 2 to 3 times with different queries, "
            "then write the report. Never invent facts or links."
        ),
        expected_output=(
            "A Markdown report of about 500 to 700 words with these sections: "
            "Title, Introduction, Key Findings, Challenges, Conclusion, and "
            "Sources (only links that appeared in the search results)."
        ),
        agent=researcher,
    )

    crew = Crew(
        agents=[researcher],
        tasks=[task],
        process=Process.sequential,
        tracing=False,
    )

    result = crew.kickoff(inputs={"topic": topic, "today": str(date.today())})
    return result.raw
