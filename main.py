import os
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="AI Order & Delivery Resolution API",
    description="Triage hyperlocal delivery support tickets using FastAPI and structured LLM outputs.",
    version="1.0.0",
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class SupportTicket(BaseModel):
    order_id: str = Field(..., example="ORD-98421")
    order_value: float = Field(..., example=650.0)
    delay_minutes: int = Field(..., example=45)
    customer_message: str = Field(
        ...,
        example="My food is 45 minutes late and arrived cold. Very disappointed!",
    )


class TriageResult(BaseModel):
    intent: Literal["late_delivery", "food_quality", "missing_item", "general_inquiry"]
    sentiment: Literal["positive", "neutral", "frustrated", "angry"]
    urgency: Literal["low", "medium", "high"]
    recommended_action: Literal[
        "full_refund", "partial_refund_and_voucher", "apology_voucher", "agent_review"
    ]
    draft_reply: str


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ai-order-resolution-api"}


@app.post("/triage-ticket", response_model=TriageResult)
def triage_ticket(ticket: SupportTicket):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured")

    prompt = f"""
    You are an operations AI assistant for a hyperlocal food and e-commerce delivery platform.
    Analyze the following customer support ticket and apply these business rules:
    - If delay_minutes > 30 and sentiment is frustrated/angry -> recommend 'partial_refund_and_voucher' or 'full_refund' if order_value < 500.
    - Keep the draft_reply polite, concise, and ready for a support agent to send.

    Order ID: {ticket.order_id}
    Order Value: {ticket.order_value}
    Delay (mins): {ticket.delay_minutes}
    Customer Message: "{ticket.customer_message}"
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TriageResult,
                temperature=0.2,
            ),
        )
        return TriageResult.model_validate_json(response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
