# -*- coding: utf-8 -*-
"""
员工问题智能分类系统 - GUI主程序
Employee Question Classifier
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import webbrowser
import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from data_manager import QuestionDataManager
from report import QuestionReportGenerator
from charts import (draw_pie_chart, draw_bar_chart, draw_line_chart,
                   draw_wordcloud, draw_dashboard_grid)
from config import (COLORS, CATEGORIES, URGENCY_LEVELS, STATUS_LEVELS, DEPARTMENTS)


class QuestionClassifierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("员工问题智能分类系统 v1.0")
        self.root.geometry("1400x800")
        self.root.configure(bg=COLORS["light"])

        # 数据管理器
        self.dm = QuestionDataManager()
        self.rg = QuestionReportGenerator()

        # 样式
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # 当前选中的问题
        self.current_question_id = None

        self._setup_styles()
        self._create_ui()
        self.refresh_all()

    def _setup_styles(self):
        """配置样式"""
        pass

    def _create_ui(self):
        """创建UI"""
        # 顶部标题栏
        header_frame = tk.Frame(self.root, bg=COLORS["primary"], height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="❓ 员工问题智能分类系统", font=("Arial", 20, "bold"),
                fg="white", bg=COLORS["primary"]).pack(side="left", padx=20)

        btn_frame = tk.Frame(header_frame, bg=COLORS["primary"])
        btn_frame.pack(side="right", padx=20)

        tk.Button(btn_frame, text="📊 演示数据", command=self.inject_demo,
                 bg=COLORS["success"], fg="white", relief="flat", padx=15, pady=5,
                 cursor="hand2", font=("Arial", 10)).pack(side="right", padx=5)
        tk.Button(btn_frame, text="🗑️ 清空数据", command=self.clear_data,
                 bg=COLORS["danger"], fg="white", relief="flat", padx=15, pady=5,
                 cursor="hand2", font=("Arial", 10)).pack(side="right", padx=5)

        # 主内容区
        main_frame = tk.Frame(self.root, bg=COLORS["light"])
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True)

        # 四个Tab
        self.tab_input = tk.Frame(self.notebook, bg="white")
        self.tab_list = tk.Frame(self.notebook, bg="white")
        self.tab_stats = tk.Frame(self.notebook, bg="white")
        self.tab_faq = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.tab_input, text="📝 问题录入")
        self.notebook.add(self.tab_list, text="📋 问题列表")
        self.notebook.add(self.tab_stats, text="📊 统计分析")
        self.notebook.add(self.tab_faq, text="💡 FAQ知识库")

        self._create_input_tab()
        self._create_list_tab()
        self._create_stats_tab()
        self._create_faq_tab()

    def _create_input_tab(self):
        """问题录入Tab"""
        container = tk.Frame(self.tab_input, bg="white")
        container.pack(fill="both", expand=True, padx=30, pady=20)

        # 标题
        tk.Label(container, text="📝 录入新问题", font=("Arial", 16, "bold"),
                bg="white", fg=COLORS["primary"]).pack(anchor="w", pady=(0, 20))

        # 表单
        form_frame = tk.Frame(container, bg="white")
        form_frame.pack(fill="x")

        # 问题描述
        tk.Label(form_frame, text="问题描述:", font=("Arial", 11), bg="white",
                width=12, anchor="w").grid(row=0, column=0, sticky="w", pady=8)
        self.question_text = tk.Text(form_frame, font=("Arial", 11), height=4,
                                     relief="groove", bg="#F9FAFB")
        self.question_text.grid(row=0, column=1, pady=8, padx=(0, 20), columnspan=3)

        # 提问人
        tk.Label(form_frame, text="提问人:", font=("Arial", 11), bg="white",
                width=12, anchor="w").grid(row=1, column=0, sticky="w", pady=8)
        self.asker_entry = tk.Entry(form_frame, font=("Arial", 11), width=20,
                                    relief="groove", bg="#F9FAFB")
        self.asker_entry.grid(row=1, column=1, sticky="w", pady=8)

        # 部门
        tk.Label(form_frame, text="部门:", font=("Arial", 11), bg="white",
                width=12, anchor="w").grid(row=1, column=2, sticky="w", pady=8, padx=(20, 0))
        self.dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(form_frame, textvariable=self.dept_var, width=18,
                                  values=DEPARTMENTS, state="readonly")
        dept_combo.grid(row=1, column=3, sticky="w", pady=8)

        # 分类
        tk.Label(form_frame, text="问题分类:", font=("Arial", 11), bg="white",
                width=12, anchor="w").grid(row=2, column=0, sticky="w", pady=8)
        self.category_var = tk.StringVar()
        categories = [f"{info['icon']} {cat}" for cat, info in CATEGORIES.items()]
        self.category_combo = ttk.Combobox(form_frame, textvariable=self.category_var,
                                          width=18, values=categories, state="readonly")
        self.category_combo.grid(row=2, column=1, sticky="w", pady=8)
        self.category_combo.bind("<<ComboboxSelected>>", self._on_category_change)

        # AI分类提示
        self.ai_hint = tk.Label(form_frame, text="💡 输入问题描述后将自动分类",
                               font=("Arial", 9), bg="white", fg="#9CA3AF")
        self.ai_hint.grid(row=2, column=2, columnspan=2, sticky="w", pady=8, padx=(20, 0))

        # 紧急程度
        tk.Label(form_frame, text="紧急程度:", font=("Arial", 11), bg="white",
                width=12, anchor="w").grid(row=3, column=0, sticky="w", pady=8)
        self.urgency_var = tk.StringVar(value="中")
        for i, (level, info) in enumerate(URGENCY_LEVELS.items()):
            tk.Radiobutton(form_frame, text=f"{info['icon']} {level}",
                          variable=self.urgency_var, value=level,
                          bg="white", font=("Arial", 10)).grid(
                row=3, column=1+i, sticky="w", pady=8, padx=(0 if i == 0 else 5, 0))

        # 提交按钮
        btn_frame = tk.Frame(container, bg="white")
        btn_frame.pack(fill="x", pady=20)

        tk.Button(btn_frame, text="💾 提交问题", command=self.submit_question,
                 bg=COLORS["primary"], fg="white", relief="flat",
                 cursor="hand2", font=("Arial", 12, "bold"), padx=30, pady=10).pack()

        # 分隔线
        tk.Frame(container, bg="#E5E7EB", height=2).pack(fill="x", pady=30)

        # 回复区域
        tk.Label(container, text="💬 回复内容", font=("Arial", 16, "bold"),
                bg="white", fg=COLORS["primary"]).pack(anchor="w", pady=(0, 20))

        self.reply_text = tk.Text(container, font=("Arial", 11), height=4,
                                 relief="groove", bg="#F9FAFB")
        self.reply_text.pack(fill="x", pady=(0, 10))

        # 快捷回复模板
        tk.Label(container, text="快捷模板:", font=("Arial", 10), bg="white",
                fg="#6B7280").pack(anchor="w", pady=(5, 5))

        templates_frame = tk.Frame(container, bg="white")
        templates_frame.pack(fill="x", pady=(0, 10))

        for cat in ["技术类", "流程类", "咨询类"]:
            tk.Button(templates_frame, text=cat, command=lambda c=cat: self._fill_template(c),
                     bg="#F3F4F6", relief="flat", cursor="hand2",
                     font=("Arial", 9), padx=10).pack(side="left", padx=3)

        tk.Button(templates_frame, text="✅ 标记已解决", command=self.mark_resolved,
                 bg=COLORS["success"], fg="white", relief="flat",
                 cursor="hand2", font=("Arial", 10), padx=15).pack(side="left", padx=10)

    def _create_list_tab(self):
        """问题列表Tab"""
        container = tk.Frame(self.tab_list, bg="white")
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # 搜索筛选
        search_frame = tk.Frame(container, bg="#F9FAFB", bd=2, relief="groove")
        search_frame.pack(fill="x", pady=(0, 10))

        tk.Label(search_frame, text="🔍 搜索:", font=("Arial", 11), bg="#F9FAFB").pack(side="left", padx=10, pady=10)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 11), width=20)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_questions())

        tk.Label(search_frame, text="分类:", font=("Arial", 11), bg="#F9FAFB").pack(side="left", padx=(20, 5))
        self.filter_category = tk.StringVar()
        cat_combo = ttk.Combobox(search_frame, textvariable=self.filter_category, width=12,
                                 values=["全部"] + list(CATEGORIES.keys()), state="readonly")
        cat_combo.pack(side="left", padx=5)
        cat_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_questions())

        tk.Label(search_frame, text="状态:", font=("Arial", 11), bg="#F9FAFB").pack(side="left", padx=(20, 5))
        self.filter_status = tk.StringVar()
        status_combo = ttk.Combobox(search_frame, textvariable=self.filter_status, width=10,
                                    values=["全部"] + list(STATUS_LEVELS.keys()), state="readonly")
        status_combo.pack(side="left", padx=5)
        status_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_questions())

        tk.Button(search_frame, text="🔄 重置", command=self._reset_filters,
                 bg="#6B7280", fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10), padx=10).pack(side="right", padx=10)

        # 问题列表
        list_frame = tk.Frame(container)
        list_frame.pack(fill="both", expand=True)

        # 表头
        header = tk.Frame(list_frame, bg="#EEF2FF", height=35)
        header.pack(fill="x")
        header.pack_propagate(False)

        headers = [("ID", 60), ("问题描述", 300), ("分类", 80), ("提问人", 80),
                  ("部门", 100), ("紧急", 50), ("状态", 80), ("日期", 100)]
        for text, width in headers:
            tk.Label(header, text=text, font=("Arial", 10, "bold"), bg="#EEF2FF",
                    width=width, anchor="w").pack(side="left", padx=5)

        # 列表内容
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.question_listbox = tk.Listbox(list_frame, font=("Arial", 10),
                                           yscrollcommand=scrollbar.set, relief="flat",
                                           selectbackground=COLORS["primary"],
                                           selectforeground="white", activestyle="none",
                                           height=20)
        self.question_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.question_listbox.yview)

        self.question_listbox.bind("<<ListboxSelect>>", self.on_question_select)

        # 操作按钮
        btn_frame = tk.Frame(container, bg="white")
        btn_frame.pack(fill="x", pady=10)

        tk.Button(btn_frame, text="✏️ 编辑", command=self.edit_question,
                 bg=COLORS["info"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10), padx=20).pack(side="left", padx=5)
        tk.Button(btn_frame, text="🗑️ 删除", command=self.delete_question,
                 bg=COLORS["danger"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10), padx=20).pack(side="left", padx=5)
        tk.Button(btn_frame, text="📄 生成报告", command=self.generate_report,
                 bg=COLORS["secondary"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10), padx=20).pack(side="right", padx=5)

    def _create_stats_tab(self):
        """统计分析Tab"""
        canvas = tk.Canvas(self.tab_stats, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.tab_stats, orient="vertical", command=canvas.yview)
        self.stats_content = tk.Frame(canvas, bg="white")

        self.stats_content.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.stats_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.stats_canvas = canvas

        # 初始化图表标签
        self.chart_labels = {}

    def _create_faq_tab(self):
        """FAQ知识库Tab"""
        container = tk.Frame(self.tab_faq, bg="white")
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # 标题
        tk.Label(container, text="💡 FAQ知识库", font=("Arial", 16, "bold"),
                bg="white", fg=COLORS["primary"]).pack(anchor="w", pady=(0, 10))

        # 搜索
        search_frame = tk.Frame(container, bg="#F9FAFB", bd=2, relief="groove")
        search_frame.pack(fill="x", pady=(0, 10))

        tk.Label(search_frame, text="🔍 搜索FAQ:", font=("Arial", 11), bg="#F9FAFB").pack(side="left", padx=10, pady=10)
        self.faq_search_entry = tk.Entry(search_frame, font=("Arial", 11), width=30)
        self.faq_search_entry.pack(side="left", padx=5)
        self.faq_search_entry.bind("<KeyRelease>", lambda e: self.search_faq())

        tk.Button(search_frame, text="📄 生成FAQ报告", command=self.generate_faq_report,
                 bg=COLORS["secondary"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10), padx=15).pack(side="right", padx=10)

        # FAQ列表
        self.faq_list_frame = tk.Frame(container, bg="white")
        self.faq_list_frame.pack(fill="both", expand=True)

        # 滚动条
        canvas = tk.Canvas(self.faq_list_frame, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.faq_list_frame, orient="vertical", command=canvas.yview)
        self.faq_content = tk.Frame(canvas, bg="white")

        self.faq_content.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.faq_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

    def _on_category_change(self, event):
        """分类选择变化"""
        pass

    def _reset_filters(self):
        """重置筛选"""
        self.search_entry.delete(0, tk.END)
        self.filter_category.set("全部")
        self.filter_status.set("全部")
        self.refresh_question_list()

    def refresh_all(self):
        """刷新所有数据"""
        self.refresh_question_list()
        self.refresh_stats()
        self.refresh_faq()

    def submit_question(self):
        """提交问题"""
        question = self.question_text.get("1.0", tk.END).strip()
        asker = self.asker_entry.get().strip()
        department = self.dept_var.get()
        category_text = self.category_var.get()

        if not question:
            messagebox.showwarning("提示", "请输入问题描述")
            return

        # 解析分类
        category = "其他类"
        for cat in CATEGORIES.keys():
            if cat in category_text:
                category = cat
                break

        # 如果没有选择分类，尝试自动分类
        if category == "其他类" or not category_text:
            category = self.dm._auto_classify(question)
            self.category_var.set(category)

        data = {
            "question": question,
            "asker": asker,
            "department": department,
            "category": category,
            "urgency": self.urgency_var.get(),
            "status": "待处理",
            "reply": self.reply_text.get("1.0", tk.END).strip(),
        }

        self.dm.add_question(data)

        # 清空表单
        self.question_text.delete("1.0", tk.END)
        self.asker_entry.delete(0, tk.END)
        self.dept_var.set("")
        self.category_var.set("")
        self.reply_text.delete("1.0", tk.END)

        self.refresh_all()
        self.notebook.select(1)  # 切换到列表
        messagebox.showinfo("成功", "问题已提交！")

    def refresh_question_list(self):
        """刷新问题列表"""
        self.question_listbox.delete(0, tk.END)

        keyword = self.search_entry.get()
        category = self.filter_category.get()
        status = self.filter_status.get()

        questions = self.dm.search_questions(
            keyword=keyword,
            category=category if category != "全部" else "",
            status=status if status != "全部" else ""
        )

        for q in questions:
            cat_info = CATEGORIES.get(q.get("category", "其他类"), {})
            cat_icon = cat_info.get("icon", "📌")
            status_info = STATUS_LEVELS.get(q.get("status", "待处理"), {})
            status_icon = status_info.get("icon", "⏳")

            display = f"{q['id']:<8} {q['question'][:35]:<40} {cat_icon}{q.get('category','其他类'):<8} {q.get('asker',''):<10} {q.get('department',''):<12} {q.get('urgency','中'):<6} {status_icon}{q.get('status','待处理'):<8} {q.get('created_at','')[:10]}"

            self.question_listbox.insert(tk.END, display)

    def filter_questions(self):
        """筛选问题"""
        self.refresh_question_list()

    def on_question_select(self, event):
        """选中的问题"""
        selection = self.question_listbox.curselection()
        if not selection:
            return

        content = self.question_listbox.get(selection[0])
        question_id = content[:8].strip()
        self.current_question_id = question_id

    def edit_question(self):
        """编辑问题"""
        if not self.current_question_id:
            messagebox.showwarning("提示", "请先选择一个问题")
            return

        question = self.dm.get_question(self.current_question_id)
        if not question:
            return

        # 切换到录入Tab并填充数据
        self.notebook.select(0)
        self.question_text.delete("1.0", tk.END)
        self.question_text.insert("1.0", question.get("question", ""))
        self.asker_entry.delete(0, tk.END)
        self.asker_entry.insert(0, question.get("asker", ""))
        self.dept_var.set(question.get("department", ""))
        self.category_var.set(question.get("category", "其他类"))
        self.urgency_var.set(question.get("urgency", "中"))
        self.reply_text.delete("1.0", tk.END)
        self.reply_text.insert("1.0", question.get("reply", ""))

    def delete_question(self):
        """删除问题"""
        if not self.current_question_id:
            messagebox.showwarning("提示", "请先选择一个问题")
            return

        if messagebox.askyesno("确认", f"确定删除问题 {self.current_question_id} 吗？"):
            self.dm.delete_question(self.current_question_id)
            self.current_question_id = None
            self.refresh_all()
            messagebox.showinfo("成功", "问题已删除！")

    def mark_resolved(self):
        """标记已解决"""
        if not self.current_question_id:
            messagebox.showwarning("提示", "请先选择一个问题，或在下方输入回复内容")
            return

        reply = self.reply_text.get("1.0", tk.END).strip()
        if not reply:
            reply = "已处理"

        self.dm.update_question(self.current_question_id, {
            "status": "已解决",
            "reply": reply
        })

        self.reply_text.delete("1.0", tk.END)
        self.refresh_all()
        messagebox.showinfo("成功", "问题已标记为已解决！")

    def _fill_template(self, category):
        """填充回复模板"""
        from config import REPLY_TEMPLATES
        templates = REPLY_TEMPLATES.get(category, ["感谢您的提问，我们会尽快回复"])
        self.reply_text.delete("1.0", tk.END)
        self.reply_text.insert("1.0", templates[0])

    def refresh_stats(self):
        """刷新统计"""
        for widget in self.stats_content.winfo_children():
            widget.destroy()

        container = self.stats_content

        # 标题
        tk.Label(container, text="📊 问题统计分析", font=("Arial", 16, "bold"),
                bg="white", fg=COLORS["primary"]).pack(anchor="w", padx=20, pady=(20, 10))

        # KPI卡片
        kpi_frame = tk.Frame(container, bg="white")
        kpi_frame.pack(fill="x", padx=20, pady=(0, 20))

        total = len(self.dm.get_all_questions())
        resolved = self.dm.get_status_stats().get("已解决", 0)
        pending = self.dm.get_status_stats().get("待处理", 0)
        resolution_rate = self.dm.get_resolution_rate()

        kpis = [
            ("📝 问题总数", str(total), COLORS["primary"]),
            ("✅ 已解决", str(resolved), COLORS["success"]),
            ("⏳ 待处理", str(pending), COLORS["warning"]),
            ("📈 解决率", f"{resolution_rate:.1f}%", COLORS["secondary"]),
        ]

        for title, value, color in kpis:
            card = tk.Frame(kpi_frame, bg=color, bd=0)
            card.pack(side="left", padx=5, fill="both", expand=True)

            tk.Label(card, text=title, font=("Arial", 11), bg=color,
                    fg="white").pack(pady=(15, 5))
            tk.Label(card, text=value, font=("Arial", 24, "bold"),
                    bg=color, fg="white").pack(pady=(0, 15))

        # 图表区域
        charts_frame = tk.Frame(container, bg="white")
        charts_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 生成图表
        try:
            # 分类饼图
            cat_stats = self.dm.get_category_stats()
            if any(cat_stats.values()):
                cat_path = "stats_category.png"
                draw_pie_chart(cat_stats, filename=cat_path)
                self._display_chart(charts_frame, cat_path, "📂 分类分布")
        except Exception as e:
            print(f"图表生成失败: {e}")

    def _display_chart(self, parent, img_path, title):
        """显示图表"""
        try:
            from PIL import Image, ImageTk

            if not os.path.exists(img_path):
                return

            img = Image.open(img_path)
            photo = ImageTk.PhotoImage(img)

            chart_frame = tk.Frame(parent, bg="white", bd=2, relief="groove")
            chart_frame.pack(side="left", padx=10, fill="both", expand=True)

            tk.Label(chart_frame, text=title, font=("Arial", 11, "bold"),
                    bg="white", fg=COLORS["primary"]).pack(pady=5)

            label = tk.Label(chart_frame, image=photo, bg="white")
            label.image = photo
            label.pack(padx=10, pady=(0, 10))

            os.remove(img_path)
        except Exception as e:
            print(f"图表显示失败: {e}")

    def refresh_faq(self):
        """刷新FAQ"""
        for widget in self.faq_content.winfo_children():
            widget.destroy()

        faq_list = self.dm.get_faq()

        if not faq_list:
            tk.Label(self.faq_content, text="暂无FAQ数据",
                    font=("Arial", 12), bg="white", fg="#9CA3AF").pack(pady=50)
            return

        for i, faq in enumerate(faq_list):
            cat = faq.get("category", "其他类")
            cat_color = self._get_category_color(cat)

            frame = tk.Frame(self.faq_content, bg="#F9FAFB", bd=2, relief="groove")
            frame.pack(fill="x", padx=10, pady=5)

            header = tk.Frame(frame, bg="white")
            header.pack(fill="x", padx=10, pady=(10, 5))

            tk.Label(header, text=f"Q{i+1}: {faq.get('question', '')}",
                    font=("Arial", 11, "bold"), bg="white", fg=COLORS["dark"],
                    anchor="w").pack(side="left")

            tk.Label(header, text=cat, font=("Arial", 9), bg=cat_color, fg="white",
                    padx=8, pady=2).pack(side="right")

            tk.Label(frame, text=f"A: {faq.get('answer', '')}",
                    font=("Arial", 10), bg="#F9FAFB", fg="#374151",
                    anchor="w", justify="left").pack(fill="x", padx=10, pady=(0, 10))

            footer = tk.Frame(frame, bg="white")
            footer.pack(fill="x", padx=10, pady=(0, 10))

            tk.Label(footer, text=f"使用次数: {faq.get('usage_count', 0)}",
                    font=("Arial", 9), bg="white", fg="#9CA3AF").pack(side="left")

            tk.Button(footer, text="💬 使用此回复",
                     command=lambda f=faq, idx=i: self._use_faq_reply(f, idx),
                     bg=COLORS["info"], fg="white", relief="flat",
                     cursor="hand2", font=("Arial", 9), padx=10).pack(side="right")

    def _get_category_color(self, category):
        """获取分类颜色"""
        info = CATEGORIES.get(category, {})
        return info.get("color", "#6B7280")

    def _use_faq_reply(self, faq, idx):
        """使用FAQ回复"""
        self.dm.increment_faq_usage(idx)
        self.notebook.select(0)
        self.reply_text.delete("1.0", tk.END)
        self.reply_text.insert("1.0", faq.get("answer", ""))
        messagebox.showinfo("提示", "已填充回复内容！")

    def search_faq(self):
        """搜索FAQ"""
        keyword = self.faq_search_entry.get()
        faqs = self.dm.search_faq(keyword)

        for widget in self.faq_content.winfo_children():
            widget.destroy()

        if not faqs:
            tk.Label(self.faq_content, text="未找到匹配的FAQ",
                    font=("Arial", 12), bg="white", fg="#9CA3AF").pack(pady=50)
            return

        for i, faq in enumerate(faqs):
            cat = faq.get("category", "其他类")
            cat_color = self._get_category_color(cat)

            frame = tk.Frame(self.faq_content, bg="#F9FAFB", bd=2, relief="groove")
            frame.pack(fill="x", padx=10, pady=5)

            tk.Label(frame, text=f"Q{i+1}: {faq.get('question', '')}",
                    font=("Arial", 11, "bold"), bg="#F9FAFB", fg=COLORS["dark"],
                    anchor="w", padx=10, pady=10).pack(fill="x")

            tk.Label(frame, text=f"A: {faq.get('answer', '')}",
                    font=("Arial", 10), bg="#F9FAFB", fg="#374151",
                    anchor="w", justify="left", padx=10, pady=(0, 10)).pack(fill="x")

    def generate_report(self):
        """生成分析报告"""
        report_path = self.rg.generate_analysis_report(self.dm)

        if messagebox.askyesno("报告已生成", f"报告已保存至:\n{report_path}\n\n是否在浏览器中打开？"):
            webbrowser.open(f"file://{os.path.abspath(report_path)}")

    def generate_faq_report(self):
        """生成FAQ报告"""
        report_path = self.rg.generate_faq_report(self.dm)

        if messagebox.askyesno("报告已生成", f"报告已保存至:\n{report_path}\n\n是否在浏览器中打开？"):
            webbrowser.open(f"file://{os.path.abspath(report_path)}")

    def inject_demo(self):
        """注入演示数据"""
        count = self.dm.inject_demo_data()
        self.refresh_all()
        messagebox.showinfo("成功", f"已注入 {count} 条演示数据！")

    def clear_data(self):
        """清空数据"""
        if messagebox.askyesno("确认", "确定清空所有数据吗？此操作不可恢复！"):
            self.dm.clear_all_data()
            self.refresh_all()
            messagebox.showinfo("成功", "数据已清空！")


def main():
    root = tk.Tk()
    app = QuestionClassifierApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
