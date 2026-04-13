#  Copyright 2025 Google LLC. This software is provided as-is, without warranty or representation.
"""
Economic Research Agent (ERA) - ADK 2.0 Implementation.
Replaces LangChain/LangGraph with native Vertex AI Agent Development Kit.
"""

import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini

load_dotenv()

# Specialized Skill Imports
from economic_research.tools.bea_skill import fetch_bea_regional_data
from economic_research.tools.bls_skill import (
    labor_force_stats_skill,
    median_hourly_wages_skill,
    state_tax_rate_skill,
    state_union_employment_skill,
)
from economic_research.tools.census_skill import fetch_census_education_stats
from economic_research.tools.eia_skill import fetch_state_electricity_rates
from economic_research.tools.fred_skill import fetch_regional_macro_stats
from economic_research.tools.hud_skill import (
    analyze_housing_affordability,
    fetch_hud_fmr_data,
    fetch_hud_income_limits,
)
from economic_research.tools.real_estate_skill import get_real_estate_roi
from economic_research.tools.regulatory_skill import fetch_regulatory_notices
from economic_research.tools.talent_pipeline_skill import (
    get_talent_pipeline_roi,
)
from economic_research.tools.tax_foundation_skill import fetch_state_tax_rates
from economic_research.tools.trade_skill import fetch_regional_trade_data
from economic_research.tools.economic_demographic_agent import get_economic_indicators
from economic_research.tools.hotel_market_agent import search_hotel_market_data
from economic_research.tools.market_sentiment_agent import get_market_sentiment

from .prompt import Prompts

prompts = Prompts()
ERA_INSTRUCTIONS = prompts.main_era_instructions()


class ERAAgent:
    agent_framework = "google-adk"

    def __init__(self):
        """Standard container for the Reasoning Engine. State-free to ensure cloud pickling stability."""
        pass

    def get_app(self) -> App:
        """Lazily instantiates the ADK App and Agent only when needed."""
        tools = [
            labor_force_stats_skill,
            median_hourly_wages_skill,
            state_tax_rate_skill,
            state_union_employment_skill,
            fetch_regional_macro_stats,
            fetch_state_electricity_rates,
            get_real_estate_roi,
            get_talent_pipeline_roi,
            fetch_census_education_stats,
            fetch_bea_regional_data,
            fetch_hud_fmr_data,
            fetch_hud_income_limits,
            analyze_housing_affordability,
            fetch_state_tax_rates,
            fetch_regional_trade_data,
            fetch_regulatory_notices,
            get_economic_indicators,
            search_hotel_market_data,
            get_market_sentiment,
        ]

        era_agent = Agent(
            name="ERA_Consultant",
            model=Gemini(model_name="gemini-2.5-flash"),
            instruction=ERA_INSTRUCTIONS,
            tools=tools,
        )
        return App(root_agent=era_agent, name="Economic_Research_Agent")

    def generate_executive_memo(self, report_data: str, user_query: str) -> str:
        """
        Calls Gemini 2.5 Flash directly to reformat the consolidated research
        into a Hospitality REIT Executive Memo, tailored to the user's query.
        """
        from google import genai
        
        client = genai.Client()
        
        prompt = f"""You are a Chief Investment Officer (CIO) for a Hospitality REIT. Reformat the following research data into a professional Hospitality REIT Executive Memo.
        Use standard Markdown. Focus on clarity, structure, and professional presentation.

        You should adapt the headers and sections to be highly relevant to the user's query: "{user_query}".
        
        Suggested structure (adapt headers as needed but keep professional):
        # Executive Report: [Tailored Title]
        
        ## 1. Executive Summary
        [Summary tailored to the query]
        
        ## 2. [Relevant Topic 1]
        [Analysis based on data]
        
        ## 3. [Relevant Topic 2]
        [Analysis based on data]
        
        ...
        
        ## N. Verdict & Recommendations
        [Specific actions and recommendations based on the data]

        Rules:
        - Adapt the section headers to best fit the query and the available data.
        - Do NOT include sections with "Data unavailable" if the query was narrow and that data wasn't requested or relevant. Focus on what was asked and what data was found.
        - However, if the query was broad (e.g., "Analyze investment potential") and key data is missing, DO state it is unavailable.
        - Do not alter or invent quantitative figures. Use the exact values provided in the data.
        - Ensure all units are clear (e.g., Millions, Billions, %).
        - **Source Attribution**: You MUST include source attribution (e.g., "Source: FRED", "Source: News article") wherever numbers or news articles are referenced in the text or tables. If the source is not provided in the data, state "Source not specified".
        - Keep the tone professional, objective, and executive-ready.
        - **Handling Failures**: If the provided data consists mostly of error messages, "Data unavailable" statements for all requested metrics, or indicates that the query failed entirely (e.g., "MSA FIPS not found"), do NOT generate a full Hospitality REIT Executive Memo. Instead, return a simple, clear error message explaining that the analysis could not be performed and summarize the failure.
        
        Data to include:
        {report_data}
        """
        
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text
        except Exception as e:
            return f"⚠️ Failed to generate Hospitality REIT Executive Memo: {{e}}\\n\\nOriginal Data:\\n{{report_data}}"

    def query(self, input: str) -> str:
        """Standard Reasoning Engine entry point."""

        # Cloud Secrets fallback using Secret Manager
        def get_cloud_secret(key_name):
            val = os.getenv(key_name)
            if val:
                return val
            try:
                from economic_research.shared_libraries.helper import (
                    access_secret_version,
                )

                # We can hardcode the workshop project-maui for consistency
                return access_secret_version(
                    project_id="project-maui", secret_id=key_name
                )
            except Exception:
                return None

        # Provision keys in runtime environment
        env_vars = {
            "BEA_API_KEY": get_cloud_secret("BEA_API_KEY"),
            "FRED_API_KEY": get_cloud_secret("FRED_API_KEY"),
            "CENSUS_API_KEY": get_cloud_secret("CENSUS_API_KEY"),
            "EIA_API_KEY": get_cloud_secret("EIA_API_KEY"),
            "BLS_API_KEY": get_cloud_secret("BLS_API_KEY"),
            "HUD_API_KEY": get_cloud_secret("HUD_API_KEY"),
            "FEC_API_KEY": get_cloud_secret("FEC_API_KEY"),
            "NEWS_API_KEY": get_cloud_secret("NEWS_API_KEY"),
            "SERPER_API_KEY": get_cloud_secret("SERPER_API_KEY"),
            "CDC_APP_TOKEN": get_cloud_secret("CDC_APP_TOKEN"),
            "OPENFDA_API_KEY": get_cloud_secret("OPENFDA_API_KEY"),
        }
        for k, v in env_vars.items():
            if v:
                os.environ[k] = v

        # Instantiate App & Runner at runtime rather than deploy-time
        app = self.get_app()

        from google.adk.runners import InMemoryRunner
        from google.genai import types

        runner = InMemoryRunner(app=app)
        runner.auto_create_session = True

        import uuid
        session_id = f"web-session-{uuid.uuid4()}"
        responses = runner.run(new_message=types.Content(parts=[types.Part(text=input)]), user_id="web-user", session_id=session_id)
        full_text = ""
        debug_log = []
        for res in responses:
            debug_log.append(f"Type: {type(res)}")
            if hasattr(res, "content") and res.content:
                if res.content.parts:
                    for part in res.content.parts:
                        if part.text:
                            full_text += part.text
                else:
                    debug_log.append("Content has no parts")
            else:
                debug_log.append("No content attribute or content is None")
        
        if not full_text:
            full_text = "⚠️ Debug Info: No text generated.\n" + "\n".join(debug_log)

        # ⚖️ Active Actor-Critic Loop (Self-Correction)
        try:
            from google.adk.apps import App

            from .sub_agents.agent import JudgeAgent

            judge = JudgeAgent().get_agent()
            judge_app = App(root_agent=judge, name="Judge_Review")
            judge_runner = InMemoryRunner(app=judge_app)
            judge_runner.auto_create_session = True

            # Iteration 1: Judge the initial draft
            judge_prompt = (
                "Please audit this draft report. Use Google Search to verify quantitative claims if needed. "
                "If you find contradictions or hallucinations, start your response with '[REJECT]' and explain exactly what to fix."
                f"\n\nDraft:\n{full_text}"
            )
            judge_session_id = f"judge-session-{uuid.uuid4()}"
            judge_responses = judge_runner.run(new_message=types.Content(parts=[types.Part(text=judge_prompt)]), user_id="web-user", session_id=judge_session_id)

            judge_text = ""
            for res in judge_responses:
                if hasattr(res, "content") and res.content.parts:
                    for part in res.content.parts:
                        if part.text:
                            judge_text += part.text

            # If rejected, run Researcher again with the correction context!
            if "[REJECT]" in judge_text:
                print(
                    "⚠️ [Actor-Critic] Judge rejected the draft! Self-correcting..."
                )
                correction_prompt = (
                    f"Your previous draft was REJECTED by the Auditor Judge. Please use your tools to FIX the following discrepancies and generate a final report:\n\n"
                    f"### Auditor Feedback:\n{judge_text}\n\n"
                    f"### Previous Draft:\n{full_text}"
                )

                # Reset runner or run again
                from google.adk.runners import InMemoryRunner
                retry_runner = InMemoryRunner(app=self.get_app())
                retry_runner.auto_create_session = True
                retry_session_id = f"retry-session-{uuid.uuid4()}"
                retry_responses = retry_runner.run(new_message=types.Content(parts=[types.Part(text=correction_prompt)]), user_id="web-user", session_id=retry_session_id)
                corrected_text = ""
                for res in retry_responses:
                    if hasattr(res, "content") and res.content.parts:
                        for part in res.content.parts:
                            if part.text:
                                corrected_text += part.text

                executive_memo = self.generate_executive_memo(corrected_text, input)
                return f"{executive_memo}\n\n---\n### ⚖️ Auditor Judge Feedback on Initial Draft (Resolved via Self-Correction)\n{judge_text}"

            executive_memo = self.generate_executive_memo(full_text, input)
            return f"{executive_memo}\n\n---\n### ⚖️ Auditor Judge Verification (Passed v1)\n{judge_text}"

        except Exception as e:
            return f"{full_text}\n\n---\n⚠️ *Judge verification failed: {e}*"


export_agent = ERAAgent()

# Also export root_agent for local CLI usage
root_agent = export_agent.get_app().root_agent
