import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

class DataStore:
    def __init__(self):
        self.supplier_master = self._load_csv("supplier_master.csv")
        self.purchase_orders = self._load_csv("purchase_orders.csv", parse_dates=["Order Date", "Expected Delivery Date", "Actual Delivery Date"])
        self.invoice_history = self._load_csv("invoice_history.csv", parse_dates=["Invoice Date", "Payment Date"])
        self.grn = self._load_csv("grn.csv")
        self.price_history = self._load_csv("price_history.csv", parse_dates=["Effective Date"])
        self.delivery_performance = self._load_csv("delivery_performance.csv")
        self.quality_incidents = self._load_csv("quality_incidents.csv")
        self.external_signals = self._load_csv("external_signals.csv", parse_dates=["Date"])

    def _load_csv(self, file_name: str, **kwargs) -> pd.DataFrame:
        file_path = DATA_DIR / file_name
        if not file_path.exists():
            raise FileNotFoundError(f"Missing dataset: {file_path}")
        return pd.read_csv(file_path, **kwargs)

    def get_supplier(self, supplier_id: str):
        return self.supplier_master[self.supplier_master["Supplier ID"] == supplier_id]

    def get_supplier_orders(self, supplier_id: str):
        return self.purchase_orders[self.purchase_orders["Supplier ID"] == supplier_id]

    def get_supplier_invoices(self, supplier_id: str):
        supplier_pos = self.get_supplier_orders(supplier_id)["PO Number"].unique()
        return self.invoice_history[self.invoice_history["PO Number"].isin(supplier_pos)]

    def get_supplier_grn(self, supplier_id: str):
        supplier_pos = self.get_supplier_orders(supplier_id)["PO Number"].unique()
        return self.grn[self.grn["PO Number"].isin(supplier_pos)]

    def get_supplier_price_history(self, supplier_id: str):
        return self.price_history[self.price_history["Supplier"] == supplier_id]

    def get_supplier_quality(self, supplier_id: str):
        return self.quality_incidents[self.quality_incidents["Supplier"] == supplier_id]

    def get_external_signals(self):
        return self.external_signals
