"""Shiny for Python dashboard.  Run:  shiny run app/app.py"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from shiny import App, reactive, render, ui

from tss import report, scoring

W = scoring.DEFAULT_WEIGHTS

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.input_text("symbol", "Target gene symbol", value="KCNH2"),
        ui.input_action_button("go", "Score target", class_="btn-primary"),
        ui.hr(),
        ui.h6("Evidence weights"),
        *[ui.input_slider(f"w_{s}", s, min=0, max=1, value=W[s], step=0.05) for s in scoring.SOURCES],
        ui.p("Weights are renormalised over the sources that have data for the target.",
             class_="text-muted small"),
        width=300,
    ),
    ui.layout_columns(
        ui.card(ui.card_header("Organ-level liability score"), ui.output_plot("bars", height="320px")),
        ui.card(ui.card_header("Evidence by source (0–1)"), ui.output_plot("heat", height="320px")),
        col_widths=[5, 7],
    ),
    ui.card(ui.card_header("Report"), ui.output_ui("report_md")),
    title="Target safety liability scoring",
)


def server(input, output, session):
    @reactive.calc
    @reactive.event(input.go, ignore_none=False)
    def evidence():
        sym = input.symbol().strip().upper()
        with ui.Progress(min=0, max=1) as p:
            p.set(message=f"Collecting evidence for {sym} …")
            return scoring.collect(sym)

    @reactive.calc
    def weights():
        return {s: input[f"w_{s}"]() for s in scoring.SOURCES}

    @reactive.calc
    def scores():
        src = scoring.source_scores(evidence())
        return src, scoring.organ_scores(src, weights())

    @render.plot
    def bars():
        _, org = scores()
        org = org.sort_values()
        fig, ax = plt.subplots(figsize=(5, 3.2))
        ax.barh(org.index, org.values, color="#3a6ea5")
        ax.set_xlim(0, 1)
        ax.set_xlabel("weighted score")
        ax.spines[["top", "right"]].set_visible(False)
        fig.subplots_adjust(left=0.32, right=0.97, bottom=0.18, top=0.97)
        return fig

    @render.plot
    def heat():
        src, org = scores()
        src = src.reindex(org.index)
        fig, ax = plt.subplots(figsize=(7, 3.2))
        data = src.to_numpy(dtype=float)
        masked = np.ma.masked_invalid(data)
        im = ax.imshow(masked, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        ax.set_xticks(range(len(src.columns)), src.columns, rotation=30, ha="right")
        ax.set_yticks(range(len(src.index)), src.index)
        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                v = data[i, j]
                ax.text(j, i, "–" if np.isnan(v) else f"{v:.2f}", ha="center", va="center",
                        color="white" if (not np.isnan(v) and v > 0.6) else "black", fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.03)
        fig.subplots_adjust(left=0.22, right=0.95, bottom=0.25, top=0.97)
        return fig

    @render.ui
    def report_md():
        return ui.markdown(report.build(evidence(), weights()))


app = App(app_ui, server)
