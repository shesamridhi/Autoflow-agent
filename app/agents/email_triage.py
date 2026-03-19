from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from app.core.config import settings

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, openai_api_key=settings.OPENAI_API_KEY)

def parse_email(state):
    r = llm.invoke([SystemMessage(content="Extract sender, subject, intent from this email. Be brief."), HumanMessage(content=state["email_content"])])
    state["steps_log"].append({"step": "parse_email", "tool": "LLM", "output": r.content, "status": "done"})
    return state

def classify_email(state):
    r = llm.invoke([SystemMessage(content="Classify as URGENT/HIGH/MEDIUM/LOW. State action needed."), HumanMessage(content=state["email_content"])])
    state["classification"] = r.content
    state["steps_log"].append({"step": "classify", "tool": "LLM Classifier", "output": r.content, "status": "done"})
    return state

def check_crm(state):
    mock = "Previous interaction: Contract discussion 3 months ago. Account value: $84K/year."
    state["crm_history"] = mock
    state["steps_log"].append({"step": "check_crm", "tool": "Salesforce API", "output": mock, "status": "done"})
    return state

def draft_reply(state):
    prompt = f"Email: {state['email_content']}\nPriority: {state['classification']}\nCRM: {state['crm_history']}\n\nDraft a professional reply."
    r = llm.invoke([SystemMessage(content="You are an executive assistant."), HumanMessage(content=prompt)])
    state["draft_reply"] = r.content
    state["steps_log"].append({"step": "draft_reply", "tool": "LLM Generation", "output": r.content, "status": "done"})
    return state

def human_approval_gate(state):
    state["steps_log"].append({"step": "human_approval", "tool": "Human Review", "output": f"Draft ready:\n{state['draft_reply']}", "status": "awaiting_human"})
    return state

def send_and_log(state):
    state["steps_log"].append({"step": "send_and_log", "tool": "Gmail + CRM", "output": "Email sent. Activity logged. Follow-up task created.", "status": "done"})
    return state

def run_email_workflow(email_content):
    state = {"email_content": email_content, "classification": None, "crm_history": None, "draft_reply": None, "steps_log": []}
    state = parse_email(state)
    state = classify_email(state)
    state = check_crm(state)
    state = draft_reply(state)
    state = human_approval_gate(state)
    return state

def run_post_approval(state):
    state = send_and_log(state)
    return state
