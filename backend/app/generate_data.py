import random
from datetime import datetime, timedelta
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_DIR.mkdir(exist_ok=True)

SUPPLIERS = [
    {"Supplier ID": f"SUP{str(i).zfill(3)}", "Supplier Name": name, "Company Name": f"{name} Industries", "Contact Details": f"{name.lower()}@example.com", "City": city, "Country": country, "Product Categories": cat, "Preferred Supplier Flag": random.choice([True, False]), "Standard Lead Time": random.randint(7, 25), "Minimum Order Quantity": random.choice([50, 100, 200])}
    for i, (name, city, country, cat) in enumerate([
        ("Artemis", "Mumbai", "India", "Metals"),
        ("Bridgewater", "Pune", "India", "Electronics"),
        ("Cresta", "Delhi", "India", "Plastics"),
        ("Dynamo", "Bengaluru", "India", "Chemicals"),
        ("Eureka", "Chennai", "India", "Packaging"),
        ("Falcon", "Kolkata", "India", "Machinery"),
        ("Galaxy", "Ahmedabad", "India", "Hardware"),
        ("Horizon", "Hyderabad", "India", "Fasteners"),
        ("Ionix", "Surat", "India", "Textiles"),
        ("Jupiter", "Vadodara", "India", "Rubber"),
    ], start=1)
]

ITEMS = [
    {"Item Code": f"ITM{str(i).zfill(3)}", "Item Name": name, "Category": cat}
    for i, (name, cat) in enumerate([
        ("Steel Sheet", "Metals"),
        ("Copper Wire", "Electronics"),
        ("PVC Resin", "Plastics"),
        ("Solvent", "Chemicals"),
        ("Carton Box", "Packaging"),
        ("Gear Motor", "Machinery"),
        ("Hex Bolt", "Hardware"),
        ("Spring Washer", "Fasteners"),
        ("Polyester Fabric", "Textiles"),
        ("Rubber Seal", "Rubber"),
    ], start=1)
]

start_date = datetime(2024, 1, 1)
po_rows = []
invoice_rows = []
grns = []
price_rows = []
delivery_rows = []
quality_rows = []

po_count = 0
invoice_count = 0
grn_count = 0

for supplier in SUPPLIERS:
    supplier_id = supplier["Supplier ID"]
    category = supplier["Product Categories"]
    supplier_items = [item for item in ITEMS if item["Category"] == category]
    deliveries = 0
    late = 0
    total_delay = 0
    for month in range(18):
        order_date = start_date + timedelta(days=month * 20)
        item = random.choice(supplier_items)
        qty = random.choice([100, 150, 200, 250])
        unit_price = random.uniform(20, 120)
        total_amount = round(qty * unit_price, 2)
        lead_days = supplier["Standard Lead Time"] + random.randint(-3, 7)
        expected_delivery = order_date + timedelta(days=lead_days)
        delay = random.choice([0, 0, 1, 2, 3, 5])
        actual_delivery = expected_delivery + timedelta(days=delay)
        status = "Delivered" if actual_delivery <= order_date + timedelta(days=lead_days + 7) else "Late"
        po_count += 1
        po_number = f"PO{str(po_count).zfill(4)}"
        po_rows.append({
            "PO Number": po_number,
            "Supplier ID": supplier_id,
            "Item Code": item["Item Code"],
            "Item Name": item["Item Name"],
            "Category": item["Category"],
            "Quantity Ordered": qty,
            "Unit Price": round(unit_price, 2),
            "Total Amount": total_amount,
            "Order Date": order_date.date(),
            "Expected Delivery Date": expected_delivery.date(),
            "Actual Delivery Date": actual_delivery.date(),
            "Purchase Status": status,
            "Payment Terms": random.choice(["Net 30", "Net 60", "Net 90", "Early Payment Discount"]),
        })
        invoice_count += 1
        invoice_date = order_date + timedelta(days=random.randint(3, 15))
        paid = random.choice([True, True, True, False])
        payment_date = invoice_date + timedelta(days=random.randint(15, 45)) if paid else None
        outstanding = 0.0 if paid else round(total_amount * random.uniform(0.3, 0.8), 2)
        invoice_rows.append({
            "Invoice Number": f"INV{str(invoice_count).zfill(4)}",
            "PO Number": po_number,
            "Invoice Amount": total_amount,
            "Invoice Date": invoice_date.date(),
            "Payment Status": "Paid" if paid else "Open",
            "Payment Date": payment_date.date() if payment_date else "",
            "Outstanding Amount": outstanding,
        })
        grn_count += 1
        qty_received = qty - random.choice([0, 0, 5, 10])
        qty_rejected = qty - qty_received
        quality_ok = random.choice(["Pass", "Pass", "Pass", "Inspect"])
        quality_score = random.randint(70, 98) if quality_ok == "Pass" else random.randint(50, 75)
        grns.append({
            "GRN Number": f"GRN{str(grn_count).zfill(4)}",
            "PO Number": po_number,
            "Quantity Received": qty_received,
            "Quantity Rejected": qty_rejected,
            "Inspection Status": quality_ok,
            "Quality Score": quality_score,
            "Damage Description": "" if qty_rejected == 0 else "Surface defect"
        })
        price_rows.append({
            "Supplier": supplier_id,
            "Item": item["Item Name"],
            "Historical Price": round(unit_price * random.uniform(0.92, 0.98), 2),
            "Current Price": round(unit_price, 2),
            "Effective Date": order_date.date(),
        })
        deliveries += 1
        if delay > 0:
            late += 1
            total_delay += delay
        if random.random() < 0.15:
            quality_rows.append({
                "Supplier": supplier_id,
                "Item": item["Item Name"],
                "Defect Type": random.choice(["Scratch", "Warp", "Crack"]),
                "Return Quantity": random.choice([5, 8, 10]),
                "Complaint Severity": random.choice(["Medium", "High"]),
                "Replacement Cost": round(random.uniform(100, 300), 2),
            })
    delivery_rows.append({
        "Supplier": supplier_id,
        "Total Deliveries": deliveries,
        "On-Time Deliveries": deliveries - late,
        "Late Deliveries": late,
        "Average Delay": round(total_delay / max(1, late), 1),
        "Average Lead Time": supplier["Standard Lead Time"],
    })

market_indices = []
for period in range(18):
    date = (start_date + timedelta(days=30 * period)).date()
    market_indices.append({
        "Date": date,
        "Index Name": "Steel Price Index",
        "Category": "Metals",
        "Value": round(120 + period * 1.4 + random.uniform(-3, 3), 2),
    })
    market_indices.append({
        "Date": date,
        "Index Name": "Polymer Input Index",
        "Category": "Plastics",
        "Value": round(95 + period * 1.1 + random.uniform(-2, 2), 2),
    })
    market_indices.append({
        "Date": date,
        "Index Name": "Electronics Commodity Index",
        "Category": "Electronics",
        "Value": round(88 + period * 0.9 + random.uniform(-2, 2), 2),
    })
    market_indices.append({
        "Date": date,
        "Index Name": "Chemical Feedstock Index",
        "Category": "Chemicals",
        "Value": round(105 + period * 1.2 + random.uniform(-2.5, 2.5), 2),
    })

pd.DataFrame(SUPPLIERS).to_csv(DATA_DIR / "supplier_master.csv", index=False)
pd.DataFrame(po_rows).to_csv(DATA_DIR / "purchase_orders.csv", index=False)
pd.DataFrame(invoice_rows).to_csv(DATA_DIR / "invoice_history.csv", index=False)
pd.DataFrame(grns).to_csv(DATA_DIR / "grn.csv", index=False)
pd.DataFrame(price_rows).to_csv(DATA_DIR / "price_history.csv", index=False)
pd.DataFrame(delivery_rows).to_csv(DATA_DIR / "delivery_performance.csv", index=False)
pd.DataFrame(quality_rows).to_csv(DATA_DIR / "quality_incidents.csv", index=False)
pd.DataFrame(market_indices).to_csv(DATA_DIR / "external_signals.csv", index=False)

print("Data generation complete.")
