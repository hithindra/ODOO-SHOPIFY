#!/usr/bin/env python3
"""
Intelligent Copilot Bot for Odoo + Shopify Integration Project
Dynamically reads the task document on each invocation to maintain context awareness.
"""

import zipfile
import xml.etree.ElementTree as ET
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

# Document path
DOC_PATH = "/Users/hithindra/Downloads/Odoo _ Task description for Odoo Developer 01 feb 2026  (1).docx"

# Project root
PROJECT_ROOT = Path(__file__).parent


class CopilotBot:
    """Intelligent copilot bot for Odoo + Shopify integration context"""
    
    instructions: str
    project_context: dict[str, Any]
    phases: dict[str, str]
    
    def __init__(self) -> None:
        self.instructions = self._load_instructions()
        self.project_context = self._load_project_context()
        self.phases = self._parse_phases()

    def _load_instructions(self) -> str:
        """Dynamically load instructions from the Word document."""
        try:
            if not os.path.exists(DOC_PATH):
                return ""
            with zipfile.ZipFile(DOC_PATH, "r") as zip_ref:
                with zip_ref.open("word/document.xml") as f:
                    tree = ET.parse(f)
                    root = tree.getroot()
                    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
                    text_elements = root.findall(".//w:t", ns)
                    return "".join([elem.text for elem in text_elements if elem.text])
        except Exception as e:
            print(f"Warning: Could not load instructions: {e}")
            return ""

    def _load_project_context(self) -> dict[str, Any]:
        """Load project structure and current state."""
        files_list: list[dict[str, Any]] = []
        for item in ["odoo_integration.py", "shopify_integration.py", "api_server.py", "requirements.txt"]:
            path = PROJECT_ROOT / item
            files_list.append({"name": item, "exists": path.exists()})
        
        context: dict[str, Any] = {
            "root": str(PROJECT_ROOT),
            "files": files_list,
            "integrations": {
                "odoo": os.path.exists(PROJECT_ROOT / "odoo_integration.py"),
                "shopify": os.path.exists(PROJECT_ROOT / "shopify_integration.py"),
                "erp_agent": os.path.exists(PROJECT_ROOT / "erp_agent.py"),
                "day_agent": os.path.exists(PROJECT_ROOT / "day_agent.py"),
            },
        }
        return context

    def _parse_phases(self) -> dict[str, str]:
        """Extract phases from instructions."""
        phases: dict[str, str] = {}
        phase_pattern = r"Phase (\d+) — ([^\n(]+)"
        for match in re.finditer(phase_pattern, self.instructions):
            phase_num: str = match.group(1)
            phase_title: str = match.group(2).strip()
            phases[f"Phase {phase_num}"] = phase_title
        return phases

    def get_project_purpose(self) -> str:
        """Return core project purpose."""
        return """
CORE PROJECT PURPOSE:
Multi-phase Odoo + Shopify integration for solar/energy products:
- B2B onboarding with approval workflow and tiered pricing
- B2C lead routing to installers with SLA tracking
- Full commerce integration (orders, inventory, status sync)
- Supply chain automation (MTO, OEM, intercompany invoicing)
- Supplier portal (QC, serials, production tracking)
- EMS/warranty/RMA foundations
- Logistics tracking and ETA enrichment
- CRM pipeline with online meeting booking

13 PHASES total, spanning product master → go-live.
        """

    def get_relevant_phase(self, query: str) -> list[str]:
        """Find the most relevant phase(s) for a user query."""
        query_lower: str = query.lower()
        keywords: dict[str, list[str]] = {
            "phase 1": ["product", "master", "attribute", "taxonomy"],
            "phase 2": ["datasheet", "certification", "repository", "supplier"],
            "phase 3": ["filter", "faceted", "export"],
            "phase 4": ["availability", "eta", "batch", "status"],
            "phase 5": ["b2b", "approval", "pricing", "tier"],
            "phase 6": ["shopify", "odoo", "order", "status sync"],
            "phase 7": ["manufacturing", "oem", "intercompany", "supply chain"],
            "phase 8": ["supplier", "portal", "qc", "serial", "packing"],
            "phase 9": ["crm", "b2b", "meeting", "booking", "prospect"],
            "phase 10": ["b2c", "lead", "installer", "routing"],
            "phase 11": ["logistics", "tracking", "eta", "carrier"],
            "phase 12": ["warranty", "rma", "device", "ems"],
            "phase 13": ["testing", "migration", "uap", "go-live"],
        }

        matches: list[str] = []
        for phase, keywords_list in keywords.items():
            if any(kw in query_lower for kw in keywords_list):
                matches.append(phase)
        return matches if matches else list(self.phases.keys())[:3]

    def get_phase_details(self, phase_key: str) -> str:
        """Extract detailed info for a specific phase."""
        pattern = f"{phase_key} — (.+?)(?=Phase \\d+|$)"
        match = re.search(pattern, self.instructions, re.DOTALL)
        if match:
            return match.group(0)[:1000]  # First 1000 chars
        return f"Phase details not found for {phase_key}"

    def check_deliverables(self, phase_key: str) -> list[str]:
        """List deliverables for a phase."""
        phase_text: str = self.get_phase_details(phase_key)
        deliverables_match = re.search(r"Deliverables(.+?)(?=Milestone|\Z)", phase_text, re.DOTALL)
        if deliverables_match:
            items: list[str] = re.findall(r"([A-Z][^•\n]+)", deliverables_match.group(1))
            return items
        return []

    def get_milestones(self) -> list[tuple[str, str]]:
        """Extract all milestones."""
        milestones: list[tuple[Any, ...]] = re.findall(r"Milestone (M\d+)(.+?)(?=Phase |\Z)", self.instructions, re.DOTALL)
        return [(m[0], m[1]) for m in milestones]

    def suggest_next_step(self, current_phase_num: int) -> str:
        """Suggest what to work on next."""
        if current_phase_num < 13:
            next_phase: str = f"Phase {current_phase_num + 1}"
            if next_phase in self.phases:
                return f"→ Next: {next_phase} — {self.phases[next_phase]}"
        return "→ Final phase (Phase 13): Testing, documentation, UAT, go-live"

    def answer_query(self, user_query: str) -> str:
        """Answer a user question with project context."""
        response: list[str] = []
        response.append(f"🤖 Copilot Bot responding at {datetime.now().isoformat()}")
        response.append(f"📋 Instructions loaded from: {DOC_PATH}")
        response.append("")

        # Identify relevant phases
        relevant_phases: list[str] = self.get_relevant_phase(user_query)
        response.append(f"📍 Relevant phases for '{user_query}':")
        for phase in relevant_phases[:3]:
            response.append(f"   - {phase}: {self.phases.get(phase, 'Unknown')}")

        response.append("")

        # Get context from project
        response.append("📁 Project Context:")
        response.append(f"   Root: {self.project_context['root']}")
        response.append(f"   Odoo integration: {'✓' if self.project_context['integrations']['odoo'] else '✗'}")
        response.append(f"   Shopify integration: {'✓' if self.project_context['integrations']['shopify'] else '✗'}")

        response.append("")

        # Check deliverables
        if relevant_phases:
            response.append(f"✅ Deliverables for {relevant_phases[0]}:")
            deliverables: list[str] = self.check_deliverables(relevant_phases[0])
            for item in deliverables[:5]:
                response.append(f"   • {item.strip()}")

        response.append("")
        response.append("💡 Tip: Ask about specific phases, deliverables, or next steps.")

        return "\n".join(response)

    def print_all_phases(self) -> None:
        """Print all 13 phases."""
        print("\n📋 ALL 13 PROJECT PHASES:")
        print("=" * 70)
        for i in range(1, 14):
            phase_key: str = f"Phase {i}"
            if phase_key in self.phases:
                print(f"{phase_key} → {self.phases[phase_key]}")
        print("=" * 70)

    def generate_checklist(self, phase_num: int) -> str:
        """Generate a checklist for a phase."""
        phase_key: str = f"Phase {phase_num}"
        if phase_key not in self.phases:
            return f"Phase {phase_num} not found"

        response: list[str] = [f"\n✓ CHECKLIST FOR {phase_key}", "=" * 50]

        # Get steps
        phase_text: str = self.get_phase_details(phase_key)
        steps_match = re.search(r"Steps(.+?)(?=Deliverables)", phase_text, re.DOTALL)
        if steps_match:
            steps: list[str] = re.findall(r"([A-Z][^.\n]+\.)", steps_match.group(1))
            for idx, step in enumerate(steps[:8], 1):
                response.append(f"  [ ] {idx}. {step.strip()}")

        response.append("")
        return "\n".join(response)


def main() -> None:
    import sys

    bot: CopilotBot = CopilotBot()

    if len(sys.argv) < 2:
        print(bot.get_project_purpose())
        bot.print_all_phases()
        return

    command: str = sys.argv[1].lower()
    query: str = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""

    if command == "help":
        print(bot.get_project_purpose())
        print("\nCommands:")
        print("  ask <query>        — Answer a query with phase context")
        print("  phases             — List all 13 phases")
        print("  phase <N>          — Details for phase N (1-13)")
        print("  checklist <N>      — Generate checklist for phase N")
        print("  milestones         — Show all milestones")

    elif command == "ask":
        if query:
            print(bot.answer_query(query))
        else:
            print("Usage: ask <your question>")

    elif command == "phases":
        bot.print_all_phases()

    elif command == "phase" and query:
        try:
            phase_num: int = int(query.split()[0])
            phase_key: str = f"Phase {phase_num}"
            print(f"\n📖 {phase_key}:\n")
            print(bot.get_phase_details(phase_key)[:800])
        except (ValueError, IndexError):
            print("Usage: phase <number 1-13>")

    elif command == "checklist" and query:
        try:
            phase_num: int = int(query.split()[0])
            print(bot.generate_checklist(phase_num))
        except ValueError:
            print("Usage: checklist <number 1-13>")

    elif command == "milestones":
        print("\n🏁 PROJECT MILESTONES:")
        print("=" * 70)
        for milestone, details in bot.get_milestones():
            print(f"{milestone}: {details.strip()[:100]}...")
        print("=" * 70)

    else:
        # Treat as a query
        print(bot.answer_query(" ".join(sys.argv[1:])))


if __name__ == "__main__":
    main()
