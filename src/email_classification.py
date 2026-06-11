from pydantic import BaseModel, Field
from typing import Literal
from langchain_openai import OpenAI,ChatOpenAI
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate, load_prompt 
import json
import asyncio
from tqdm import tqdm

class RouterSchema(BaseModel):
    """Analyze the unread email and route it according to its content."""

    reasoning: str = Field(
        description="Step-by-step reasoning behind the classification."
    )
    classification: Literal["Normal", "Urgent", "Low Priority"] = Field(
        description="The classification of an email: 'Normal' for Needs attention but not immediately "
        "'Urgent' for Needs action immediately "
        "'Low Priority' for non-actionable",
    )



llm = ChatOpenAI(
    openai_api_base="http://127.0.0.1:8080/v1",
    openai_api_key="not-needed",                  
    model_name="Qwen_Qwen2.5-7B-Instruct",                          
    temperature=0
)
# Load prompt from YAML file
prompt_template = load_prompt("prompts/EmailPrompt.yaml")


llm_router = llm.with_structured_output(RouterSchema) 


all_document_synthetic=[]
with open("data/preprocceed_emails.json","r") as file:
        data=json.load(file)   



async def invoke_chain():
    for all_msg in tqdm(data):
        msg=all_msg["body"]
        # Asynchronous Invocation
        result = await llm_router.ainvoke(prompt_template.format(topic= msg))
        all_document_synthetic.append({
            **all_msg,
            "email_calssification":result.classification,
        })
    

if __name__=="__main__":
    asyncio.run(invoke_chain())

    with open("data/preprocceed_emails.json", "w") as data:
            json.dump(all_document_synthetic,data,ensure_ascii=False, indent=2 )
       