#!/usr/bin/env python3
"""
FastCommerce Data Engineering Challenge - Automated Submission Reviewer

This script analyzes candidate submissions and provides scoring assistance
based on the evaluation rubric. It checks code quality, completeness,
and generates a structured evaluation report.

Usage:
    python submission_reviewer.py /path/to/candidate/submission
    python submission_reviewer.py --help
"""

import os
import sys
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import ast
import re


class SubmissionReviewer:
    """Automated reviewer for data engineering challenge submissions."""
    
    def __init__(self, submission_path: str):
        self.submission_path = Path(submission_path)
        self.scores = {
            'architecture_design': 0,
            'code_quality': 0,
            'data_engineering_practices': 0,
            'completeness': 0,
            'innovation_optimization': 0,
            'documentation': 0,
            'decision_justification': 0
        }
        self.findings = []
        self.bonus_points = []
        self.red_flags = []
        
    def analyze_submission(self) -> Dict[str, Any]:
        """Run complete analysis of the submission."""
        print(f"🔍 Analyzing submission: {self.submission_path}")
        print("=" * 50)
        
        # Basic structure analysis
        structure_score = self._analyze_structure()
        
        # Code analysis
        code_analysis = self._analyze_code_files()
        
        # Documentation analysis
        doc_analysis = self._analyze_documentation()
        
        # Technical implementation analysis
        tech_analysis = self._analyze_technical_implementation()
        
        # Generate final report
        report = self._generate_report()
        
        return report
    
    def _analyze_structure(self) -> Dict[str, Any]:
        """Analyze project structure and organization."""
        print("📁 Analyzing project structure...")
        
        findings = []
        score_adjustments = 0
        
        # Check if submission exists
        if not self.submission_path.exists():
            self.red_flags.append("Submission path does not exist")
            return {"score": 0, "findings": ["Submission not found"]}
        
        # Get all files
        all_files = list(self.submission_path.rglob("*"))
        py_files = list(self.submission_path.rglob("*.py"))
        sql_files = list(self.submission_path.rglob("*.sql"))
        config_files = list(self.submission_path.rglob("*.yml")) + list(self.submission_path.rglob("*.yaml")) + list(self.submission_path.rglob("*.json"))
        
        findings.append(f"Total files: {len(all_files)}")
        findings.append(f"Python files: {len(py_files)}")
        findings.append(f"SQL files: {len(sql_files)}")
        findings.append(f"Config files: {len(config_files)}")
        
        # Check for essential files
        essential_files = ['README.md', 'requirements.txt']
        for file in essential_files:
            if (self.submission_path / file).exists():
                findings.append(f"✅ Found {file}")
                score_adjustments += 2
            else:
                findings.append(f"❌ Missing {file}")
                score_adjustments -= 1
        
        # Check for good practices
        if (self.submission_path / 'tests').exists() or any('test' in f.name for f in py_files):
            findings.append("✅ Tests found")
            self.bonus_points.append(("Test coverage", 2))
            score_adjustments += 3
        
        if (self.submission_path / 'docker-compose.yml').exists() or (self.submission_path / 'Dockerfile').exists():
            findings.append("✅ Containerization found")
            self.bonus_points.append(("Infrastructure as Code", 2))
            score_adjustments += 2
        
        # Check for organization
        if len(py_files) > 3:  # Multiple files suggests good organization
            findings.append("✅ Modular code structure")
            score_adjustments += 2
        elif len(py_files) == 1:
            findings.append("⚠️  Single file implementation")
            score_adjustments -= 1
        
        self.findings.extend(findings)
        return {"score": max(0, min(10, 5 + score_adjustments)), "findings": findings}
    
    def _analyze_code_files(self) -> Dict[str, Any]:
        """Analyze Python code files for quality and practices."""
        print("🐍 Analyzing Python code...")
        
        py_files = list(self.submission_path.rglob("*.py"))
        if not py_files:
            self.red_flags.append("No Python files found")
            return {"score": 0, "findings": ["No Python code found"]}
        
        findings = []
        total_lines = 0
        total_functions = 0
        total_classes = 0
        has_docstrings = 0
        has_type_hints = 0
        has_error_handling = 0
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                lines = content.split('\n')
                total_lines += len([line for line in lines if line.strip() and not line.strip().startswith('#')])
                
                # Parse AST for analysis
                try:
                    tree = ast.parse(content)
                    
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            total_functions += 1
                            if ast.get_docstring(node):
                                has_docstrings += 1
                            if node.returns or any(arg.annotation for arg in node.args.args):
                                has_type_hints += 1
                        elif isinstance(node, ast.ClassDef):
                            total_classes += 1
                        elif isinstance(node, (ast.Try, ast.ExceptHandler)):
                            has_error_handling += 1
                
                except SyntaxError as e:
                    self.red_flags.append(f"Syntax error in {py_file}: {e}")
                    
            except Exception as e:
                findings.append(f"Error reading {py_file}: {e}")
        
        findings.append(f"Total lines of code: {total_lines}")
        findings.append(f"Functions: {total_functions}")
        findings.append(f"Classes: {total_classes}")
        
        # Calculate quality scores
        code_quality_score = 0
        
        if total_functions > 0:
            docstring_ratio = has_docstrings / total_functions
            type_hint_ratio = has_type_hints / total_functions
            
            findings.append(f"Functions with docstrings: {docstring_ratio:.1%}")
            findings.append(f"Functions with type hints: {type_hint_ratio:.1%}")
            
            if docstring_ratio > 0.7:
                findings.append("✅ Good documentation coverage")
                code_quality_score += 3
            elif docstring_ratio > 0.3:
                findings.append("⚠️  Partial documentation")
                code_quality_score += 1
            
            if type_hint_ratio > 0.5:
                findings.append("✅ Good type hint usage")
                code_quality_score += 2
        
        if has_error_handling > 0:
            findings.append(f"✅ Error handling found ({has_error_handling} instances)")
            code_quality_score += 3
        else:
            findings.append("❌ No error handling found")
            self.red_flags.append("No error handling")
        
        # Check for data engineering patterns
        content_lower = '\n'.join([open(f, 'r').read().lower() for f in py_files])
        
        if 'logging' in content_lower:
            findings.append("✅ Logging implementation found")
            code_quality_score += 2
        
        if any(pattern in content_lower for pattern in ['pandas', 'dataframe', 'sql']):
            findings.append("✅ Data processing libraries found")
            code_quality_score += 2
        
        if any(pattern in content_lower for pattern in ['batch', 'stream', 'pipeline']):
            findings.append("✅ Data pipeline patterns found")
            code_quality_score += 2
        
        self.scores['code_quality'] = min(20, code_quality_score)
        self.findings.extend(findings)
        
        return {"score": self.scores['code_quality'], "findings": findings}
    
    def _analyze_documentation(self) -> Dict[str, Any]:
        """Analyze documentation quality."""
        print("📚 Analyzing documentation...")
        
        findings = []
        doc_score = 0
        
        # Check README
        readme_path = self.submission_path / 'README.md'
        if readme_path.exists():
            with open(readme_path, 'r', encoding='utf-8') as f:
                readme_content = f.read()
            
            readme_length = len(readme_content)
            findings.append(f"README length: {readme_length} characters")
            
            # Check for essential sections
            essential_sections = [
                ('setup', 'Setup/Installation instructions'),
                ('usage', 'Usage instructions'),
                ('architecture', 'Architecture description'),
                ('requirements', 'Requirements/Dependencies')
            ]
            
            for keyword, description in essential_sections:
                if keyword.lower() in readme_content.lower():
                    findings.append(f"✅ {description} found")
                    doc_score += 2
                else:
                    findings.append(f"❌ {description} missing")
            
            if readme_length > 1000:
                findings.append("✅ Comprehensive README")
                doc_score += 3
            elif readme_length > 500:
                findings.append("✅ Adequate README")
                doc_score += 2
            elif readme_length > 100:
                findings.append("⚠️  Basic README")
                doc_score += 1
        else:
            findings.append("❌ No README found")
            self.red_flags.append("No README documentation")
        
        # Check for additional documentation
        doc_files = list(self.submission_path.rglob("*.md"))
        if len(doc_files) > 1:
            findings.append(f"✅ Additional documentation files: {len(doc_files)}")
            doc_score += 2
        
        # Check for inline comments
        py_files = list(self.submission_path.rglob("*.py"))
        total_comments = 0
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    comments = [line for line in lines if line.strip().startswith('#')]
                    total_comments += len(comments)
            except:
                pass
        
        if total_comments > 20:
            findings.append(f"✅ Good inline documentation ({total_comments} comments)")
            doc_score += 2
        elif total_comments > 5:
            findings.append(f"⚠️  Some inline documentation ({total_comments} comments)")
            doc_score += 1
        
        self.scores['documentation'] = min(10, doc_score)
        self.findings.extend(findings)
        
        return {"score": self.scores['documentation'], "findings": findings}
    
    def _analyze_technical_implementation(self) -> Dict[str, Any]:
        """Analyze technical implementation against requirements."""
        print("⚙️  Analyzing technical implementation...")
        
        findings = []
        
        # Check for the four main parts
        parts_score = 0
        
        # Part 1: Data Pipeline (40%)
        pipeline_indicators = ['pipeline', 'process', 'ingest', 'batch', 'stream']
        if self._check_implementation_indicators(pipeline_indicators):
            findings.append("✅ Data pipeline implementation found")
            parts_score += 10
            self.scores['completeness'] += 4
        
        # Part 2: Data Quality (25%)
        quality_indicators = ['valid', 'quality', 'check', 'monitor', 'alert']
        if self._check_implementation_indicators(quality_indicators):
            findings.append("✅ Data quality implementation found")
            parts_score += 8
            self.scores['completeness'] += 3
        
        # Part 3: Analytics (25%)
        analytics_indicators = ['report', 'analytic', 'query', 'aggregate', 'metric']
        if self._check_implementation_indicators(analytics_indicators):
            findings.append("✅ Analytics implementation found")
            parts_score += 8
            self.scores['completeness'] += 3
        
        # Part 4: Production Readiness (10%)
        production_indicators = ['deploy', 'scale', 'config', 'docker', 'test']
        if self._check_implementation_indicators(production_indicators):
            findings.append("✅ Production readiness features found")
            parts_score += 4
            self.scores['completeness'] += 2
        
        # Check for advanced features
        if self._check_implementation_indicators(['kafka', 'streaming', 'real-time']):
            findings.append("✅ Real-time streaming implementation")
            self.bonus_points.append(("Real-time streaming", 5))
        
        if self._check_implementation_indicators(['prometheus', 'grafana', 'monitoring']):
            findings.append("✅ Comprehensive monitoring")
            self.bonus_points.append(("Comprehensive monitoring", 3))
        
        if self._check_implementation_indicators(['ml', 'machine learning', 'anomaly']):
            findings.append("✅ Advanced analytics/ML")
            self.bonus_points.append(("Advanced analytics", 3))
        
        # Architecture analysis
        arch_score = 0
        if self._has_modular_structure():
            findings.append("✅ Modular architecture")
            arch_score += 5
        
        if self._has_separation_of_concerns():
            findings.append("✅ Good separation of concerns")
            arch_score += 5
        
        if self._has_configuration_management():
            findings.append("✅ Configuration management")
            arch_score += 3
        
        self.scores['architecture_design'] = min(20, arch_score + 5)
        self.scores['completeness'] = min(15, self.scores['completeness'])
        
        # Data engineering practices
        practices_score = 0
        if self._check_implementation_indicators(['idempotent', 'exactly-once', 'dedup']):
            findings.append("✅ Idempotency considerations")
            practices_score += 5
        
        if self._check_implementation_indicators(['schema', 'evolution', 'validation']):
            findings.append("✅ Schema evolution handling")
            practices_score += 5
        
        if self._check_implementation_indicators(['retry', 'backoff', 'recovery']):
            findings.append("✅ Error recovery mechanisms")
            practices_score += 5
        
        self.scores['data_engineering_practices'] = min(20, practices_score + 5)
        
        self.findings.extend(findings)
        return {"findings": findings}
    
    def _check_implementation_indicators(self, indicators: List[str]) -> bool:
        """Check if implementation contains indicators of specific functionality."""
        py_files = list(self.submission_path.rglob("*.py"))
        all_content = ""
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    all_content += f.read().lower()
            except:
                continue
        
        # Also check README and other docs
        doc_files = list(self.submission_path.rglob("*.md"))
        for doc_file in doc_files:
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    all_content += f.read().lower()
            except:
                continue
        
        return any(indicator in all_content for indicator in indicators)
    
    def _has_modular_structure(self) -> bool:
        """Check if the code has modular structure."""
        py_files = list(self.submission_path.rglob("*.py"))
        return len(py_files) >= 3
    
    def _has_separation_of_concerns(self) -> bool:
        """Check for separation of concerns in the code."""
        py_files = list(self.submission_path.rglob("*.py"))
        
        # Look for different types of files
        file_types = set()
        for py_file in py_files:
            name = py_file.name.lower()
            if any(keyword in name for keyword in ['config', 'settings']):
                file_types.add('config')
            elif any(keyword in name for keyword in ['pipeline', 'process']):
                file_types.add('pipeline')
            elif any(keyword in name for keyword in ['model', 'schema']):
                file_types.add('model')
            elif any(keyword in name for keyword in ['util', 'helper']):
                file_types.add('utility')
        
        return len(file_types) >= 2
    
    def _has_configuration_management(self) -> bool:
        """Check for configuration management."""
        config_files = [
            'config.py', 'settings.py', 'config.yml', 'config.yaml',
            '.env', 'requirements.txt'
        ]
        
        return any((self.submission_path / config_file).exists() for config_file in config_files)
    
    def _calculate_final_scores(self) -> Dict[str, int]:
        """Calculate final scores based on analysis."""
        # Innovation score based on bonus points and advanced features
        innovation_score = min(10, len(self.bonus_points) * 2)
        self.scores['innovation_optimization'] = innovation_score
        
        # Decision justification based on documentation quality
        if self.scores['documentation'] >= 8:
            self.scores['decision_justification'] = 5
        elif self.scores['documentation'] >= 5:
            self.scores['decision_justification'] = 3
        else:
            self.scores['decision_justification'] = 1
        
        return self.scores
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive evaluation report."""
        self._calculate_final_scores()
        
        # Calculate totals
        technical_total = (
            self.scores['architecture_design'] + 
            self.scores['code_quality'] + 
            self.scores['data_engineering_practices']
        )
        
        problem_solving_total = (
            self.scores['completeness'] + 
            self.scores['innovation_optimization']
        )
        
        communication_total = (
            self.scores['documentation'] + 
            self.scores['decision_justification']
        )
        
        base_total = technical_total + problem_solving_total + communication_total
        bonus_total = sum(points for _, points in self.bonus_points)
        red_flag_deductions = len(self.red_flags) * 5  # 5 points per red flag
        
        final_score = base_total + bonus_total - red_flag_deductions
        
        # Determine recommendation
        if final_score >= 90:
            recommendation = "Strong Hire"
            band = "Exceptional"
        elif final_score >= 80:
            recommendation = "Likely Hire"
            band = "Strong"
        elif final_score >= 70:
            recommendation = "Consider for Hire"
            band = "Good"
        elif final_score >= 60:
            recommendation = "Proceed with Caution"
            band = "Adequate"
        else:
            recommendation = "Not Recommended"
            band = "Weak"
        
        report = {
            'submission_path': str(self.submission_path),
            'analysis_timestamp': datetime.now().isoformat(),
            'scores': {
                'technical_implementation': {
                    'architecture_design': self.scores['architecture_design'],
                    'code_quality': self.scores['code_quality'],
                    'data_engineering_practices': self.scores['data_engineering_practices'],
                    'subtotal': technical_total,
                    'max_points': 60
                },
                'problem_solving': {
                    'completeness': self.scores['completeness'],
                    'innovation_optimization': self.scores['innovation_optimization'],
                    'subtotal': problem_solving_total,
                    'max_points': 25
                },
                'communication': {
                    'documentation': self.scores['documentation'],
                    'decision_justification': self.scores['decision_justification'],
                    'subtotal': communication_total,
                    'max_points': 15
                }
            },
            'bonus_points': self.bonus_points,
            'red_flags': self.red_flags,
            'final_score': final_score,
            'recommendation': recommendation,
            'band': band,
            'findings': self.findings
        }
        
        return report


def print_report(report: Dict[str, Any]) -> None:
    """Print formatted evaluation report."""
    print("\n" + "=" * 60)
    print("🎯 FASTCOMMERCE DATA ENGINEERING CHALLENGE EVALUATION")
    print("=" * 60)
    
    print(f"\n📁 Submission: {report['submission_path']}")
    print(f"📅 Analysis Date: {report['analysis_timestamp']}")
    
    print(f"\n🏆 FINAL SCORE: {report['final_score']}/100")
    print(f"📊 Assessment: {report['band']} Candidate")
    print(f"✅ Recommendation: {report['recommendation']}")
    
    print("\n📋 DETAILED SCORES:")
    print("-" * 40)
    
    scores = report['scores']
    
    print("Technical Implementation (60 points):")
    tech = scores['technical_implementation']
    print(f"  • Architecture & Design: {tech['architecture_design']}/20")
    print(f"  • Code Quality: {tech['code_quality']}/20")
    print(f"  • Data Engineering Practices: {tech['data_engineering_practices']}/20")
    print(f"  • Subtotal: {tech['subtotal']}/60")
    
    print("\nProblem Solving (25 points):")
    ps = scores['problem_solving']
    print(f"  • Completeness: {ps['completeness']}/15")
    print(f"  • Innovation & Optimization: {ps['innovation_optimization']}/10")
    print(f"  • Subtotal: {ps['subtotal']}/25")
    
    print("\nCommunication (15 points):")
    comm = scores['communication']
    print(f"  • Documentation: {comm['documentation']}/10")
    print(f"  • Decision Justification: {comm['decision_justification']}/5")
    print(f"  • Subtotal: {comm['subtotal']}/15")
    
    if report['bonus_points']:
        print(f"\n🎁 BONUS POINTS:")
        for category, points in report['bonus_points']:
            print(f"  • {category}: +{points}")
        total_bonus = sum(points for _, points in report['bonus_points'])
        print(f"  • Total Bonus: +{total_bonus}")
    
    if report['red_flags']:
        print(f"\n⚠️  RED FLAGS:")
        for flag in report['red_flags']:
            print(f"  • {flag}")
    
    print(f"\n📝 KEY FINDINGS:")
    print("-" * 40)
    for finding in report['findings'][-10:]:  # Show last 10 findings
        print(f"  • {finding}")
    
    print(f"\n🎯 NEXT STEPS:")
    if report['final_score'] >= 80:
        print("  • Schedule system design interview")
        print("  • Focus on scaling and architecture challenges")
    elif report['final_score'] >= 60:
        print("  • Schedule technical deep-dive interview")
        print("  • Discuss implementation decisions and trade-offs")
    else:
        print("  • Provide constructive feedback")
        print("  • Consider if candidate shows potential for growth")


def save_report(report: Dict[str, Any], output_file: str) -> None:
    """Save report to JSON file."""
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    print(f"\n💾 Report saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="FastCommerce Data Engineering Challenge - Submission Reviewer"
    )
    parser.add_argument(
        'submission_path',
        help='Path to candidate submission directory'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file for JSON report (optional)'
    )
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress detailed output'
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.submission_path):
        print(f"❌ Error: Submission path '{args.submission_path}' does not exist")
        sys.exit(1)
    
    # Run analysis
    reviewer = SubmissionReviewer(args.submission_path)
    report = reviewer.analyze_submission()
    
    # Print report
    if not args.quiet:
        print_report(report)
    
    # Save report if requested
    if args.output:
        save_report(report, args.output)
    else:
        # Auto-generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        candidate_name = Path(args.submission_path).name
        output_file = f"evaluation_{candidate_name}_{timestamp}.json"
        save_report(report, output_file)
    
    # Exit with appropriate code
    if report['final_score'] >= 70:
        sys.exit(0)  # Success
    else:
        sys.exit(1)  # Below threshold


if __name__ == "__main__":
    main()
