import asyncio
from agents import Agent, GuardrailFunctionOutput, InputGuardrailTripwireTriggered, Runner, input_guardrail, trace
from pydantic import BaseModel
from connection import config



class ChildOutput(BaseModel):
   response : str
   isBelowTemp : bool


Father_agent = Agent(
    name = "Father Agent",
    instructions= "Your task is to stop your children from running ac below 26C temperature.",
    output_type= ChildOutput
    
)
@input_guardrail
async def FatherAgent(ctx, agent, input):
    result = await Runner.run(
            Father_agent,
            input,
            run_config=config
        )
    return GuardrailFunctionOutput(
    output_info=result.final_output.response,
    tripwire_triggered=result.final_output.isBelowTemp
)
Child_agent = Agent(
    name = "child agent",
    instructions= "you are a child Agent. if the guardrail functions does not run return you are in a limited temperature. The Ac is on!!",
    input_guardrails =[FatherAgent]

)    
async def main():
 with trace("Father Agent"):
    try:
         result = await Runner.run(
        Child_agent,
        input= input("What is your ac Temperature??"),
        run_config= config,
   
        
      )
    
        
         print("The Ac is still On!! you are in a limited temperature.")
    except InputGuardrailTripwireTriggered:
       print("Dont go below 26C temperature.")     


if __name__ == "__main__":
 asyncio.run(main())