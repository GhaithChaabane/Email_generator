from tqdm import tqdm
import asyncio 
from email.message import EmailMessage
from langchain_openai import OpenAI,ChatOpenAI
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate, load_prompt 
import json

llm = ChatOpenAI(
    openai_api_base="http://127.0.0.1:8080/v1",
    openai_api_key="not-needed",                  
    model_name="Qwen_Qwen2.5-7B-Instruct",                          
    temperature=0
)

# Load prompt from YAML file
prompt_summary = load_prompt("prompts/summaryemail.yaml")


all_document_synthetic=[]
# Build the chain
chain = prompt_summary | llm 

with open("data/preprocceed_emails.json","r") as file:
        data=json.load(file)    

async def invoke_chain():
    for all_msg in tqdm(data):
        msg=all_msg["body"]
        id=all_msg["id"]
        # Asynchronous Invocation
        result = await chain.ainvoke(prompt_summary.format(topic= msg))
        all_document_synthetic.append({
            **all_msg,
            "email_summary":result.content,
        })
if __name__=="__main__":
    asyncio.run(invoke_chain())

    with open("data/preprocceed_emails.json", "w") as data:
                    json.dump(all_document_synthetic,data,ensure_ascii=False, indent=2 )