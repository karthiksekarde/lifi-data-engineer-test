# 🏗️ Data Engineering Take-Home Challenge

## Challenge Overview

**Repository**: `lifi-data-engineer-test`  
**Time Commitment**: 4-6 hours  
**Timeline**: 1 week to complete  
**Submission**: Fork repository, create solution branch, submit via PR  

---

## 🎯 Business Scenario

FastCommerce is a growing e-commerce platform processing thousands of orders daily across web, mobile, and API channels. They need a robust data pipeline that can:

- **Handle real-time order processing** with exactly-once guarantees
- **Process batch inventory updates** with change data capture
- **Generate business reports** within 15 minutes of day end
- **Detect and alert on data quality issues** automatically
- **Support 10x growth** in data volume

### Success Metrics
- Process 10,000+ orders per day reliably
- Generate business reports within 15 minutes of day end
- Detect and alert on data quality issues automatically
- Support 10x growth in data volume

---

## 📊 Technical Requirements

| **Part** | **Weight** | **Requirements** |
|----------|------------|------------------|
| **Data Pipeline** | **40%** | Streaming orders, batch inventory, catalog enrichment, schema evolution |
| **Data Quality & Monitoring** | **25%** | Validation, anomaly detection, monitoring, alerting |
| **Analytics & Reporting** | **25%** | Revenue reports, customer insights, inventory analysis, operational metrics |
| **Production Readiness** | **10%** | Scalability, deployment, security, failure recovery |

### Part 1: Data Pipeline (40%)
Build a pipeline that:
- Ingests streaming order data (simulate real-time processing)
- Processes batch inventory updates
- Enriches orders with product catalog data
- Handles schema evolution and data validation
- Stores both raw and processed data

**Key Considerations:**
- How do you ensure exactly-once processing?
- What happens when data arrives late or out of order?
- How do you handle schema changes gracefully?

### Part 2: Data Quality & Monitoring (25%)
Implement quality checks and monitoring for:
- Data completeness (missing required fields)
- Business rule validation (order totals, valid product IDs)
- Anomaly detection (unusual patterns, spikes)
- Pipeline health monitoring (throughput, latency, errors)

**Key Considerations:**
- What constitutes "bad" data and how do you handle it?
- How do you monitor pipeline performance?
- What alerts would you set up for production?

### Part 3: Analytics & Reporting (25%)
Create queries/reports that answer:
- Daily revenue by channel and region
- Top products by sales volume and revenue
- Inventory turnover rates and low-stock alerts
- Customer purchase patterns
- Operational metrics (order processing times, error rates)

**Key Considerations:**
- How do you optimize queries for large datasets?
- What aggregations do you pre-compute vs calculate on demand?
- How do you handle historical vs real-time analytics?

### Part 4: Production Readiness (10%)
Address scalability and operational concerns:
- How does your solution scale with 10x data volume?
- What's your deployment and testing strategy?
- How do you handle failures and recovery?
- What security considerations are important?

---

## 📁 Sample Data Provided

### Dataset Overview
- **1,000 orders** across 30 days (~372KB JSONL file)
- **50 products** with full metadata (~8KB JSON file)
- **50 inventory records** across warehouses (~4KB CSV file)

### Data Formats

#### Orders (JSONL)
```json
{
  "order_id": "ORD-123456",
  "customer_id": "CUST-789",
  "timestamp": "2024-01-15T10:30:00Z",
  "channel": "web",
  "items": [
    {
      "product_id": "PROD-001",
      "quantity": 2,
      "unit_price": 29.99
    }
  ],
  "shipping_address": {
    "country": "US",
    "state": "CA",
    "city": "San Francisco"
  },
  "status": "confirmed"
}
```

#### Inventory Updates (CSV)
```csv
product_id,available_quantity,warehouse_location,last_updated
PROD-001,150,WH-SF,2024-01-15T09:00:00Z
PROD-002,75,WH-NY,2024-01-15T08:45:00Z
```

#### Product Catalog (JSON)
```json
[
  {
    "product_id": "PROD-001",
    "category": "Electronics",
    "brand": "TechCorp",
    "price": 299.99,
    "launch_date": "2023-06-15T00:00:00.000Z",
    "description": "High-performance wireless headphones"
  }
]
```

---

## 🎯 Bonus Challenge: Code Debugging (+10 points)

The `Evaluation-Files/broken_pipeline_code.py` contains intentionally broken code that needs to be:
1. **Debugged and fixed** - identify all bugs and issues
2. **Improved** - add proper error handling and validation
3. **Documented** - explain what was wrong and how you fixed it

---

## 📊 Evaluation Rubric

### Technical Implementation (60 points)

#### Architecture & Design (20 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **18-20 (Excellent)** | Clean, scalable architecture with clear separation of concerns |
| **14-17 (Good)** | Well-structured solution with minor architectural issues |
| **10-13 (Satisfactory)** | Basic structure present but some design problems |
| **0-9 (Needs Improvement)** | Poor architecture, difficult to understand or maintain |

#### Code Quality (20 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **18-20 (Excellent)** | Clean, readable, well-documented code following best practices |
| **14-17 (Good)** | Good code structure with minor style or documentation issues |
| **10-13 (Satisfactory)** | Functional code but inconsistent style or limited documentation |
| **0-9 (Needs Improvement)** | Poor code quality, difficult to read or understand |

#### Data Engineering Practices (20 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **18-20 (Excellent)** | Strong data engineering principles (idempotency, error handling, schema evolution) |
| **14-17 (Good)** | Good practices with minor gaps |
| **10-13 (Satisfactory)** | Basic practices implemented |
| **0-9 (Needs Improvement)** | Poor or missing data engineering practices |

### Problem Solving (25 points)

#### Completeness (15 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **14-15 (Excellent)** | Addresses all requirements thoroughly |
| **11-13 (Good)** | Addresses most requirements well |
| **8-10 (Satisfactory)** | Addresses basic requirements |
| **0-7 (Needs Improvement)** | Missing key requirements |

#### Innovation & Optimization (10 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **9-10 (Excellent)** | Creative solutions, performance optimizations, goes beyond requirements |
| **7-8 (Good)** | Some optimization or creative problem solving |
| **5-6 (Satisfactory)** | Standard approach, minimal optimization |
| **0-4 (Needs Improvement)** | No evidence of optimization or creative thinking |

### Communication (15 points)

#### Documentation (10 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **9-10 (Excellent)** | Comprehensive, clear documentation with setup instructions |
| **7-8 (Good)** | Good documentation with minor gaps |
| **5-6 (Satisfactory)** | Basic documentation present |
| **0-4 (Needs Improvement)** | Poor or missing documentation |

#### Decision Justification (5 points)
| **Score** | **Criteria** |
|-----------|--------------|
| **5 (Excellent)** | Clear explanation of design decisions and trade-offs |
| **4 (Good)** | Most decisions explained |
| **2-3 (Satisfactory)** | Some explanation of key decisions |
| **0-1 (Needs Improvement)** | Little to no justification of decisions |

---

## 🏆 Bonus Points

| **Category** | **Points** | **Criteria** |
|--------------|------------|--------------|
| **Real-time streaming** | +5 | Implements actual streaming (Kafka, etc.) |
| **Comprehensive monitoring** | +3 | Prometheus/Grafana or similar setup |
| **Advanced analytics** | +3 | ML integration, advanced algorithms |
| **Infrastructure as Code** | +2 | Docker, Kubernetes, Terraform |
| **Excellent test coverage** | +2 | Unit tests, integration tests |
| **Code debugging challenge** | +10 | Fixes broken code with improvements |

---

## ⚠️ Red Flags (Automatic Deductions)

| **Issue** | **Deduction** |
|-----------|---------------|
| **Solution doesn't run or has major bugs** | -10 to -20 |
| **No error handling** | -5 |
| **Hardcoded credentials or poor security** | -5 |
| **Plagiarized code without attribution** | -20 |

---

## 📈 Scoring Bands

| **Score Range** | **Assessment** | **Decision** |
|-----------------|----------------|--------------|
| **90-100** | Exceptional candidate | **Strong Hire** |
| **80-89** | Strong candidate | **Likely Hire** |
| **70-79** | Good candidate | **Consider for Hire** |
| **60-69** | Adequate candidate | **Proceed with Caution** |
| **Below 60** | Weak candidate | **Not Recommended** |

---

## 📝 What We're Looking For

### Technical Excellence
- **Scalable Architecture**: Can the solution handle 10x growth?
- **Production Mindset**: Error handling, monitoring, security
- **Data Engineering Best Practices**: Idempotency, schema evolution, data quality
- **Clean Code**: Readable, maintainable, well-documented

### Problem Solving
- **Complete Solution**: Addresses all four main requirements
- **Creative Thinking**: Goes beyond basic requirements
- **Trade-off Analysis**: Understands and documents design decisions
- **Business Understanding**: Translates requirements into technical solutions

### Communication
- **Clear Documentation**: Easy to understand and run
- **Setup Instructions**: Someone else can run your solution
- **Decision Justification**: Explains why choices were made
- **Professional Presentation**: Well-organized, thoughtful submission

---

## 🚀 Technology Guidelines

### Encouraged Technologies
- **Languages**: Python, JavaScript/Node.js, SQL
- **Databases**: PostgreSQL, MySQL, SQLite (for simplicity)
- **Processing**: Pandas, Apache Spark (if relevant)
- **Storage**: Local files, S3-compatible storage
- **Containerization**: Docker (optional but appreciated)

### What We're NOT Looking For
- Complex distributed systems unless justified
- Over-engineered solutions for the scale provided
- Proprietary cloud services (keep it runnable locally)

---

*This challenge tests real-world data engineering skills including pipeline design, data quality, analytics, and production readiness.*
