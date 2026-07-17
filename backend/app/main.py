from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from .data_loader import DataStore
from .analytics import AnalyticsService
from .agent import GemmaAgent
from .schemas import (
    KpiCard, SupplierSummary, SupplierDetail,
    ChatQuery, ChatResponse,
    AgentQuery, AgentResponse,
    LeadTimeQuery, LeadTimeResponse,
)

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

app = FastAPI(title="Gemma Supplier Management Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
        "http://localhost:5176",
        "http://127.0.0.1:5176",
        "http://localhost:5177",
        "http://127.0.0.1:5177",
        "http://localhost:5180",
        "http://127.0.0.1:5180",
        "http://localhost:5185",
        "http://127.0.0.1:5185",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "service": "Gemma Supplier Management Agent",
        "status": "running",
        "documentation": "/docs",
        "api_base": "/api",
        "agent_endpoint": "/api/agent/chat",
    }

@app.get("/favicon.ico")
def favicon():
    return Response(status_code=204)

ds = DataStore()
analytics = AnalyticsService(ds)
agent = GemmaAgent(analytics)


@app.get("/api/kpis", response_model=KpiCard)
def get_kpis(as_of_date: str | None = None):
    return analytics.compute_kpis(as_of_date)


@app.get("/api/suppliers", response_model=list[SupplierSummary])
def get_suppliers(as_of_date: str | None = None):
    return analytics.supplier_summaries(as_of_date)


@app.get("/api/suppliers/{supplier_id}", response_model=SupplierDetail)
def get_supplier_detail(supplier_id: str, as_of_date: str | None = None):
    try:
        return analytics.supplier_detail(supplier_id, as_of_date)
    except Exception:
        raise HTTPException(status_code=404, detail="Supplier not found")


@app.get("/api/price-anomalies")
def get_price_anomalies():
    return analytics.price_anomalies()


@app.get("/api/supplier-clusters")
def get_supplier_clusters():
    return analytics.supplier_clusters()


@app.get("/api/lead-time-prediction")
def lead_time_prediction(supplier_id: str, item_category: str, quantity: int, month: int):
    return analytics.lead_time_prediction(supplier_id, item_category, quantity, month)


@app.get("/api/lead-time-all")
def lead_time_all():
    return analytics.lead_time_all_suppliers()


@app.get("/api/procurement-forecast")
def procurement_forecast():
    return analytics.procurement_forecast()


@app.get("/api/recommendations/{supplier_id}")
def supplier_recommendations(supplier_id: str):
    return analytics.supplier_recommendations(supplier_id)


@app.get("/api/external-signals")
def external_signals():
    return analytics.get_external_signals()


@app.get("/api/market-signal-insights")
def market_signal_insights(as_of_date: str | None = None):
    return analytics.market_signal_insights(as_of_date)


@app.get("/api/dashboard")
def dashboard(as_of_date: str | None = None):
    return analytics.dashboard_summary(as_of_date)


@app.get("/api/risk-analysis")
def risk_analysis(as_of_date: str | None = None):
    return analytics.risk_analysis(as_of_date)


@app.get("/api/price-analysis")
def price_analysis(as_of_date: str | None = None):
    return analytics.price_analysis(as_of_date)


@app.get("/api/quality")
def quality_analytics(as_of_date: str | None = None):
    return analytics.quality_analytics(as_of_date)


@app.get("/api/clusters")
def clusters():
    return analytics.cluster_overview()


@app.get("/api/leadtime-forecast")
def leadtime_forecast(supplier_id: str, item_category: str, quantity: int, month: int):
    return analytics.lead_time_prediction(supplier_id, item_category, quantity, month)


@app.get("/api/ml-insights")
def ml_insights():
    return analytics.ml_insights()


@app.get("/api/shap")
def shap_values():
    return analytics.shap_values()


@app.post("/api/chat", response_model=AgentResponse)
def chat(query: AgentQuery):
    return agent_chat(query)


@app.get("/api/risk-distribution")
def risk_distribution():
    return analytics.risk_distribution()


@app.post("/api/agent/chat", response_model=AgentResponse)
def agent_chat(query: AgentQuery):
    result = agent.chat(query.message, query.history)
    kpis = analytics.compute_kpis()
    return AgentResponse(
        answer=result["answer"],
        tool_used=result["tool_used"],
        context_summary={
            "total_suppliers": kpis["total_suppliers"],
            "high_risk": kpis["high_risk_suppliers"],
            "on_time_rate": kpis["on_time_delivery_rate"],
        },
    )


@app.post("/api/gemma-chat", response_model=ChatResponse)
def gemma_chat(query: ChatQuery):
    result = agent.chat(query.question, query.history)
    return ChatResponse(answer=result["answer"], tool_used=result["tool_used"])
