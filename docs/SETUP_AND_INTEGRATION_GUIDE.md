# SETUP & INTEGRATION GUIDE

**For: Production Integration & Local Testing**  
**Document Version**: 1.0  
**Date**: February 2, 2026  

---

## 📋 TABLE OF CONTENTS

1. [Quick Overview](#quick-overview)
2. [System Requirements](#system-requirements)
3. [Step-by-Step Setup](#step-by-step-setup)
4. [Integration into Production](#integration-into-production)
5. [Local Testing](#local-testing)
6. [Troubleshooting](#troubleshooting)
7. [Support & Maintenance](#support--maintenance)

---

## 🚀 QUICK OVERVIEW

This document provides **complete instructions** for integrating the Shopify ↔ Odoo demo instance into:
- Local development environment
- Production testing environment
- Staging deployment

**What You're Getting**:
- ✅ Virtual Odoo ERP simulation with complete domain models
- ✅ Virtual Shopify store with HMAC-SHA256 webhook signing
- ✅ 3 production-grade APIs (Availability, Pricing, Webhooks)
- ✅ Comprehensive test suite (9/9 tests passing)
- ✅ Execution kernel for metrics tracking and future reference
- ✅ Complete documentation and integration guides

**Setup Time**: 15-20 minutes  
**Difficulty**: Beginner to Intermediate  

---

## 📋 SYSTEM REQUIREMENTS

### Minimum Requirements
- **Python**: 3.9+ (tested on 3.11+)
- **OS**: macOS, Linux, or Windows (WSL)
- **Disk Space**: ~500MB
- **RAM**: 2GB minimum

### Recommended Requirements
- **Python**: 3.11 or newer
- **Virtual Environment**: venv or conda
- **Package Manager**: pip
- **Git**: For version control

### Python Packages
All dependencies are listed in `requirements.txt`. Primary packages:
- `flask` - REST API framework (if needed)
- `python-dateutil` - Date/time utilities
- `requests` - HTTP client library
- `pytest` - Testing framework (optional)

---

## 🔧 STEP-BY-STEP SETUP

### **PHASE 1: Clone & Prepare (5 minutes)**

#### Step 1.1: Clone the Repository
```bash
# Clone from your Git repository
git clone <your-repo-url> odoo-shopify-integration
cd odoo-shopify-integration

# If using Git submodules or specific branch
git clone <url> -b main
cd odoo-shopify-integration
```

#### Step 1.2: Verify Directory Structure
```bash
# Check that all files exist
ls -la | grep -E '(kernel|demo_|DEMO_|DELIVERABLES|INDEX)'

# Expected files (should see):
# demo_instance_builder.py    [691 lines]
# demo_test_suite.py          [419 lines]
# demo_config.py              [346 lines]
# demo_validation_report.py   [490 lines]
# kernel.py                   [kernel with execution tracking]
# DEMO_QUICK_START.md
# DEMO_INSTANCE_REPORT.md
# DEMO_COMPLETION_SUMMARY.md
# DELIVERABLES.md
# INDEX.md
```

---

### **PHASE 2: Environment Setup (5 minutes)**

#### Step 2.1: Create Virtual Environment
```bash
# Option A: Using venv (recommended)
python3 -m venv .venv
source .venv/bin/activate          # macOS/Linux
# OR
.venv\Scripts\activate              # Windows

# Option B: Using conda
conda create -n odoo-shopify python=3.11
conda activate odoo-shopify
```

#### Step 2.2: Install Dependencies
```bash
# Upgrade pip first
pip install --upgrade pip

# Install required packages
pip install -r requirements.txt

# Verify installation
python3 -c "import json, datetime; print('✅ Python environment ready')"
```

#### Step 2.3: Verify Kernel Module
```bash
# Test kernel import
python3 -c "from kernel import ExecutionKernel; print('✅ Kernel module loaded')"
```

---

### **PHASE 3: Run Demo Instance (5 minutes)**

#### Step 3.1: Run Full Demo with Insights
```bash
# Execute complete demo with all integrations
python3 demo_instance_builder.py --insights

# Expected output:
# ✅ Loaded 2 products, 2 batches, 1 customer tier
# ✅ Integration Layer configured (3 endpoints)
# ✅ FLOW 1: Availability API (5ms) - shows stock levels
# ✅ FLOW 2: Pricing API (8ms) - applies tier discounts
# ✅ FLOW 3: Webhook Handler (10ms) - idempotent orders
# ✅ Idempotency Test - duplicate detection working
# ✅ ACTIONABLE INSIGHTS - business recommendations
```

#### Step 3.2: Build Demo Instance (No Output)
```bash
# Just build without showcase
python3 demo_instance_builder.py --build
```

#### Step 3.3: View Showcase Only
```bash
# Run API flows showcase
python3 demo_instance_builder.py --showcase
```

---

### **PHASE 4: Run Tests (3 minutes)**

#### Step 4.1: Execute Full Test Suite
```bash
# Run all 9 tests
python3 demo_test_suite.py

# Expected results:
# ✅ test_virtual_odoo_initialization
# ✅ test_availability_api
# ✅ test_pricing_api
# ✅ test_webhook_idempotency
# ✅ test_webhook_signature_validation
# ✅ test_regional_visibility
# ✅ test_performance_metrics
# ✅ test_sales_order_lifecycle
# ✅ test_data_consistency
# 
# RESULTS: 9 passed, 0 failed
```

#### Step 4.2: Run Specific Test (Optional)
```bash
# Test only availability API
python3 -c "from demo_test_suite import test_availability_api; test_availability_api()"

# Test pricing logic
python3 -c "from demo_test_suite import test_pricing_api; test_pricing_api()"
```

---

### **PHASE 5: View Reports & Configuration (2 minutes)**

#### Step 5.1: Generate Validation Report
```bash
# Create comprehensive validation report
python3 demo_validation_report.py

# Generates:
# - Display: Console output with all metrics
# - File: demo_validation_report.json (for CI/CD integration)
```

#### Step 5.2: View Configuration Presets
```bash
# See available configuration scenarios
python3 demo_config.py

# Shows:
# - Default config (2 products, 2 batches)
# - Minimal config (quick tests)
# - Extended config (10 SKUs, 100 orders)
# - Staging config (production-like)
# - Production config (production-ready)
```

---

### **PHASE 6: Documentation Review (2 minutes)**

#### Step 6.1: Start with Navigation Guide
```bash
# Begin here - complete navigation guide
cat INDEX.md
```

#### Step 6.2: Read User Guide
```bash
# Comprehensive guide with examples
cat DEMO_QUICK_START.md
```

#### Step 6.3: Review Executive Summary
```bash
# Business insights and recommendations
cat DEMO_INSTANCE_REPORT.md
```

#### Step 6.4: Check All Deliverables
```bash
# Complete listing of all files and features
cat DELIVERABLES.md
```

---

## 🏭 INTEGRATION INTO PRODUCTION

### **For Production Testing Environment**

#### Step 1: Set Up Staging Secrets
```bash
# Create configuration file for staging
cat > .env.staging << 'EOF'
ODOO_HOST=staging-odoo.example.com
ODOO_PORT=8069
ODOO_DB=staging_db
SHOPIFY_API_KEY=your-staging-key
SHOPIFY_WEBHOOK_SECRET=your-staging-secret
ENVIRONMENT=staging
EOF

# Never commit secrets to Git
echo ".env*" >> .gitignore
```

#### Step 2: Configure Demo for Staging
```python
# In your main application, import kernel tracking
from kernel import ExecutionKernel

# Initialize before your main service starts
kernel = ExecutionKernel("production-service")
kernel.start()

# Track integrations
kernel.track_feature("odoo_integration")
kernel.track_feature("shopify_integration")
kernel.track_feature("availability_api")
kernel.track_feature("pricing_api")
kernel.track_feature("webhook_handler")

# After work completes
result = kernel.end(success=True, summary="Integration test completed")
kernel.print_summary()
```

#### Step 3: Replace Mock Implementations
```python
# Before (demo/mock):
from demo_instance_builder import VirtualOdoo, VirtualShopify

# After (production):
from odoo_integration import OdooClient
from shopify_integration import ShopifyOrderExtractor

# The APIs remain the same, just wire to real services
```

#### Step 4: Load Real Data
```bash
# Export demo schema
python3 << 'PYEOF'
from demo_config import DemoConfig
config = DemoConfig()

# Save product catalog template
import json
products = config.get_demo_products()
with open("product_catalog_template.json", "w") as f:
    json.dump(products, f, indent=2)

print("✅ Product catalog exported to product_catalog_template.json")
PYEOF

# Modify product_catalog_template.json with real data
# Then load into real Odoo
```

#### Step 5: Set Up Monitoring
```bash
# The kernel automatically logs executions to .kernel/ directory
# Monitor these logs during staging

# View recent executions
tail -n 10 .kernel/production-service/executions.jsonl

# View feature usage
cat .kernel/production-service/features.json

# View current state
cat .kernel/production-service/state.json
```

---

## 💻 LOCAL TESTING

### **For Developers: Running Locally**

#### Step 1: Create Test Script
```python
# test_local.py - Complete local integration test
from demo_instance_builder import DemoOrchestrator
from kernel import ExecutionKernel
import json

def test_local_integration():
    """Complete local integration test"""
    kernel = ExecutionKernel("local_developer")
    kernel.start()
    
    try:
        # Build demo
        print("1️⃣ Building demo instance...")
        orchestrator = DemoOrchestrator()
        orchestrator.build()
        kernel.track_event("demo_built")
        kernel.track_feature("demo_orchestration")
        
        # Test availability
        print("2️⃣ Testing Availability API...")
        availability = orchestrator.integration.get_availability("SOLAR-PANEL-400W", "EU")
        assert availability["status"] == "success"
        kernel.track_event("availability_tested", {"quantity": availability["data"]["quantity_available"]})
        kernel.track_feature("availability_api")
        
        # Test pricing
        print("3️⃣ Testing Pricing API...")
        pricing = orchestrator.integration.get_pricing("SOLAR-PANEL-400W", "SHOPIFY-CUST-7001112223334", 5)
        assert pricing["status"] == "success"
        kernel.track_event("pricing_tested", {"total": pricing["data"]["total_price"]})
        kernel.track_feature("pricing_api")
        
        # Test webhook
        print("4️⃣ Testing Webhook Handler...")
        order_data = {
            "id": 5001234567890,
            "customer": {"id": 7001112223334, "email": "test@local.com"},
            "line_items": [{"sku": "SOLAR-PANEL-400W", "quantity": 5, "price": "254.99"}]
        }
        webhook = orchestrator.shopify.emit_order_paid_event(order_data)
        result = orchestrator.integration.handle_webhook(webhook)
        assert result["status"] == "success"
        kernel.track_event("webhook_tested", {"so_id": result["sales_order_id"]})
        kernel.track_feature("webhook_handler")
        
        # End
        kernel.end(success=True, summary="All local tests passed")
        kernel.print_summary()
        
        print("\n✅ LOCAL INTEGRATION TEST PASSED")
        
    except Exception as e:
        kernel.track_error(str(e))
        kernel.end(success=False, summary=f"Test failed: {str(e)}")
        kernel.print_summary()
        raise

if __name__ == "__main__":
    test_local_integration()
```

#### Step 2: Run Local Test
```bash
python3 test_local.py
```

#### Step 3: Check Kernel Logs
```bash
# View execution history
cat .kernel/local_developer/executions.jsonl

# View features used
cat .kernel/local_developer/features.json

# View current state
cat .kernel/local_developer/state.json
```

---

## 🐛 TROUBLESHOOTING

### **Issue: Import Errors**
```bash
# Problem: "ModuleNotFoundError: No module named 'kernel'"
# Solution: Ensure kernel.py is in project root
ls -la kernel.py

# If missing:
# - Verify file exists from the deliverables
# - Check PYTHONPATH includes current directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### **Issue: Tests Failing**
```bash
# Problem: "9 passed, X failed"
# Solution: Ensure all dependencies are installed
pip install -r requirements.txt --upgrade

# Verify Python version
python3 --version  # Should be 3.9+

# Run individual test to see details
python3 -c "from demo_test_suite import test_availability_api; test_availability_api()"
```

### **Issue: Type Errors in IDE**
```bash
# Problem: Pylance showing type errors
# Solution: Ensure all files have proper type annotations

# Check specific file
python3 -m py_compile day_agent.py

# All files should compile without syntax errors
find . -name "*.py" -exec python3 -m py_compile {} \;
```

### **Issue: Kernel Not Tracking**
```bash
# Problem: .kernel/ directory not created
# Solution: Check write permissions in project directory

# Test write access
touch .kernel_test.txt
rm .kernel_test.txt

# Verify kernel initialization
python3 << 'PYEOF'
from kernel import ExecutionKernel
k = ExecutionKernel("test")
print(f"✅ Kernel initialized: {k.KERNEL_DIR}")
PYEOF
```

---

## 📞 SUPPORT & MAINTENANCE

### **Getting Help**

#### Documentation
- **Quick Start**: [DEMO_QUICK_START.md](DEMO_QUICK_START.md)
- **Executive Report**: [DEMO_INSTANCE_REPORT.md](DEMO_INSTANCE_REPORT.md)
- **Completion Summary**: [DEMO_COMPLETION_SUMMARY.md](DEMO_COMPLETION_SUMMARY.md)
- **Navigation**: [INDEX.md](INDEX.md)

#### Code
- **Main Implementation**: demo_instance_builder.py
- **Tests**: demo_test_suite.py
- **Configuration**: demo_config.py
- **Kernel**: kernel.py

#### Commands
```bash
# View all available commands
python3 demo_instance_builder.py --help
python3 demo_test_suite.py --help
python3 demo_config.py --help

# Generate validation report
python3 demo_validation_report.py

# View kernel report for an agent
python3 -c "from kernel import print_kernel_report; print_kernel_report('day_agent')"
```

### **Maintenance**

#### Regular Checks
```bash
# Weekly: Verify all tests still pass
python3 demo_test_suite.py

# Weekly: Check kernel logs for errors
find .kernel -name "executions.jsonl" -exec tail -5 {} \;

# Monthly: Review execution statistics
python3 << 'PYEOF'
from kernel import ExecutionKernel
for agent in ["day_agent", "erp_agent", "production-service"]:
    try:
        kernel = ExecutionKernel(agent)
        stats = kernel.get_feature_stats()
        print(f"\n{agent}: {stats['total_features']} features, {stats['total_uses']} uses")
    except:
        pass
PYEOF
```

#### Updating
```bash
# Pull latest changes
git pull origin main

# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Run full test suite
python3 demo_test_suite.py

# Verify kernel still works
python3 -c "from kernel import ExecutionKernel; print('✅ Kernel ready')"
```

---

## ✅ VERIFICATION CHECKLIST

After setup, verify everything works:

- [ ] Python 3.9+ installed and active
- [ ] Virtual environment created and activated
- [ ] All dependencies installed from requirements.txt
- [ ] kernel.py present in project root
- [ ] Demo instance builds without errors: `python3 demo_instance_builder.py --insights`
- [ ] All 9 tests pass: `python3 demo_test_suite.py`
- [ ] Validation report generates: `python3 demo_validation_report.py`
- [ ] INDEX.md, DEMO_QUICK_START.md, and other docs are readable
- [ ] .kernel directory created and logs being recorded
- [ ] All agents (day_agent, copilot_bot) have kernel imports

---

## 🎯 NEXT STEPS

1. ✅ **Complete this setup** (you are here)
2. ✅ **Run the demo** and verify all tests pass
3. ✅ **Review documentation** to understand the architecture
4. ✅ **Check kernel logs** to see execution tracking
5. 📅 **Schedule Phase 2 kickoff** for production integration
6. 📅 **Plan real Odoo/Shopify credentials** setup
7. 📅 **Deploy to staging** with real integrations

---

**Questions?** See [INDEX.md](INDEX.md) for complete navigation guide.

**Status**: ✅ READY FOR SETUP & INTEGRATION

**Version**: 1.0 | Date: February 2, 2026
