from pathlib import Path
p = Path(r"c:\Users\himanshu shukla\Desktop\DE_project\insurance-analytics\indian_dashboard.py")
if not p.exists():
    print("ERROR: file not found:", p)
    raise SystemExit(1)

s = p.read_text(encoding='utf-8')
start = s.find("def show_chart(")
if start == -1:
    print("ERROR: show_chart not found")
    raise SystemExit(2)

# Find start of the next class to determine function end
class_pos = s.find("\nclass InsuranceDashboard")
if class_pos == -1:
    class_pos = s.find("\n\nclass InsuranceDashboard")
if class_pos == -1:
    print("ERROR: InsuranceDashboard class not found")
    raise SystemExit(3)

new_func = '''def show_chart(fig, height=420):
    """Render Plotly figure with readable labels on any Streamlit theme.

    Enforce a white canvas and dark text for titles, axes, ticks, legends and
    trace-level labels (pie/sunburst/treemap) so they remain visible when
    Streamlit applies a dark theme.
    """
    text_color = "#0f172a"  # dark slate for maximum contrast

    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Inter, sans-serif", size=14, color=text_color),
        title=dict(font=dict(color=text_color, size=18), x=0.01),
        legend=dict(
            font=dict(color=text_color, size=13),
            title=dict(font=dict(color=text_color)),
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor="rgba(15,23,42,0.15)",
            borderwidth=1,
        ),
        hoverlabel=dict(font=dict(color=text_color), bgcolor="#ffffff"),
        margin=dict(l=52, r=28, t=60, b=52),
        autosize=True,
    )

    fig.update_xaxes(
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
        showline=True,
        linewidth=1,
        linecolor="rgba(15,23,42,0.25)",
        gridcolor="rgba(15,23,42,0.08)",
        zerolinecolor="rgba(15,23,42,0.12)",
    )
    fig.update_yaxes(
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
        showline=True,
        linewidth=1,
        linecolor="rgba(15,23,42,0.25)",
        gridcolor="rgba(15,23,42,0.08)",
        zerolinecolor="rgba(15,23,42,0.12)",
    )

    # Best-effort trace-level styling for labels inside traces
    try:
        fig.update_traces(
            textfont=dict(color=text_color, size=13),
            insidetextfont=dict(color=text_color, size=13),
            outsidetextfont=dict(color=text_color, size=13),
            marker_line_width=0.5,
            marker_line_color="rgba(15,23,42,0.15)",
        )
    except Exception:
        pass

    # Some trace objects (pie/sunburst/treemap) need attribute-level updates
    for tr in getattr(fig, "data", []) or []:
        ttype = getattr(tr, "type", "")
        if ttype in {"pie", "sunburst", "treemap"}:
            for attr in ("textfont", "insidetextfont", "outsidetextfont"):
                try:
                    setattr(tr, attr, dict(color=text_color, size=13))
                except Exception:
                    pass

    st.plotly_chart(fig, use_container_width=True, config=CFG)
'''

# Replace from start through just before class def
prefix = s[:start]
# ensure we drop any trailing blank lines up to class_pos
suffix = s[class_pos:]
new_s = prefix + new_func + suffix
p.write_text(new_s, encoding='utf-8')
print('OK: show_chart replaced')
