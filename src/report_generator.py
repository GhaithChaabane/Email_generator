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
prompt_summary = load_prompt("prompts/report_generation.yaml")


all_document_synthetic=[]
# Build the chain
chain = prompt_summary | llm 

with open("data/preprocceed_emails.json","r") as file:
        preprocceed_emails=json.load(file) 




emails=[{"email_calssification":email_summary.get("email_calssification"),
 "email_summary":email_summary.get("email_summary"),
 "sender":email_summary.get("sender")
 } for email_summary in preprocceed_emails
]


with open("data/calender_events.json","r") as file:
        calender_event=json.load(file)       

calender=[{
        "summary":calender_events.get("summary"),
        "creator":calender_events.get("creator"),
        "organizer":calender_events.get("organizer"),
        "start":calender_events.get("start"),
        "end":calender_events.get("end"),
} for calender_events in calender_event
]
if __name__=="__main__":
        result = chain.invoke({"email_summary" :emails, "calender_events":calender, })
                
        with open("data/emails_report.md", "w", encoding="utf-8") as f:
                  f.write(result.content)
