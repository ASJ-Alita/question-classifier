# -*- coding: utf-8 -*-
"""
可视化图表模块 - 员工问题智能分类系统
Charts Module
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from config import COLORS, CATEGORIES, STATUS_LEVELS


# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti']
plt.rcParams['axes.unicode_minus'] = False


def draw_pie_chart(data: dict, title: str = "", filename: str = "pie.png",
                  colors: list = None, figsize: tuple = (8, 8)):
    """绘制饼图"""
    fig, ax = plt.subplots(figsize=figsize)

    labels = list(data.keys())
    sizes = list(data.values())
    total = sum(sizes)

    if not total:
        ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=14)
        ax.axis('off')
        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        return

    if colors is None:
        colors = [CATEGORIES.get(lab, {}).get("color", '#6B7280') for lab in labels]

    def autopct_func(pct):
        return f'{pct:.1f}%\n({int(pct/100*total)})'

    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct=autopct_func,
                                       colors=colors, startangle=90,
                                       wedgeprops=dict(edgecolor='white'))

    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_color('white')

    for text in texts:
        text.set_fontsize(11)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def draw_bar_chart(data: dict, title: str = "", xlabel: str = "",
                  ylabel: str = "数量", filename: str = "bar.png",
                  colors: list = None, figsize: tuple = (10, 6)):
    """绘制柱状图"""
    fig, ax = plt.subplots(figsize=figsize)

    names = list(data.keys())
    values = list(data.values())

    if colors is None:
        colors = [COLORS["primary"]] * len(names)

    bars = ax.bar(names, values, color=colors, edgecolor='white', linewidth=0.5)

    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
               f'{val}', ha='center', va='bottom', fontsize=11, fontweight='bold')

    ax.set_xlabel(xlabel, size=11)
    ax.set_ylabel(ylabel, size=11)
    ax.set_ylim(0, max(values) * 1.2 if values else 10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def draw_horizontal_bar(data: dict, title: str = "", xlabel: str = "",
                       filename: str = "h_bar.png", colors: list = None,
                       figsize: tuple = (8, 6)):
    """绘制水平柱状图"""
    fig, ax = plt.subplots(figsize=figsize)

    names = list(data.keys())
    values = list(data.values())

    if colors is None:
        colors = [COLORS["primary"]] * len(names)

    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, values, color=colors, edgecolor='white', linewidth=0.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.set_xlabel(xlabel, size=11)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
               f'{val}', ha='left', va='center', fontsize=10, fontweight='bold')

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def draw_line_chart(data: dict, title: str = "", filename: str = "line.png",
                   figsize: tuple = (10, 6)):
    """绘制折线图"""
    fig, ax = plt.subplots(figsize=figsize)

    if not data:
        ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=14)
        ax.axis('off')
        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        return

    months = sorted(data.keys())
    totals = [data[m]["total"] for m in months]
    resolved = [data[m]["resolved"] for m in months]

    x = np.arange(len(months))
    width = 0.35

    bars1 = ax.bar(x - width/2, totals, width, label='问题总数', color=COLORS["primary"])
    bars2 = ax.bar(x + width/2, resolved, width, label='已解决', color=COLORS["success"])

    ax.set_xlabel('月份', size=11)
    ax.set_ylabel('数量', size=11)
    ax.set_xticks(x)
    ax.set_xticklabels(months)
    ax.legend()

    for bar in bars1 + bars2:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 0.1,
               f'{int(height)}', ha='center', va='bottom', fontsize=9)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def draw_wordcloud(keywords: list, title: str = "", filename: str = "wordcloud.png",
                  figsize: tuple = (10, 6)):
    """绘制词云（简单版 - 使用柱状图模拟）"""
    if not keywords:
        return

    fig, ax = plt.subplots(figsize=figsize)

    # 取前15个词
    top_words = keywords[:15] if len(keywords) > 15 else keywords
    words = [w[0] for w in top_words]
    counts = [w[1] for w in top_words]

    # 归一化大小
    max_count = max(counts) if counts else 1
    sizes = [int(50 + (c / max_count) * 50) for c in counts]

    colors = plt.cm.Blues(np.linspace(0.4, 1, len(words)))

    y_pos = np.arange(len(words))
    bars = ax.barh(y_pos, counts, color=colors)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(words, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel('出现频次', size=11)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
               f'{count}', ha='left', va='center', fontsize=10)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def draw_dashboard_grid(stats: dict, filename: str = "dashboard.png", figsize: tuple = (14, 10)):
    """绘制仪表盘网格"""
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    fig.suptitle('问题分类统计仪表盘', size=18, fontweight='bold', y=1.02)

    # 饼图 - 分类统计
    if stats.get("category"):
        ax1 = axes[0, 0]
        data = stats["category"]
        labels = list(data.keys())
        sizes = list(data.values())
        colors = [CATEGORIES.get(lab, {}).get("color", '#6B7280') for lab in labels]

        ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
               startangle=90, wedgeprops=dict(edgecolor='white'))
        ax1.set_title('问题分类分布', size=12, fontweight='bold')
    else:
        axes[0, 0].text(0.5, 0.5, '暂无数据', ha='center', va='center')
        axes[0, 0].axis('off')

    # 饼图 - 状态统计
    if stats.get("status"):
        ax2 = axes[0, 1]
        data = stats["status"]
        labels = list(data.keys())
        sizes = list(data.values())
        colors = [STATUS_LEVELS.get(s, {}).get("color", '#6B7280') for s in labels]

        ax2.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
               startangle=90, wedgeprops=dict(edgecolor='white'))
        ax2.set_title('处理状态分布', size=12, fontweight='bold')
    else:
        axes[0, 1].text(0.5, 0.5, '暂无数据', ha='center', va='center')
        axes[0, 1].axis('off')

    # 柱状图 - 部门统计
    if stats.get("department"):
        ax3 = axes[1, 0]
        data = stats["department"]
        names = list(data.keys())
        values = list(data.values())
        ax3.bar(names, values, color=COLORS["primary"])
        ax3.set_xlabel('部门')
        ax3.set_ylabel('问题数')
        ax3.set_title('各部门问题数量', size=12, fontweight='bold')
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
    else:
        axes[1, 0].text(0.5, 0.5, '暂无数据', ha='center', va='center')
        axes[1, 0].axis('off')

    # 折线图 - 月度趋势
    if stats.get("monthly"):
        ax4 = axes[1, 1]
        data = stats["monthly"]
        months = sorted(data.keys())
        totals = [data[m]["total"] for m in months]
        resolved = [data[m]["resolved"] for m in months]
        ax4.plot(months, totals, 'o-', color=COLORS["primary"], label='问题总数', linewidth=2)
        ax4.plot(months, resolved, 's--', color=COLORS["success"], label='已解决', linewidth=2)
        ax4.set_xlabel('月份')
        ax4.set_ylabel('数量')
        ax4.set_title('月度趋势', size=12, fontweight='bold')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
    else:
        axes[1, 1].text(0.5, 0.5, '暂无数据', ha='center', va='center')
        axes[1, 1].axis('off')

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
