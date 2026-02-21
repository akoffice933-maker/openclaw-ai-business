import os
import json
from datetime import datetime
from typing import Dict, List, Optional

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


class MarketerBot:
    """Маркетинговый агент для поиска трендов и анализа конкурентов."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("TAVILY_API_KEY")
        self.tavily_url = "https://api.tavily.com/search"
        self.data_dir = os.path.expanduser("~/.openclaw/data/marketer")
        os.makedirs(self.data_dir, exist_ok=True)

    def search_trends(
        self,
        niche: str,
        days: int = 7,
        max_results: int = 5
    ) -> Dict:
        """Поиск трендов в заданной нише."""
        if not self.api_key:
            return {"error": "TAVILY_API_KEY not set"}

        if not HAS_REQUESTS:
            return {"error": "requests library not installed"}

        query = f"{niche} trends news {datetime.now().strftime('%Y %B')}"

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "advanced",
            "include_answers": True,
            "max_results": max_results,
            "domains": ["twitter.com", "reddit.com", "news.ycombinator.com"],
            "time_range": f"{'past' if days <= 7 else 'past month'}"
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

            trends = []
            for result in data.get("results", [])[:max_results]:
                trends.append({
                    "title": result.get("title", ""),
                    "content": result.get("content", ""),
                    "url": result.get("url", ""),
                    "score": result.get("score", 0),
                    "published_date": result.get("published_date", "")
                })

            # Сохранение результатов
            self._save_search_history(niche, trends)

            return {
                "niche": niche,
                "search_date": datetime.now().isoformat(),
                "trends": trends,
                "total_found": len(trends)
            }

        except requests.exceptions.RequestException as e:
            return {"error": f"Search failed: {str(e)}"}

    def analyze_competitor(self, competitor_name: str) -> Dict:
        """Анализ конкурента."""
        if not self.api_key:
            return {"error": "TAVILY_API_KEY not set"}

        query = f"{competitor_name} reviews OR news OR discussion"

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "advanced",
            "include_answers": True,
            "max_results": 10,
            "time_range": "past week"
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

            mentions = []
            sentiment = {"positive": 0, "negative": 0, "neutral": 0}

            for result in data.get("results", []):
                content = result.get("content", "").lower()
                mentions.append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                    "date": result.get("published_date", "")
                })

                # Простой анализ тональности
                if any(w in content for w in ["great", "excellent", "amazing", "love", "best"]):
                    sentiment["positive"] += 1
                elif any(w in content for w in ["bad", "terrible", "awful", "hate", "worst"]):
                    sentiment["negative"] += 1
                else:
                    sentiment["neutral"] += 1

            return {
                "competitor": competitor_name,
                "analysis_date": datetime.now().isoformat(),
                "mentions": mentions[:5],
                "sentiment": sentiment,
                "total_mentions": len(mentions)
            }

        except requests.exceptions.RequestException as e:
            return {"error": f"Analysis failed: {str(e)}"}

    def generate_content_ideas(
        self,
        niche: str,
        trends: List[Dict] = None,
        count: int = 5
    ) -> List[Dict]:
        """Генерация идей для контента на основе трендов."""
        ideas = []

        base_topics = [
            "Как начать работать с",
            "Топ-5 инструментов для",
            "Разбор кейса:",
            "Прогнозы развития",
            "Сравнение популярных решений в"
        ]

        for i, topic in enumerate(base_topics[:count]):
            ideas.append({
                "id": i + 1,
                "title": f"{topic} {niche}",
                "hook": f"Почему это важно именно сейчас",
                "format": "статья" if i % 2 == 0 else "пост",
                "estimated_engagement": "высокий" if i < 2 else "средний",
                "related_trend": trends[i]["title"] if trends and i < len(trends) else None
            })

        return ideas

    def _save_search_history(self, niche: str, results: List):
        """Сохранение истории поисков."""
        history_file = os.path.join(self.data_dir, "search_history.json")

        if os.path.exists(history_file):
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
        else:
            history = []

        history.append({
            "niche": niche,
            "date": datetime.now().isoformat(),
            "results_count": len(results)
        })

        # Храним последние 100 записей
        history = history[-100:]

        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    def monitor_moltbook(self, keywords: List[str]) -> Dict:
        """Мониторинг обсуждений на Moltbook."""
        # Заглушка для будущего функционала
        return {
            "status": "not_implemented",
            "message": "Moltbook API integration pending",
            "keywords": keywords,
            "check_date": datetime.now().isoformat()
        }


def main(input_data: Dict) -> Dict:
    """Точка входа для OpenClaw."""
    bot = MarketerBot()
    action = input_data.get("action", "")

    if action == "search_trends":
        return bot.search_trends(
            niche=input_data.get("niche", ""),
            days=int(input_data.get("days", 7)),
            max_results=int(input_data.get("max_results", 5))
        )
    elif action == "analyze_competitor":
        return bot.analyze_competitor(
            competitor_name=input_data.get("competitor", "")
        )
    elif action == "generate_content_ideas":
        trends = input_data.get("trends", [])
        return {
            "ideas": bot.generate_content_ideas(
                niche=input_data.get("niche", ""),
                trends=trends,
                count=int(input_data.get("count", 5))
            )
        }
    elif action == "monitor_moltbook":
        return bot.monitor_moltbook(
            keywords=input_data.get("keywords", [])
        )
    else:
        return {"error": f"Unknown action: {action}"}
