from datetime import date
from typing import List, Optional
from pydantic import BaseModel


class KpiCard(BaseModel):
    total_suppliers: int
    active_suppliers: int
    procurement_spend_current_month: float
    average_lead_time: float
    on_time_delivery_rate: float
    high_risk_suppliers: int
    quality_incidents: int
    average_procurement_cost: float


class SupplierSummary(BaseModel):
    supplier_id: str
    supplier_name: str
    reliability_score: float
    on_time_delivery_rate: float
    average_lead_time: float
    total_purchase_orders: int
    total_spend: float
    defect_rate: float
    risk_score: float
    risk_status: str
    market_signal_pressure: float = 0.0


class SupplierDetail(BaseModel):
    supplier_id: str
    supplier_name: str
    company_name: str
    contact_details: str
    city: str
    country: str
    product_categories: str
    preferred_supplier: bool
    standard_lead_time: int
    minimum_order_quantity: int
    summary: SupplierSummary
    external_signal_context: List[dict] = []
    procurement_history: List[dict]
    invoices: List[dict]
    grn: List[dict]
    quality_incidents: List[dict]
    price_history: List[dict]
    risk_analysis: dict


class ChatQuery(BaseModel):
    question: str
    history: List[dict] = []


class ChatResponse(BaseModel):
    answer: str
    tool_used: str = "general_analysis"


class AgentQuery(BaseModel):
    message: str
    history: List[dict] = []


class AgentResponse(BaseModel):
    answer: str
    tool_used: str
    context_summary: dict = {}


class LeadTimeQuery(BaseModel):
    supplier_id: str
    item_category: str
    quantity: int
    month: int


class LeadTimeResponse(BaseModel):
    supplier_id: str
    item_category: str
    quantity: int
    month: int
    predicted_lead_time: float
    expected_delivery_days: int
    confidence_score: float
    model_type: str
    feature_importance: dict = {}
