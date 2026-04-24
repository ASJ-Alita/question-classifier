# -*- coding: utf-8 -*-
"""
数据管理模块 - 员工问题智能分类系统
Question Classifier Data Manager
"""
import json
import os
import datetime
from typing import List, Dict, Optional
from config import CATEGORIES, DEMO_QUESTIONS, STATUS_LEVELS


class QuestionDataManager:
    """问题数据管理器"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.questions_file = os.path.join(data_dir, "questions.json")
        self.faq_file = os.path.join(data_dir, "faq.json")
        self.now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        os.makedirs(data_dir, exist_ok=True)
        self.questions = self._load_questions()
        self.faq = self._load_faq()

    def _load_questions(self) -> List[Dict]:
        if os.path.exists(self.questions_file):
            try:
                with open(self.questions_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _load_faq(self) -> List[Dict]:
        if os.path.exists(self.faq_file):
            try:
                with open(self.faq_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _save_questions(self):
        with open(self.questions_file, 'w', encoding='utf-8') as f:
            json.dump(self.questions, f, ensure_ascii=False, indent=2)

    def _save_faq(self):
        with open(self.faq_file, 'w', encoding='utf-8') as f:
            json.dump(self.faq, f, ensure_ascii=False, indent=2)

    def _generate_id(self) -> str:
        if not self.questions:
            return "Q001"
        max_id = max(int(q["id"][1:]) for q in self.questions)
        return f"Q{max_id + 1:03d}"

    # ============================================================
    # 问题管理 CRUD
    # ============================================================
    def add_question(self, data: Dict) -> Dict:
        """添加问题"""
        # 智能分类
        if not data.get("category"):
            data["category"] = self._auto_classify(data.get("question", ""))

        question = {
            "id": self._generate_id(),
            "question": data.get("question", ""),
            "asker": data.get("asker", ""),
            "department": data.get("department", ""),
            "category": data.get("category", "其他类"),
            "urgency": data.get("urgency", "中"),
            "status": data.get("status", "待处理"),
            "reply": data.get("reply", ""),
            "created_at": data.get("created_at", self.now_str),
            "resolved_at": data.get("resolved_at", ""),
            "notes": data.get("notes", ""),
        }
        self.questions.append(question)
        self._save_questions()

        # 如果已解决，加入FAQ
        if question["status"] == "已解决" and question["reply"]:
            self._add_to_faq(question)

        return question

    def update_question(self, question_id: str, data: Dict) -> Optional[Dict]:
        """更新问题"""
        for i, q in enumerate(self.questions):
            if q["id"] == question_id:
                old_status = self.questions[i]["status"]
                self.questions[i].update(data)

                # 如果状态变为已解决
                if data.get("status") == "已解决" and old_status != "已解决":
                    self.questions[i]["resolved_at"] = self.now_str
                    if self.questions[i].get("reply"):
                        self._add_to_faq(self.questions[i])

                self._save_questions()
                return self.questions[i]
        return None

    def delete_question(self, question_id: str) -> bool:
        """删除问题"""
        for i, q in enumerate(self.questions):
            if q["id"] == question_id:
                self.questions.pop(i)
                self._save_questions()
                return True
        return False

    def get_question(self, question_id: str) -> Optional[Dict]:
        for q in self.questions:
            if q["id"] == question_id:
                return q
        return None

    def get_all_questions(self) -> List[Dict]:
        return self.questions

    # ============================================================
    # 智能分类
    # ============================================================
    def _auto_classify(self, question: str) -> str:
        """基于关键词自动分类"""
        question_lower = question.lower()

        scores = {}
        for category, info in CATEGORIES.items():
            if category == "其他类":
                continue
            score = 0
            for keyword in info.get("keywords", []):
                if keyword.lower() in question_lower:
                    score += 1
            scores[category] = score

        # 返回最高分类别
        if scores:
            max_score = max(scores.values())
            if max_score > 0:
                for cat, score in scores.items():
                    if score == max_score:
                        return cat

        return "其他类"

    # ============================================================
    # 搜索筛选
    # ============================================================
    def search_questions(self, keyword: str = "", category: str = "",
                       status: str = "", urgency: str = "",
                       department: str = "") -> List[Dict]:
        results = self.questions

        if keyword:
            kw = keyword.lower()
            results = [q for q in results if
                      kw in q["question"].lower() or
                      kw in q["asker"].lower() or
                      kw in q.get("reply", "").lower()]

        if category:
            results = [q for q in results if q["category"] == category]

        if status:
            results = [q for q in results if q["status"] == status]

        if urgency:
            results = [q for q in results if q["urgency"] == urgency]

        if department:
            results = [q for q in results if q["department"] == department]

        return results

    # ============================================================
    # 统计分析
    # ============================================================
    def get_category_stats(self) -> Dict[str, int]:
        """获取分类统计"""
        stats = {cat: 0 for cat in CATEGORIES.keys()}
        for q in self.questions:
            cat = q.get("category", "其他类")
            if cat in stats:
                stats[cat] += 1
            else:
                stats["其他类"] += 1
        return stats

    def get_status_stats(self) -> Dict[str, int]:
        """获取状态统计"""
        stats = {status: 0 for status in STATUS_LEVELS.keys()}
        for q in self.questions:
            status = q.get("status", "待处理")
            if status in stats:
                stats[status] += 1
        return stats

    def get_department_stats(self) -> Dict[str, int]:
        """获取部门问题统计"""
        stats = {}
        for q in self.questions:
            dept = q.get("department", "未知")
            stats[dept] = stats.get(dept, 0) + 1
        return stats

    def get_monthly_stats(self) -> Dict[str, Dict]:
        """获取月度趋势统计"""
        monthly = {}
        for q in self.questions:
            created = q.get("created_at", "")[:7]  # YYYY-MM
            if not created:
                continue
            if created not in monthly:
                monthly[created] = {"total": 0, "resolved": 0}
            monthly[created]["total"] += 1
            if q.get("status") == "已解决":
                monthly[created]["resolved"] += 1
        return monthly

    def get_high_frequency_keywords(self, top_n: int = 20) -> List[tuple]:
        """获取高频词汇"""
        from collections import Counter
        import re

        words = []
        stopwords = {"的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都",
                    "一", "这", "上", "也", "个", "与", "到", "来", "为", "什么",
                    "怎么", "如何", "吗", "呢", "吧", "啊", "哦", "嗯", "请"}

        for q in self.questions:
            text = q.get("question", "")
            # 提取中文字符
            chinese_chars = re.findall(r'[\u4e00-\u9fff]+', text)
            for chars in chinese_chars:
                # 简单分词（2-4字词）
                for i in range(len(chars)):
                    for length in [2, 3, 4]:
                        if i + length <= len(chars):
                            word = chars[i:i+length]
                            if word not in stopwords and len(word) >= 2:
                                words.append(word)

        counter = Counter(words)
        return counter.most_common(top_n)

    def get_resolution_rate(self) -> float:
        """获取解决率"""
        if not self.questions:
            return 0.0
        resolved = sum(1 for q in self.questions if q.get("status") == "已解决")
        return resolved / len(self.questions) * 100

    # ============================================================
    # FAQ管理
    # ============================================================
    def _add_to_faq(self, question: Dict):
        """将已解决问题加入FAQ"""
        # 检查是否已存在
        for faq in self.faq:
            if faq.get("question_id") == question["id"]:
                return

        faq_entry = {
            "question_id": question["id"],
            "question": question["question"],
            "answer": question.get("reply", ""),
            "category": question.get("category", "其他类"),
            "usage_count": 0,
            "created_at": self.now_str,
        }
        self.faq.append(faq_entry)
        self._save_faq()

    def get_faq(self) -> List[Dict]:
        return self.faq

    def search_faq(self, keyword: str) -> List[Dict]:
        """搜索FAQ"""
        if not keyword:
            return self.faq
        kw = keyword.lower()
        return [f for f in self.faq if
                kw in f["question"].lower() or kw in f["answer"].lower()]

    def increment_faq_usage(self, faq_id: int):
        """增加FAQ使用次数"""
        if 0 <= faq_id < len(self.faq):
            self.faq[faq_id]["usage_count"] = self.faq[faq_id].get("usage_count", 0) + 1
            self._save_faq()

    # ============================================================
    # 演示数据
    # ============================================================
    def inject_demo_data(self):
        """注入演示数据"""
        self.questions = []
        for demo in DEMO_QUESTIONS:
            self.add_question(demo.copy())
        return len(DEMO_QUESTIONS)

    def clear_all_data(self):
        """清空所有数据"""
        self.questions = []
        self.faq = []
        self._save_questions()
        self._save_faq()
