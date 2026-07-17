import json
import os
from google import genai


AGENT_SYSTEM_PROMPT = """You are Gemma, an AI procurement and supplier management agent. You have access to tools that analyze supplier data using machine learning models.

You can perform these tasks:
1. **Supplier Risk Analysis** - Analyze risk scores, identify high-risk suppliers, explain risk factors
2. **Price Anomaly Detection** - Detect unusual price changes using Isolation Forest ML
3. **Supplier Clustering** - Group suppliers into strategic segments using K-Means clustering
4. **Lead Time Prediction** - Predict delivery lead times using Random Forest ML
5. **Market Signal Analysis** - Analyze external market signals and their impact on procurement
6. **Supplier Recommendations** - Suggest alternative suppliers based on risk and performance

IMPORTANT RULES:
- Always use the provided tools/data to answer. Never make up numbers or supplier names.
- Be concise and actionable. Give specific supplier names, scores, and recommendations.
- When analyzing risk, mention the specific factors (late delivery, quality issues, price volatility).
- Format responses clearly with bullet points or structured sections.
- If a user asks about a specific supplier, look up that supplier's data.
- If a user asks a general question, provide an overview with key highlights.
"""


class GemmaAgent:
    def __init__(self, analytics_service):
        self.analytics = analytics_service
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("Gemma_MODEL", "gemma-4-26b-a4b-it")

    def _build_context(self):
        kpis = self.analytics.compute_kpis()
        summaries = self.analytics.supplier_summaries()
        anomalies = self.analytics.price_anomalies()
        clusters = self.analytics.supplier_clusters()
        market = self.analytics.market_signal_insights()

        high_risk = [s for s in summaries if s["risk_status"] == "High"]

        context = f"""=== DASHBOARD KPIs ===
Total Suppliers: {kpis['total_suppliers']}
Active Suppliers: {kpis['active_suppliers']}
Procurement Spend (Current Month): INR {kpis['procurement_spend_current_month']:,.2f}
Average Lead Time: {kpis['average_lead_time']} days
On-Time Delivery Rate: {kpis['on_time_delivery_rate']}%
High-Risk Suppliers: {kpis['high_risk_suppliers']}
Quality Incidents: {kpis['quality_incidents']}
Average Procurement Cost: INR {kpis['average_procurement_cost']:.2f}

=== SUPPLIER RISK SCORES ===
"""
        for s in summaries:
            context += f"- {s['supplier_name']} ({s['supplier_id']}): risk={s['risk_score']}, status={s['risk_status']}, reliability={s['reliability_score']}%, on-time={s['on_time_delivery_rate']}%, lead_time={s['average_lead_time']}d, spend=INR {s['total_spend']:,.2f}, defects={s['defect_rate']}%\n"

        if anomalies:
            context += "\n=== PRICE ANOMALIES DETECTED ===\n"
            for a in anomalies[:5]:
                context += f"- {a.get('Supplier', 'Unknown')}: {a.get('Item', 'N/A')} - Historical: INR {a.get('Historical Price', 0)}, Current: INR {a.get('Current Price', 0)}\n"

        if clusters:
            context += "\n=== SUPPLIER CLUSTERS ===\n"
            for c in clusters:
                context += f"- {c['supplier_name']}: Cluster = {c.get('cluster_name', 'Unknown')}\n"

        if market:
            context += "\n=== MARKET SIGNALS ===\n"
            for m in market:
                trend_dir = "rising" if m['trend'] > 0 else "falling/stable"
                context += f"- {m['index_name']}: {m['latest_value']} (trend: {trend_dir} {abs(m['trend'])}%) - {m['reason']}\n"

        if high_risk:
            context += "\n=== HIGH-RISK SUPPLIER ALERTS ===\n"
            for s in high_risk:
                context += f"- {s['supplier_name']}: Score {s['risk_score']}, On-time {s['on_time_delivery_rate']}%, Lead time {s['average_lead_time']}d\n"

        return context

    def chat(self, user_message: str, history: list = None) -> dict:
        if not self.api_key:
            result = self._local_agent(user_message)
            return {"answer": result["answer"], "tool_used": result.get("tool_used", "local_fallback")}

        try:
            client = genai.Client(api_key=self.api_key)

            context = self._build_context()

            system = AGENT_SYSTEM_PROMPT + "\n\n" + context

            contents = []
            if history:
                for msg in history[-6:]:
                    role = "user" if msg.get("role") == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": msg.get("content", "")}]})

            contents.append({"role": "user", "parts": [{"text": user_message}]})

            response = client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config={
                    "system_instruction": system,
                    "temperature": 0.3,
                    "max_output_tokens": 1024,
                },
            )

            answer = response.text or "I couldn't generate a response. Please try again."
            tool_used = self._detect_tool_used(user_message)

            return {"answer": answer, "tool_used": tool_used}

        except Exception as e:
            result = self._local_agent(user_message)
            return {"answer": result["answer"], "tool_used": result.get("tool_used", "local_fallback")}

    def _detect_tool_used(self, message: str) -> str:
        msg = message.lower()
        if any(w in msg for w in ["anomal", "price spike", "unusual price"]):
            return "anomaly_detection"
        if any(w in msg for w in ["cluster", "segment", "group supplier"]):
            return "clustering"
        if any(w in msg for w in ["lead time", "delivery time", "how long"]):
            return "lead_time_prediction"
        if any(w in msg for w in ["risk", "high risk", "danger"]):
            return "risk_analysis"
        if any(w in msg for w in ["recommend", "alternative", "replace", "switch"]):
            return "recommendations"
        if any(w in msg for w in ["market", "signal", "trend", "index"]):
            return "market_signals"
        return "general_analysis"

    def _local_agent(self, message: str) -> dict:
        msg = message.lower()

        kpis = self.analytics.compute_kpis()
        summaries = self.analytics.supplier_summaries()

        if any(w in msg for w in ["anomal", "price spike", "unusual price"]):
            anomalies = self.analytics.price_anomalies()
            if anomalies:
                lines = []
                for a in anomalies[:5]:
                    lines.append(f"- **{a.get('Supplier', 'Unknown')}** - {a.get('Item', 'N/A')}: Historical INR {a.get('Historical Price', 0)} -> Current INR {a.get('Current Price', 0)}")
                return {"answer": f"**Price Anomalies Detected** ({len(anomalies)} total):\n\n" + "\n".join(lines) + "\n\nThese anomalies were detected using Isolation Forest algorithm analyzing price deviations from historical baselines.", "tool_used": "anomaly_detection"}
            return {"answer": "No price anomalies detected in the current dataset.", "tool_used": "anomaly_detection"}

        if any(w in msg for w in ["cluster", "segment", "group supplier"]):
            clusters = self.analytics.supplier_clusters()
            cluster_groups = {}
            for c in clusters:
                name = c.get("cluster_name", "Unknown")
                if name not in cluster_groups:
                    cluster_groups[name] = []
                cluster_groups[name].append(c["supplier_name"])
            lines = []
            for group, suppliers in cluster_groups.items():
                lines.append(f"- **{group}**: {', '.join(suppliers)}")
            return {"answer": f"**Supplier Clustering Analysis** (K-Means, 5 clusters):\n\n" + "\n".join(lines) + "\n\nClustering is based on reliability, spend, lead time, and defect rate.", "tool_used": "clustering"}

        if any(w in msg for w in ["recommend", "alternative", "replace", "switch"]):
            for s in summaries[:1]:
                recs = self.analytics.supplier_recommendations(s["supplier_id"])
                if recs:
                    lines = [f"- **{r['supplier_name']}**: Risk {r.get('supplier_id', '')} - saves INR {r.get('expected_cost_savings', 0):,.2f}, improves delivery by {r.get('delivery_improvement_days', 0)} days" for r in recs]
                    return {"answer": f"**Supplier Recommendations** (for top supplier alternatives):\n\n" + "\n".join(lines), "tool_used": "recommendations"}
            return {"answer": "No alternative suppliers found with better risk profiles.", "tool_used": "recommendations"}

        if any(w in msg for w in ["market", "signal", "trend", "index"]):
            market = self.analytics.market_signal_insights()
            if market:
                lines = [f"- **{m['index_name']}**: {m['latest_value']} ({m['trend']}%) - {m['reason']}" for m in market]
                return {"answer": f"**Market Signal Analysis**:\n\n" + "\n".join(lines), "tool_used": "market_signals"}
            return {"answer": "No market signals available.", "tool_used": "market_signals"}

        if any(w in msg for w in ["risk", "high risk", "danger"]):
            high_risk = [s for s in summaries if s["risk_status"] == "High"]
            if high_risk:
                lines = [f"- **{s['supplier_name']}**: Score {s['risk_score']}, On-time {s['on_time_delivery_rate']}%, Lead {s['average_lead_time']}d, Defects {s['defect_rate']}%" for s in high_risk]
                return {"answer": f"**High-Risk Supplier Analysis** ({len(high_risk)} suppliers):\n\n" + "\n".join(lines) + "\n\nRisk is computed from: late delivery frequency, lead time, quality incidents, return rate, price volatility, and market signal pressure.", "tool_used": "risk_analysis"}
            return {"answer": "No high-risk suppliers identified currently.", "tool_used": "risk_analysis"}

        high_risk = [s for s in summaries if s["risk_status"] == "High"]
        answer = (
            f"**Supplier Dashboard Overview**\n\n"
            f"- Total Suppliers: {kpis['total_suppliers']} ({kpis['active_suppliers']} active)\n"
            f"- Monthly Spend: INR {kpis['procurement_spend_current_month']:,.2f}\n"
            f"- On-Time Delivery: {kpis['on_time_delivery_rate']}%\n"
            f"- Avg Lead Time: {kpis['average_lead_time']} days\n"
            f"- High-Risk Suppliers: {len(high_risk)}\n"
            f"- Quality Incidents: {kpis['quality_incidents']}\n\n"
            f"Ask me about supplier risk, price anomalies, clustering, lead time predictions, or market signals."
        )
        return {"answer": answer, "tool_used": "general_analysis"}
