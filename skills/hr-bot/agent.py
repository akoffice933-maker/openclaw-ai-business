import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


class HRBot:
    """HR-менеджер для поиска и оценки кандидатов."""

    def __init__(self, api_key: str = None, data_dir: str = None):
        self.api_key = api_key or os.environ.get("TAVILY_API_KEY")
        self.tavily_url = "https://api.tavily.com/search"
        self.data_dir = data_dir or os.path.expanduser("~/.openclaw/data/hr")
        os.makedirs(self.data_dir, exist_ok=True)
        self.candidates_file = os.path.join(self.data_dir, "candidates.json")
        self.interviews_file = os.path.join(self.data_dir, "interviews.json")
        self._init_files()

    def _init_files(self):
        """Инициализация файлов, если их нет."""
        for file in [self.candidates_file, self.interviews_file]:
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

    def search_candidates(
        self,
        role: str,
        requirements: List[str] = None,
        budget: str = None,
        max_results: int = 5
    ) -> Dict:
        """Поиск кандидатов на фриланс-биржах."""
        if not HAS_REQUESTS:
            return {"error": "requests library not installed"}

        if not self.api_key:
            return {"error": "TAVILY_API_KEY not set"}

        query_parts = [role, "freelancer", "hire"]
        if budget:
            query_parts.append(f"rate {budget}")

        query = " ".join(query_parts)

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "advanced",
            "max_results": max_results * 2,
            "domains": ["upwork.com", "freelancer.com", "weworkremotely.com", "linkedin.com"]
        }

        try:
            response = requests.post(
                self.tavily_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            candidates = []
            for result in data.get("results", [])[:max_results]:
                candidate = self._parse_candidate_profile(result, role, budget)
                if candidate:
                    candidates.append(candidate)

            return {
                "role": role,
                "search_date": datetime.now().isoformat(),
                "candidates": candidates,
                "total_found": len(candidates)
            }

        except requests.exceptions.RequestException as e:
            return {"error": f"Search failed: {str(e)}"}

    def _parse_candidate_profile(
        self,
        result: Dict,
        role: str,
        budget: str = None
    ) -> Optional[Dict]:
        """Парсинг профиля кандидата из результатов поиска."""
        title = result.get("title", "")
        content = result.get("content", "")
        url = result.get("url", "")

        # Извлечение имени из URL или заголовка
        name_match = re.search(r'/~([^/]+)', url) or re.search(r'/profile/([^/]+)', url)
        name = name_match.group(1) if name_match else title.split()[0] if title else "Unknown"

        # Попытка извлечь рейтинг
        rating_match = re.search(r'(\d\.?\d*)\s*stars', content, re.IGNORECASE)
        rating = float(rating_match.group(1)) if rating_match else None

        # Попытка извлечь ставку
        rate_match = re.search(r'\$(\d+)\s*(?:per\s*(?:hour|project))?', content, re.IGNORECASE)
        rate = rate_match.group(1) if rate_match else budget

        return {
            "name": name,
            "role": role,
            "url": url,
            "title": title,
            "rating": rating,
            "estimated_rate": f"${rate}/hr" if rate else "Negotiable",
            "summary": content[:200] + "..." if len(content) > 200 else content,
            "source": url.split('/')[2] if url else "unknown",
            "found_at": datetime.now().isoformat()
        }

    def analyze_resume(self, resume_text: str, requirements: List[str] = None) -> Dict:
        """Анализ резюме."""
        analysis = {
            "name": self._extract_name(resume_text),
            "contact": self._extract_contact(resume_text),
            "skills": self._extract_skills(resume_text),
            "experience_years": self._extract_experience(resume_text),
            "education": self._extract_education(resume_text),
            "projects": self._extract_projects(resume_text),
            "strengths": [],
            "weaknesses": [],
            "recommendation": "",
            "match_score": 0
        }

        # Оценка соответствия требованиям
        if requirements:
            matched_reqs = []
            for req in requirements:
                if req.lower() in resume_text.lower():
                    matched_reqs.append(req)
                    analysis["strengths"].append(f"Соответствует: {req}")
                else:
                    analysis["weaknesses"].append(f"Отсутствует: {req}")

            analysis["match_score"] = int(len(matched_reqs) / len(requirements) * 100)

        # Рекомендация
        if analysis["match_score"] >= 70:
            analysis["recommendation"] = "Рекомендуется пригласить на собеседование"
        elif analysis["match_score"] >= 40:
            analysis["recommendation"] = "Рассмотреть как запасного кандидата"
        else:
            analysis["recommendation"] = "Не соответствует требованиям"

        return analysis

    def _extract_name(self, text: str) -> str:
        """Извлечение имени из резюме."""
        patterns = [
            r'(?:Name|Имя):\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'^([A-Z][a-z]+\s+[A-Z][a-z]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.MULTILINE)
            if match:
                return match.group(1)
        return "Не указано"

    def _extract_contact(self, text: str) -> Dict:
        """Извлечение контактной информации."""
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        phone_match = re.search(r'[\+\d][\d\s\-\(\)]{9,}\d', text)

        return {
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0) if phone_match else None
        }

    def _extract_skills(self, text: str) -> List[str]:
        """Извлечение навыков из резюме."""
        skills_section = re.search(
            r'(?:Skills|Навыки|Технологии)[:\s]*(.*?)(?:\n\n|\Z)',
            text,
            re.DOTALL | re.IGNORECASE
        )
        if skills_section:
            skills_text = skills_section.group(1)
            return [s.strip() for s in re.split(r'[,\n•]', skills_text) if s.strip()]
        return []

    def _extract_experience(self, text: str) -> Dict:
        """Извлечение опыта работы."""
        years_match = re.search(r'(\d+)\s*(?:лет|года|year|years)', text, re.IGNORECASE)
        years = int(years_match.group(1)) if years_match else 0

        positions = []
        for match in re.finditer(
            r'([A-Z][^\n]+)\s*(?:в|at|@)\s*([^\n]+)\s*\n(.*?)(?=\n\n|\Z)',
            text,
            re.DOTALL
        ):
            positions.append({
                "title": match.group(1).strip(),
                "company": match.group(2).strip(),
                "description": match.group(3).strip()[:100]
            })

        return {
            "total_years": years,
            "positions": positions[:3]
        }

    def _extract_education(self, text: str) -> List[Dict]:
        """Извлечение образования."""
        education = []
        for match in re.finditer(
            r'([A-Z][^\n]+(?:University|Institute|Университет|Институт)[^\n]*)',
            text,
            re.IGNORECASE
        ):
            education.append({"institution": match.group(1).strip()})
        return education[:2]

    def _extract_projects(self, text: str) -> List[str]:
        """Извлечение проектов из портфолио."""
        projects = []
        for match in re.finditer(
            r'(?:Project|Проект|Portfolio)[:\s\n]*([^\n]+)',
            text,
            re.IGNORECASE
        ):
            projects.append(match.group(1).strip())
        return projects[:5]

    def add_candidate(
        self,
        name: str,
        role: str,
        contact: str,
        source: str = "manual",
        notes: str = None
    ) -> Dict:
        """Добавление кандидата в базу."""
        candidates = self._load_json(self.candidates_file)

        candidate_id = f"cand-{len(candidates) + 1:03d}"
        candidate = {
            "id": candidate_id,
            "name": name,
            "role": role,
            "contact": contact,
            "source": source,
            "status": "new",
            "notes": notes or "",
            "created": datetime.now().isoformat(),
            "updated": datetime.now().isoformat()
        }

        candidates.append(candidate)
        self._save_json(self.candidates_file, candidates)
        return candidate

    def update_candidate_status(self, candidate_id: str, status: str) -> Optional[Dict]:
        """Обновление статуса кандидата."""
        candidates = self._load_json(self.candidates_file)

        for candidate in candidates:
            if candidate["id"] == candidate_id:
                candidate["status"] = status
                candidate["updated"] = datetime.now().isoformat()
                self._save_json(self.candidates_file, candidates)
                return candidate

        return None

    def schedule_interview(
        self,
        candidate_id: str,
        candidate_name: str,
        datetime_str: str,
        interviewer: str = None,
        notes: str = None
    ) -> Dict:
        """Планирование собеседования."""
        interviews = self._load_json(self.interviews_file)

        interview = {
            "id": f"int-{len(interviews) + 1:03d}",
            "candidate_id": candidate_id,
            "candidate_name": candidate_name,
            "datetime": datetime_str,
            "interviewer": interviewer or "HR Team",
            "status": "scheduled",
            "notes": notes or "",
            "created": datetime.now().isoformat(),
            "reminder_sent": False
        }

        interviews.append(interview)
        self._save_json(self.interviews_file, interviews)

        # Обновляем статус кандидата
        self.update_candidate_status(candidate_id, "interview_scheduled")

        return interview

    def get_interviews(self, days: int = 7) -> List[Dict]:
        """Получение предстоящих собеседований."""
        interviews = self._load_json(self.interviews_file)
        cutoff = datetime.now()

        upcoming = []
        for interview in interviews:
            int_datetime = datetime.fromisoformat(interview["datetime"])
            if int_datetime >= cutoff:
                upcoming.append(interview)

        return sorted(upcoming, key=lambda x: x["datetime"])[:10]

    def get_candidate(self, candidate_id: str) -> Optional[Dict]:
        """Получение информации о кандидате."""
        candidates = self._load_json(self.candidates_file)

        for candidate in candidates:
            if candidate["id"] == candidate_id:
                return candidate

        return None

    def get_all_candidates(self, limit: int = 50) -> List[Dict]:
        """Получение всех кандидатов."""
        candidates = self._load_json(self.candidates_file)
        return candidates[-limit:]

    def get_stats(self) -> Dict:
        """Получение статистики по кандидатам."""
        candidates = self._load_json(self.candidates_file)
        interviews = self._load_json(self.interviews_file)

        return {
            "total_candidates": len(candidates),
            "by_status": self._group_by_field(candidates, "status"),
            "by_source": self._group_by_field(candidates, "source"),
            "upcoming_interviews": len([i for i in interviews if i["status"] == "scheduled"])
        }

    def _group_by_field(self, items: List[Dict], field: str) -> Dict:
        """Группировка элементов по полю."""
        result = {}
        for item in items:
            value = item.get(field, "unknown")
            result[value] = result.get(value, 0) + 1
        return result


def main(input_data: Dict) -> Dict:
    """Точка входа для OpenClaw."""
    bot = HRBot()
    action = input_data.get("action", "")

    if action == "search_candidates":
        return bot.search_candidates(
            role=input_data.get("role", ""),
            requirements=input_data.get("requirements", []),
            budget=input_data.get("budget"),
            max_results=int(input_data.get("max_results", 5))
        )
    elif action == "analyze_resume":
        return bot.analyze_resume(
            resume_text=input_data.get("resume_text", ""),
            requirements=input_data.get("requirements", [])
        )
    elif action == "add_candidate":
        return bot.add_candidate(
            name=input_data.get("name", ""),
            role=input_data.get("role", ""),
            contact=input_data.get("contact", ""),
            source=input_data.get("source", "manual"),
            notes=input_data.get("notes")
        )
    elif action == "update_candidate_status":
        result = bot.update_candidate_status(
            candidate_id=input_data.get("candidate_id", ""),
            status=input_data.get("status", "")
        )
        return {"success": result is not None, "candidate": result}
    elif action == "schedule_interview":
        return bot.schedule_interview(
            candidate_id=input_data.get("candidate_id", ""),
            candidate_name=input_data.get("candidate_name", ""),
            datetime_str=input_data.get("datetime", ""),
            interviewer=input_data.get("interviewer"),
            notes=input_data.get("notes")
        )
    elif action == "get_interviews":
        return {"interviews": bot.get_interviews(days=int(input_data.get("days", 7)))}
    elif action == "get_candidate":
        result = bot.get_candidate(candidate_id=input_data.get("candidate_id", ""))
        return {"candidate": result} if result else {"error": "Candidate not found"}
    elif action == "get_all_candidates":
        return {"candidates": bot.get_all_candidates(limit=int(input_data.get("limit", 50)))}
    elif action == "get_stats":
        return bot.get_stats()
    else:
        return {"error": f"Unknown action: {action}"}
