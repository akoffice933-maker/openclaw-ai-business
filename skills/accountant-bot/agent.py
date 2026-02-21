import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class AccountantBot:
    """Финансовый агент для учета доходов и расходов."""

    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir or os.path.expanduser("~/.openclaw/data/accountant")
        os.makedirs(self.data_dir, exist_ok=True)
        self.invoices_file = os.path.join(self.data_dir, "invoices.json")
        self.expenses_file = os.path.join(self.data_dir, "expenses.json")
        self._init_files()

    def _init_files(self):
        """Инициализация файлов, если их нет."""
        for file in [self.invoices_file, self.expenses_file]:
            if not os.path.exists(file):
                with open(file, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)

    def _load_json(self, file_path: str) -> List:
        """Загрузка JSON файла."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_json(self, file_path: str, data: List):
        """Сохранение JSON файла."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def create_invoice(
        self,
        client: str,
        amount: float,
        description: str = "",
        currency: str = "USDC"
    ) -> Dict:
        """Создание нового счета."""
        invoices = self._load_json(self.invoices_file)

        # Генерация ID
        date_str = datetime.now().strftime("%Y%m%d")
        existing_ids = [
            inv.get("id", "") for inv in invoices
            if date_str in inv.get("id", "")
        ]
        next_num = len(existing_ids) + 1
        invoice_id = f"INV-{date_str}-{next_num:03d}"

        invoice = {
            "id": invoice_id,
            "client": client,
            "amount": amount,
            "currency": currency,
            "description": description,
            "status": "pending",
            "created": datetime.now().isoformat(),
            "dueDate": (datetime.now() + timedelta(days=14)).isoformat()
        }

        invoices.append(invoice)
        self._save_json(self.invoices_file, invoices)
        return invoice

    def check_payment(self, invoice_id: str) -> Dict:
        """Проверка статуса оплаты."""
        invoices = self._load_json(self.invoices_file)
        for inv in invoices:
            if inv["id"] == invoice_id:
                # Здесь можно интегрировать проверку с MoltsPay
                return inv
        return {"error": "Invoice not found"}

    def mark_paid(self, invoice_id: str) -> bool:
        """Отметить счет как оплаченный."""
        invoices = self._load_json(self.invoices_file)
        for inv in invoices:
            if inv["id"] == invoice_id:
                inv["status"] = "paid"
                inv["paidAt"] = datetime.now().isoformat()
                self._save_json(self.invoices_file, invoices)
                return True
        return False

    def mark_overdue(self):
        """Отметить просроченные счета."""
        invoices = self._load_json(self.invoices_file)
        updated = False

        for inv in invoices:
            if inv["status"] == "pending":
                due_date = datetime.fromisoformat(inv["dueDate"])
                if datetime.now() > due_date:
                    inv["status"] = "overdue"
                    updated = True

        if updated:
            self._save_json(self.invoices_file, invoices)

    def get_report(self, days: int = 7) -> Dict:
        """Получение отчета за последние N дней."""
        invoices = self._load_json(self.invoices_file)
        cutoff = datetime.now() - timedelta(days=days)

        result = {
            "total": 0,
            "paid": 0,
            "pending": 0,
            "overdue": 0,
            "amount_paid": 0.0,
            "amount_pending": 0.0,
            "amount_overdue": 0.0,
            "period_start": cutoff.isoformat(),
            "period_end": datetime.now().isoformat()
        }

        for inv in invoices:
            created = datetime.fromisoformat(inv["created"])
            if created < cutoff:
                continue

            result["total"] += 1
            if inv["status"] == "paid":
                result["paid"] += 1
                result["amount_paid"] += inv["amount"]
            elif inv["status"] == "overdue":
                result["overdue"] += 1
                result["amount_overdue"] += inv["amount"]
            else:
                result["pending"] += 1
                result["amount_pending"] += inv["amount"]

        return result

    def add_expense(
        self,
        category: str,
        amount: float,
        description: str = "",
        currency: str = "USDC"
    ) -> Dict:
        """Добавление расхода."""
        expenses = self._load_json(self.expenses_file)

        expense = {
            "id": f"EXP-{datetime.now().strftime('%Y%m%d')}-{len(expenses) + 1:03d}",
            "category": category,
            "amount": amount,
            "currency": currency,
            "description": description,
            "created": datetime.now().isoformat()
        }

        expenses.append(expense)
        self._save_json(self.expenses_file, expenses)
        return expense

    def get_expenses_report(self, days: int = 7) -> Dict:
        """Отчет по расходам за последние N дней."""
        expenses = self._load_json(self.expenses_file)
        cutoff = datetime.now() - timedelta(days=days)

        result = {
            "total": 0,
            "total_amount": 0.0,
            "by_category": {},
            "period_start": cutoff.isoformat(),
            "period_end": datetime.now().isoformat()
        }

        for exp in expenses:
            created = datetime.fromisoformat(exp["created"])
            if created < cutoff:
                continue

            result["total"] += 1
            result["total_amount"] += exp["amount"]

            category = exp["category"]
            if category not in result["by_category"]:
                result["by_category"][category] = {"count": 0, "amount": 0.0}
            result["by_category"][category]["count"] += 1
            result["by_category"][category]["amount"] += exp["amount"]

        return result


def main(input_data: Dict) -> Dict:
    """Точка входа для OpenClaw."""
    bot = AccountantBot()
    action = input_data.get("action", "")

    if action == "create_invoice":
        return bot.create_invoice(
            client=input_data.get("client", ""),
            amount=float(input_data.get("amount", 0)),
            description=input_data.get("description", "")
        )
    elif action == "check_payment":
        return bot.check_payment(input_data.get("invoice_id", ""))
    elif action == "mark_paid":
        success = bot.mark_paid(input_data.get("invoice_id", ""))
        return {"success": success}
    elif action == "get_report":
        return bot.get_report(days=int(input_data.get("days", 7)))
    elif action == "add_expense":
        return bot.add_expense(
            category=input_data.get("category", ""),
            amount=float(input_data.get("amount", 0)),
            description=input_data.get("description", "")
        )
    elif action == "get_expenses_report":
        return bot.get_expenses_report(days=int(input_data.get("days", 7)))
    else:
        return {"error": f"Unknown action: {action}"}
