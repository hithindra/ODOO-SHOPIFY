# 🚀 QUICK START - DARWIN ENERGY

Get up and running in 5 minutes.

---

## 1️⃣ SETUP (2 minutes)

```bash
# Navigate to project
cd /Users/hithindra/Downloads/Oddo+Shopyfy

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install packages
pip install -r requirements.txt
```

---

## 2️⃣ RUN DEMO (2 minutes)

```bash
# Complete demo: Build + Showcase + Insights
python main.py demo --mode insights

# Just run tests
python main.py demo --mode test

# Just build
python main.py demo --mode build
```

**Expected Output:**
```
✅ DarwinOrchestrator initialized
🔧 Building demo instance...
   - Creating Odoo models
   - Setting up Shopify orders
   - Applying pricing rules
📊 Showcasing API flows...
✅ All 9/9 integration tests passed
🎯 Generating insights...
📊 Demo Complete!
```

---

## 3️⃣ NEXT: EXPLORE COMMANDS

### Task Management
```bash
# Add a task
python main.py task add "My task"

# List tasks
python main.py task list

# Mark complete
python main.py task complete 1
```

### Integration Sync
```bash
# Sync Odoo
python main.py sync odoo

# Sync Shopify
python main.py sync shopify
```

### Copilot Help
```bash
# Ask anything
python main.py copilot "what should I do?"

# Get phase info
python main.py copilot "phase 5"
```

---

## 📚 HELPFUL DOCS

| Link | Purpose |
|------|---------|
| [README.md](README.md) | Full overview |
| [docs/INDEX.md](docs/INDEX.md) | Documentation index |
| [docs/SETUP_AND_INTEGRATION_GUIDE.md](docs/SETUP_AND_INTEGRATION_GUIDE.md) | Detailed setup |
| [docs/REPOSITORY_STRUCTURE.md](docs/REPOSITORY_STRUCTURE.md) | Code organization |
| [docs/API_CONTRACT.md](docs/API_CONTRACT.md) | API specs |

---

## 🎯 COMMAND REFERENCE

```bash
# Demo workflows
python main.py demo --mode insights      # Full demo
python main.py demo --mode test          # Tests only
python main.py demo --mode build         # Build only
python main.py demo --mode validate      # Validate

# Tasks
python main.py task add "Title"          # Add task
python main.py task list                 # Show tasks
python main.py task complete <id>        # Mark done
python main.py task remind <id> "time"   # Set reminder

# Sync
python main.py sync odoo                 # Sync Odoo
python main.py sync shopify              # Sync Shopify

# Help
python main.py copilot "question"        # Ask copilot
python main.py --help                    # Show help
```

---

## ✅ VERIFICATION

After running demo, check:

```bash
# View execution logs
cat .kernel/darwin_orchestrator/executions.jsonl

# View feature tracking
cat .kernel/darwin_orchestrator/features.json

# Check task file
cat .day_agent_tasks.json
```

---

**All set!** 🎉

Start with: `python main.py demo --mode insights`

