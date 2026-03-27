from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns


def setup_style() -> None:
    sns.set_theme(style="whitegrid", palette="deep")
    plt.rcParams["figure.figsize"] = (10, 6)
    plt.rcParams["axes.titlesize"] = 14
    plt.rcParams["axes.labelsize"] = 11


def save_matplotlib(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def save_plotly(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(path))


def line_chart(df: pd.DataFrame, x: str, y: str, title: str, path: Path) -> None:
    setup_style()
    fig, ax = plt.subplots()
    sns.lineplot(data=df, x=x, y=y, marker="o", ax=ax)
    ax.set_title(title)
    save_matplotlib(fig, path)


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, path: Path, horizontal: bool = False) -> None:
    setup_style()
    fig, ax = plt.subplots()
    if horizontal:
        sns.barplot(data=df, x=y, y=x, ax=ax)
    else:
        sns.barplot(data=df, x=x, y=y, ax=ax)
    ax.set_title(title)
    if not horizontal:
        ax.tick_params(axis="x", rotation=30)
    save_matplotlib(fig, path)


def pie_chart(labels: list[str], values: list[float], title: str, path: Path) -> None:
    setup_style()
    fig, ax = plt.subplots()
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    ax.set_title(title)
    save_matplotlib(fig, path)


def heatmap(df: pd.DataFrame, title: str, path: Path) -> None:
    setup_style()
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(df.corr(numeric_only=True), annot=True, cmap="YlGnBu", fmt=".2f", ax=ax)
    ax.set_title(title)
    save_matplotlib(fig, path)


def funnel_chart(stages: list[str], values: list[float], title: str, path: Path) -> None:
    fig = px.funnel(
        x=values,
        y=stages,
        title=title,
        color=stages,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    save_plotly(fig, path)
