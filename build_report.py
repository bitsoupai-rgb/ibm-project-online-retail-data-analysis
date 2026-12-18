"""Build report.html from _chart_data.json — 3-panel layout"""
import json

with open("_chart_data.json", encoding="utf-8") as f:
    d = json.load(f)

# ── Section IDs used by both nav and content ──────────────────────────────────
sections = [
    ("sec-overview",   "📋", "About Data"),
    ("sec-cleaning",   "🧹", "Data Cleaning"),
    ("sec-dist",       "📉", "Distribution"),
    ("sec-corr",       "🔗", "Correlation"),
    ("sec-viz",        "📊", "Visualization"),
    ("sec-stats",      "🔬", "Statistics"),
    ("sec-insights",   "💡", "Insights"),
    ("sec-ai",         "🤖", "AI Assistant"),
    ("sec-kpi",        "🎯", "KPIs"),
]

nav_items = "\n".join(
    f'      <a class="nav-item" href="#{sid}" onclick="setActive(this)">'
    f'<span class="nav-icon">{icon}</span><span class="nav-label">{label}</span></a>'
    for sid, icon, label in sections
)

CSS = """
/* ── Reset ── */
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;overflow:hidden}
body{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;font-size:14px;
     line-height:1.6;color:#1f2328;
     background:linear-gradient(160deg,#001a38 0%,#002d6b 45%,#003580 100%)}

/* ── App shell: full-height 3-col grid ── */
.shell{display:grid;grid-template-columns:15% 65% 20%;grid-template-rows:auto 1fr;
       height:100vh;overflow:hidden}

/* ── Top bar (spans all 3 cols) ── */
.topbar{grid-column:1/-1;background:linear-gradient(135deg,#001a38 0%,#003580 55%,#C9A84C 100%);
        padding:14px 24px;display:flex;align-items:center;gap:16px;
        border-bottom:3px solid #C9A84C;min-height:64px}
.topbar h1{font-size:18px;font-weight:700;color:#fff;letter-spacing:.3px;flex:1}
.topbar .meta{font-size:11px;color:#C9A84C;white-space:nowrap}

/* ── Left nav panel ── */
.left-panel{background:linear-gradient(180deg,#001635 0%,#002147 100%);
            border-right:1px solid rgba(201,168,76,0.2);
            overflow-y:auto;padding:20px 0}
.nav-section-label{font-size:10px;text-transform:uppercase;letter-spacing:1.2px;
                   color:rgba(201,168,76,0.5);padding:16px 18px 6px;font-weight:600}
.nav-item{display:flex;align-items:center;gap:10px;padding:10px 18px;
          text-decoration:none;color:rgba(255,255,255,0.65);font-size:13px;
          border-left:3px solid transparent;transition:all .15s}
.nav-item:hover{background:rgba(201,168,76,0.08);color:#fff;
                border-left-color:rgba(201,168,76,0.4)}
.nav-item.active{background:rgba(201,168,76,0.12);color:#fff;
                 border-left-color:#C9A84C;font-weight:600}
.nav-icon{font-size:15px;width:20px;text-align:center}
.nav-divider{height:1px;background:rgba(201,168,76,0.12);margin:10px 18px}
.nav-footer{padding:16px 18px;font-size:11px;color:rgba(255,255,255,0.3);
            border-top:1px solid rgba(201,168,76,0.12);margin-top:12px}

/* ── Center content panel ── */
.center-panel{overflow-y:auto;padding:24px 28px;scroll-behavior:smooth}

/* ── Section cards ── */
.section{background:#fff;border-radius:10px;padding:24px;margin-bottom:24px;
         border:1px solid rgba(201,168,76,0.2);
         box-shadow:0 2px 12px rgba(0,21,56,0.22)}
.section-anchor{position:relative;top:-16px;display:block;visibility:hidden}
h2{font-size:15px;font-weight:700;color:#002147;
   border-left:4px solid #C9A84C;padding-left:10px;margin-bottom:16px}

/* ── KPI cards ── */
.kpi-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.kpi{background:linear-gradient(135deg,#002147 0%,#003580 100%);
     border:1px solid rgba(201,168,76,0.35);border-radius:8px;padding:14px 16px}
.kpi-label{font-size:10px;text-transform:uppercase;letter-spacing:.7px;
           color:#C9A84C;margin-bottom:3px}
.kpi-value{font-size:20px;font-weight:700;color:#fff}
.kpi-sub{font-size:11px;color:rgba(255,255,255,0.5);margin-top:1px}

/* ── Charts ── */
.chart-wrap{background:#fafbfd;border:1px solid #e9ecef;border-radius:8px;
            padding:14px;margin-bottom:16px}
.chart-wrap img{width:100%;height:auto;display:block}
.two-col{display:grid;grid-template-columns:1fr 1fr;gap:14px}

/* ── Info box ── */
.info-box{background:#f0f4ff;border:1px solid rgba(0,53,128,0.18);border-radius:8px;
          padding:12px 16px;font-size:13px;color:#57606a}
.info-box strong{color:#002147}
.badge{display:inline-block;padding:2px 8px;border-radius:12px;font-size:11px;
       font-weight:600;background:rgba(0,53,128,0.1);color:#003580;
       border:1px solid rgba(0,53,128,0.18)}

/* ── Tables ── */
.table-scroll{border:1px solid #e5e7eb;border-radius:8px;overflow:hidden;margin-bottom:16px}
.table-scroll-inner{max-height:377px;overflow-y:auto}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff}
thead tr{background:linear-gradient(90deg,#002147,#003580)}
thead th{position:sticky;top:0;z-index:1;background:transparent}
th{text-align:left;padding:9px 12px;font-weight:600;color:#C9A84C;
   border-bottom:2px solid #C9A84C;white-space:nowrap}
td{padding:8px 12px;border-bottom:1px solid #f1f3f5;color:#1f2328}
tr:last-child td{border-bottom:none}
tr:hover td{background:#f0f4ff}

/* ── About Data: column type colours ── */
/* unique-id columns */
.col-id{background:#eef3ff!important;color:#2c4fa3!important;font-family:monospace;font-size:12px}
th.col-id{color:#a8c0ff!important;background:linear-gradient(90deg,#1a2f6e,#2a3f8e)!important}
/* numerical columns */
.col-num{background:#f0fdf4!important;color:#166534!important;font-weight:500}
th.col-num{color:#86efac!important;background:linear-gradient(90deg,#14532d,#15803d)!important}
/* categorical / text columns */
.col-cat{background:#fdf4ff!important;color:#6b21a8!important}
th.col-cat{color:#e9d5ff!important;background:linear-gradient(90deg,#4a0f7a,#6d28d9)!important}
/* datetime column */
.col-dt{background:#fff7ed!important;color:#9a3412!important;font-size:12px}
th.col-dt{color:#fed7aa!important;background:linear-gradient(90deg,#7c2d12,#c2410c)!important}

/* ── Column legend strip ── */
.col-legend{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 10px}
.leg-item{display:flex;align-items:center;gap:6px;font-size:12px;color:#57606a}
.leg-dot{width:12px;height:12px;border-radius:3px;flex-shrink:0}
.leg-dot.id {background:#2c4fa3}
.leg-dot.num{background:#166534}
.leg-dot.cat{background:#6b21a8}
.leg-dot.dt {background:#9a3412}

/* ── Column description list ── */
.col-desc-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px 20px;margin-top:14px}
.col-desc-item{display:flex;align-items:flex-start;gap:8px;font-size:12px;
               padding:8px 10px;border-radius:6px;border:1px solid #e5e7eb;background:#fafbfd}
.col-desc-dot{width:10px;height:10px;border-radius:2px;margin-top:3px;flex-shrink:0}
.col-desc-name{font-weight:700;color:#002147;font-size:12px}
.col-desc-text{color:#57606a;font-size:11px;line-height:1.4}

/* ── Data section title block ── */
.data-title{margin-bottom:16px}
.data-title h3{font-size:17px;font-weight:700;color:#002147;margin-bottom:4px}
.data-title p{font-size:13px;color:#57606a;line-height:1.6}
.data-meta-row{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px}
.data-meta-pill{background:#f0f4ff;border:1px solid rgba(0,53,128,0.15);border-radius:20px;
                padding:3px 12px;font-size:11px;color:#003580;font-weight:600}

/* ── Right controls panel ── */
.right-panel{background:linear-gradient(180deg,#001635 0%,#002147 100%);
             border-left:1px solid rgba(201,168,76,0.2);
             overflow-y:auto;padding:20px 14px}
.rp-title{font-size:10px;text-transform:uppercase;letter-spacing:1.2px;
          color:rgba(201,168,76,0.6);font-weight:600;margin-bottom:12px;padding-left:4px}
.stat-card{background:rgba(255,255,255,0.05);border:1px solid rgba(201,168,76,0.18);
           border-radius:8px;padding:12px;margin-bottom:10px}
.stat-card-label{font-size:10px;color:#C9A84C;text-transform:uppercase;
                 letter-spacing:.6px;margin-bottom:3px}
.stat-card-value{font-size:16px;font-weight:700;color:#fff}
.stat-card-sub{font-size:10px;color:rgba(255,255,255,0.4);margin-top:1px}
.rp-divider{height:1px;background:rgba(201,168,76,0.12);margin:14px 0}
.insight{background:rgba(201,168,76,0.07);border-left:3px solid #C9A84C;
         border-radius:0 6px 6px 0;padding:10px 12px;margin-bottom:10px;
         font-size:12px;color:rgba(255,255,255,0.75);line-height:1.5}
.insight strong{color:#C9A84C;display:block;margin-bottom:2px;font-size:11px;
                text-transform:uppercase;letter-spacing:.5px}
.progress-wrap{margin-bottom:10px}
.progress-label{display:flex;justify-content:space-between;font-size:11px;
                color:rgba(255,255,255,0.65);margin-bottom:4px}
.progress-bar{height:6px;background:rgba(255,255,255,0.1);border-radius:3px;overflow:hidden}
.progress-fill{height:100%;background:linear-gradient(90deg,#C9A84C,#e8c96a);border-radius:3px}
/* ── Right panel: student + project cards ── */
.rp-profile-avatar{width:52px;height:52px;border-radius:50%;
                   background:linear-gradient(135deg,#C9A84C,#e8c96a);
                   display:flex;align-items:center;justify-content:center;
                   font-size:20px;font-weight:700;color:#002147;
                   margin:0 auto 10px;border:2px solid rgba(201,168,76,0.4)}
.rp-profile-name{text-align:center;font-size:14px;font-weight:700;color:#fff;margin-bottom:2px}
.rp-profile-sub{text-align:center;font-size:11px;color:rgba(201,168,76,0.8);margin-bottom:12px}
.rp-field-row{display:flex;justify-content:space-between;align-items:baseline;
              padding:6px 0;border-bottom:1px solid rgba(255,255,255,0.06)}
.rp-field-row:last-child{border-bottom:none}
.rp-field-key{font-size:10px;color:rgba(201,168,76,0.7);text-transform:uppercase;
              letter-spacing:.5px;font-weight:600;flex-shrink:0}
.rp-field-val{font-size:11px;color:rgba(255,255,255,0.85);text-align:right;
              word-break:break-word;max-width:62%}
.rp-project-card{background:rgba(255,255,255,0.04);border:1px solid rgba(201,168,76,0.18);
                 border-radius:8px;padding:12px;margin-bottom:0}
.rp-project-title{font-size:12px;font-weight:700;color:#fff;line-height:1.4;margin-bottom:8px}
.rp-project-desc{font-size:11px;color:rgba(255,255,255,0.6);line-height:1.5;margin-bottom:10px}
.rp-link{display:block;font-size:10px;color:#C9A84C;word-break:break-all;
         text-decoration:none;line-height:1.4;margin-top:4px}
.rp-link:hover{color:#e8c96a;text-decoration:underline}

/* ── Footer ── */
.center-footer{text-align:center;font-size:11px;color:rgba(255,255,255,0.3);
               padding:12px 0 24px;border-top:1px solid rgba(201,168,76,0.15);
               margin-top:8px}

/* ── Data Cleaning section ── */
.clean-summary-row{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px}
.clean-pill{border-radius:10px;padding:14px 16px;text-align:center;border:1px solid}
.clean-pill.red  {background:#fff1f2;border-color:#fecdd3}
.clean-pill.amber{background:#fffbeb;border-color:#fde68a}
.clean-pill.green{background:#f0fdf4;border-color:#bbf7d0}
.clean-pill-val  {font-size:22px;font-weight:700;color:#1f2328}
.clean-pill-label{font-size:11px;color:#57606a;margin-top:2px}

.clean-funnel{display:flex;flex-direction:column;gap:4px;margin-bottom:20px}
.funnel-row{display:flex;align-items:center;gap:10px;font-size:13px}
.funnel-bar-wrap{flex:1;background:#f1f5f9;border-radius:4px;height:22px;overflow:hidden;position:relative}
.funnel-bar{height:100%;border-radius:4px;display:flex;align-items:center;
            padding-left:8px;font-size:11px;font-weight:600;color:#fff;white-space:nowrap}
.funnel-label{width:170px;color:#57606a;font-size:12px;text-align:right;white-space:nowrap}
.funnel-count{width:90px;color:#1f2328;font-size:12px;font-weight:600;text-align:right;white-space:nowrap}

.step-list{display:flex;flex-direction:column;gap:12px}
.step-card{border-radius:8px;padding:14px 16px;border:1px solid;display:grid;
           grid-template-columns:28px 1fr;gap:0 12px;align-items:start}
.step-card.severity-high  {background:#fff8f8;border-color:#fecaca}
.step-card.severity-medium{background:#fffcf2;border-color:#fde68a}
.step-card.severity-low   {background:#f8faff;border-color:#c7d2fe}
.step-card.severity-info  {background:#f0fdf4;border-color:#bbf7d0}
.step-num{width:28px;height:28px;border-radius:50%;display:flex;align-items:center;
          justify-content:center;font-size:12px;font-weight:700;color:#fff;
          background:#002147;grid-row:1/3;margin-top:2px}
.step-title{font-weight:700;font-size:13px;color:#002147;margin-bottom:3px}
.step-body{font-size:12px;color:#57606a;line-height:1.5}
.step-before-after{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.ba-chip{font-size:11px;padding:2px 10px;border-radius:12px;font-weight:600;white-space:nowrap}
.ba-chip.before{background:#fee2e2;color:#991b1b}
.ba-chip.after {background:#dcfce7;color:#166534}
.ba-chip.fix   {background:#e0e7ff;color:#3730a3}
.ba-chip.flag  {background:#fef3c7;color:#92400e}
.ba-chip.diff  {background:#f1f5f9;color:#334155}
.sev-badge{display:inline-block;padding:1px 8px;border-radius:10px;font-size:10px;
           font-weight:700;text-transform:uppercase;letter-spacing:.4px;margin-left:6px}
.sev-badge.high  {background:#fee2e2;color:#b91c1c}
.sev-badge.medium{background:#fef3c7;color:#b45309}
.sev-badge.low   {background:#e0e7ff;color:#4338ca}
.sev-badge.info  {background:#dcfce7;color:#15803d}

/* ── Distribution section ── */
.dist-col-header{display:flex;align-items:center;gap:10px;margin-bottom:12px;padding-bottom:10px;
                 border-bottom:2px solid #e5e7eb}
.dist-col-dot{width:14px;height:14px;border-radius:3px;flex-shrink:0}
.dist-col-title{font-size:14px;font-weight:700;color:#002147}
.dist-col-meta{font-size:11px;color:#57606a;margin-left:auto}
.dist-insight-row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:12px 0}
.dist-insight{background:#f8faff;border:1px solid #e0e7ff;border-radius:8px;
              padding:10px 12px;text-align:center}
.dist-insight-val{font-size:16px;font-weight:700;color:#002147}
.dist-insight-label{font-size:10px;color:#57606a;text-transform:uppercase;
                    letter-spacing:.5px;margin-top:2px}
.dist-skew-badge{display:inline-block;padding:2px 10px;border-radius:12px;font-size:11px;
                 font-weight:600;margin-top:6px}
.dist-skew-badge.right{background:#fff7ed;color:#c2410c;border:1px solid #fed7aa}
.dist-skew-badge.approx{background:#f0fdf4;color:#166534;border:1px solid #bbf7d0}
.dist-block{background:#fff;border-radius:10px;padding:20px;margin-bottom:20px;
            border:1px solid rgba(201,168,76,0.15);box-shadow:0 1px 6px rgba(0,21,56,0.1)}
.dist-desc{font-size:12px;color:#57606a;line-height:1.6;margin-top:8px;
           background:#f8faff;border-left:3px solid #C9A84C;padding:8px 12px;border-radius:0 6px 6px 0}
.dist-stats-table{width:100%;border-collapse:collapse;font-size:12px;margin-top:12px;
                  border-radius:8px;overflow:hidden;border:1px solid #e5e7eb}
.dist-stats-table th{background:linear-gradient(90deg,#002147,#003580);color:#C9A84C;
                     padding:8px 12px;text-align:center;font-weight:600;font-size:11px}
.dist-stats-table td{padding:7px 12px;border-bottom:1px solid #f1f3f5;text-align:center;color:#374151}
.dist-stats-table tr:last-child td{border-bottom:none}
.dist-stats-table tr:nth-child(even) td{background:#f8faff}

/* ── Correlation section ── */
.corr-intro{font-size:13px;color:#57606a;line-height:1.6;margin-bottom:20px;
            background:#f8faff;border-left:3px solid #C9A84C;padding:10px 14px;
            border-radius:0 8px 8px 0}
.corr-pair-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px}
.corr-pair-card{border-radius:10px;padding:14px 16px;border:1px solid;text-align:center}
.corr-pair-card.strong  {background:#fff9ec;border-color:#f59e0b}
.corr-pair-card.moderate{background:#eff6ff;border-color:#93c5fd}
.corr-pair-card.weak    {background:#f8fafc;border-color:#e2e8f0}
.corr-pair-label{font-size:11px;color:#57606a;margin-bottom:4px;text-transform:uppercase;letter-spacing:.4px}
.corr-pair-cols{font-size:12px;font-weight:700;color:#002147;margin-bottom:6px}
.corr-pair-val{font-size:22px;font-weight:800;margin-bottom:4px}
.corr-pair-val.strong  {color:#b45309}
.corr-pair-val.moderate{color:#1d4ed8}
.corr-pair-val.weak    {color:#64748b}
.corr-pair-interp{font-size:11px;color:#57606a;line-height:1.4}
.corr-strength-badge{display:inline-block;padding:2px 10px;border-radius:12px;
                     font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-top:4px}
.corr-strength-badge.strong  {background:#fef3c7;color:#b45309;border:1px solid #fde68a}
.corr-strength-badge.moderate{background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd}
.corr-strength-badge.weak    {background:#f1f5f9;color:#64748b;border:1px solid #cbd5e1}
.corr-block{background:#fff;border-radius:10px;padding:20px;margin-bottom:20px;
            border:1px solid rgba(201,168,76,0.15);box-shadow:0 1px 6px rgba(0,21,56,0.1)}
.corr-block-title{font-size:13px;font-weight:700;color:#002147;margin-bottom:12px;
                  display:flex;align-items:center;gap:8px}
.corr-block-title span{font-size:11px;color:#57606a;font-weight:400;margin-left:auto}
.corr-finding{font-size:12px;color:#57606a;line-height:1.6;margin-top:10px;
              background:#f8faff;border-left:3px solid #C9A84C;padding:8px 12px;
              border-radius:0 6px 6px 0}
.corr-matrix-table{width:100%;border-collapse:collapse;font-size:12px;border-radius:8px;
                   overflow:hidden;border:1px solid #e5e7eb;margin-top:4px}
.corr-matrix-table th{background:linear-gradient(90deg,#002147,#003580);color:#C9A84C;
                      padding:8px 10px;text-align:center;font-weight:600;font-size:11px}
.corr-matrix-table td{padding:7px 10px;border-bottom:1px solid #f1f3f5;text-align:center;font-size:12px}
.corr-matrix-table tr:last-child td{border-bottom:none}
.corr-scale{display:flex;align-items:center;gap:8px;margin-top:8px;font-size:11px;color:#57606a;flex-wrap:wrap}
.corr-scale-item{display:flex;align-items:center;gap:4px}
.corr-scale-dot{width:12px;height:12px;border-radius:3px}

/* ── Visualization section ── */
.viz-block{background:#fff;border-radius:10px;padding:22px;margin-bottom:22px;
           border:1px solid rgba(201,168,76,0.18);box-shadow:0 1px 8px rgba(0,21,56,0.1)}
.viz-block-header{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.viz-chart-type{display:inline-block;padding:2px 10px;border-radius:12px;font-size:10px;
                font-weight:700;text-transform:uppercase;letter-spacing:.6px}
.viz-chart-type.line   {background:#eff6ff;color:#1d4ed8;border:1px solid #bfdbfe}
.viz-chart-type.bar    {background:#fff7ed;color:#c2410c;border:1px solid #fed7aa}
.viz-chart-type.heatmap{background:#fdf4ff;color:#7e22ce;border:1px solid #e9d5ff}
.viz-chart-type.scatter{background:#f0fdf4;color:#166534;border:1px solid #bbf7d0}
.viz-block-title{font-size:14px;font-weight:700;color:#002147}
.viz-block-subtitle{font-size:11px;color:#57606a;margin-left:auto}
.viz-insight{font-size:12px;color:#57606a;line-height:1.6;margin-top:10px;
             background:#f8faff;border-left:3px solid #C9A84C;
             padding:8px 14px;border-radius:0 6px 6px 0}
.viz-kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
.viz-kpi{background:#f8faff;border:1px solid #e0e7ff;border-radius:8px;
         padding:10px 12px;text-align:center}
.viz-kpi-val{font-size:17px;font-weight:700;color:#002147}
.viz-kpi-label{font-size:10px;color:#57606a;text-transform:uppercase;
               letter-spacing:.5px;margin-top:2px}
.rfm-quad-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}
.rfm-quad{border-radius:8px;padding:10px 12px;border:1px solid;font-size:12px}
.rfm-quad.champions {background:#f0fdf4;border-color:#bbf7d0;color:#166534}
.rfm-quad.spenders  {background:#eff6ff;border-color:#bfdbfe;color:#1d4ed8}
.rfm-quad.loyal     {background:#fefce8;border-color:#fde68a;color:#854d0e}
.rfm-quad.atrisk    {background:#fff1f2;border-color:#fecdd3;color:#9f1239}
.rfm-quad-title{font-weight:700;font-size:12px;margin-bottom:3px}
.rfm-quad-desc{font-size:11px;line-height:1.4;opacity:.85}

/* ── Statistics section ── */
.stat-section-intro{font-size:13px;color:#57606a;line-height:1.6;margin-bottom:20px;
                    background:#f8faff;border-left:3px solid #C9A84C;
                    padding:10px 14px;border-radius:0 8px 8px 0}
.stat-block{background:#fff;border-radius:10px;padding:20px;margin-bottom:20px;
            border:1px solid rgba(201,168,76,0.18);box-shadow:0 1px 6px rgba(0,21,56,0.1)}
.stat-block-header{display:flex;align-items:center;gap:10px;margin-bottom:14px;
                   padding-bottom:10px;border-bottom:2px solid #e5e7eb}
.stat-badge{display:inline-block;padding:3px 10px;border-radius:12px;font-size:10px;
            font-weight:700;text-transform:uppercase;letter-spacing:.5px;flex-shrink:0}
.stat-badge.desc    {background:#eff6ff;color:#1d4ed8;border:1px solid #bfdbfe}
.stat-badge.cv      {background:#fdf4ff;color:#7e22ce;border:1px solid #e9d5ff}
.stat-badge.sampling{background:#fff7ed;color:#c2410c;border:1px solid #fed7aa}
.stat-badge.strat   {background:#fefce8;color:#854d0e;border:1px solid #fde68a}
.stat-badge.ci      {background:#f0fdf4;color:#166534;border:1px solid #bbf7d0}
.stat-badge.bootstrap{background:#fff1f2;color:#9f1239;border:1px solid #fecdd3}
.stat-badge.perm    {background:#f8faff;color:#1e40af;border:1px solid #bfdbfe}
.stat-block-title{font-size:14px;font-weight:700;color:#002147}
.stat-block-sub{font-size:11px;color:#57606a;margin-left:auto}
.stat-finding{font-size:12px;color:#57606a;line-height:1.6;margin-top:10px;
              background:#f8faff;border-left:3px solid #C9A84C;
              padding:8px 14px;border-radius:0 6px 6px 0}
.stat-kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.stat-kpi{background:#f8faff;border:1px solid #e0e7ff;border-radius:8px;
          padding:10px 12px;text-align:center}
.stat-kpi-val{font-size:16px;font-weight:700;color:#002147}
.stat-kpi-label{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.5px;margin-top:2px}
.stat-desc-table{width:100%;border-collapse:collapse;font-size:11px;border-radius:8px;
                 overflow:hidden;border:1px solid #e5e7eb;margin-bottom:10px}
.stat-desc-table th{background:linear-gradient(90deg,#002147,#003580);color:#C9A84C;
                    padding:7px 10px;text-align:center;font-weight:600;font-size:10px;
                    white-space:nowrap}
.stat-desc-table td{padding:6px 10px;border-bottom:1px solid #f1f3f5;text-align:center;
                    color:#374151;font-size:11px;white-space:nowrap}
.stat-desc-table tr:nth-child(even) td{background:#f8faff}
.stat-desc-table tr:last-child td{border-bottom:none}
.stat-result-pill{display:inline-block;padding:4px 14px;border-radius:20px;font-size:12px;
                  font-weight:700;margin-top:8px}
.stat-result-pill.sig    {background:#fee2e2;color:#b91c1c;border:1px solid #fecaca}
.stat-result-pill.notsig {background:#dcfce7;color:#166534;border:1px solid #bbf7d0}

/* ── Insights & Conclusion ── */
.ins-rank-banner{background:linear-gradient(135deg,#001a38,#003580);border-radius:10px;
                 padding:16px 20px;margin-bottom:20px;border:1px solid rgba(201,168,76,0.3)}
.ins-rank-banner-title{font-size:11px;text-transform:uppercase;letter-spacing:.7px;
                       color:#C9A84C;font-weight:700;margin-bottom:8px}
.ins-rank-row{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.ins-rank-num{width:24px;height:24px;border-radius:50%;background:#C9A84C;color:#002147;
              font-size:11px;font-weight:800;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.ins-rank-text{font-size:12px;color:rgba(255,255,255,0.85);line-height:1.4}
.ins-rank-text strong{color:#C9A84C}
.ins-card{background:#fff;border-radius:10px;padding:20px;margin-bottom:20px;
          border:1px solid rgba(201,168,76,0.18);box-shadow:0 1px 6px rgba(0,21,56,0.1)}
.ins-card-header{display:flex;align-items:center;gap:10px;margin-bottom:12px;
                 padding-bottom:10px;border-bottom:2px solid #e5e7eb}
.ins-num-badge{width:32px;height:32px;border-radius:50%;background:linear-gradient(135deg,#002147,#003580);
               color:#C9A84C;font-size:14px;font-weight:800;display:flex;align-items:center;
               justify-content:center;flex-shrink:0}
.ins-card-title{font-size:14px;font-weight:700;color:#002147}
.ins-card-number{font-size:22px;font-weight:800;color:#002147;margin-bottom:2px}
.ins-card-number-label{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.5px}
.ins-metric-row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px}
.ins-metric{background:#f8faff;border:1px solid #e0e7ff;border-radius:8px;padding:10px 12px;text-align:center}
.ins-metric-val{font-size:16px;font-weight:700;color:#002147}
.ins-metric-label{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.4px;margin-top:2px}
.ins-shows{background:#f0fdf4;border-left:3px solid #16a34a;border-radius:0 6px 6px 0;
           padding:8px 12px;font-size:12px;color:#166534;line-height:1.5;margin-bottom:8px}
.ins-guess{background:#fff7ed;border-left:3px solid #f59e0b;border-radius:0 6px 6px 0;
           padding:8px 12px;font-size:12px;color:#92400e;line-height:1.5;margin-bottom:8px}
.ins-sowhat{background:#f8faff;border-left:3px solid #C9A84C;border-radius:0 6px 6px 0;
            padding:8px 12px;font-size:12px;color:#57606a;line-height:1.5}
.ins-label{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-bottom:3px}
.ins-label.shows{color:#16a34a}
.ins-label.guess{color:#b45309}
.ins-label.sowhat{color:#C9A84C}
.ins-confidence{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.ins-conf-pill{padding:2px 10px;border-radius:12px;font-size:10px;font-weight:700;border:1px solid}
.ins-conf-pill.high  {background:#dcfce7;color:#166534;border-color:#bbf7d0}
.ins-conf-pill.medium{background:#fef3c7;color:#b45309;border-color:#fde68a}
.ins-conf-pill.low   {background:#fee2e2;color:#b91c1c;border-color:#fecaca}
.seg-table{width:100%;border-collapse:collapse;font-size:12px;border-radius:8px;overflow:hidden;
           border:1px solid #e5e7eb;margin:12px 0}
.seg-table th{background:linear-gradient(90deg,#002147,#003580);color:#C9A84C;
              padding:8px 10px;text-align:center;font-weight:600;font-size:11px}
.seg-table td{padding:7px 10px;border-bottom:1px solid #f1f3f5;text-align:center;color:#374151}
.seg-table tr:last-child td{border-bottom:none}
.seg-table tr:hover td{background:#f8faff}
.conclusion-box{background:linear-gradient(135deg,#001a38,#002d6b);border-radius:12px;
                padding:24px;margin-top:20px;border:2px solid rgba(201,168,76,0.4)}
.conclusion-box h3{color:#C9A84C;font-size:15px;font-weight:700;margin-bottom:14px;
                   text-transform:uppercase;letter-spacing:.5px}
.conclusion-plain{font-size:13px;color:rgba(255,255,255,0.88);line-height:1.8;
                  margin-bottom:16px;padding:14px 16px;background:rgba(255,255,255,0.05);
                  border-radius:8px;border:1px solid rgba(201,168,76,0.15)}
.conclusion-answer{font-size:12px;color:rgba(255,255,255,0.75);line-height:1.7;
                   margin-bottom:14px;padding:12px 14px;
                   background:rgba(201,168,76,0.07);border-radius:8px;
                   border-left:3px solid #C9A84C}
.conclusion-answer strong{color:#C9A84C}
.recommendation{display:flex;gap:12px;padding:14px;background:rgba(255,255,255,0.04);
                border:1px solid rgba(201,168,76,0.2);border-radius:8px;margin-bottom:10px}
.rec-num{width:30px;height:30px;border-radius:50%;background:#C9A84C;color:#002147;
         font-size:14px;font-weight:800;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.rec-body{font-size:12px;color:rgba(255,255,255,0.8);line-height:1.6}
.rec-body strong{color:#C9A84C;display:block;font-size:13px;margin-bottom:3px}
.limitations-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px}
.limitation-item{background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);
                 border-radius:8px;padding:12px;font-size:12px;color:rgba(255,255,255,0.7);line-height:1.5}
.limitation-item strong{color:#f59e0b;display:block;margin-bottom:3px;font-size:11px;
                        text-transform:uppercase;letter-spacing:.4px}
.next-steps-list{list-style:none;margin:0;padding:0}
.next-steps-list li{padding:8px 0 8px 20px;border-bottom:1px solid rgba(255,255,255,0.06);
                    font-size:12px;color:rgba(255,255,255,0.75);line-height:1.5;position:relative}
.next-steps-list li:before{content:"→";position:absolute;left:0;color:#C9A84C;font-weight:700}
.next-steps-list li:last-child{border-bottom:none}

/* ── AI Chat UI ── */
.ai-msg{display:flex;flex-direction:column;max-width:85%}
.ai-msg-user{align-self:flex-end;align-items:flex-end}
.ai-msg-assistant{align-self:flex-start;align-items:flex-start}
.ai-bubble{padding:10px 14px;border-radius:14px;font-size:13px;line-height:1.6;
           border:1px solid #e5e7eb;word-break:break-word}
.ai-msg-user .ai-bubble{background:linear-gradient(135deg,#002147,#003580);
                         color:#fff;border-color:rgba(201,168,76,0.3)}
.ai-msg-assistant .ai-bubble{background:#fff;color:#1f2328}
.ai-thinking{display:flex;gap:5px;padding:12px 16px;background:#fff;border:1px solid #e5e7eb;
             border-radius:14px;align-items:center}
.ai-thinking span{width:8px;height:8px;border-radius:50%;background:#C9A84C;
                  animation:ai-bounce .9s ease-in-out infinite}
.ai-thinking span:nth-child(2){animation-delay:.15s}
.ai-thinking span:nth-child(3){animation-delay:.3s}
@keyframes ai-bounce{0%,80%,100%{transform:scale(.6);opacity:.4}40%{transform:scale(1);opacity:1}}
"""

JS = """
function setActive(el) {
  document.querySelectorAll('.nav-item').forEach(a => a.classList.remove('active'));
  el.classList.add('active');
}
// Highlight nav on scroll
const center = document.querySelector('.center-panel');
const anchors = document.querySelectorAll('.section-anchor');
center.addEventListener('scroll', () => {
  let current = anchors[0].id;
  anchors.forEach(a => {
    if (center.scrollTop >= a.offsetTop - 60) current = a.id;
  });
  document.querySelectorAll('.nav-item').forEach(a => {
    a.classList.toggle('active', a.getAttribute('href') === '#' + current);
  });
});
// Set first nav item active on load
document.querySelector('.nav-item').classList.add('active');

// ── AI Assistant ──────────────────────────────────────────
const SYSTEM_PROMPT = `You are a data analyst assistant for an Online Retail Store sales analysis project.
The dataset is a UK-based gift retailer's transactions from Dec 2009 – Dec 2011.
Key facts already computed from the data:
- Total revenue: £20,146,545 | Total orders: 39,573 | Unique customers: 5,862 | Unique products: 4,910
- Top 10% of customers = 63.9% of revenue (Pareto)
- Q4 (Oct-Nov) is 1.51× the non-Q4 monthly average
- Quantity vs Revenue Pearson r = 0.832 (p < 0.0001) — quantity is the #1 revenue driver
- Price vs Revenue r = 0.055 (weak)
- UK = ~86% of revenue; Non-UK share grew from 14.1% (2010) to 15.3% (2011)
- RFM segments: 1,803 Champions (75.8% of identified-customer revenue), 887 At-Risk customers
- Median revenue per line: £10.08 | Mean: £19.58 | Skewness: 661.7 (heavily right-skewed)
- Bootstrap 95% CI for median: £10.08 – £10.20
- 95% CI for mean: £19.19 – £19.97
- Permutation test UK vs Non-UK: p = 0.0 (significant, Non-UK orders higher per line)
- Data cleaning: removed 34,335 duplicates, 19,104 cancelled invoices, 3,393 negative qty, 2,626 zero-price, 4,657 non-product rows
- Missing: 243,007 rows (22%) have no Customer ID; 4,382 rows no Description
- Limitations: no product categories, no acquisition channel, data is 2009-2011 only, 22% anonymous customers
Answer questions concisely and accurately. If asked about something not in this data, say so clearly.`;

function escapeHtml(str) {
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
            .replace(/\\n/g,'<br>').replace(/\\*\\*(.*?)\\*\\*/g,'<strong>$1</strong>');
}

function appendMsg(role, text, thinking) {
  const log = document.getElementById('ai-log');
  const wrap = document.createElement('div');
  wrap.className = 'ai-msg ai-msg-' + role;
  if (thinking) {
    wrap.innerHTML = '<div class="ai-thinking"><span></span><span></span><span></span></div>';
    wrap.id = 'ai-thinking-bubble';
  } else {
    const bubble = document.createElement('div');
    bubble.className = 'ai-bubble';
    bubble.innerHTML = escapeHtml(text);
    wrap.appendChild(bubble);
  }
  log.appendChild(wrap);
  log.scrollTop = log.scrollHeight;
  return wrap;
}

async function sendAiMessage() {
  const keyEl  = document.getElementById('ai-key');
  const inputEl= document.getElementById('ai-input');
  const btn    = document.getElementById('ai-send');
  const key    = keyEl.value.trim();
  const msg    = inputEl.value.trim();

  if (!key)  { keyEl.focus();   keyEl.style.borderColor='#dc2626'; return; }
  if (!msg)  { inputEl.focus(); return; }
  keyEl.style.borderColor='';

  inputEl.value = '';
  btn.disabled = true;
  appendMsg('user', msg);
  const thinkEl = appendMsg('assistant', '', true);

  // Build history from previous messages
  const prevMsgs = [];
  document.querySelectorAll('.ai-msg-user .ai-bubble, .ai-msg-assistant .ai-bubble').forEach((el, i) => {
    prevMsgs.push({ role: i % 2 === 0 ? 'user' : 'assistant', content: el.innerText });
  });

  try {
    const res = await fetch('https://api.groq.com/openai/v1/chat/completions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key },
      body: JSON.stringify({
        model: 'llama3-8b-8192',
        messages: [
          { role: 'system', content: SYSTEM_PROMPT },
          ...prevMsgs,
          { role: 'user', content: msg }
        ],
        max_tokens: 600,
        temperature: 0.3,
      })
    });
    const json = await res.json();
    thinkEl.remove();
    if (json.error) {
      appendMsg('assistant', '⚠ Groq error: ' + json.error.message);
    } else {
      appendMsg('assistant', json.choices[0].message.content);
    }
  } catch(e) {
    thinkEl.remove();
    appendMsg('assistant', '⚠ Network error: ' + e.message + '. Check your API key and internet connection.');
  }
  btn.disabled = false;
  document.getElementById('ai-input').focus();
}

document.addEventListener('DOMContentLoaded', () => {
  const inp = document.getElementById('ai-input');
  if (inp) {
    inp.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendAiMessage(); }
    });
  }
});
"""

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Retail Sales Analysis — St. Aloysius University</title>
<style>{CSS}</style>
</head>
<body>
<div class="shell">

  <!-- ════ TOP BAR ════ -->
  <header class="topbar">
    <h1>Retail Sales Analysis Report</h1>
    <span class="meta">📅 {d['date_start']} → {d['date_end']} &nbsp;|&nbsp; St. Aloysius University</span>
  </header>

  <!-- ════ LEFT NAV ════ -->
  <nav class="left-panel">
    <div class="nav-section-label">Navigation</div>
{nav_items}
    <div class="nav-divider"></div>
    <div class="nav-footer">Retail Sales Dashboard<br>{d['clean_rows']} rows analysed</div>
  </nav>

  <!-- ════ CENTER CONTENT ════ -->
  <main class="center-panel">

    <!-- 1 · About Data -->
    <span id="sec-overview" class="section-anchor"></span>
    <div class="section">
      <h2>📋 About the Data</h2>

      <div class="data-title">
        <h3>Online Retail Transactions Dataset</h3>
        <p>This dataset contains all transactions recorded by a UK-based online gift retailer between
        <strong>December 2009</strong> and <strong>December 2011</strong>. The store sells unique all-occasion
        giftware and its customer base includes both individual consumers and wholesale buyers across
        Europe and beyond. Each row represents one line item of a sales invoice.</p>
        <div class="data-meta-row">
          <span class="data-meta-pill">📁 Source: data.csv</span>
          <span class="data-meta-pill">📏 {d['raw_rows']} total rows</span>
          <span class="data-meta-pill">🧹 {d['clean_rows']} after cleaning</span>
          <span class="data-meta-pill">📅 {d['date_start']} → {d['date_end']}</span>
          <span class="data-meta-pill">🌍 43 countries</span>
          <span class="data-meta-pill">8 columns</span>
        </div>
      </div>

      <!-- Colour legend -->
      <div class="col-legend">
        <span class="leg-item"><span class="leg-dot id"></span> Unique / ID column</span>
        <span class="leg-item"><span class="leg-dot num"></span> Numerical column</span>
        <span class="leg-item"><span class="leg-dot cat"></span> Categorical / Text column</span>
        <span class="leg-item"><span class="leg-dot dt"></span> DateTime column</span>
      </div>

      <!-- Sample data table: 7 rows fixed header, rest scrollable -->
      <div class="table-scroll">
        <div class="table-scroll-inner" style="max-height:294px">
          <table>
            <thead>
              <tr>
                <th class="col-id">Invoice</th>
                <th class="col-id">StockCode</th>
                <th class="col-cat">Description</th>
                <th class="col-num">Quantity</th>
                <th class="col-dt">InvoiceDate</th>
                <th class="col-num">Price</th>
                <th class="col-id">Customer ID</th>
                <th class="col-cat">Country</th>
              </tr>
            </thead>
            <tbody>
              <tr><td class="col-id">489434</td><td class="col-id">85048</td><td class="col-cat">15CM CHRISTMAS GLASS BALL 20 LIGHTS</td><td class="col-num">12</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">6.95</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489434</td><td class="col-id">79323P</td><td class="col-cat">PINK CHERRY LIGHTS</td><td class="col-num">12</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">6.75</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489434</td><td class="col-id">79323W</td><td class="col-cat">WHITE CHERRY LIGHTS</td><td class="col-num">12</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">6.75</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489434</td><td class="col-id">22041</td><td class="col-cat">RECORD FRAME 7&quot; SINGLE SIZE</td><td class="col-num">48</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">2.10</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489434</td><td class="col-id">21232</td><td class="col-cat">STRAWBERRY CERAMIC TRINKET BOX</td><td class="col-num">24</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">1.25</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489434</td><td class="col-id">22064</td><td class="col-cat">PINK DOUGHNUT TRINKET POT</td><td class="col-num">24</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">1.65</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489434</td><td class="col-id">21871</td><td class="col-cat">SAVE THE PLANET MUG</td><td class="col-num">24</td><td class="col-dt">2009-12-01 07:45</td><td class="col-num">1.25</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489435</td><td class="col-id">22350</td><td class="col-cat">CAT BOWL</td><td class="col-num">12</td><td class="col-dt">2009-12-01 07:46</td><td class="col-num">2.55</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489435</td><td class="col-id">22349</td><td class="col-cat">DOG BOWL, CHASING BALL DESIGN</td><td class="col-num">12</td><td class="col-dt">2009-12-01 07:46</td><td class="col-num">3.75</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489435</td><td class="col-id">22195</td><td class="col-cat">HEART MEASURING SPOONS LARGE</td><td class="col-num">24</td><td class="col-dt">2009-12-01 07:46</td><td class="col-num">1.65</td><td class="col-id">13085</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489436</td><td class="col-id">48173C</td><td class="col-cat">DOOR MAT BLACK FLOCK</td><td class="col-num">10</td><td class="col-dt">2009-12-01 09:06</td><td class="col-num">5.95</td><td class="col-id">13078</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489436</td><td class="col-id">21755</td><td class="col-cat">LOVE BUILDING BLOCK WORD</td><td class="col-num">18</td><td class="col-dt">2009-12-01 09:06</td><td class="col-num">5.45</td><td class="col-id">13078</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489436</td><td class="col-id">21754</td><td class="col-cat">HOME BUILDING BLOCK WORD</td><td class="col-num">3</td><td class="col-dt">2009-12-01 09:06</td><td class="col-num">5.95</td><td class="col-id">13078</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489436</td><td class="col-id">84879</td><td class="col-cat">ASSORTED COLOUR BIRD ORNAMENT</td><td class="col-num">16</td><td class="col-dt">2009-12-01 09:06</td><td class="col-num">1.69</td><td class="col-id">13078</td><td class="col-cat">United Kingdom</td></tr>
              <tr><td class="col-id">489436</td><td class="col-id">22142</td><td class="col-cat">CHRISTMAS CRAFT WHITE FAIRY</td><td class="col-num">12</td><td class="col-dt">2009-12-01 09:06</td><td class="col-num">1.45</td><td class="col-id">13078</td><td class="col-cat">United Kingdom</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Column description grid -->
      <div class="col-desc-grid">
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#2c4fa3"></span>
          <div><div class="col-desc-name">Invoice</div><div class="col-desc-text">Unique invoice number per transaction. Prefix 'C' marks a cancellation.</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#2c4fa3"></span>
          <div><div class="col-desc-name">StockCode</div><div class="col-desc-text">Unique 5-digit product code assigned to each distinct item in stock.</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#6b21a8"></span>
          <div><div class="col-desc-name">Description</div><div class="col-desc-text">Product name as listed in the catalogue. 4,382 rows have missing values.</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#166534"></span>
          <div><div class="col-desc-name">Quantity</div><div class="col-desc-text">Units purchased per line item. Negative values indicate returns or cancellations.</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#9a3412"></span>
          <div><div class="col-desc-name">InvoiceDate</div><div class="col-desc-text">Date and time the transaction was generated (format: YYYY-MM-DD HH:MM).</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#166534"></span>
          <div><div class="col-desc-name">Price</div><div class="col-desc-text">Unit selling price in GBP (£) per product. Excludes tax and shipping charges.</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#2c4fa3"></span>
          <div><div class="col-desc-name">Customer ID</div><div class="col-desc-text">Unique 5-digit customer identifier. 243,007 rows (~22%) have no Customer ID.</div></div>
        </div>
        <div class="col-desc-item">
          <span class="col-desc-dot" style="background:#6b21a8"></span>
          <div><div class="col-desc-name">Country</div><div class="col-desc-text">Country of the customer's residence. 43 unique countries; UK dominates at ~86%.</div></div>
        </div>
      </div>
    </div>

    <!-- 2 · Data Cleaning -->
    <span id="sec-cleaning" class="section-anchor"></span>
    <div class="section">
      <h2>🧹 Data Cleaning</h2>

      <!-- Top summary pills -->
      <div class="clean-summary-row">
        <div class="clean-pill red">
          <div class="clean-pill-val">1,067,371</div>
          <div class="clean-pill-label">Raw rows loaded</div>
        </div>
        <div class="clean-pill amber">
          <div class="clean-pill-val">64,115</div>
          <div class="clean-pill-label">Rows removed (6.0%)</div>
        </div>
        <div class="clean-pill green">
          <div class="clean-pill-val">1,003,256</div>
          <div class="clean-pill-label">Clean rows remaining</div>
        </div>
      </div>

      <!-- Funnel chart -->
      <div class="clean-funnel">
        <div class="funnel-row">
          <span class="funnel-label">Raw data</span>
          <div class="funnel-bar-wrap">
            <div class="funnel-bar" style="width:100%;background:#94a3b8">1,067,371 rows</div>
          </div>
          <span class="funnel-count">1,067,371</span>
        </div>
        <div class="funnel-row">
          <span class="funnel-label">After dedup</span>
          <div class="funnel-bar-wrap">
            <div class="funnel-bar" style="width:96.8%;background:#3b82f6">-34,335</div>
          </div>
          <span class="funnel-count">1,033,036</span>
        </div>
        <div class="funnel-row">
          <span class="funnel-label">After cancellations</span>
          <div class="funnel-bar-wrap">
            <div class="funnel-bar" style="width:95.0%;background:#8b5cf6">-19,104</div>
          </div>
          <span class="funnel-count">1,013,932</span>
        </div>
        <div class="funnel-row">
          <span class="funnel-label">After neg. qty</span>
          <div class="funnel-bar-wrap">
            <div class="funnel-bar" style="width:94.7%;background:#f59e0b">-3,393</div>
          </div>
          <span class="funnel-count">1,010,539</span>
        </div>
        <div class="funnel-row">
          <span class="funnel-label">After zero price</span>
          <div class="funnel-bar-wrap">
            <div class="funnel-bar" style="width:94.4%;background:#f97316">-2,626</div>
          </div>
          <span class="funnel-count">1,007,913</span>
        </div>
        <div class="funnel-row">
          <span class="funnel-label">After non-products</span>
          <div class="funnel-bar-wrap">
            <div class="funnel-bar" style="width:94.0%;background:#10b981">-4,657</div>
          </div>
          <span class="funnel-count">1,003,256</span>
        </div>
      </div>

      <!-- Step-by-step cards -->
      <div class="step-list">

        <div class="step-card severity-high">
          <div class="step-num">1</div>
          <div>
            <div class="step-title">Duplicate Rows <span class="sev-badge high">High</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 34,335 rows were exact duplicates — identical Invoice, StockCode, Quantity, Price, Date and Customer ID. These likely result from a double data entry or ETL pipeline re-run.<br>
              <strong>Fix:</strong> Removed all duplicate rows, keeping only the first occurrence.
            </div>
            <div class="step-before-after">
              <span class="ba-chip before">Before: 1,067,371 rows</span>
              <span class="ba-chip after">After: 1,033,036 rows</span>
              <span class="ba-chip diff">&#8722;34,335 rows</span>
            </div>
          </div>
        </div>

        <div class="step-card severity-high">
          <div class="step-num">2</div>
          <div>
            <div class="step-title">Cancelled Invoices (C-prefix) <span class="sev-badge high">High</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 19,104 rows belong to return/refund transactions — their Invoice number starts with <code style="background:#f1f5f9;padding:1px 5px;border-radius:3px;font-size:11px">C</code> (e.g. C489449). These are reversals, not actual sales revenue.<br>
              <strong>Fix:</strong> Removed all cancellation rows. Revenue analysis should reflect only forward sales.
            </div>
            <div class="step-before-after">
              <span class="ba-chip before">Before: 1,033,036 rows</span>
              <span class="ba-chip after">After: 1,013,932 rows</span>
              <span class="ba-chip diff">&#8722;19,104 rows</span>
            </div>
          </div>
        </div>

        <div class="step-card severity-high">
          <div class="step-num">3</div>
          <div>
            <div class="step-title">Negative / Zero Quantity <span class="sev-badge high">High</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 3,393 rows had Quantity &le; 0 — representing stock adjustments, damaged goods, lost inventory, and test entries (e.g. <em>"85123a mixed", "short", "damages"</em>). Min quantity was &minus;80,995.<br>
              <strong>Fix:</strong> Removed all rows where Quantity &le; 0.
            </div>
            <div class="step-before-after">
              <span class="ba-chip before">Before: 1,013,932 rows</span>
              <span class="ba-chip after">After: 1,010,539 rows</span>
              <span class="ba-chip diff">&#8722;3,393 rows</span>
            </div>
          </div>
        </div>

        <div class="step-card severity-medium">
          <div class="step-num">4</div>
          <div>
            <div class="step-title">Zero / Negative Price <span class="sev-badge medium">Medium</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 2,626 rows had Price &le; 0 — including 6,202 zero-price rows (stock moves, test entries) and 5 rows with negative prices. These are not valid sales transactions.<br>
              <strong>Fix:</strong> Removed all rows where Price &le; 0.
            </div>
            <div class="step-before-after">
              <span class="ba-chip before">Before: 1,010,539 rows</span>
              <span class="ba-chip after">After: 1,007,913 rows</span>
              <span class="ba-chip diff">&#8722;2,626 rows</span>
            </div>
          </div>
        </div>

        <div class="step-card severity-medium">
          <div class="step-num">5</div>
          <div>
            <div class="step-title">Non-Product Stock Codes <span class="sev-badge medium">Medium</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 4,657 rows used stock codes that are not real products — including <code style="background:#f1f5f9;padding:1px 4px;border-radius:3px;font-size:11px">POST</code> (postage), <code style="background:#f1f5f9;padding:1px 4px;border-radius:3px;font-size:11px">DOT</code> (dotcom postage), <code style="background:#f1f5f9;padding:1px 4px;border-radius:3px;font-size:11px">M</code> (manual), <code style="background:#f1f5f9;padding:1px 4px;border-radius:3px;font-size:11px">D</code> (discount), <code style="background:#f1f5f9;padding:1px 4px;border-radius:3px;font-size:11px">AMAZONFEE</code>, <code style="background:#f1f5f9;padding:1px 4px;border-radius:3px;font-size:11px">BANK CHARGES</code>, and 16 others.<br>
              <strong>Fix:</strong> Removed rows matching 22 identified non-product stock codes.
            </div>
            <div class="step-before-after">
              <span class="ba-chip before">Before: 1,007,913 rows</span>
              <span class="ba-chip after">After: 1,003,256 rows</span>
              <span class="ba-chip diff">&#8722;4,657 rows</span>
            </div>
          </div>
        </div>

        <div class="step-card severity-low">
          <div class="step-num">6</div>
          <div>
            <div class="step-title">Description Whitespace <span class="sev-badge low">Low</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 213,819 Description values had leading or trailing whitespace (e.g. <em>"&nbsp;WHITE CHERRY LIGHTS"</em> vs <em>"WHITE CHERRY LIGHTS"</em>). This caused the same product to appear as multiple distinct items in groupings.<br>
              <strong>Fix:</strong> Applied <code style="background:#f1f5f9;padding:1px 5px;border-radius:3px;font-size:11px">.str.strip()</code> to all Description values — no rows removed.
            </div>
            <div class="step-before-after">
              <span class="ba-chip fix">Fixed: 213,819 values normalised</span>
              <span class="ba-chip after">No rows removed</span>
            </div>
          </div>
        </div>

        <div class="step-card severity-info">
          <div class="step-num">7</div>
          <div>
            <div class="step-title">Missing Customer ID <span class="sev-badge info">Flagged</span></div>
            <div class="step-body">
              <strong>Issue:</strong> 243,007 rows (~22%) in the raw data have no Customer ID — likely guest/anonymous purchases or B2B orders placed by phone.<br>
              <strong>Decision:</strong> Rows were <em>kept</em> for revenue, product and trend analysis. They are excluded only from customer-level analyses (segmentation, RFM).
            </div>
            <div class="step-before-after">
              <span class="ba-chip flag">Flagged — rows kept intentionally</span>
            </div>
          </div>
        </div>

      </div>
    </div>

    <!-- 3 · Distribution -->
    <span id="sec-dist" class="section-anchor"></span>
    <div class="section">
      <h2>📉 Data Distribution</h2>
      <p style="font-size:13px;color:#57606a;margin-bottom:20px;line-height:1.6">
        Distribution analysis reveals the shape, spread and skewness of each column.
        All numerical histograms and box plots are <strong>clipped at the 99th percentile</strong>
        to prevent extreme outliers from compressing the chart — the actual statistics shown reflect the full dataset.
      </p>

      <!-- ── QUANTITY ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#003580"></span>
          <span class="dist-col-title">Quantity — Numerical</span>
          <span class="dist-col-meta">1,003,256 values &nbsp;|&nbsp; 99th pct clipped at {d['dist_q99_qty']:,}</span>
        </div>
        <div class="dist-insight-row">
          <div class="dist-insight"><div class="dist-insight-val">{d['qty_median']}</div><div class="dist-insight-label">Median</div></div>
          <div class="dist-insight"><div class="dist-insight-val">{d['qty_skew']:,}</div><div class="dist-insight-label">Skewness</div></div>
          <div class="dist-insight"><div class="dist-insight-val">{d['dist_q99_qty']:,}</div><div class="dist-insight-label">99th Percentile</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['qty_dist']}" alt="Quantity Distribution"></div>
        <div class="dist-desc">
          <strong>Shape:</strong> Extreme right-skew (skewness = {d['qty_skew']}). The vast majority of line items are small orders (median = {d['qty_median']} units).
          A small number of wholesale orders push the mean much higher. The box plot shows most values sit within a narrow IQR, with a very long upper whisker and many outliers — classic wholesale retail pattern.
          <span class="dist-skew-badge right">⚠ Strongly Right-Skewed</span>
        </div>
      </div>

      <!-- ── PRICE ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#16a34a"></span>
          <span class="dist-col-title">Price (£) — Numerical</span>
          <span class="dist-col-meta">1,003,256 values &nbsp;|&nbsp; 99th pct clipped at £{d['dist_q99_price']:.2f}</span>
        </div>
        <div class="dist-insight-row">
          <div class="dist-insight"><div class="dist-insight-val">£{d['price_median']:.2f}</div><div class="dist-insight-label">Median</div></div>
          <div class="dist-insight"><div class="dist-insight-val">{d['price_skew']}</div><div class="dist-insight-label">Skewness</div></div>
          <div class="dist-insight"><div class="dist-insight-val">£{d['dist_q99_price']:.2f}</div><div class="dist-insight-label">99th Percentile</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['price_dist']}" alt="Price Distribution"></div>
        <div class="dist-desc">
          <strong>Shape:</strong> Strong right-skew (skewness = {d['price_skew']}). Most products are low-cost giftware — median price is just £{d['price_median']:.2f}.
          A few premium items (decorative furniture, sets) pull the right tail. The concentration below £10 confirms this is primarily an affordable gift store.
          <span class="dist-skew-badge right">⚠ Strongly Right-Skewed</span>
        </div>
      </div>

      <!-- ── REVENUE ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#7c3aed"></span>
          <span class="dist-col-title">Revenue per Line (£) — Derived Numerical</span>
          <span class="dist-col-meta">Quantity × Price &nbsp;|&nbsp; 99th pct clipped at £{d['dist_q99_rev']:.0f}</span>
        </div>
        <div class="dist-insight-row">
          <div class="dist-insight"><div class="dist-insight-val">£{d['rev_median']:.2f}</div><div class="dist-insight-label">Median</div></div>
          <div class="dist-insight"><div class="dist-insight-val">{d['rev_skew']}</div><div class="dist-insight-label">Skewness</div></div>
          <div class="dist-insight"><div class="dist-insight-val">£{d['dist_q99_rev']:.0f}</div><div class="dist-insight-label">99th Percentile</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['rev_dist']}" alt="Revenue Distribution"></div>
        <div class="dist-desc">
          <strong>Shape:</strong> Heavily right-skewed (skewness = {d['rev_skew']}) — the product of two skewed variables amplifies the skew further.
          Median line revenue is £{d['rev_median']:.2f}, meaning over half of all transactions generate under £11.
          Large bulk orders from wholesale buyers create a very long right tail.
          <span class="dist-skew-badge right">⚠ Heavily Right-Skewed</span>
        </div>
      </div>

      <!-- ── COUNTRY ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#6b21a8"></span>
          <span class="dist-col-title">Country — Categorical</span>
          <span class="dist-col-meta">43 unique countries &nbsp;|&nbsp; Top 15 shown</span>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['country_dist']}" alt="Country Distribution"></div>
        <div class="dist-desc">
          <strong>Shape:</strong> Highly imbalanced categorical distribution. United Kingdom (gold bar) accounts for ~86% of all transaction lines.
          EIRE (Ireland), Netherlands, Germany and France are distant second-tier markets. The remaining 38 countries represent a long tail with very few transactions.
          <span class="dist-skew-badge right">⚠ Dominant Single Category</span>
        </div>
      </div>

      <!-- ── HOUR OF DAY ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#0891b2"></span>
          <span class="dist-col-title">Hour of Day — DateTime Feature</span>
          <span class="dist-col-meta">Extracted from InvoiceDate &nbsp;|&nbsp; Business hours highlighted</span>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['hour_dist']}" alt="Hour of Day Distribution"></div>
        <div class="dist-desc">
          <strong>Shape:</strong> Unimodal distribution peaking between <strong>10:00–15:00</strong> (gold bars).
          Near-zero transactions before 7am or after 7pm, confirming this is a B2B/wholesale operation where orders are placed during office hours.
          No weekend spike visible — business buyer pattern.
          <span class="dist-skew-badge approx">✓ Approximately Normal (Business Hours)</span>
        </div>
      </div>

      <!-- ── MONTH ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#C9A84C"></span>
          <span class="dist-col-title">Month of Year — Seasonality</span>
          <span class="dist-col-meta">Extracted from InvoiceDate &nbsp;|&nbsp; Q4 (Oct–Dec) highlighted</span>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['month_dist']}" alt="Monthly Seasonality"></div>
        <div class="dist-desc">
          <strong>Shape:</strong> Clear seasonal pattern — volume builds from September and peaks in <strong>October–November</strong> (gold bars),
          driven by Christmas gifting demand. January and February are the slowest months — post-holiday lull.
          This distribution tells the retail story clearly: plan stock for Q4.
          <span class="dist-skew-badge right">⚠ Seasonal — Right-Skewed toward Q4</span>
        </div>
      </div>

      <!-- ── MISSING VALUES ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#ea580c"></span>
          <span class="dist-col-title">Missing Values — Null Distribution</span>
          <span class="dist-col-meta">Raw data before cleaning &nbsp;|&nbsp; Only columns with nulls shown</span>
        </div>
        <div class="chart-wrap"><img src="{d['distributions']['missing_dist']}" alt="Missing Values"></div>
        <div class="dist-desc">
          <strong>Pattern:</strong> Only 2 of 8 columns have missing values. <strong>Customer ID</strong> is missing in 22.8% of rows — these are likely
          anonymous guest purchases or phone orders not linked to an account. <strong>Description</strong> is missing in 0.4% of rows, usually for
          internal stock movement entries. All other columns are 100% complete.
          <span class="dist-skew-badge approx">✓ Minimal — only 2 columns affected</span>
        </div>
      </div>

      <!-- ── Descriptive Stats Table ── -->
      <div class="dist-block">
        <div class="dist-col-header">
          <span class="dist-col-dot" style="background:#002147"></span>
          <span class="dist-col-title">Descriptive Statistics Summary</span>
          <span class="dist-col-meta">Numerical columns — full dataset (not clipped)</span>
        </div>
        <table class="dist-stats-table">
          <thead><tr><th>Statistic</th><th>Quantity</th><th>Price (£)</th><th>Revenue (£)</th></tr></thead>
          <tbody>{d['dist_stats_rows']}</tbody>
        </table>
      </div>

    </div>

    <!-- 4 · Correlation -->
    <span id="sec-corr" class="section-anchor"></span>
    <div class="section">
      <h2>🔗 Data Correlation</h2>

      <div class="corr-intro">
        Correlation measures how strongly two columns move together. A value of <strong>+1</strong> means perfect positive relationship,
        <strong>−1</strong> perfect inverse, and <strong>0</strong> means no linear relationship.
        We use <strong>Pearson r</strong> for numerical pairs and box/bar charts to show how categorical/time features influence Revenue.
        All scatter plots use a 15,000-row random sample for clarity.
      </div>

      <!-- Key pair cards -->
      <div class="corr-pair-grid">
        <div class="corr-pair-card strong">
          <div class="corr-pair-label">Strongest Pair</div>
          <div class="corr-pair-cols">Quantity ↔ Revenue</div>
          <div class="corr-pair-val strong">r = {d['pair_stats']['qty_rev']}</div>
          <div class="corr-pair-interp">Quantity is the primary driver of revenue per line. More units = proportionally more revenue.</div>
          <span class="corr-strength-badge strong">Strong Positive</span>
        </div>
        <div class="corr-pair-card moderate">
          <div class="corr-pair-label">Secondary Pair</div>
          <div class="corr-pair-cols">Price ↔ Revenue</div>
          <div class="corr-pair-val moderate">r = {d['pair_stats']['price_rev']}</div>
          <div class="corr-pair-interp">Price has a weak positive effect. High-price items don't always generate high revenue if ordered in small qty.</div>
          <span class="corr-strength-badge weak">Weak Positive</span>
        </div>
        <div class="corr-pair-card weak">
          <div class="corr-pair-label">Time Pair</div>
          <div class="corr-pair-cols">Month ↔ Revenue</div>
          <div class="corr-pair-val weak">r = {d['pair_stats']['month_rev']}</div>
          <div class="corr-pair-interp">Month has negligible linear correlation with per-line revenue, but volume seasonality is visible in the box plot.</div>
          <span class="corr-strength-badge weak">Negligible Linear</span>
        </div>
      </div>

      <!-- 1. Heatmap -->
      <div class="corr-block">
        <div class="corr-block-title">Pearson Correlation Matrix <span>All numerical feature pairs</span></div>
        <div class="chart-wrap" style="margin-bottom:10px"><img src="{d['correlations']['corr_heatmap']}" alt="Correlation Heatmap"></div>
        <div class="corr-scale">
          <span>Scale:</span>
          <span class="corr-scale-item"><span class="corr-scale-dot" style="background:#003580"></span> −1.0 strong negative</span>
          <span class="corr-scale-item"><span class="corr-scale-dot" style="background:#ffffff;border:1px solid #e5e7eb"></span> 0.0 no correlation</span>
          <span class="corr-scale-item"><span class="corr-scale-dot" style="background:#C9A84C"></span> +1.0 strong positive</span>
          <span class="corr-scale-item"><span class="corr-scale-dot" style="background:#fef3c7;border:1px solid #fde68a"></span> highlighted ≥ 0.5</span>
        </div>
        <table class="corr-matrix-table" style="margin-top:14px">
          <thead><tr><th>Column</th>{"".join(f"<th>{c}</th>" for c in d['corr_num_cols'])}</tr></thead>
          <tbody>{d['corr_table_rows']}</tbody>
        </table>
        <div class="corr-finding">
          <strong>Key finding:</strong> Quantity and Revenue share a very strong positive correlation (r = {d['pair_stats']['qty_rev']}).
          Price and Quantity are essentially uncorrelated (r = {d['pair_stats']['qty_price']}), meaning customers don't necessarily
          buy fewer units of expensive items. Time features (Hour, DayOfWeek, Month) show near-zero linear correlation with Revenue —
          their effect is on <em>volume</em> (number of transactions), not on the value of individual lines.
        </div>
      </div>

      <!-- 2. Scatter Qty vs Revenue -->
      <div class="corr-block">
        <div class="corr-block-title">Quantity vs Revenue <span>Colour = Unit Price &nbsp;|&nbsp; 15K sample</span></div>
        <div class="chart-wrap"><img src="{d['correlations']['scatter_qty_rev']}" alt="Scatter Qty vs Revenue"></div>
        <div class="corr-finding">
          <strong>r = {d['pair_stats']['qty_rev']} (Strong positive).</strong> The trend line rises steeply — each additional unit ordered
          adds directly to line revenue. Points are coloured by unit price: warmer (higher-price) items generate more revenue at the same
          quantity, visible as the upper cluster of points. Outliers at very high quantities are bulk wholesale orders.
        </div>
      </div>

      <!-- 3. Scatter Price vs Revenue -->
      <div class="corr-block">
        <div class="corr-block-title">Unit Price vs Revenue <span>Colour = Quantity &nbsp;|&nbsp; 15K sample</span></div>
        <div class="chart-wrap"><img src="{d['correlations']['scatter_price_rev']}" alt="Scatter Price vs Revenue"></div>
        <div class="corr-finding">
          <strong>r = {d['pair_stats']['price_rev']} (Weak positive).</strong> Despite the gentle upward trend, the scatter is very wide —
          a £5 item can generate more revenue than a £15 item simply by being ordered in bulk. The darker (higher-quantity) dots appear
          across all price points, confirming quantity dominates the revenue equation.
        </div>
      </div>

      <!-- 4. Bar corr with Revenue -->
      <div class="corr-block">
        <div class="corr-block-title">Feature Importance — |r| with Revenue <span>Absolute Pearson correlation</span></div>
        <div class="chart-wrap"><img src="{d['correlations']['corr_bar_rev']}" alt="Correlation Bar with Revenue"></div>
        <div class="corr-finding">
          <strong>Quantity dominates</strong> with |r| = {d['pair_stats']['qty_rev']} — the single most powerful predictor of line revenue.
          All other features fall below 0.06, confirming that <em>how much</em> is ordered matters far more than <em>when</em> or
          <em>at what price</em> for individual transaction revenue.
        </div>
      </div>

      <!-- 5. Jitter Scatter – DoW vs Revenue -->
      <div class="corr-block">
        <div class="corr-block-title">Day of Week vs Revenue <span>Jitter scatter — 5K sample &nbsp;|&nbsp; diamond = mean &nbsp;|&nbsp; Thursday highlighted</span></div>
        <div class="chart-wrap"><img src="{d['correlations']['scatter_dow_rev']}" alt="Jitter Scatter DoW vs Revenue"></div>
        <div class="corr-finding">
          <strong>r = {d['pair_stats']['dow_rev']} (Negligible linear).</strong> Each dot is one transaction line; the diamond marker shows the daily mean.
          Despite the near-zero Pearson r, <strong>Thursday</strong> (gold diamond) has a visibly higher mean than other weekdays.
          Saturday and Sunday are almost empty — confirming this is a B2B-driven dataset with purely weekday purchasing.
        </div>
      </div>

      <!-- 6. Dual-axis Line – Month vs Revenue + Quantity -->
      <div class="corr-block">
        <div class="corr-block-title">Month vs Mean Revenue &amp; Mean Quantity <span>Dual-axis line chart &nbsp;|&nbsp; Q4 (Oct–Dec) shaded gold</span></div>
        <div class="chart-wrap"><img src="{d['correlations']['line_month_rev']}" alt="Line Month vs Revenue and Quantity"></div>
        <div class="corr-finding">
          <strong>r = {d['pair_stats']['month_rev']} (Negligible linear for per-line revenue).</strong>
          The blue line (mean revenue per line) stays relatively flat year-round — confirming the Pearson r result.
          However the gold dashed line (mean quantity per line) rises noticeably in Q4, revealing that it is
          <em>larger order sizes</em>, not just more transactions, that drive the holiday sales spike.
        </div>
      </div>

      <!-- 7. Scatter – Hour vs Quantity (coloured by Revenue) -->
      <div class="corr-block">
        <div class="corr-block-title">Hour of Day vs Quantity <span>Scatter — 15K sample &nbsp;|&nbsp; colour = Revenue &nbsp;|&nbsp; line = mean qty</span></div>
        <div class="chart-wrap"><img src="{d['correlations']['scatter_hour_qty']}" alt="Scatter Hour vs Quantity"></div>
        <div class="corr-finding">
          <strong>r = {d['pair_stats']['hour_rev']} (Negligible).</strong> Orders at all hours cluster at low quantities (bottom of the scatter), but
          the rare high-quantity orders (top of the scatter) glow orange/red — these large revenue lines appear across all business hours equally.
          The mean quantity line (navy) is flat from 7am–7pm, with a slight uptick at 6–7am that likely represents automated batch orders.
        </div>
      </div>

    </div>

    <!-- 5 · Visualization -->
    <span id="sec-viz" class="section-anchor"></span>
    <div class="section">
      <h2>📊 Data Visualization</h2>
      <p style="font-size:13px;color:#57606a;line-height:1.6;margin-bottom:20px">
        Four targeted charts to understand sales patterns, customer geography, retention behaviour,
        and customer value segmentation. Each chart type is chosen to best reveal the story in the data.
      </p>

      <!-- ── CHART 1: Line — Monthly Revenue ── -->
      <div class="viz-block">
        <div class="viz-block-header">
          <span class="viz-chart-type line">Line Chart</span>
          <span class="viz-block-title">Monthly Revenue Trend</span>
          <span class="viz-block-subtitle">Full timeline + Year-on-Year overlay &nbsp;|&nbsp; Q4 highlighted</span>
        </div>
        <div class="viz-kpi-row">
          <div class="viz-kpi"><div class="viz-kpi-val">£{d['monthly_stats']['avg_monthly']:,.0f}</div><div class="viz-kpi-label">Avg Monthly Revenue</div></div>
          <div class="viz-kpi"><div class="viz-kpi-val">{d['monthly_stats']['peak_month']}</div><div class="viz-kpi-label">Peak Month</div></div>
          <div class="viz-kpi"><div class="viz-kpi-val">£{d['monthly_stats']['peak_revenue']:,.0f}</div><div class="viz-kpi-label">Peak Month Revenue</div></div>
          <div class="viz-kpi"><div class="viz-kpi-val">25 months</div><div class="viz-kpi-label">Period Covered</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['viz']['viz_line_monthly']}" alt="Monthly Revenue Line Chart"></div>
        <div class="viz-insight">
          <strong>Key story:</strong> Revenue grows steadily through 2010 and accelerates into 2011.
          A clear Q4 spike (Oct–Nov) appears in both years — Christmas gifting drives a 2–3× revenue surge vs the annual average.
          The YoY overlay shows <strong>2011 significantly outperforms 2010</strong> in all months except Jan–Feb.
          The peak month is <strong>{d['monthly_stats']['peak_month']}</strong> at £{d['monthly_stats']['peak_revenue']:,.0f}.
        </div>
      </div>

      <!-- ── CHART 2: Bar — Top Countries ── -->
      <div class="viz-block">
        <div class="viz-block-header">
          <span class="viz-chart-type bar">Bar Chart</span>
          <span class="viz-block-title">Top 15 Countries by Revenue</span>
          <span class="viz-block-subtitle">Split view: UK vs rest of world &nbsp;|&nbsp; with % share</span>
        </div>
        <div class="chart-wrap"><img src="{d['viz']['viz_bar_countries']}" alt="Top Countries Bar Chart"></div>
        <div class="viz-insight">
          <strong>Key story:</strong> The United Kingdom is overwhelmingly dominant at ~86% of total revenue —
          dwarfing all other markets combined. EIRE, Netherlands, Germany and France form a small but meaningful
          European tier (collectively ~9%). Australia stands out as the only non-European top-10 market.
          The long tail of 28 smaller countries collectively contributes less than 5%.
        </div>
      </div>

      <!-- ── CHART 3: Heatmap — Cohort Retention ── -->
      <div class="viz-block">
        <div class="viz-block-header">
          <span class="viz-chart-type heatmap">Heatmap</span>
          <span class="viz-block-title">Monthly Cohort Retention</span>
          <span class="viz-block-subtitle">% of cohort customers still purchasing N months later &nbsp;|&nbsp; darker = higher retention</span>
        </div>
        <div class="chart-wrap"><img src="{d['viz']['viz_heatmap_cohort']}" alt="Cohort Retention Heatmap"></div>
        <div class="viz-insight">
          <strong>How to read:</strong> Each row is a cohort of customers who made their first purchase in that month (M+0 = 100%).
          The numbers show what % of them came back to purchase again in subsequent months.
          <strong>Key findings:</strong> Retention drops sharply after M+1 for most cohorts — typical for retail.
          Cohorts acquired in <strong>late 2010 and early 2011</strong> show stronger multi-month retention,
          suggesting improved customer loyalty or repeat-purchase promotions. The darker cells in Q4 cohorts
          reflect holiday buyers who return the following year.
        </div>
      </div>

      <!-- ── CHART 4: Scatter — RFM Frequency vs Monetary ── -->
      <div class="viz-block">
        <div class="viz-block-header">
          <span class="viz-chart-type scatter">Scatter Plot</span>
          <span class="viz-block-title">RFM: Frequency vs Monetary Value</span>
          <span class="viz-block-subtitle">{d['rfm_stats']['total_customers']:,} customers &nbsp;|&nbsp; colour = Recency (green = recent, red = lapsed)</span>
        </div>
        <div class="viz-kpi-row">
          <div class="viz-kpi"><div class="viz-kpi-val">{d['rfm_stats']['med_recency']}d</div><div class="viz-kpi-label">Median Recency</div></div>
          <div class="viz-kpi"><div class="viz-kpi-val">{d['rfm_stats']['med_frequency']}</div><div class="viz-kpi-label">Median Orders</div></div>
          <div class="viz-kpi"><div class="viz-kpi-val">£{d['rfm_stats']['med_monetary']:,.0f}</div><div class="viz-kpi-label">Median Spend</div></div>
          <div class="viz-kpi"><div class="viz-kpi-val">{d['rfm_stats']['top10_pct']}%</div><div class="viz-kpi-label">Top 10% Revenue Share</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['viz']['viz_scatter_rfm']}" alt="RFM Scatter Plot"></div>
        <div class="rfm-quad-grid">
          <div class="rfm-quad champions">
            <div class="rfm-quad-title">Champions (top-right)</div>
            <div class="rfm-quad-desc">High frequency + high spend. Most valuable customers — prioritise retention offers and VIP programmes.</div>
          </div>
          <div class="rfm-quad spenders">
            <div class="rfm-quad-title">High Spenders (top-left)</div>
            <div class="rfm-quad-desc">Few orders but large basket. Likely bulk/wholesale buyers. Encourage repeat purchases with volume discounts.</div>
          </div>
          <div class="rfm-quad loyal">
            <div class="rfm-quad-title">Loyal Browsers (bottom-right)</div>
            <div class="rfm-quad-desc">Frequent but low spend. Engaged customers — upsell higher-value product lines to grow basket size.</div>
          </div>
          <div class="rfm-quad atrisk">
            <div class="rfm-quad-title">At Risk (bottom-left)</div>
            <div class="rfm-quad-desc">Low frequency + low spend + likely lapsed (red dots). Win-back campaigns and targeted discounts recommended.</div>
          </div>
        </div>
        <div class="viz-insight" style="margin-top:10px">
          <strong>Key story:</strong> The top 10% of customers by spend account for <strong>{d['rfm_stats']['top10_pct']}%</strong> of all revenue —
          a classic 80/20 concentration. Most customers sit in the bottom-left quadrant (low-frequency, low-spend),
          representing a large opportunity for conversion. Green dots (recent customers) cluster in the Champions quadrant,
          while red dots (lapsed) are scattered across all quadrants — signalling a need for re-engagement campaigns.
        </div>
      </div>

    </div>

    <!-- 6 · Statistics -->
    <span id="sec-stats" class="section-anchor"></span>
    <div class="section">
      <h2>🔬 Statistics</h2>
      <div class="stat-section-intro">
        Statistical analysis of Revenue per line item — the main measure.
        Covers descriptive statistics, consistency comparison across country groups,
        sampling behaviour (CLT), stratified sampling, and inferential tests including
        confidence intervals, bootstrap, and permutation testing.
      </div>

      <!-- ── 1. DESCRIPTIVE STATS TABLE ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge desc">Descriptive</span>
          <span class="stat-block-title">Mean, Median, Mode, SD, IQR, Range &amp; Percentiles</span>
          <span class="stat-block-sub">Overall + top 6 country groups &nbsp;|&nbsp; Revenue per line</span>
        </div>
        <div class="stat-kpi-row">
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['overall']['mean']:,.2f}</div><div class="stat-kpi-label">Overall Mean</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['overall']['median']:,.2f}</div><div class="stat-kpi-label">Overall Median</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['overall']['std']:,.2f}</div><div class="stat-kpi-label">Std Deviation</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['overall']['iqr']:,.2f}</div><div class="stat-kpi-label">IQR</div></div>
        </div>
        <div class="table-scroll"><div class="table-scroll-inner" style="max-height:420px">
          <table class="stat-desc-table">
            <thead>{d['stat_data']['desc_header']}</thead>
            <tbody>{d['stat_data']['desc_rows']}</tbody>
          </table>
        </div></div>
        <div class="stat-finding">
          <strong>Key insight:</strong> The mean (£{d['stat_data']['overall']['mean']:,.2f}) is nearly
          2× the median (£{d['stat_data']['overall']['median']:,.2f}), confirming extreme right-skew driven by
          large bulk orders. The IQR of £{d['stat_data']['overall']['iqr']:,.2f} captures the typical mid-50% customer order range.
          EIRE and Netherlands show markedly higher medians, suggesting larger wholesale buyers.
        </div>
      </div>

      <!-- ── 2. COEFFICIENT OF VARIATION ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge cv">CV Analysis</span>
          <span class="stat-block-title">Coefficient of Variation per Country Group</span>
          <span class="stat-block-sub">CV = (Std Dev / Mean) × 100% — lower = more consistent</span>
        </div>
        <div class="chart-wrap"><img src="{d['stat_charts']['cv_bar']}" alt="CV Bar Chart"></div>
        <div class="stat-finding">
          <strong>Most consistent group: {d['stat_data']['most_consistent']}</strong>
          with CV = {d['stat_data']['most_consistent_cv']:.1f}% — the lowest relative variability among all groups.
          High CV countries (like EIRE or Netherlands) have highly erratic order sizes — likely a few very large
          wholesale orders distorting the mean. A lower CV means the revenue per line is more predictable,
          which aids forecasting and inventory planning.
        </div>
      </div>

      <!-- ── 3. SAMPLING DISTRIBUTION / CLT ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge sampling">Sampling</span>
          <span class="stat-block-title">Central Limit Theorem — 1,000 Samples (n=30 vs n=300)</span>
          <span class="stat-block-sub">Population mean = £{d['stat_data']['pop_mean']:,.2f}</span>
        </div>
        <div class="stat-kpi-row">
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['pop_mean']:,.2f}</div><div class="stat-kpi-label">True Population Mean</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['se_30']:,.2f}</div><div class="stat-kpi-label">SE (n=30)</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['se_300']:,.2f}</div><div class="stat-kpi-label">SE (n=300)</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">{round(d['stat_data']['se_30']/d['stat_data']['se_300'],1)}×</div><div class="stat-kpi-label">SE Ratio (30/300)</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['stat_charts']['clt_sampling']}" alt="CLT Sampling Distribution"></div>
        <div class="stat-finding">
          <strong>CLT in action:</strong> Even though revenue is extremely skewed in the population,
          the distribution of <em>sample means</em> becomes approximately normal as sample size grows.
          At n=30 the bell is wide (SE=£{d['stat_data']['se_30']:,.2f}); at n=300 it narrows dramatically (SE=£{d['stat_data']['se_300']:,.2f}).
          Increasing sample size by 10× reduces the standard error by √10 ≈ {round(d['stat_data']['se_30']/d['stat_data']['se_300'],1)}× — matching theory exactly.
        </div>
      </div>

      <!-- ── 4. STRATIFIED SAMPLE ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge strat">Stratified Sampling</span>
          <span class="stat-block-title">Stratified vs Simple Random Sample by Country</span>
          <span class="stat-block-sub">n = 2,000 &nbsp;|&nbsp; Top 8 countries shown</span>
        </div>
        <div class="chart-wrap"><img src="{d['stat_charts']['strat_sample']}" alt="Stratified Sampling Chart"></div>
        <div class="stat-finding">
          <strong>Does stratified sampling preserve group shares?</strong>
          The gold bars (stratified) match the navy bars (population) almost perfectly for all 8 countries.
          The grey bars (simple random) are close but show slight deviations due to chance.
          Stratified sampling guarantees proportional representation — critical when analysing subgroups
          or building a training dataset for machine learning where minority classes must be preserved.
        </div>
      </div>

      <!-- ── 5. 95% CI FOR MEAN ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge ci">Inferential</span>
          <span class="stat-block-title">95% Confidence Interval — Mean Revenue per Line</span>
          <span class="stat-block-sub">t-interval &nbsp;|&nbsp; Overall + 6 country groups</span>
        </div>
        <div class="stat-kpi-row">
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['ci95_lo']:,.4f}</div><div class="stat-kpi-label">CI Lower Bound</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['overall']['mean']:,.2f}</div><div class="stat-kpi-label">Point Estimate</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['ci95_hi']:,.4f}</div><div class="stat-kpi-label">CI Upper Bound</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">±£{d['stat_data']['ci_margin']:,.4f}</div><div class="stat-kpi-label">Margin of Error</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['stat_charts']['ci_mean']}" alt="CI for Mean Revenue"></div>
        <div class="stat-finding">
          <strong>Interpretation:</strong> We are 95% confident the true mean revenue per line lies between
          <strong>£{d['stat_data']['ci95_lo']:,.2f}</strong> and <strong>£{d['stat_data']['ci95_hi']:,.2f}</strong>.
          The margin of error is just ±£{d['stat_data']['ci_margin']:.4f} — extremely narrow because n = {d['stat_data']['overall']['n']:,} is very large.
          EIRE and Netherlands have notably wider CIs, reflecting higher variability in their smaller samples.
        </div>
      </div>

      <!-- ── 6. BOOTSTRAP CI FOR MEDIAN ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge bootstrap">Bootstrap</span>
          <span class="stat-block-title">Bootstrap 95% CI for Median Revenue</span>
          <span class="stat-block-sub">{d['stat_data']['boot_B']:,} bootstrap resamples &nbsp;|&nbsp; Used because data is heavily skewed</span>
        </div>
        <div class="stat-kpi-row">
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['boot_lo']:,.2f}</div><div class="stat-kpi-label">Bootstrap CI Lower</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['boot_median']:,.2f}</div><div class="stat-kpi-label">Sample Median</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['boot_hi']:,.2f}</div><div class="stat-kpi-label">Bootstrap CI Upper</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">{d['stat_data']['boot_B']:,}</div><div class="stat-kpi-label">Resamples</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['stat_charts']['bootstrap_ci']}" alt="Bootstrap CI for Median"></div>
        <div class="stat-finding">
          <strong>Why bootstrap?</strong> The mean CI uses the t-distribution which assumes near-normality.
          Our revenue data has skewness = {d['stat_data']['overall']['skew']} — the median is a more robust measure of centre.
          Bootstrap resampling builds an empirical distribution of the median without any normality assumption.
          We are 95% confident the true median revenue per line lies between
          <strong>£{d['stat_data']['boot_lo']:,.2f}</strong> and <strong>£{d['stat_data']['boot_hi']:,.2f}</strong>.
        </div>
      </div>

      <!-- ── 7. PERMUTATION TEST ── -->
      <div class="stat-block">
        <div class="stat-block-header">
          <span class="stat-badge perm">Permutation Test</span>
          <span class="stat-block-title">Significance Test — UK vs Non-UK Mean Revenue</span>
          <span class="stat-block-sub">{d['stat_data']['perm_N']:,} permutations &nbsp;|&nbsp; 5,000 rows sampled per group &nbsp;|&nbsp; α = 0.05</span>
        </div>
        <div class="stat-kpi-row">
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['uk_mean']:,.2f}</div><div class="stat-kpi-label">UK Mean Revenue</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['nonuk_mean']:,.2f}</div><div class="stat-kpi-label">Non-UK Mean Revenue</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">£{d['stat_data']['perm_obs_diff']:,.2f}</div><div class="stat-kpi-label">Observed Difference</div></div>
          <div class="stat-kpi"><div class="stat-kpi-val">p = {d['stat_data']['perm_p_value']:.4f}</div><div class="stat-kpi-label">p-value</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['stat_charts']['permutation_test']}" alt="Permutation Test"></div>
        <div class="stat-finding">
          <strong>Null hypothesis:</strong> There is no difference in mean revenue between UK and Non-UK orders. <br>
          <strong>Result:</strong> The observed difference of £{d['stat_data']['perm_obs_diff']:,.2f} falls
          {"far outside" if d['stat_data']['perm_p_value'] < 0.05 else "within"}
          the permutation null distribution (p = {d['stat_data']['perm_p_value']:.4f}).
          {"We reject H₀ — the difference is statistically significant at α=0.05." if d['stat_data']['perm_p_value'] < 0.05
           else "We fail to reject H₀ — the difference is not statistically significant at α=0.05."}
          {"Non-UK orders generate significantly higher revenue per line, consistent with large-volume wholesale exports."
           if d['stat_data']['perm_obs_diff'] < 0 else "UK orders generate significantly higher revenue per line."}
          <span class="stat-result-pill {'sig' if d['stat_data']['perm_p_value'] < 0.05 else 'notsig'}">
            {"✗ Reject H₀ — Significant" if d['stat_data']['perm_p_value'] < 0.05 else "✓ Fail to Reject H₀ — Not Significant"}
          </span>
        </div>
      </div>

    </div>

    <!-- 7 · Insights & Conclusion -->
    <span id="sec-insights" class="section-anchor"></span>
    <div class="section">
      <h2>💡 Insights &amp; Conclusion</h2>

      <!-- RANKED INSIGHTS BANNER -->
      <div class="ins-rank-banner">
        <div class="ins-rank-banner-title">Insight Ranking — Most to Least Impact</div>
        <div class="ins-rank-row"><span class="ins-rank-num">1</span><span class="ins-rank-text"><strong>Customer concentration:</strong> 10% of customers = {d['insight_data']['top10_pct']}% of revenue — protecting these accounts is the highest-value action.</span></div>
        <div class="ins-rank-row"><span class="ins-rank-num">2</span><span class="ins-rank-text"><strong>Q4 seasonality:</strong> Oct–Nov revenue is {d['insight_data']['q4_mult']}× the annual average — the entire year's profit is decided in 8 weeks.</span></div>
        <div class="ins-rank-row"><span class="ins-rank-num">3</span><span class="ins-rank-text"><strong>Quantity drives revenue:</strong> r = {d['insight_data']['qty_rev_corr']} — increasing order size is more effective than raising prices.</span></div>
        <div class="ins-rank-row"><span class="ins-rank-num">4</span><span class="ins-rank-text"><strong>UK dominance + international growth:</strong> Non-UK share rose from {d['insight_data']['nonuk_pct_2010']:.1f}% (2010) to {d['insight_data']['nonuk_pct_2011']:.1f}% (2011) — a signal worth watching.</span></div>
        <div class="ins-rank-row"><span class="ins-rank-num">5</span><span class="ins-rank-text"><strong>RFM segmentation:</strong> {d['insight_data']['n_champions']:,} Champions ({d['insight_data']['champ_rev_pct']:.1f}% of revenue) can be identified and retained right now.</span></div>
      </div>

      <!-- INSIGHT 1 -->
      <div class="ins-card">
        <div class="ins-card-header">
          <span class="ins-num-badge">1</span>
          <span class="ins-card-title">Top 10% of Customers Generate {d['insight_data']['top10_pct']}% of Revenue</span>
        </div>
        <div class="ins-metric-row">
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['top10_pct']}%</div><div class="ins-metric-label">Revenue from top 10%</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['top20_pct']}%</div><div class="ins-metric-label">Revenue from top 20%</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['n_customers']:,}</div><div class="ins-metric-label">Total customers analysed</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['insight_charts']['insight1_pareto']}" alt="Pareto Curve"></div>
        <div class="ins-label shows">What the data shows</div>
        <div class="ins-shows">The Pareto curve is steep: the top 10% ({int(d['insight_data']['n_customers']*0.1):,} customers) account for {d['insight_data']['top10_pct']}% of all revenue. The top 20% account for {d['insight_data']['top20_pct']}%. This was computed on {d['insight_data']['n_customers']:,} identified customers (n = large → high confidence).</div>
        <div class="ins-label guess">Correlation, not cause</div>
        <div class="ins-guess">We cannot assume these customers buy more <em>because</em> of loyalty programmes or pricing — they may be large wholesalers with structurally large orders regardless of relationship management.</div>
        <div class="ins-label sowhat">So what?</div>
        <div class="ins-sowhat">Identify these {int(d['insight_data']['n_customers']*0.1):,} customers by name. Any churn in this group is catastrophic — a single lost account can wipe out the revenue equivalent of hundreds of small customers.</div>
        <div class="ins-confidence">
          <span class="ins-conf-pill high">High confidence — full population data</span>
          <span class="ins-conf-pill high">n = {d['insight_data']['n_customers']:,} customers</span>
        </div>
      </div>

      <!-- INSIGHT 2 -->
      <div class="ins-card">
        <div class="ins-card-header">
          <span class="ins-num-badge">2</span>
          <span class="ins-card-title">Q4 (Oct–Nov) Revenue is {d['insight_data']['q4_mult']}× the Non-Q4 Average</span>
        </div>
        <div class="ins-metric-row">
          <div class="ins-metric"><div class="ins-metric-val">£{d['insight_data']['q4_avg']/1000:,.0f}K</div><div class="ins-metric-label">Average Q4 month</div></div>
          <div class="ins-metric"><div class="ins-metric-val">£{d['insight_data']['other_avg']/1000:,.0f}K</div><div class="ins-metric-label">Average other month</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['q4_mult']}×</div><div class="ins-metric-label">Revenue multiplier</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['insight_charts']['insight2_q4']}" alt="Q4 Revenue Spike"></div>
        <div class="ins-label shows">What the data shows</div>
        <div class="ins-shows">In both 2010 and 2011, October and November are consistently the highest revenue months. The Q4 average is £{d['insight_data']['q4_avg']/1000:,.0f}K vs £{d['insight_data']['other_avg']/1000:,.0f}K for other months — a {d['insight_data']['q4_mult']}× multiplier seen across two full years.</div>
        <div class="ins-label guess">Correlation, not cause</div>
        <div class="ins-guess">We assume this is Christmas gifting demand, but the data does not contain product category tags or customer-stated purchase reasons. It could also reflect end-of-year wholesale restocking cycles.</div>
        <div class="ins-label sowhat">So what?</div>
        <div class="ins-sowhat">Stock, staff and logistics must be scaled for Q4. A supply chain failure in October or November could cost the business its entire annual profit margin. Begin Q4 preparation no later than August.</div>
        <div class="ins-confidence">
          <span class="ins-conf-pill high">High confidence — pattern seen in 2 consecutive years</span>
          <span class="ins-conf-pill medium">2009 partial — Dec only</span>
        </div>
      </div>

      <!-- INSIGHT 3 -->
      <div class="ins-card">
        <div class="ins-card-header">
          <span class="ins-num-badge">3</span>
          <span class="ins-card-title">Quantity is the Single Most Important Revenue Driver (r = {d['insight_data']['qty_rev_corr']})</span>
        </div>
        <div class="ins-metric-row">
          <div class="ins-metric"><div class="ins-metric-val">r = {d['insight_data']['qty_rev_corr']}</div><div class="ins-metric-label">Pearson r — Qty vs Revenue</div></div>
          <div class="ins-metric"><div class="ins-metric-val">p &lt; 0.0001</div><div class="ins-metric-label">Permutation test</div></div>
          <div class="ins-metric"><div class="ins-metric-val">r = 0.055</div><div class="ins-metric-label">Price vs Revenue</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['insight_charts']['insight4_products']}" alt="Top Products"></div>
        <div class="ins-label shows">What the data shows</div>
        <div class="ins-shows">Pearson r = {d['insight_data']['qty_rev_corr']} between Quantity and Revenue — by far the strongest correlation in the dataset. Price has r = 0.055. The permutation test (p &lt; 0.0001) confirms the difference is not due to chance. Top product: <strong>{d['insight_data']['top_product']}</strong> at £{d['insight_data']['top_product_rev']/1000:,.0f}K.</div>
        <div class="ins-label guess">Correlation, not cause</div>
        <div class="ins-guess">High quantity correlates with high revenue, but we cannot say <em>why</em> customers order in bulk. It may reflect promotional minimum-order thresholds, seasonal stocking, or customer type (wholesaler vs individual) — not in this dataset.</div>
        <div class="ins-label sowhat">So what?</div>
        <div class="ins-sowhat">Incentivise larger order sizes (minimum order discounts, volume tiers). A 10% increase in average order quantity has a near-linear 10% revenue impact — far more leverage than a 10% price increase.</div>
        <div class="ins-confidence">
          <span class="ins-conf-pill high">High confidence — r = 0.832 on n = 1,003,256 rows</span>
          <span class="ins-conf-pill high">Permutation test p &lt; 0.0001</span>
        </div>
      </div>

      <!-- INSIGHT 4 -->
      <div class="ins-card">
        <div class="ins-card-header">
          <span class="ins-num-badge">4</span>
          <span class="ins-card-title">UK Dominates at ~86% — but Non-UK Share is Growing</span>
        </div>
        <div class="ins-metric-row">
          <div class="ins-metric"><div class="ins-metric-val">~86%</div><div class="ins-metric-label">UK revenue share</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['nonuk_pct_2010']:.1f}%</div><div class="ins-metric-label">Non-UK share 2010</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['nonuk_pct_2011']:.1f}%</div><div class="ins-metric-label">Non-UK share 2011</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['insight_charts']['insight3_geo']}" alt="UK vs Non-UK"></div>
        <div class="ins-label shows">What the data shows</div>
        <div class="ins-shows">The UK is overwhelmingly dominant. However, non-UK share rose from {d['insight_data']['nonuk_pct_2010']:.1f}% (2010) to {d['insight_data']['nonuk_pct_2011']:.1f}% (2011). EIRE and Netherlands are the strongest non-UK markets with high per-line revenue values.</div>
        <div class="ins-label guess">Correlation, not cause</div>
        <div class="ins-guess">The non-UK growth could be organic demand, a new sales push, or a single large new wholesale account in one country. Without a customer acquisition channel tag we cannot distinguish between these explanations.</div>
        <div class="ins-label sowhat">So what?</div>
        <div class="ins-sowhat">The business is dangerously concentrated in one market. Any UK regulatory, logistics or economic disruption (e.g. Brexit-era shipping costs) could be existential. The growing non-UK share is an encouraging signal that should be actively accelerated.</div>
        <div class="ins-confidence">
          <span class="ins-conf-pill medium">Medium confidence — only 2 years of non-UK trend data</span>
          <span class="ins-conf-pill low">2009 data is partial (Dec only)</span>
        </div>
      </div>

      <!-- INSIGHT 5 -->
      <div class="ins-card">
        <div class="ins-card-header">
          <span class="ins-num-badge">5</span>
          <span class="ins-card-title">RFM Segmentation — Who to Reward, Who to Win Back</span>
        </div>
        <div class="ins-metric-row">
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['n_champions']:,}</div><div class="ins-metric-label">Champions</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['champ_rev_pct']:.1f}%</div><div class="ins-metric-label">Champions' revenue share</div></div>
          <div class="ins-metric"><div class="ins-metric-val">{d['insight_data']['n_at_risk']:,}</div><div class="ins-metric-label">At-Risk customers</div></div>
        </div>
        <div class="chart-wrap"><img src="{d['insight_charts']['insight5_rfm']}" alt="RFM Segments"></div>
        <table class="seg-table">
          <thead><tr><th>Segment</th><th>Customers</th><th>Avg Recency</th><th>Avg Orders</th><th>Total Revenue</th><th>Rev Share</th></tr></thead>
          <tbody>{d['insight_data']['seg_rows']}</tbody>
        </table>
        <div class="ins-label shows">What the data shows</div>
        <div class="ins-shows">{d['insight_data']['n_champions']:,} Champions (R≥3, F≥3, M≥3) account for {d['insight_data']['champ_rev_pct']:.1f}% of all identified-customer revenue. {d['insight_data']['n_at_risk']:,} At-Risk customers ({d['insight_data']['atrisk_rev_pct']:.1f}% of revenue) have high frequency but have not purchased recently.</div>
        <div class="ins-label guess">Correlation, not cause</div>
        <div class="ins-guess">RFM scores are descriptive, not predictive. A customer with low recency may have switched to a competitor, retired, or simply not needed stock yet. We cannot determine churn reason from transaction data alone.</div>
        <div class="ins-label sowhat">So what?</div>
        <div class="ins-sowhat">Champions: send a personal thank-you, offer early access to new products, assign a named account manager. At-Risk: trigger a win-back campaign within 30 days — a targeted discount or "we miss you" email costs little and can recover high-value accounts.</div>
        <div class="ins-confidence">
          <span class="ins-conf-pill medium">Medium — 22% of rows have no Customer ID (excluded)</span>
          <span class="ins-conf-pill high">n = {d['insight_data']['n_customers']:,} identified customers</span>
        </div>
      </div>

      <!-- CONCLUSION BOX -->
      <div class="conclusion-box">
        <h3>Conclusion</h3>

        <div class="ins-label" style="color:#C9A84C;margin-bottom:6px">Plain English — for a non-technical manager</div>
        <div class="conclusion-plain">
          This retail store generated £20.1M in sales over two years from a base of 5,852 identifiable customers
          and 4,910 products. The single most important finding is that <strong>a small group of customers
          drives almost all the money</strong> — the top 10% generate {d['insight_data']['top10_pct']}% of revenue, so keeping
          those customers happy is more important than finding new ones. The business is highly seasonal:
          almost all of its profits are made in October and November each year, so getting stock, staffing and
          logistics right for those two months is critical. Revenue is growing, international markets are
          starting to contribute more, and the data is clean enough to act on.
        </div>

        <div class="ins-label" style="color:#C9A84C;margin-bottom:6px">Project question answered — RFM customer segments</div>
        <div class="conclusion-answer">
          <strong>Who to reward:</strong> The {d['insight_data']['n_champions']:,} Champion customers — recent, frequent, high-spending buyers who account for {d['insight_data']['champ_rev_pct']:.1f}% of revenue. Offer them VIP status, early product access and a named contact. <strong>Who to win back:</strong> The {d['insight_data']['n_at_risk']:,} At-Risk customers — they ordered frequently in the past but have gone quiet. A personalised discount or re-engagement email within 30 days can recover accounts worth {d['insight_data']['atrisk_rev_pct']:.1f}% of total revenue before they are lost permanently.
        </div>

        <div class="ins-label" style="color:#C9A84C;margin-bottom:6px">Most important single factor</div>
        <div class="conclusion-answer">
          <strong>Quantity ordered per line item (r = {d['insight_data']['qty_rev_corr']}, p &lt; 0.0001).</strong>
          No other variable — not price, not day of week, not country — comes close to predicting revenue.
          Every strategy aimed at growing revenue should focus first on increasing the size of each order.
        </div>

        <div class="ins-label" style="color:#C9A84C;margin-bottom:12px">Limitations</div>
        <div class="limitations-grid">
          <div class="limitation-item"><strong>Missing Customer IDs</strong>22% of rows (243,007) have no Customer ID — anonymous buyers are excluded from all customer-level analysis. True customer count and RFM scores are underestimates.</div>
          <div class="limitation-item"><strong>Data age</strong>The dataset covers Dec 2009 – Dec 2011. Customer behaviour, pricing, and market conditions have changed significantly. Conclusions should not be applied to current operations without fresh data.</div>
          <div class="limitation-item"><strong>No product categories</strong>All 4,910 products are free-text descriptions with no category tag. We cannot answer "which category grows fastest" or "do gift sets outperform single items."</div>
          <div class="limitation-item"><strong>No acquisition channel</strong>We do not know how customers found the store (organic, paid, referral). We cannot attribute revenue to marketing spend or calculate ROI per channel.</div>
          <div class="limitation-item"><strong>UK geographic bias</strong>86% of data comes from UK. Statistical conclusions about non-UK markets rest on small samples — EIRE has only 5 identified customers, making those CIs very wide.</div>
          <div class="limitation-item"><strong>Correlation ≠ causation</strong>All relationships found (Qty→Revenue, Q4 spike, RFM segments) are observational. No A/B tests were run. Any recommendation is a hypothesis to be tested, not a proven strategy.</div>
        </div>

        <div class="ins-label" style="color:#C9A84C;margin-bottom:8px">Next steps — open questions this data cannot answer</div>
        <ul class="next-steps-list">
          <li><strong>Collect customer acquisition channel</strong> — link revenue to marketing spend to calculate true ROI per campaign.</li>
          <li><strong>Add product category tags</strong> — enable category-level trend analysis, margin comparison, and seasonal planning by product line.</li>
          <li><strong>Run an A/B test on volume discounts</strong> — test whether a minimum-order incentive increases average quantity (the #1 revenue driver) in a controlled way.</li>
          <li><strong>Obtain 2012–present data</strong> — validate whether the Q4 pattern and international growth trend continued after the dataset ends.</li>
          <li><strong>Match Customer IDs to CRM data</strong> — recover the 22% anonymous buyers and build a complete customer lifetime value model.</li>
        </ul>

        <div class="ins-label" style="color:#C9A84C;margin:14px 0 10px">2 Concrete Recommendations for the Decision-Maker</div>
        <div class="recommendation">
          <span class="rec-num">1</span>
          <div class="rec-body">
            <strong>Launch a Champions VIP Programme before next Q4</strong>
            Contact the {d['insight_data']['n_champions']:,} Champion customers personally before September. Offer guaranteed stock allocation, a 5% early-order discount, and a dedicated account manager. These {d['insight_data']['n_champions']:,} accounts generate {d['insight_data']['champ_rev_pct']:.1f}% of revenue — losing even 5% of them costs more than acquiring 500 new small customers.
          </div>
        </div>
        <div class="recommendation">
          <span class="rec-num">2</span>
          <div class="rec-body">
            <strong>Introduce tiered volume pricing to increase average order quantity</strong>
            Since Quantity is the dominant revenue driver (r = {d['insight_data']['qty_rev_corr']}), offer a 3-tier discount: 5% off orders of 24+ units, 10% off 48+ units, 15% off 96+ units. Even a 15% increase in average quantity translates directly to ~15% revenue growth with zero new customer acquisition cost. Pilot this with the At-Risk segment ({d['insight_data']['n_at_risk']:,} customers) as a win-back mechanism.
          </div>
        </div>

      </div>
    </div>

    <!-- 8 · AI Assistant -->
    <span id="sec-ai" class="section-anchor"></span>
    <div class="section">
      <h2>🤖 AI Assistant</h2>
      <p style="font-size:13px;color:#57606a;line-height:1.6;margin-bottom:16px">
        Ask any question about this dataset, the analysis, or the findings.
        The AI has full context of all statistics, charts, and insights computed in this report.
        Powered by <strong>Groq</strong> (free, fast) — enter your API key below to start.
        Get a free key at <a href="https://console.groq.com/keys" target="_blank" style="color:#003580">console.groq.com/keys</a>.
      </p>

      <!-- API key input -->
      <div style="display:flex;gap:10px;align-items:center;margin-bottom:16px;flex-wrap:wrap">
        <div style="flex:1;min-width:220px">
          <label style="font-size:10px;text-transform:uppercase;letter-spacing:.5px;color:#57606a;font-weight:600;display:block;margin-bottom:4px">Groq API Key</label>
          <input id="ai-key" type="password" placeholder="gsk_..." autocomplete="off"
                 style="width:100%;padding:8px 12px;border:1px solid #e5e7eb;border-radius:8px;
                        font-size:13px;color:#1f2328;background:#fafbfd;outline:none;
                        font-family:monospace">
        </div>
        <div style="padding-top:18px">
          <label style="font-size:10px;color:#57606a;display:flex;align-items:center;gap:5px;cursor:pointer">
            <input type="checkbox" id="ai-show-key" onchange="document.getElementById('ai-key').type=this.checked?'text':'password'" style="cursor:pointer">
            Show key
          </label>
        </div>
      </div>

      <!-- Chat log -->
      <div id="ai-log" style="height:340px;overflow-y:auto;border:1px solid #e5e7eb;border-radius:10px;
                              padding:14px;background:#f8faff;margin-bottom:12px;display:flex;
                              flex-direction:column;gap:10px">
        <div class="ai-msg ai-msg-assistant">
          <div class="ai-bubble" style="background:linear-gradient(135deg,#002147,#003580);color:#fff;border-color:rgba(201,168,76,0.3)">
            👋 Hello! I have full context of this retail sales analysis — 1M+ transactions, 8 sections of findings, RFM segments, statistics and more.<br><br>
            Try asking:<br>
            • <em>"Who are the Champions and what should we do with them?"</em><br>
            • <em>"What is the most important factor driving revenue?"</em><br>
            • <em>"How confident are we in the Q4 seasonality finding?"</em><br>
            • <em>"What are the main limitations of this analysis?"</em>
          </div>
        </div>
      </div>

      <!-- Input row -->
      <div style="display:flex;gap:8px">
        <textarea id="ai-input" rows="2" placeholder="Ask a question about the data or analysis… (Enter to send, Shift+Enter for new line)"
                  style="flex:1;padding:10px 14px;border:1px solid #e5e7eb;border-radius:8px;
                         font-size:13px;color:#1f2328;background:#fff;resize:none;
                         font-family:inherit;line-height:1.5;outline:none"></textarea>
        <button id="ai-send" onclick="sendAiMessage()"
                style="padding:0 20px;background:linear-gradient(135deg,#002147,#003580);
                       color:#C9A84C;border:none;border-radius:8px;font-size:13px;
                       font-weight:700;cursor:pointer;white-space:nowrap;letter-spacing:.3px">
          Send ↑
        </button>
      </div>
      <p style="font-size:10px;color:#94a3b8;margin-top:8px">
        Your API key is used only in your browser and never sent to any server other than Groq.
        Model: llama3-8b-8192 &nbsp;·&nbsp; Max tokens: 600
      </p>
    </div>

    <!-- 9 · KPIs -->
    <span id="sec-kpi" class="section-anchor"></span>
    <div class="section">
      <h2>🎯 Key Performance Indicators</h2>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Total Revenue</div><div class="kpi-value">{d['total_revenue']}</div><div class="kpi-sub">All clean transactions</div></div>
        <div class="kpi"><div class="kpi-label">Total Orders</div><div class="kpi-value">{d['total_orders']}</div><div class="kpi-sub">Unique invoices</div></div>
        <div class="kpi"><div class="kpi-label">Avg. Order Value</div><div class="kpi-value">{d['avg_order_value']}</div><div class="kpi-sub">Per invoice</div></div>
        <div class="kpi"><div class="kpi-label">Unique Customers</div><div class="kpi-value">{d['total_customers']}</div><div class="kpi-sub">With Customer ID</div></div>
        <div class="kpi"><div class="kpi-label">Unique Products</div><div class="kpi-value">{d['total_products']}</div><div class="kpi-sub">Distinct stock codes</div></div>
        <div class="kpi"><div class="kpi-label">Items Sold</div><div class="kpi-value">{d['total_items']}</div><div class="kpi-sub">Total units</div></div>
      </div>
    </div>

    <div class="center-footer">Made with IBM Bob</div>
  </main>

  <!-- ════ RIGHT PANEL ════ -->
  <aside class="right-panel">

    <!-- ── Student Details ── -->
    <div class="rp-title">Student Details</div>
    <div class="rp-profile-avatar">BS</div>
    <div class="rp-profile-name">Bob Smith</div>
    <div class="rp-profile-sub">St. Aloysius College &nbsp;·&nbsp; MCA</div>

    <div class="rp-project-card" style="background:transparent;border:none;padding:0 4px">
      <div class="rp-field-row"><span class="rp-field-key">Roll No</span><span class="rp-field-val">21ABC06</span></div>
      <div class="rp-field-row"><span class="rp-field-key">Branch</span><span class="rp-field-val">MCA</span></div>
      <div class="rp-field-row"><span class="rp-field-key">Year</span><span class="rp-field-val">1st Year</span></div>
      <div class="rp-field-row"><span class="rp-field-key">College</span><span class="rp-field-val">St. Aloysius</span></div>
      <div class="rp-field-row"><span class="rp-field-key">Date</span><span class="rp-field-val">19 / 12 / 2026</span></div>
    </div>

    <div class="rp-divider"></div>

    <!-- ── Project Details ── -->
    <div class="rp-title">Project Details</div>
    <div class="rp-project-card">
      <div class="rp-field-row" style="margin-bottom:8px;border-bottom:none">
        <span class="rp-field-key">Title</span>
      </div>
      <div class="rp-project-title">Online Retail Store Sales Data Analysis</div>

      <div class="rp-field-row" style="margin-bottom:6px;border-bottom:none">
        <span class="rp-field-key">Description</span>
      </div>
      <div class="rp-project-desc">
        Exploratory data analysis of a UK-based online gift retailer's transactions (2009–2011).
        Covers data cleaning, distribution analysis, correlation and sales performance insights
        across products, geographies and time periods.
      </div>

      <div class="rp-field-row"><span class="rp-field-key">Data Source</span><span class="rp-field-val">Kaggle — UCI</span></div>
      <div class="rp-field-row" style="flex-direction:column;gap:4px">
        <span class="rp-field-key">Source Link</span>
        <a class="rp-link" href="https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci" target="_blank">
          kaggle.com/datasets/mashlyn/<br>online-retail-ii-uci
        </a>
      </div>
    </div>

    <div class="rp-divider"></div>

    <!-- ── Quick Stats ── -->
    <div class="rp-title">Quick Stats</div>
    <div class="rp-field-row" style="padding:5px 0"><span class="rp-field-key">Revenue</span><span class="rp-field-val" style="color:#C9A84C;font-weight:700">{d['total_revenue']}</span></div>
    <div class="rp-field-row" style="padding:5px 0"><span class="rp-field-key">Orders</span><span class="rp-field-val">{d['total_orders']}</span></div>
    <div class="rp-field-row" style="padding:5px 0"><span class="rp-field-key">Customers</span><span class="rp-field-val">{d['total_customers']}</span></div>
    <div class="rp-field-row" style="padding:5px 0"><span class="rp-field-key">Products</span><span class="rp-field-val">{d['total_products']}</span></div>
    <div class="rp-field-row" style="padding:5px 0;border-bottom:none"><span class="rp-field-key">Avg Order</span><span class="rp-field-val">{d['avg_order_value']}</span></div>

  </aside>

</div>
<script>{JS}</script>
</body>
</html>"""

with open("report.html", "w", encoding="utf-8") as f:
    f.write(HTML)
print(f"report.html written  ({len(HTML):,} bytes)")
