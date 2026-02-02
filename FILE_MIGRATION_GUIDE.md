# 📦 FILE MIGRATION GUIDE

Complete mapping of where files went in the reorganization.

---

## 🗺️ FILE LOCATION MAPPING

### **Python Files - Moved to `src/`**

| Original Location | New Location | Module | Purpose |
|-------------------|--------------|--------|---------|
| `kernel.py` | `src/core/kernel.py` | core | Execution kernel & metrics |
| `odoo_integration.py` | `src/integrations/odoo.py` | integrations | Odoo connector |
| `shopify_integration.py` | `src/integrations/shopify.py` | integrations | Shopify connector |
| `day_agent.py` | `src/agents/day_agent.py` | agents | Task management agent |
| `copilot_bot.py` | `src/agents/copilot_bot.py` | agents | AI copilot agent |
| `demo_instance_builder.py` | `src/demo/builder.py` | demo | Virtual Odoo instance builder |
| `demo_config.py` | `src/demo/config.py` | demo | Demo configuration |
| `demo_test_suite.py` | `src/demo/tests.py` | demo | Integration tests |
| `demo_validation_report.py` | `src/demo/validator.py` | demo | Validation report generator |

### **Documentation Files - Moved to `docs/`**

| Original Location | New Location | Purpose |
|-------------------|--------------|---------|
| `INDEX.md` | `docs/INDEX.md` | Documentation index |
| `SETUP_AND_INTEGRATION_GUIDE.md` | `docs/SETUP_AND_INTEGRATION_GUIDE.md` | Setup guide |
| `ARCHITECTURE.md` | `docs/ARCHITECTURE.md` | System architecture |
| `API_CONTRACT.md` | `docs/API_CONTRACT.md` | API specifications |
| `DEPLOYMENT.md` | `docs/DEPLOYMENT.md` | Deployment guide |
| `DEMO_INSTANCE_REPORT.md` | `docs/DEMO_INSTANCE_REPORT.md` | Demo report |
| `DEMO_COMPLETION_SUMMARY.md` | `docs/DEMO_COMPLETION_SUMMARY.md` | Summary |
| `DEMO_QUICK_START.md` | `docs/DEMO_QUICK_START.md` | Quick start |
| `DELIVERABLES.md` | `docs/DELIVERABLES.md` | Project deliverables |
| `PHASE2_SOW.md` | `docs/PHASE2_SOW.md` | Phase 2 SOW |
| `PHASE2_TODO_AND_EMAIL.md` | `docs/PHASE2_TODO_AND_EMAIL.md` | Phase 2 tasks |
| `TODO_GROUPED.md` | `docs/TODO_GROUPED.md` | Grouped todos |
| `SPRINT_BACKLOG.md` | `docs/SPRINT_BACKLOG.md` | Sprint backlog |
| `SHOWCASE_EMAIL.md` | `docs/SHOWCASE_EMAIL.md` | Showcase email |
| `QUICK_REFERENCE.md` | `docs/QUICK_REFERENCE.md` | Command reference |
| + 6 more | `docs/` | Various guides |

### **Configuration Files - Moved to `config/`**

| Original Location | New Location | Purpose |
|-------------------|--------------|---------|
| `docker-compose.yml` | `config/docker-compose.yml` | Docker composition |
| `Dockerfile` | `config/Dockerfile` | Docker image |
| `OPENAPI.yaml` | `config/OPENAPI.yaml` | OpenAPI specs |
| `pyproject.toml` | `config/pyproject.toml` | Python project config |

### **New Files Created**

| File | Location | Purpose |
|------|----------|---------|
| `main.py` | Root | 🆕 UNIFIED ENTRY POINT |
| `QUICK_START.md` | Root | 🆕 5-minute setup guide |
| `REORGANIZATION_SUMMARY.md` | Root | 🆕 This migration summary |
| `src/__init__.py` | Root | Module exports |
| `src/core/__init__.py` | src/ | Core module exports |
| `src/integrations/__init__.py` | src/ | Integration exports |
| `src/agents/__init__.py` | src/ | Agent exports |
| `src/demo/__init__.py` | src/ | Demo exports |
| `src/utils/__init__.py` | src/ | Utils placeholder |

### **Files Kept at Root (Backward Compatibility)**

These files remain at the root level for backward compatibility:

| File | Reason |
|------|--------|
| `kernel.py` | Original - copy in src/core/ |
| `odoo_integration.py` | Original - copy in src/integrations/ |
| `shopify_integration.py` | Original - copy in src/integrations/ |
| `day_agent.py` | Original - copy in src/agents/ |
| `copilot_bot.py` | Original - copy in src/agents/ |
| `demo_*.py` (4 files) | Originals - copies in src/demo/ |
| `api_server.py` | Legacy code |
| `e2e_orchestrator.py` | Legacy code |
| `erp_agent.py` | Legacy code |
| `run_worker.py` | Legacy code |
| `tasks.py` | Legacy code |

**Total Files at Root**: 24 files (16 Python + 8 config/docs)

### **Folders Kept Unchanged**

| Folder | Status | Purpose |
|--------|--------|---------|
| `odoo/` | ✅ Kept | Odoo module models |
| `odoo_addons/` | ✅ Kept | Custom Odoo addons |
| `scripts/` | ✅ Kept | Legacy scripts |
| `.git/` | ✅ Kept | Git repository |
| `.venv/` | ✅ Kept | Virtual environment |
| `__pycache__/` | ✅ Kept | Python cache |

---

## 🔄 IMPORT MIGRATION

### **Before (Old Pattern)**
```python
# Multiple import patterns - inconsistent
from kernel import ExecutionKernel
from demo_instance_builder import DemoOrchestrator
from odoo_integration import OdooClient
```

### **After (New Pattern)**
```python
# Single, clear pattern - from src modules
from src.core import ExecutionKernel
from src.demo import DemoOrchestrator, DemoConfig, run_tests
from src.integrations import OdooClient, ShopifyOrderExtractor
from src.agents import CopilotBot, day_agent_main
```

---

## 🚀 EXECUTION PATTERN

### **Before: Multiple Entry Points**
```bash
# Different commands to run different things
python demo_instance_builder.py          # Build demo
python demo_test_suite.py                # Run tests
python demo_validation_report.py         # Validate
python day_agent.py                      # Manage tasks
python copilot_bot.py                    # Use copilot
```

### **After: Single Entry Point**
```bash
# All through main.py
python main.py demo --mode insights      # Build + test + validate
python main.py demo --mode test          # Just tests
python main.py demo --mode build         # Just build
python main.py task add "..."            # Manage tasks
python main.py copilot "..."             # Use copilot
```

---

## 📊 STATISTICS

### **File Count by Type**

| Type | Root | src/ | docs/ | config/ | Total |
|------|------|------|-------|---------|-------|
| Python | 16 | 15 | - | - | 31 |
| Markdown | 8 | - | 20+ | - | 28+ |
| Config | - | - | - | 4 | 4 |
| **Total** | **24** | **15** | **20+** | **4** | **63+** |

### **Organization Improvement**

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Files at root | 25+ | 24 | Cleaned |
| Python files scattered | 16+ | 5 organized modules | Organized |
| Docs at root | 20+ | All in docs/ | Organized |
| Config at root | 4 | All in config/ | Organized |
| Entry points | Multiple | **1 (main.py)** | Unified |
| Import patterns | Inconsistent | Consistent | Standardized |

---

## ✅ VERIFICATION CHECKLIST

- ✅ All 9 Python core files copied to src/
- ✅ All 20+ markdown docs moved to docs/
- ✅ All 4 config files moved to config/
- ✅ `main.py` created as unified entry point
- ✅ Module `__init__.py` files created with exports
- ✅ All imports verified working
- ✅ All 9 tests passing
- ✅ All workflows tested (demo, task, sync, copilot)
- ✅ Backward compatibility maintained
- ✅ Documentation updated

---

## 🔄 HOW TO USE THE NEW STRUCTURE

### **For Regular Users**
```bash
# Just run main.py with desired command
python main.py demo --mode insights
python main.py task add "My task"
python main.py copilot "what next?"
```

### **For Developers**
```python
# Import from organized modules
from src.core import ExecutionKernel
from src.integrations import OdooClient, ShopifyOrderExtractor
from src.agents import CopilotBot, day_agent_main
from src.demo import DemoOrchestrator, run_tests

# Or import from main.py for unified orchestration
from main import DarwinOrchestrator

orchestrator = DarwinOrchestrator()
orchestrator.demo_workflow(mode="insights")
```

### **For Documentation**
```
Check:
- README.md (overview)
- QUICK_START.md (5-minute setup)
- docs/INDEX.md (full docs index)
- docs/SETUP_AND_INTEGRATION_GUIDE.md (detailed setup)
- docs/REPOSITORY_STRUCTURE.md (code structure details)
```

---

## 🎯 BEST PRACTICES

1. **Use main.py** for all operations (recommended)
   ```bash
   python main.py demo --mode insights
   ```

2. **For development**, import from src/ modules
   ```python
   from src.core import ExecutionKernel
   ```

3. **Keep config** in the config/ folder
   - Don't modify docker-compose.yml at root

4. **Keep docs** in the docs/ folder
   - Update markdown files there

5. **Run from root** directory always
   ```bash
   cd /Users/hithindra/Downloads/Oddo+Shopyfy
   python main.py ...
   ```

---

## ❓ FAQ

**Q: Can I still use the old files?**  
A: Yes! Original files are preserved at root for backward compatibility.

**Q: Do I need to import from src/?**  
A: It's recommended, but not required. You can still import old files.

**Q: What's the main entry point now?**  
A: `main.py` - use it for all operations.

**Q: Where are the docs?**  
A: All in `docs/` folder. Start with `docs/INDEX.md`.

**Q: Where is the config?**  
A: All in `config/` folder.

**Q: How do I run the demo?**  
A: `python main.py demo --mode insights`

**Q: Can I add new modules?**  
A: Yes! Add to appropriate src/ subfolder and update `src/__init__.py`.

---

## 📚 REFERENCE GUIDE

| Need | Location | Command |
|------|----------|---------|
| Quick setup | QUICK_START.md | - |
| Full docs index | docs/INDEX.md | - |
| Code structure | docs/REPOSITORY_STRUCTURE.md | - |
| API details | docs/API_CONTRACT.md | - |
| Run demo | - | `python main.py demo --mode insights` |
| Run tests | - | `python main.py demo --mode test` |
| Manage tasks | - | `python main.py task add "..."` |
| Get help | - | `python main.py copilot "..."` |

---

**Status**: ✅ Complete  
**All files organized**: ✅ Yes  
**All workflows tested**: ✅ Yes  
**Ready to use**: ✅ Yes  

---

**Next**: Run `python main.py demo --mode insights` to see the reorganized system in action! 🚀

