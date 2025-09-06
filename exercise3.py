import asyncio
from agents import Agent, GuardrailFunctionOutput, InputGuardrailTripwireTriggered, Runner, input_guardrail, trace
from pydantic import BaseModel
from connection import config
  


class StudentOutput(BaseModel):
  response: str
  isOtherStudent: bool  

Gate_keeper = Agent(
   name = "Gate keeper Agent",
   instructions="Your task is to dont allow student of other school. allow Only Elite English high school Students",
   output_type= StudentOutput

)
@input_guardrail
async def GateKeeper(ctx, agent, input):
  result = await Runner.run(
    Gate_keeper,
    input,
    run_config= config
  )
  return GuardrailFunctionOutput(
    output_info= result.final_output.response,
    tripwire_triggered= result.final_output.isOtherStudent
  )

Student_Agent = Agent(
    name = "Student Agent",
    instructions ="You are a student Agent",
    input_guardrails=[GateKeeper]
)

async def main():
   with trace("Gate Checker"):
    try:
      result = await Runner.run(
        Student_Agent,
        input = input("Your school Name??"),
        run_config = config
       ) 
      print("You are Allowed")
    except InputGuardrailTripwireTriggered:
          print("Sorry You are Not Allowed!!")
      
if __name__ == "__main__":
   asyncio.run(main())