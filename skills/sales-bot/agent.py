import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class SalesBot:
    """Агент по продажам для обработки лидов."""

    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir or os.path.expanduser("~/.openclaw/data/sales")
        os.makedirs(self.data_dir, exist_ok=True)
        self.leads_file = os.path.join(self.data_dir, "leads.json")
        self._init_files()

    def _init_files(self):
        """Инициализация файлов, если их нет."""
        if not os.path.exists(self.leads_file):
            with open(self.leads_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)

    def _load_json(self, file_path: str) -> List:
        """Загрузка JSON файла."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_json(self, file_path: str, data: List):
        """Сохранение JSON файла."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def create_lead(
        self,
        contact: str,
        message: str,
        source: str = "telegram",
        name: str = None
    ) -> Dict:
        """Создание нового лида."""
        leads = self._load_json(self.leads_file)

        lead_id = datetime.now().timestamp()
        lead = {
            "id": int(lead_id),
            "source": source,
            "contact": contact,
            "name": name or contact,
            "message": message,
            "status": "new",
            "qualification": {},
            "created": datetime.now().isoformat(),
            "updated": datetime.now().isoformat()
        }

        leads.append(lead)
        self._save_json(self.leads_file, leads)
        return lead

    def update_lead_status(self, lead_id: int, status: str) -> Optional[Dict]:
        """Обновление статуса лида."""
        leads = self._load_json(self.leads_file)

        for lead in leads:
            if lead["id"] == lead_id:
                lead["status"] = status
                lead["updated"] = datetime.now().isoformat()
                self._save_json(self.leads_file, leads)
                return lead

        return None

    def qualify_lead(
        self,
        lead_id: int,
        budget: str = None,
        authority: str = None,
        need: str = None,
        timeline: str = None
    ) -> Optional[Dict]:
        """Квалификация лида по методологии BANT."""
        leads = self._load_json(self.leads_file)

        for lead in leads:
            if lead["id"] == lead_id:
                lead["qualification"] = {
                    "budget": budget,
                    "authority": authority,
                    "need": need,
                    "timeline": timeline,
                    "qualified_at": datetime.now().isoformat()
                }
                lead["status"] = "qualified" if all([budget, need]) else "contacted"
                lead["updated"] = datetime.now().isoformat()
                self._save_json(self.leads_file, leads)
                return lead

        return None

    def get_lead(self, lead_id: int) -> Optional[Dict]:
        """Получение информации о лиде."""
        leads = self._load_json(self.leads_file)

        for lead in leads:
            if lead["id"] == lead_id:
                return lead

        return None

    def get_leads_by_status(self, status: str) -> List[Dict]:
        """Получение лидов по статусу."""
        leads = self._load_json(self.leads_file)
        return [lead for lead in leads if lead["status"] == status]

    def get_all_leads(self, limit: int = 50) -> List[Dict]:
        """Получение всех лидов с ограничением."""
        leads = self._load_json(self.leads_file)
        return leads[-limit:]

    def close_won(self, lead_id: int, invoice_id: str = None) -> Optional[Dict]:
        """Закрытие сделки как успешной."""
        leads = self._load_json(self.leads_file)

        for lead in leads:
            if lead["id"] == lead_id:
                lead["status"] = "closed_won"
                lead["invoice_id"] = invoice_id
                lead["closed_at"] = datetime.now().isoformat()
                lead["updated"] = datetime.now().isoformat()
                self._save_json(self.leads_file, leads)
                return lead

        return None

    def close_lost(self, lead_id: int, reason: str = None) -> Optional[Dict]:
        """Закрытие сделки как проигранной."""
        leads = self._load_json(self.leads_file)

        for lead in leads:
            if lead["id"] == lead_id:
                lead["status"] = "closed_lost"
                lead["loss_reason"] = reason
                lead["closed_at"] = datetime.now().isoformat()
                lead["updated"] = datetime.now().isoformat()
                self._save_json(self.leads_file, leads)
                return lead

        return None

    def add_note(self, lead_id: int, note: str) -> Optional[Dict]:
        """Добавление заметки к лиду."""
        leads = self._load_json(self.leads_file)

        for lead in leads:
            if lead["id"] == lead_id:
                if "notes" not in lead:
                    lead["notes"] = []

                lead["notes"].append({
                    "text": note,
                    "created": datetime.now().isoformat()
                })
                lead["updated"] = datetime.now().isoformat()
                self._save_json(self.leads_file, leads)
                return lead

        return None

    def get_stats(self) -> Dict:
        """Получение статистики по лидам."""
        leads = self._load_json(self.leads_file)

        stats = {
            "total": len(leads),
            "by_status": {},
            "by_source": {},
            "recent": {
                "last_7_days": 0,
                "last_30_days": 0
            }
        }

        from datetime import timedelta

        cutoff_7 = datetime.now() - timedelta(days=7)
        cutoff_30 = datetime.now() - timedelta(days=30)

        for lead in leads:
            # По статусам
            status = lead["status"]
            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1

            # По источникам
            source = lead["source"]
            stats["by_source"][source] = stats["by_source"].get(source, 0) + 1

            # По датам
            created = datetime.fromisoformat(lead["created"])
            if created > cutoff_7:
                stats["recent"]["last_7_days"] += 1
            if created > cutoff_30:
                stats["recent"]["last_30_days"] += 1

        return stats


def main(input_data: Dict) -> Dict:
    """Точка входа для OpenClaw."""
    bot = SalesBot()
    action = input_data.get("action", "")

    if action == "create_lead":
        return bot.create_lead(
            contact=input_data.get("contact", ""),
            message=input_data.get("message", ""),
            source=input_data.get("source", "telegram"),
            name=input_data.get("name")
        )
    elif action == "update_status":
        result = bot.update_lead_status(
            lead_id=int(input_data.get("lead_id", 0)),
            status=input_data.get("status", "")
        )
        return {"success": result is not None, "lead": result}
    elif action == "qualify":
        result = bot.qualify_lead(
            lead_id=int(input_data.get("lead_id", 0)),
            budget=input_data.get("budget"),
            authority=input_data.get("authority"),
            need=input_data.get("need"),
            timeline=input_data.get("timeline")
        )
        return {"success": result is not None, "lead": result}
    elif action == "get_lead":
        result = bot.get_lead(lead_id=int(input_data.get("lead_id", 0)))
        return {"lead": result} if result else {"error": "Lead not found"}
    elif action == "get_leads_by_status":
        return {"leads": bot.get_leads_by_status(input_data.get("status", ""))}
    elif action == "get_all_leads":
        return {"leads": bot.get_all_leads(limit=int(input_data.get("limit", 50)))}
    elif action == "close_won":
        result = bot.close_won(
            lead_id=int(input_data.get("lead_id", 0)),
            invoice_id=input_data.get("invoice_id")
        )
        return {"success": result is not None, "lead": result}
    elif action == "close_lost":
        result = bot.close_lost(
            lead_id=int(input_data.get("lead_id", 0)),
            reason=input_data.get("reason")
        )
        return {"success": result is not None, "lead": result}
    elif action == "add_note":
        result = bot.add_note(
            lead_id=int(input_data.get("lead_id", 0)),
            note=input_data.get("note", "")
        )
        return {"success": result is not None, "lead": result}
    elif action == "get_stats":
        return bot.get_stats()
    else:
        return {"error": f"Unknown action: {action}"}
