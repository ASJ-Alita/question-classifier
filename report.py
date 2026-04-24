# -*- coding: utf-8 -*-
"""
报告生成模块 - 员工问题智能分类系统
Report Generator
"""
import os
import datetime
import base64
from charts import draw_dashboard_grid, draw_pie_chart, draw_bar_chart


class QuestionReportGenerator:
    """问题分析报告生成器"""

    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
        self.date_str = datetime.date.today().strftime("%Y%m%d")

    def _img_to_base64(self, img_path: str) -> str:
        """图片转base64"""
        if not os.path.exists(img_path):
            return ""
        with open(img_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')

    def _get_category_color(self, category: str) -> str:
        """获取分类颜色"""
        colors = {
            "技术类": "#3B82F6",
            "流程类": "#8B5CF6",
            "咨询类": "#10B981",
            "投诉类": "#EF4444",
            "其他类": "#6B7280"
        }
        return colors.get(category, "#6B7280")

    def _get_status_color(self, status: str) -> str:
        """获取状态颜色"""
        colors = {
            "待处理": "#EF4444",
            "处理中": "#F59E0B",
            "已解决": "#10B981",
            "已归档": "#6B7280"
        }
        return colors.get(status, "#6B7280")

    def generate_analysis_report(self, dm) -> str:
        """生成问题分析报告"""
        report_id = f"report_{self.date_str}"
        reports_dir = os.path.join(self.reports_dir, report_id)
        os.makedirs(reports_dir, exist_ok=True)

        # 生成图表
        stats = {
            "category": dm.get_category_stats(),
            "status": dm.get_status_stats(),
            "department": dm.get_department_stats(),
            "monthly": dm.get_monthly_stats()
        }

        dashboard_path = os.path.join(reports_dir, 'dashboard.png')
        draw_dashboard_grid(stats, filename=dashboard_path)

        category_pie_path = os.path.join(reports_dir, 'category_pie.png')
        draw_pie_chart(stats["category"], title="问题分类分布", filename=category_pie_path)

        dept_bar_path = os.path.join(reports_dir, 'dept_bar.png')
        draw_bar_chart(stats["department"], title="各部门问题数量",
                      xlabel="部门", ylabel="问题数", filename=dept_bar_path)

        # 读取图片
        dashboard_b64 = self._img_to_base64(dashboard_path)
        category_b64 = self._img_to_base64(category_pie_path)
        dept_b64 = self._img_to_base64(dept_bar_path)

        # 统计数据
        total = len(dm.get_all_questions())
        resolved = stats["status"].get("已解决", 0)
        pending = stats["status"].get("待处理", 0)
        processing = stats["status"].get("处理中", 0)
        resolution_rate = (resolved / total * 100) if total > 0 else 0

        # 问题列表HTML
        questions_html = ""
        for q in dm.get_all_questions()[-10:]:  # 最近10条
            cat_color = self._get_category_color(q.get("category", "其他类"))
            status_color = self._get_status_color(q.get("status", "待处理"))
            questions_html += f"""
            <tr>
                <td>{q.get('id', '')}</td>
                <td style="text-align:left;">{q.get('question', '')[:50]}{'...' if len(q.get('question', '')) > 50 else ''}</td>
                <td><span style="background:{cat_color};color:white;padding:2px 8px;border-radius:12px;font-size:11px;">{q.get('category', '')}</span></td>
                <td>{q.get('asker', '')}</td>
                <td><span style="background:{status_color};color:white;padding:2px 8px;border-radius:12px;font-size:11px;">{q.get('status', '')}</span></td>
                <td>{q.get('created_at', '')[:10]}</td>
            </tr>
            """

        # 生成HTML
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>员工问题分析报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #f5f7fa; color: #1f2937; line-height: 1.6; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
                   color: white; padding: 30px; border-radius: 12px; margin-bottom: 20px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px; }}
        .kpi-card {{ background: white; border-radius: 12px; padding: 20px; text-align: center;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .kpi-value {{ font-size: 32px; font-weight: bold; margin-bottom: 5px; }}
        .kpi-label {{ font-size: 14px; color: #6B7280; }}
        .card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .card h2 {{ font-size: 18px; color: #6366F1; margin-bottom: 16px; border-bottom: 2px solid #EEF2FF;
                   padding-bottom: 8px; }}
        .chart-container {{ text-align: center; }}
        .chart-container img {{ max-width: 100%; border-radius: 8px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
        th, td {{ padding: 12px; text-align: center; border-bottom: 1px solid #E5E7EB; }}
        th {{ background: #F9FAFB; font-weight: 600; color: #374151; }}
        tr:hover {{ background: #F9FAFB; }}
        .footer {{ text-align: center; color: #9CA3AF; font-size: 12px; margin-top: 30px; }}
        @media (max-width: 768px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 员工问题分析报告</h1>
            <div>统计周期: {datetime.datetime.now().strftime('%Y年%m月%d日')}</div>
        </div>

        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-value" style="color:#6366F1;">{total}</div>
                <div class="kpi-label">问题总数</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value" style="color:#10B981;">{resolved}</div>
                <div class="kpi-label">已解决</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value" style="color:#EF4444;">{pending}</div>
                <div class="kpi-label">待处理</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value" style="color:#8B5CF6;">{resolution_rate:.1f}%</div>
                <div class="kpi-label">解决率</div>
            </div>
        </div>

        <div class="card">
            <h2>📈 统计仪表盘</h2>
            <div class="chart-container">
                <img src="data:image/png;base64,{dashboard_b64}" alt="统计仪表盘">
            </div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;">
            <div class="card">
                <h2>📂 分类分布</h2>
                <div class="chart-container">
                    <img src="data:image/png;base64,{category_b64}" alt="分类分布">
                </div>
            </div>
            <div class="card">
                <h2>🏢 部门分布</h2>
                <div class="chart-container">
                    <img src="data:image/png;base64,{dept_b64}" alt="部门分布">
                </div>
            </div>
        </div>

        <div class="card">
            <h2>📋 最近问题列表</h2>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th style="text-align:left;">问题描述</th>
                        <th>分类</th>
                        <th>提问人</th>
                        <th>状态</th>
                        <th>日期</th>
                    </tr>
                </thead>
                <tbody>
                    {questions_html if questions_html else '<tr><td colspan="6">暂无数据</td></tr>'}
                </tbody>
            </table>
        </div>

        <div class="footer">
            <p>Generated by 员工问题智能分类系统 | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>
    </div>
</body>
</html>"""

        output_path = os.path.join(reports_dir, 'analysis_report.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return output_path

    def generate_faq_report(self, dm) -> str:
        """生成FAQ报告"""
        faq_list = dm.get_faq()

        # 按分类分组
        faq_by_category = {}
        for faq in faq_list:
            cat = faq.get("category", "其他类")
            if cat not in faq_by_category:
                faq_by_category[cat] = []
            faq_by_category[cat].append(faq)

        # FAQ HTML
        faq_html = ""
        for cat, items in faq_by_category.items():
            cat_color = self._get_category_color(cat)
            faq_html += f'<div style="margin-bottom:24px;"><h3 style="color:{cat_color};margin-bottom:12px;">{cat} ({len(items)})</h3>'

            for i, item in enumerate(items):
                faq_html += f"""
                <div style="background:#F9FAFB;padding:16px;border-radius:8px;margin-bottom:12px;">
                    <div style="font-weight:600;color:#1f2937;margin-bottom:8px;">
                        <span style="color:#6366F1;">Q{i+1}:</span> {item.get('question', '')}
                    </div>
                    <div style="color:#374151;padding-left:20px;">
                        <span style="color:#10B981;">A:</span> {item.get('answer', '')}
                    </div>
                    <div style="font-size:12px;color:#9CA3AF;margin-top:8px;">
                        使用次数: {item.get('usage_count', 0)} | 创建: {item.get('created_at', '')}
                    </div>
                </div>
                """
            faq_html += '</div>'

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FAQ知识库报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #f5f7fa; color: #1f2937; line-height: 1.6; }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
                   color: white; padding: 30px; border-radius: 12px; margin-bottom: 20px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .footer {{ text-align: center; color: #9CA3AF; font-size: 12px; margin-top: 30px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💡 FAQ知识库</h1>
            <div>共 {len(faq_list)} 条常见问题解答 | {datetime.datetime.now().strftime('%Y年%m月%d日')}</div>
        </div>

        <div class="card">
            {faq_html if faq_html else '<p style="text-align:center;color:#9CA3AF;padding:40px;">暂无FAQ数据</p>'}
        </div>

        <div class="footer">
            <p>Generated by 员工问题智能分类系统 | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>
    </div>
</body>
</html>"""

        output_path = os.path.join(self.reports_dir, f"faq_{self.date_str}.html")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return output_path
