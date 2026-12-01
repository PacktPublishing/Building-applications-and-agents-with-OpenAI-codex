"""One SDK Agent with a hardcoded weather lookup tool."""

import os

from agents import Agent, RunConfig, function_tool


def weather_for_city(city: str) -> str:
    """Look up the city's temperature, conditions, and humidity."""
    weather = {
        "seattle": "Seattle: 12°C, cloudy, 76% humidity.",
        "san francisco": "San Francisco: 18°C, sunny, 62% humidity.",
        "portland": "Portland: 15°C, light rain, 85% humidity.",
    }
    return "Synthetic weather data. " + weather.get(
        city.strip().lower(), "Available cities: Seattle, San Francisco, and Portland."
    )


@function_tool
def get_weather(city: str) -> str:
    """Look up synthetic weather for Seattle, San Francisco, or Portland."""
    return weather_for_city(city)


def build_agent() -> Agent:
    return Agent(
        name="weather_assistant",
        instructions=(
            "For weather questions, call get_weather with the requested city before answering. "
            "Report the temperature in Celsius, conditions, and humidity from the tool. "
            "Label the weather as synthetic. If a city is unavailable, list the supported "
            "cities from the tool response without guessing its weather."
        ),
        model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
        tools=[get_weather],
    )


def build_run_config(session_id: str) -> RunConfig:
    return RunConfig(
        workflow_name="lab11_agentcore",
        group_id=session_id,
        trace_metadata={"lab": "11", "hosting": "agentcore", "data": "synthetic"},
        # The instrumentation library consumes SDK tracing callbacks. Disabling
        # SDK tracing here would also suppress its agent/model/tool spans.
        tracing_disabled=False,
        trace_include_sensitive_data=True,
    )
