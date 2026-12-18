from google.adk.agents.llm_agent import Agent
from pydantic import BaseModel, Field

class Enquiry(BaseModel):
    name:str | None = Field(default=None , description="Student's full name, properly capitalized")
    email:str
    interested_in:str
    budget_inr:int

root_agent = Agent(
    model='gemini-3.5-flash',
    name='Enquiry_Agent',
    description="Extracts students inquiry details from a message",
    instruction='Read the student"s message and extract their details.',
    output_schema=Enquiry
)
