
from pathlib import Path
import re
import xml.etree.ElementTree as ET

p = Path("custom_addons/hr_management/views/dashboard_template.xml")
content = p.read_text(encoding="utf-8")

# Correct French labels
replacements = {
    "Tableau de Bord RH - Analyse en Temps R?el":
        "Tableau de Bord RH - Analyse en Temps R\u00e9el",
    "TOTAL EMPLOY?S": "TOTAL EMPLOY\u00c9S",
    "CONG?S": "CONG\u00c9S",
    "EN CONG?S": "EN CONG\u00c9S",
    "Voir Employ?s": "Voir Employ\u00e9s",
    "Cong?s": "Cong\u00e9s",
    "DerniÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¨re mise ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â  jour:":
        "Derni\u00e8re mise \u00e0 jour:",
    "DÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â°PARTEMENTS": "D\u00c9PARTEMENTS",
    "PRÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â°SENCES": "PR\u00c9SENCES",
    "DÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â©partements": "D\u00e9partements",
    "PrÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â©sences": "Pr\u00e9sences",
}

for old, new in replacements.items():
    content = content.replace(old, new)

# Correct dashboard title
content = re.sub(
    r"<h1>.*?HR DASHBOARD</h1>",
    "<h1>\U0001F3E2 HR DASHBOARD</h1>",
    content,
    count=1
)

# Replace corrupted KPI icons
kpi_icons = [
    "\U0001F465", "\u2705", "\U0001F3E2", "\U0001F4C5",
    "\U0001F3D6", "\u274C", "\U0001F4CB", "\u23F0"
]
kpi_pattern = r'(<div class="kpi-icon">).*?(</div>)'
content, kpi_count = re.subn(
    kpi_pattern,
    lambda m: m.group(1) + kpi_icons.pop(0) + m.group(2),
    content,
    count=8
)

# Replace corrupted quick-action icons
action_icons = [
    "\U0001F465", "\U0001F3E2", "\U0001F4C5", "\U0001F4CB"
]
action_pattern = r'(<div class="action-icon">).*?(</div>)'
content, action_count = re.subn(
    action_pattern,
    lambda m: m.group(1) + action_icons.pop(0) + m.group(2),
    content,
    count=4
)

# Correct footer
content, footer_count = re.subn(
    r'(?m)^\s*\? 2026 Syst\?me RH \| Powered by Odoo 17</p>\s*$',
    '                    <p>\u00a9 2026 Syst\u00e8me RH | Powered by Odoo 17</p>',
    content,
    count=1
)

if kpi_count != 8 or action_count != 4 or footer_count != 1:
    raise SystemExit(
        f"STOP: KPI={kpi_count}/8, actions={action_count}/4, footer={footer_count}/1. File not saved."
    )

# Validate XML before saving
ET.fromstring(content)

p.write_text(content, encoding="utf-8")
print("SUCCESS: corrections saved.")
print("KPI icons:", kpi_count)
print("Action icons:", action_count)
print("Footer:", footer_count)
print("XML validation: OK")
