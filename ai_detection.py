#!/usr/bin/env python3
"""
AI Usage Detection Tool for Code Submissions

This tool analyzes code submissions to detect potential AI-generated content
by looking for common patterns, structures, and characteristics typical of
AI-generated code from tools like ChatGPT, Copilot, Claude, etc.

Usage:
    python ai_detection.py /path/to/submission
    python ai_detection.py --help
"""

import os
import sys
import json
import argparse
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple
from collections import Counter
import ast


class AIDetector:
    """Detects potential AI-generated code in submissions."""
    
    def __init__(self, submission_path: str):
        self.submission_path = Path(submission_path)
        self.ai_indicators = []
        self.confidence_score = 0.0
        self.analysis_results = {}
        
        # Common AI-generated code patterns
        self.ai_patterns = {
            'comments': [
                r'# This function does',
                r'# This method',
                r'# Initialize',
                r'# Create',
                r'# Define',
                r'# Set up',
                r'# Configure',
                r'# Example usage',
                r'# Note:',
                r'# TODO: Add',
                r'# Helper function',
                r'# Utility function',
                r'# Main function',
                r'# Entry point',
            ],
            'docstrings': [
                r'""".*This function.*"""',
                r'""".*This method.*"""',
                r'""".*Args:.*Returns:.*"""',
                r'""".*Parameters:.*Returns:.*"""',
                r'""".*\n\s+Args:',
                r'""".*\n\s+Parameters:',
                r'""".*\n\s+Returns:',
            ],
            'variable_names': [
                r'\bdata\b', r'\bdf\b', r'\bresult\b', r'\bresponse\b',
                r'\bconfig\b', r'\bparams\b', r'\boptions\b', r'\bsettings\b',
                r'\btemp\b', r'\btmp\b', r'\bitem\b', r'\bvalue\b',
                r'\bkey\b', r'\bindex\b', r'\bcounter\b', r'\bi\b', r'\bj\b',
            ],
            'function_names': [
                r'process_data', r'handle_request', r'parse_response',
                r'validate_input', r'format_output', r'create_connection',
                r'setup_logging', r'initialize_config', r'main_function',
                r'helper_function', r'utility_function', r'get_data',
                r'set_data', r'load_data', r'save_data', r'process_file',
            ],
            'generic_patterns': [
                r'if __name__ == "__main__":',
                r'parser = argparse.ArgumentParser\(',
                r'logging.basicConfig\(',
                r'try:\s*\n.*except.*:\s*\n.*pass',
                r'# Add your code here',
                r'# Implement.*here',
                r'# Your implementation goes here',
                r'raise NotImplementedError',
            ]
        }
        
        # AI-typical code structures
        self.ai_structures = [
            'excessive_error_handling',
            'generic_variable_names',
            'over_commenting',
            'template_patterns',
            'perfect_formatting',
            'academic_style_comments',
            'chatgpt_signatures',
        ]
    
    def analyze_submission(self) -> Dict[str, Any]:
        """Run complete AI detection analysis."""
        print(f"🤖 Analyzing submission for AI usage: {self.submission_path}")
        print("=" * 50)
        
        if not self.submission_path.exists():
            return {"error": "Submission path does not exist"}
        
        # Analyze different aspects
        self._analyze_code_patterns()
        self._analyze_documentation_patterns()
        self._analyze_structural_patterns()
        self._analyze_commit_patterns()
        self._analyze_linguistic_patterns()
        
        # Calculate overall confidence
        self._calculate_confidence_score()
        
        # Generate report
        return self._generate_report()
    
    def _analyze_code_patterns(self) -> None:
        """Analyze code for AI-typical patterns."""
        print("🐍 Analyzing code patterns...")
        
        py_files = list(self.submission_path.rglob("*.py"))
        if not py_files:
            return
        
        pattern_matches = {category: 0 for category in self.ai_patterns}
        total_lines = 0
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                lines = content.split('\n')
                total_lines += len(lines)
                
                # Check for AI patterns
                for category, patterns in self.ai_patterns.items():
                    for pattern in patterns:
                        matches = len(re.findall(pattern, content, re.IGNORECASE | re.MULTILINE))
                        pattern_matches[category] += matches
                
                # Analyze AST for structural patterns
                try:
                    tree = ast.parse(content)
                    self._analyze_ast_patterns(tree, py_file.name)
                except SyntaxError:
                    pass
                    
            except Exception as e:
                print(f"Error analyzing {py_file}: {e}")
        
        # Calculate pattern density
        if total_lines > 0:
            for category, count in pattern_matches.items():
                density = count / total_lines * 100
                if density > self._get_threshold(category):
                    self.ai_indicators.append({
                        'type': 'pattern_density',
                        'category': category,
                        'count': count,
                        'density': density,
                        'severity': 'high' if density > self._get_threshold(category) * 2 else 'medium'
                    })
        
        self.analysis_results['code_patterns'] = pattern_matches
    
    def _analyze_ast_patterns(self, tree: ast.AST, filename: str) -> None:
        """Analyze AST for AI-typical structures."""
        
        # Count different node types
        node_counts = Counter()
        function_complexities = []
        class_structures = []
        
        for node in ast.walk(tree):
            node_counts[type(node).__name__] += 1
            
            if isinstance(node, ast.FunctionDef):
                # Analyze function complexity
                complexity = self._calculate_function_complexity(node)
                function_complexities.append(complexity)
                
                # Check for AI-typical function patterns
                if self._is_ai_typical_function(node):
                    self.ai_indicators.append({
                        'type': 'ai_function_pattern',
                        'function': node.name,
                        'file': filename,
                        'severity': 'medium'
                    })
            
            elif isinstance(node, ast.ClassDef):
                # Analyze class structure
                methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                class_structures.append({
                    'name': node.name,
                    'methods': len(methods),
                    'has_init': any(m.name == '__init__' for m in methods)
                })
        
        # Check for AI patterns in structure
        if function_complexities:
            avg_complexity = sum(function_complexities) / len(function_complexities)
            if avg_complexity < 2:  # Very simple functions
                self.ai_indicators.append({
                    'type': 'low_complexity',
                    'avg_complexity': avg_complexity,
                    'file': filename,
                    'severity': 'low'
                })
        
        # Check for template-like class structures
        for cls in class_structures:
            if cls['methods'] > 5 and cls['has_init']:
                # Very structured classes are often AI-generated
                self.ai_indicators.append({
                    'type': 'template_class',
                    'class': cls['name'],
                    'file': filename,
                    'severity': 'medium'
                })
    
    def _calculate_function_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try, ast.With)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _is_ai_typical_function(self, node: ast.FunctionDef) -> bool:
        """Check if function has AI-typical characteristics."""
        
        # Check for generic names
        generic_names = ['process', 'handle', 'parse', 'validate', 'format', 'create', 'setup']
        if any(name in node.name.lower() for name in generic_names):
            return True
        
        # Check for excessive parameter validation
        validation_count = 0
        for child in ast.walk(node):
            if isinstance(child, ast.If):
                # Look for parameter validation patterns
                if isinstance(child.test, ast.Compare):
                    validation_count += 1
        
        if validation_count > len(node.args.args):  # More validations than parameters
            return True
        
        return False
    
    def _analyze_documentation_patterns(self) -> None:
        """Analyze documentation for AI-typical patterns."""
        print("📚 Analyzing documentation patterns...")
        
        # Analyze README
        readme_path = self.submission_path / 'README.md'
        if readme_path.exists():
            try:
                with open(readme_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self._check_readme_patterns(content)
            except Exception as e:
                print(f"Error analyzing README: {e}")
        
        # Analyze docstrings
        py_files = list(self.submission_path.rglob("*.py"))
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self._check_docstring_patterns(content, py_file.name)
            except Exception:
                continue
    
    def _check_readme_patterns(self, content: str) -> None:
        """Check README for AI-generated patterns."""
        
        ai_readme_patterns = [
            r'## Overview\s*\n\s*This project',
            r'## Features\s*\n\s*-.*\n\s*-.*\n\s*-',
            r'## Installation\s*\n\s*```bash',
            r'## Usage\s*\n\s*```python',
            r'## Requirements\s*\n\s*-.*\n\s*-',
            r'## Contributing\s*\n\s*Pull requests are welcome',
            r'## License\s*\n\s*This project is licensed',
        ]
        
        pattern_count = 0
        for pattern in ai_readme_patterns:
            if re.search(pattern, content, re.MULTILINE | re.IGNORECASE):
                pattern_count += 1
        
        if pattern_count >= 4:  # Multiple template patterns
            self.ai_indicators.append({
                'type': 'template_readme',
                'pattern_count': pattern_count,
                'severity': 'high'
            })
        
        # Check for AI-typical phrasing
        ai_phrases = [
            'this project demonstrates',
            'comprehensive solution',
            'robust implementation',
            'scalable architecture',
            'best practices',
            'production-ready',
            'easy to use',
            'highly configurable',
        ]
        
        phrase_count = sum(1 for phrase in ai_phrases if phrase in content.lower())
        if phrase_count >= 3:
            self.ai_indicators.append({
                'type': 'ai_phrasing',
                'phrase_count': phrase_count,
                'severity': 'medium'
            })
    
    def _check_docstring_patterns(self, content: str, filename: str) -> None:
        """Check docstrings for AI patterns."""
        
        # Find all docstrings
        docstring_pattern = r'"""(.*?)"""'
        docstrings = re.findall(docstring_pattern, content, re.DOTALL)
        
        if not docstrings:
            return
        
        ai_docstring_indicators = 0
        
        for docstring in docstrings:
            # Check for AI-typical docstring formats
            if re.search(r'Args:\s*\n.*Returns:\s*\n', docstring, re.MULTILINE):
                ai_docstring_indicators += 1
            
            if re.search(r'Parameters:\s*\n.*Returns:\s*\n', docstring, re.MULTILINE):
                ai_docstring_indicators += 1
            
            # Check for overly formal language
            formal_patterns = [
                'this function',
                'this method',
                'the purpose of',
                'it is used to',
                'in order to',
                'please note that',
            ]
            
            formal_count = sum(1 for pattern in formal_patterns if pattern in docstring.lower())
            if formal_count >= 2:
                ai_docstring_indicators += 1
        
        if ai_docstring_indicators >= len(docstrings) * 0.5:  # 50% of docstrings have AI patterns
            self.ai_indicators.append({
                'type': 'ai_docstrings',
                'file': filename,
                'indicator_ratio': ai_docstring_indicators / len(docstrings),
                'severity': 'medium'
            })
    
    def _analyze_structural_patterns(self) -> None:
        """Analyze overall project structure for AI patterns."""
        print("🏗️ Analyzing structural patterns...")
        
        all_files = list(self.submission_path.rglob("*"))
        py_files = list(self.submission_path.rglob("*.py"))
        
        # Check for template-like structure
        expected_files = ['README.md', 'requirements.txt', 'main.py', 'config.py']
        present_files = sum(1 for f in expected_files if (self.submission_path / f).exists())
        
        if present_files >= 3:
            self.ai_indicators.append({
                'type': 'template_structure',
                'present_files': present_files,
                'severity': 'low'
            })
        
        # Check for perfect organization (too clean)
        if len(py_files) >= 5:
            # Check if all files follow similar naming patterns
            names = [f.stem for f in py_files]
            if self._has_consistent_naming(names):
                self.ai_indicators.append({
                    'type': 'consistent_naming',
                    'severity': 'low'
                })
    
    def _analyze_commit_patterns(self) -> None:
        """Analyze git commit patterns for AI usage indicators."""
        print("📝 Analyzing commit patterns...")
        
        try:
            # Check if we're in a git repository
            import subprocess
            
            # Get commit messages
            result = subprocess.run(
                ['git', 'log', '--pretty=format:%s', '--no-merges'],
                cwd=self.submission_path,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                commit_messages = result.stdout.strip().split('\n')
                self._analyze_commit_messages(commit_messages)
            
            # Get commit timing
            result = subprocess.run(
                ['git', 'log', '--pretty=format:%at', '--no-merges'],
                cwd=self.submission_path,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                timestamps = [int(ts) for ts in result.stdout.strip().split('\n') if ts]
                self._analyze_commit_timing(timestamps)
                
        except Exception:
            # Git analysis failed, skip
            pass
    
    def _analyze_commit_messages(self, messages: List[str]) -> None:
        """Analyze commit messages for AI patterns."""
        
        if not messages:
            return
        
        ai_commit_patterns = [
            r'^Add.*functionality$',
            r'^Implement.*feature$',
            r'^Update.*configuration$',
            r'^Fix.*issue$',
            r'^Initial commit$',
            r'^Add.*documentation$',
            r'^Refactor.*code$',
        ]
        
        pattern_matches = 0
        for message in messages:
            for pattern in ai_commit_patterns:
                if re.match(pattern, message, re.IGNORECASE):
                    pattern_matches += 1
                    break
        
        if len(messages) > 3 and pattern_matches / len(messages) > 0.7:
            self.ai_indicators.append({
                'type': 'generic_commits',
                'pattern_ratio': pattern_matches / len(messages),
                'severity': 'medium'
            })
    
    def _analyze_commit_timing(self, timestamps: List[int]) -> None:
        """Analyze commit timing patterns."""
        
        if len(timestamps) < 3:
            return
        
        # Check for very regular intervals (suspicious)
        intervals = []
        for i in range(1, len(timestamps)):
            intervals.append(timestamps[i-1] - timestamps[i])
        
        if intervals:
            avg_interval = sum(intervals) / len(intervals)
            # Check if commits are too regular (within 10% variance)
            variance = sum((interval - avg_interval) ** 2 for interval in intervals) / len(intervals)
            if variance < (avg_interval * 0.1) ** 2 and len(intervals) >= 5:
                self.ai_indicators.append({
                    'type': 'regular_commits',
                    'avg_interval_hours': avg_interval / 3600,
                    'severity': 'low'
                })
    
    def _analyze_linguistic_patterns(self) -> None:
        """Analyze linguistic patterns in comments and documentation."""
        print("💬 Analyzing linguistic patterns...")
        
        all_text = ""
        
        # Collect all text content
        for file_path in self.submission_path.rglob("*"):
            if file_path.suffix in ['.py', '.md', '.txt']:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        all_text += f.read() + "\n"
                except:
                    continue
        
        if not all_text:
            return
        
        # Check for AI-typical language patterns
        ai_language_indicators = [
            r'\blet\'s\b',
            r'\bwe can\b',
            r'\bwe need to\b',
            r'\bwe should\b',
            r'\bthis will\b',
            r'\bthis allows\b',
            r'\bthis ensures\b',
            r'\bthis provides\b',
            r'\bnote that\b',
            r'\bkeep in mind\b',
            r'\bmake sure to\b',
            r'\bfeel free to\b',
        ]
        
        pattern_count = 0
        for pattern in ai_language_indicators:
            matches = len(re.findall(pattern, all_text, re.IGNORECASE))
            pattern_count += matches
        
        word_count = len(all_text.split())
        if word_count > 100:  # Only analyze if there's sufficient text
            pattern_density = pattern_count / word_count * 1000  # Per 1000 words
            
            if pattern_density > 5:  # More than 5 AI phrases per 1000 words
                self.ai_indicators.append({
                    'type': 'ai_language',
                    'pattern_density': pattern_density,
                    'severity': 'medium'
                })
    
    def _get_threshold(self, category: str) -> float:
        """Get threshold for pattern density by category."""
        thresholds = {
            'comments': 5.0,  # 5% of lines
            'docstrings': 2.0,
            'variable_names': 10.0,
            'function_names': 3.0,
            'generic_patterns': 1.0,
        }
        return thresholds.get(category, 2.0)
    
    def _has_consistent_naming(self, names: List[str]) -> bool:
        """Check if file names follow too consistent a pattern."""
        
        # Check for snake_case consistency
        snake_case_count = sum(1 for name in names if '_' in name and name.islower())
        
        # Check for similar prefixes/suffixes
        prefixes = Counter(name.split('_')[0] for name in names if '_' in name)
        suffixes = Counter(name.split('_')[-1] for name in names if '_' in name)
        
        # If most files follow the same pattern, it might be AI-generated
        if (snake_case_count / len(names) > 0.8 and 
            (max(prefixes.values()) > len(names) * 0.3 or 
             max(suffixes.values()) > len(names) * 0.3)):
            return True
        
        return False
    
    def _calculate_confidence_score(self) -> None:
        """Calculate overall AI confidence score."""
        
        if not self.ai_indicators:
            self.confidence_score = 0.0
            return
        
        # Weight different types of indicators
        weights = {
            'template_readme': 0.3,
            'ai_phrasing': 0.2,
            'ai_docstrings': 0.25,
            'generic_commits': 0.2,
            'ai_language': 0.25,
            'template_structure': 0.1,
            'pattern_density': 0.15,
            'ai_function_pattern': 0.1,
            'template_class': 0.1,
            'consistent_naming': 0.05,
            'regular_commits': 0.05,
            'low_complexity': 0.05,
        }
        
        severity_multipliers = {
            'high': 1.0,
            'medium': 0.7,
            'low': 0.3,
        }
        
        total_score = 0.0
        max_possible = 0.0
        
        for indicator in self.ai_indicators:
            indicator_type = indicator['type']
            severity = indicator.get('severity', 'medium')
            
            weight = weights.get(indicator_type, 0.1)
            multiplier = severity_multipliers[severity]
            
            total_score += weight * multiplier
            max_possible += weight
        
        # Normalize to 0-1 scale
        if max_possible > 0:
            self.confidence_score = min(1.0, total_score / max_possible)
        else:
            self.confidence_score = 0.0
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive AI detection report."""
        
        # Determine risk level
        if self.confidence_score >= 0.7:
            risk_level = "HIGH"
            recommendation = "Very likely AI-generated. Requires detailed review."
        elif self.confidence_score >= 0.4:
            risk_level = "MEDIUM"
            recommendation = "Possibly AI-assisted. Review flagged areas carefully."
        elif self.confidence_score >= 0.2:
            risk_level = "LOW"
            recommendation = "Some AI indicators present. Minor concerns."
        else:
            risk_level = "MINIMAL"
            recommendation = "No significant AI usage detected."
        
        return {
            'submission_path': str(self.submission_path),
            'analysis_timestamp': datetime.now().isoformat(),
            'confidence_score': round(self.confidence_score, 3),
            'risk_level': risk_level,
            'recommendation': recommendation,
            'indicators_found': len(self.ai_indicators),
            'detailed_indicators': self.ai_indicators,
            'analysis_results': self.analysis_results,
        }


def print_report(report: Dict[str, Any]) -> None:
    """Print formatted AI detection report."""
    
    print("\n" + "=" * 60)
    print("🤖 AI USAGE DETECTION REPORT")
    print("=" * 60)
    
    print(f"\n📁 Submission: {report['submission_path']}")
    print(f"📅 Analysis Date: {report['analysis_timestamp']}")
    
    confidence = report['confidence_score']
    risk_level = report['risk_level']
    
    # Color coding for risk levels
    risk_colors = {
        'HIGH': '🔴',
        'MEDIUM': '🟡',
        'LOW': '🟢',
        'MINIMAL': '⚪'
    }
    
    print(f"\n{risk_colors.get(risk_level, '⚪')} AI CONFIDENCE SCORE: {confidence:.1%}")
    print(f"📊 Risk Level: {risk_level}")
    print(f"💡 Recommendation: {report['recommendation']}")
    
    if report['indicators_found'] > 0:
        print(f"\n⚠️  INDICATORS FOUND ({report['indicators_found']}):")
        print("-" * 40)
        
        # Group by severity
        high_severity = [i for i in report['detailed_indicators'] if i.get('severity') == 'high']
        medium_severity = [i for i in report['detailed_indicators'] if i.get('severity') == 'medium']
        low_severity = [i for i in report['detailed_indicators'] if i.get('severity') == 'low']
        
        if high_severity:
            print("🔴 HIGH SEVERITY:")
            for indicator in high_severity:
                print(f"  • {indicator['type']}: {indicator}")
        
        if medium_severity:
            print("🟡 MEDIUM SEVERITY:")
            for indicator in medium_severity:
                print(f"  • {indicator['type']}")
                if 'file' in indicator:
                    print(f"    File: {indicator['file']}")
        
        if low_severity:
            print("🟢 LOW SEVERITY:")
            for indicator in low_severity:
                print(f"  • {indicator['type']}")
    
    else:
        print("\n✅ No significant AI indicators detected.")
    
    print(f"\n📋 REVIEW RECOMMENDATIONS:")
    if confidence >= 0.7:
        print("  • Conduct detailed technical interview")
        print("  • Ask candidate to explain specific implementation choices")
        print("  • Request live coding demonstration")
        print("  • Verify understanding of core concepts")
    elif confidence >= 0.4:
        print("  • Review flagged code sections carefully")
        print("  • Ask about specific design decisions")
        print("  • Test knowledge of implementation details")
    elif confidence >= 0.2:
        print("  • Minor review of flagged areas")
        print("  • Standard interview process")
    else:
        print("  • No additional AI-related concerns")
        print("  • Proceed with standard evaluation")


def save_report(report: Dict[str, Any], output_file: str) -> None:
    """Save AI detection report to JSON file."""
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    print(f"\n💾 AI Detection report saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="AI Usage Detection Tool for Code Submissions"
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
    parser.add_argument(
        '--threshold', '-t',
        type=float,
        default=0.4,
        help='Confidence threshold for flagging (0.0-1.0, default: 0.4)'
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.submission_path):
        print(f"❌ Error: Submission path '{args.submission_path}' does not exist")
        sys.exit(1)
    
    # Run AI detection
    detector = AIDetector(args.submission_path)
    report = detector.analyze_submission()
    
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
        output_file = f"ai_detection_{candidate_name}_{timestamp}.json"
        save_report(report, output_file)
    
    # Exit with appropriate code based on confidence threshold
    if report['confidence_score'] >= args.threshold:
        print(f"\n⚠️  AI usage confidence ({report['confidence_score']:.1%}) exceeds threshold ({args.threshold:.1%})")
        sys.exit(2)  # AI detected
    else:
        sys.exit(0)  # No significant AI usage


if __name__ == "__main__":
    main()
