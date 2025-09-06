import asyncio
import rich
from agents import Agent, GuardrailFunctionOutput, InputGuardrailTripwireTriggered, Runner, input_guardrail, trace
from pydantic import BaseModel
from connection import config


class AgentOutput(BaseModel):
    response : str
    isNotRelated : bool

Guardrail_agent = Agent(
    name="Guardrail Agent",
    instructions="""You are a Guardrail Agent, your task is to 
    check student query, their query should be related only to study.
    """,
    output_type= AgentOutput
)

@input_guardrail
async def checker_agent(ctx, agent, input):
    result = await Runner.run(
        Guardrail_agent,
        input,
        run_config=config
        )

    return GuardrailFunctionOutput(
      output_info=result.final_output.response,
      tripwire_triggered= result.final_output.isNotRelated
    )

Teacher_agent = Agent(
    name="Teacher Agent",
    instructions="You are a teacher agent, you help students by answering their queries.",
    input_guardrails = [checker_agent]
)

async def main():
    with trace("GuardrailAgent"):
        try:
            result = await Runner.run(
                Teacher_agent,
                input=input("ask your query:  "),
                run_config=config
            )
           
            print(result.final_output)
        except InputGuardrailTripwireTriggered:
            print("Guardrail triggered: Iam able to answer only study related questions..")

if __name__ == "__main__":
    asyncio.run(main())
