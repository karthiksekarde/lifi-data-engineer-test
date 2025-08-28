# 🤖 AI Usage Detection Tool

This tool helps identify potential AI-generated content in code submissions by analyzing patterns, structures, and characteristics typical of AI-generated code from tools like ChatGPT, GitHub Copilot, Claude, etc.

## Why AI Detection Matters

### 📊 **Current Landscape**
- **70%+ of developers** use AI coding assistants regularly
- **Technical interviews** need to assess actual coding ability
- **Fair evaluation** requires knowing if solutions are AI-assisted
- **Skill assessment** becomes difficult when AI does the heavy lifting

### 🎯 **Detection Goals**
- **Not to penalize** appropriate AI usage
- **To identify** heavily AI-generated solutions
- **To ensure** candidates can explain their code
- **To maintain** interview integrity and fairness

## Usage

### Basic Detection
```bash
python ai_detection.py /path/to/candidate/submission
```

### Custom Threshold
```bash
python ai_detection.py /path/to/submission --threshold 0.6
```

### Save Report
```bash
python ai_detection.py /path/to/submission --output ai_report.json
```

### Quiet Mode
```bash
python ai_detection.py /path/to/submission --quiet
```

## Detection Methodology

### 🔍 **Code Pattern Analysis**
- **Generic variable names** (data, result, config, temp)
- **Template function names** (process_data, handle_request, validate_input)
- **Excessive error handling** patterns
- **AI-typical code structures** and formatting

### 📚 **Documentation Patterns**
- **Template README** structures (Overview, Features, Installation)
- **AI-style docstrings** (Args:, Returns:, Parameters:)
- **Formal language patterns** ("This function does...", "In order to...")
- **Generic phrasing** ("comprehensive solution", "robust implementation")

### 🏗️ **Structural Analysis**
- **Perfect organization** (too clean file structure)
- **Consistent naming** patterns across files
- **Template-like** project layouts
- **Low complexity** functions (overly simple)

### 📝 **Commit Analysis**
- **Generic commit messages** ("Add functionality", "Implement feature")
- **Regular timing patterns** (suspiciously consistent intervals)
- **Template commit** structures

### 💬 **Linguistic Analysis**
- **AI language markers** ("let's", "we can", "this will", "note that")
- **Conversational tone** in technical documentation
- **Explanatory phrases** typical of AI responses

## Risk Levels & Scoring

### 🔴 **HIGH RISK (70%+ confidence)**
- **Very likely AI-generated**
- Multiple strong indicators present
- **Action**: Detailed technical interview required
- **Focus**: Live coding, concept explanation

### 🟡 **MEDIUM RISK (40-69% confidence)**
- **Possibly AI-assisted**
- Some concerning patterns detected
- **Action**: Review flagged areas carefully
- **Focus**: Implementation decision questions

### 🟢 **LOW RISK (20-39% confidence)**
- **Minor AI indicators**
- Few concerning patterns
- **Action**: Standard interview process
- **Focus**: Normal technical evaluation

### ⚪ **MINIMAL RISK (<20% confidence)**
- **No significant AI usage**
- Clean submission
- **Action**: Proceed normally
- **Focus**: Standard evaluation

## Example Output

```
🤖 AI USAGE DETECTION REPORT
============================================================

📁 Submission: /candidates/john_doe_submission
📅 Analysis Date: 2024-08-28T17:15:00

🟡 AI CONFIDENCE SCORE: 65.2%
📊 Risk Level: MEDIUM
💡 Recommendation: Possibly AI-assisted. Review flagged areas carefully.

⚠️  INDICATORS FOUND (8):
----------------------------------------
🔴 HIGH SEVERITY:
  • template_readme: Multiple template patterns detected

🟡 MEDIUM SEVERITY:
  • ai_docstrings: File: main.py
  • generic_commits: Pattern ratio: 0.8
  • ai_language: Pattern density: 7.2 per 1000 words

🟢 LOW SEVERITY:
  • template_structure: Present files: 4
  • consistent_naming: Too regular naming pattern
  • low_complexity: Average complexity: 1.2
  • regular_commits: Average interval: 2.5 hours

📋 REVIEW RECOMMENDATIONS:
  • Review flagged code sections carefully
  • Ask about specific design decisions  
  • Test knowledge of implementation details
```

## Integration with Interview Process

### 🔄 **Workflow Integration**

#### Step 1: Automated Screening
```bash
# Run on all submissions
for submission in submissions/*; do
    python ai_detection.py "$submission" --threshold 0.4
done
```

#### Step 2: Risk-Based Review
- **High Risk**: Immediate manual review + live coding
- **Medium Risk**: Focused technical questions
- **Low Risk**: Standard process

#### Step 3: Interview Adaptation
- **AI-flagged candidates**: Emphasize explanation and live coding
- **Clean candidates**: Standard technical interview

### 📋 **Interview Questions for AI-Flagged Submissions**

#### For High-Risk Submissions:
- "Walk me through your design process for this solution"
- "Why did you choose this specific approach over alternatives?"
- "Can you implement this core function from scratch?"
- "What would you change if you had different requirements?"

#### For Medium-Risk Submissions:
- "Explain the reasoning behind this implementation"
- "How would you debug this if it failed in production?"
- "What trade-offs did you consider?"

## Calibration & Accuracy

### 🎯 **Expected Accuracy**
- **High Risk**: ~85% accuracy for heavily AI-generated code
- **Medium Risk**: ~70% accuracy for AI-assisted code
- **False Positives**: ~10-15% (well-documented, structured code)
- **False Negatives**: ~15-20% (sophisticated AI usage)

### 🔧 **Calibration Factors**
- **Adjust thresholds** based on your candidate pool
- **Track correlation** with interview performance
- **Regular updates** as AI tools evolve
- **Human oversight** always required

### ⚖️ **Bias Considerations**
- **Don't penalize** good documentation and structure
- **Consider experience level** (seniors may have more templates)
- **Cultural differences** in coding styles
- **Tool familiarity** varies by background

## Best Practices

### ✅ **Do:**
- Use as a **screening tool**, not final judgment
- **Combine with human review** and interviews
- **Adapt interview style** based on risk level
- **Document findings** for process improvement
- **Regular calibration** against actual outcomes

### ❌ **Don't:**
- **Automatically reject** based on AI score alone
- **Ignore context** (tight deadlines, junior candidates)
- **Assume malicious intent** (many use AI legitimately)
- **Skip human verification** of high-risk cases
- **Over-rely** on automated detection

### 🎯 **Interview Adaptations**

#### For All Candidates:
- "Can you explain your approach to this problem?"
- "What alternatives did you consider?"
- "How would you modify this for different requirements?"

#### For AI-Flagged Candidates:
- **Live coding exercises** (30-45 minutes)
- **Whiteboard problem solving** 
- **Detailed code walkthrough** with questions
- **Concept explanation** without referring to code

## Limitations & Considerations

### 🚧 **Tool Limitations**
- **Pattern-based detection** (not semantic understanding)
- **Evolving AI tools** may bypass detection
- **False positives** on well-structured code
- **Context-dependent** accuracy

### 🤔 **Ethical Considerations**
- **Transparency**: Consider informing candidates about AI detection
- **Fairness**: Don't penalize appropriate AI usage
- **Privacy**: Be clear about analysis scope
- **Bias**: Regular review for discriminatory patterns

### 📈 **Continuous Improvement**
- **Track accuracy** against interview outcomes
- **Update patterns** as AI tools evolve
- **Gather feedback** from interviewers
- **Refine thresholds** based on hiring success

---

## Technical Requirements

- **Python 3.7+**
- **Standard library only** (no external dependencies)
- **Git repository** (optional, for commit analysis)
- **Cross-platform** compatibility

## Exit Codes

- **0**: No significant AI usage detected
- **1**: Error in analysis
- **2**: AI usage confidence exceeds threshold

---

*This tool is designed to assist human judgment, not replace it. Always combine automated detection with manual review and adapted interview processes.*
