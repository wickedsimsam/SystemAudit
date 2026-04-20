"""
Report Generator Module
Generate detailed HTML and text reports for system audit results
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from jinja2 import Template

class ReportGenerator:
    """Main report generator class"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.report_template = self._get_html_template()
    
    def generate_report(self, audit_results: Dict[str, Any], output_dir: str = "./reports") -> str:
        """Generate comprehensive HTML report"""
        self.logger.info("Generating system audit report...")
        
        try:
            # Create output directory
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            html_filename = f"system_audit_report_{timestamp}.html"
            json_filename = f"system_audit_data_{timestamp}.json"
            
            html_path = output_path / html_filename
            json_path = output_path / json_filename
            
            # Generate HTML report
            html_content = self._generate_html_report(audit_results)
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Save raw data as JSON
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(audit_results, f, indent=2, default=str)
            
            self.logger.info(f"Report generated: {html_path}")
            return str(html_path)
            
        except Exception as e:
            self.logger.error(f"Report generation failed: {e}")
            raise
    
    def generate_repair_report(self, repair_results: Dict[str, Any], output_dir: str = "./reports") -> str:
        """Generate repair report"""
        self.logger.info("Generating repair report...")
        
        try:
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            html_filename = f"repair_report_{timestamp}.html"
            
            html_path = output_path / html_filename
            
            # Generate repair HTML report
            html_content = self._generate_repair_html_report(repair_results)
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"Repair report generated: {html_path}")
            return str(html_path)
            
        except Exception as e:
            self.logger.error(f"Repair report generation failed: {e}")
            raise
    
    def _generate_html_report(self, audit_results: Dict[str, Any]) -> str:
        """Generate HTML content for audit report"""
        
        # Process data for template
        template_data = {
            'title': 'Windows System Audit Report',
            'timestamp': audit_results.get('timestamp', datetime.now().isoformat()),
            'system_info': audit_results.get('system_info', {}),
            'security_audit': audit_results.get('security_audit', {}),
            'performance_analysis': audit_results.get('performance_analysis', {}),
            'registry_audit': audit_results.get('registry_audit', {}),
            'file_integrity': audit_results.get('file_integrity', {}),
            'issues_found': audit_results.get('issues_found', {}),
            'recommendations': audit_results.get('recommendations', []),
            'summary_stats': self._calculate_summary_stats(audit_results)
        }
        
        template = Template(self.report_template)
        return template.render(**template_data)
    
    def _generate_repair_html_report(self, repair_results: Dict[str, Any]) -> str:
        """Generate HTML content for repair report"""
        
        repair_template = self._get_repair_html_template()
        
        template_data = {
            'title': 'System Repair Report',
            'timestamp': repair_results.get('timestamp', datetime.now().isoformat()),
            'repairs_attempted': repair_results.get('repairs_attempted', []),
            'repairs_successful': repair_results.get('repairs_successful', []),
            'repairs_failed': repair_results.get('repairs_failed', []),
            'reboot_required': repair_results.get('reboot_required', False),
            'warnings': repair_results.get('warnings', []),
            'summary_stats': {
                'total_attempted': len(repair_results.get('repairs_attempted', [])),
                'total_successful': len(repair_results.get('repairs_successful', [])),
                'total_failed': len(repair_results.get('repairs_failed', [])),
                'total_warnings': len(repair_results.get('warnings', []))
            }
        }
        
        template = Template(repair_template)
        return template.render(**template_data)
    
    def _calculate_summary_stats(self, audit_results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate summary statistics"""
        stats = {
            'total_issues': 0,
            'critical_issues': 0,
            'warning_issues': 0,
            'info_issues': 0,
            'health_score': 100,
            'security_score': 100,
            'performance_score': 100
        }
        
        issues_found = audit_results.get('issues_found', {})
        
        # Count issues by severity
        stats['critical_issues'] = len(issues_found.get('critical', []))
        stats['warning_issues'] = len(issues_found.get('warning', []))
        stats['info_issues'] = len(issues_found.get('info', []))
        stats['total_issues'] = stats['critical_issues'] + stats['warning_issues'] + stats['info_issues']
        
        # Calculate health score (simple algorithm)
        stats['health_score'] = max(0, 100 - (stats['critical_issues'] * 10) - (stats['warning_issues'] * 3) - (stats['info_issues'] * 1))
        
        # Calculate component scores
        security_issues = len(audit_results.get('security_audit', {}).get('issues', []))
        stats['security_score'] = max(0, 100 - (security_issues * 5))
        
        performance_issues = len(audit_results.get('performance_analysis', {}).get('performance_issues', []))
        stats['performance_score'] = max(0, 100 - (performance_issues * 3))
        
        return stats
    
    def _get_html_template(self) -> str:
        """Return HTML template for audit report"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }
        
        .card:hover {
            transform: translateY(-5px);
        }
        
        .card h3 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        
        .score {
            font-size: 2.5em;
            font-weight: bold;
            margin: 10px 0;
        }
        
        .score.excellent { color: #28a745; }
        .score.good { color: #17a2b8; }
        .score.warning { color: #ffc107; }
        .score.critical { color: #dc3545; }
        
        .section {
            background: white;
            margin-bottom: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .section-header {
            background: #667eea;
            color: white;
            padding: 20px;
            font-size: 1.4em;
            font-weight: bold;
        }
        
        .section-content {
            padding: 25px;
        }
        
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }
        
        .info-item {
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }
        
        .info-item strong {
            color: #667eea;
            display: block;
            margin-bottom: 5px;
        }
        
        .issues-list {
            list-style: none;
        }
        
        .issue-item {
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 5px;
            border-left: 4px solid;
        }
        
        .issue-item.critical {
            background: #f8d7da;
            border-color: #dc3545;
            color: #721c24;
        }
        
        .issue-item.warning {
            background: #fff3cd;
            border-color: #ffc107;
            color: #856404;
        }
        
        .issue-item.info {
            background: #d1ecf1;
            border-color: #17a2b8;
            color: #0c5460;
        }
        
        .recommendations {
            margin-top: 20px;
        }
        
        .recommendation {
            background: #e7f3ff;
            border: 1px solid #b3d9ff;
            border-radius: 5px;
            padding: 15px;
            margin-bottom: 10px;
        }
        
        .recommendation h4 {
            color: #0066cc;
            margin-bottom: 10px;
        }
        
        .priority {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }
        
        .priority.high { background: #dc3545; color: white; }
        .priority.medium { background: #ffc107; color: #212529; }
        .priority.low { background: #28a745; color: white; }
        
        .progress-bar {
            width: 100%;
            height: 20px;
            background: #e9ecef;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }
        
        .progress-fill {
            height: 100%;
            transition: width 0.3s ease;
        }
        
        .progress-fill.excellent { background: #28a745; }
        .progress-fill.good { background: #17a2b8; }
        .progress-fill.warning { background: #ffc107; }
        .progress-fill.critical { background: #dc3545; }
        
        .table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        
        .table th, .table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        .table th {
            background: #667eea;
            color: white;
            font-weight: bold;
        }
        
        .table tr:hover {
            background: #f8f9fa;
        }
        
        .status-badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
        }
        
        .status-badge.running { background: #d4edda; color: #155724; }
        .status-badge.stopped { background: #f8d7da; color: #721c24; }
        .status-badge.enabled { background: #d4edda; color: #155724; }
        .status-badge.disabled { background: #f8d7da; color: #721c24; }
        
        .footer {
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
        }
        
        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .header h1 {
                font-size: 2em;
            }
            
            .summary-cards {
                grid-template-columns: 1fr;
            }
            
            .info-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <p>Generated on {{ timestamp }}</p>
        </div>
        
        <div class="summary-cards">
            <div class="card">
                <h3>Overall Health Score</h3>
                <div class="score {{ 'excellent' if summary_stats.health_score >= 90 else 'good' if summary_stats.health_score >= 70 else 'warning' if summary_stats.health_score >= 50 else 'critical' }}">
                    {{ summary_stats.health_score }}%
                </div>
                <div class="progress-bar">
                    <div class="progress-fill {{ 'excellent' if summary_stats.health_score >= 90 else 'good' if summary_stats.health_score >= 70 else 'warning' if summary_stats.health_score >= 50 else 'critical' }}" 
                         style="width: {{ summary_stats.health_score }}%"></div>
                </div>
            </div>
            
            <div class="card">
                <h3>Security Score</h3>
                <div class="score {{ 'excellent' if summary_stats.security_score >= 90 else 'good' if summary_stats.security_score >= 70 else 'warning' if summary_stats.security_score >= 50 else 'critical' }}">
                    {{ summary_stats.security_score }}%
                </div>
                <div class="progress-bar">
                    <div class="progress-fill {{ 'excellent' if summary_stats.security_score >= 90 else 'good' if summary_stats.security_score >= 70 else 'warning' if summary_stats.security_score >= 50 else 'critical' }}" 
                         style="width: {{ summary_stats.security_score }}%"></div>
                </div>
            </div>
            
            <div class="card">
                <h3>Performance Score</h3>
                <div class="score {{ 'excellent' if summary_stats.performance_score >= 90 else 'good' if summary_stats.performance_score >= 70 else 'warning' if summary_stats.performance_score >= 50 else 'critical' }}">
                    {{ summary_stats.performance_score }}%
                </div>
                <div class="progress-bar">
                    <div class="progress-fill {{ 'excellent' if summary_stats.performance_score >= 90 else 'good' if summary_stats.performance_score >= 70 else 'warning' if summary_stats.performance_score >= 50 else 'critical' }}" 
                         style="width: {{ summary_stats.performance_score }}%"></div>
                </div>
            </div>
            
            <div class="card">
                <h3>Issues Summary</h3>
                <div style="margin: 15px 0;">
                    <div>Critical: <strong style="color: #dc3545;">{{ summary_stats.critical_issues }}</strong></div>
                    <div>Warnings: <strong style="color: #ffc107;">{{ summary_stats.warning_issues }}</strong></div>
                    <div>Info: <strong style="color: #17a2b8;">{{ summary_stats.info_issues }}</strong></div>
                    <div>Total: <strong>{{ summary_stats.total_issues }}</strong></div>
                </div>
            </div>
        </div>
        
        <!-- System Information -->
        <div class="section">
            <div class="section-header">System Information</div>
            <div class="section-content">
                <div class="info-grid">
                    <div class="info-item">
                        <strong>Operating System</strong>
                        {{ system_info.os.get('name', 'Unknown') }} {{ system_info.os.get('version', '') }}
                    </div>
                    <div class="info-item">
                        <strong>Processor</strong>
                        {{ system_info.os.get('processor', 'Unknown') }} ({{ system_info.hardware.get('cpu_count', 0) }} cores)
                    </div>
                    <div class="info-item">
                        <strong>Total Memory</strong>
                        {{ (system_info.hardware.get('memory_total', 0) / 1073741824) | round(2) }} GB
                    </div>
                    <div class="info-item">
                        <strong>Manufacturer</strong>
                        {{ system_info.hardware.get('manufacturer', 'Unknown') }} {{ system_info.hardware.get('model', '') }}
                    </div>
                </div>
                
                <h4 style="margin-top: 25px; margin-bottom: 15px;">Disk Usage</h4>
                <table class="table">
                    <thead>
                        <tr>
                            <th>Drive</th>
                            <th>Total Size</th>
                            <th>Used Space</th>
                            <th>Free Space</th>
                            <th>Usage %</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for partition in system_info.hardware.get('disk_partitions', []) %}
                        <tr>
                            <td>{{ partition.get('device', 'Unknown') }}</td>
                            <td>{{ (partition.get('total', 0) / 1073741824) | round(2) }} GB</td>
                            <td>{{ (partition.get('used', 0) / 1073741824) | round(2) }} GB</td>
                            <td>{{ (partition.get('free', 0) / 1073741824) | round(2) }} GB</td>
                            <td>
                                <div class="progress-bar" style="width: 100px; display: inline-block;">
                                    <div class="progress-fill {{ 'critical' if partition.get('percent', 0) > 90 else 'warning' if partition.get('percent', 0) > 80 else 'excellent' }}" 
                                         style="width: {{ partition.get('percent', 0) }}%"></div>
                                </div>
                                {{ "%.1f"|format(partition.get('percent', 0)) }}%
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        
        <!-- Security Audit -->
        <div class="section">
            <div class="section-header">Security Audit</div>
            <div class="section-content">
                <div class="info-grid">
                    <div class="info-item">
                        <strong>Windows Firewall</strong>
                        <span class="status-badge {{ 'enabled' if security_audit.get('firewall_status', {}).get('enabled', False) else 'disabled' }}">
                            {{ 'Enabled' if security_audit.get('firewall_status', {}).get('enabled', False) else 'Disabled' }}
                        </span>
                    </div>
                    <div class="info-item">
                        <strong>Windows Update</strong>
                        <span class="status-badge {{ 'enabled' if security_audit.get('windows_updates', {}).get('auto_update_enabled', False) else 'disabled' }}">
                            {{ 'Auto-updates Enabled' if security_audit.get('windows_updates', {}).get('auto_update_enabled', False) else 'Auto-updates Disabled' }}
                        </span>
                    </div>
                    <div class="info-item">
                        <strong>User Accounts</strong>
                        {{ security_audit.get('user_accounts', {}).get('total_accounts', 0) }} total, {{ security_audit.get('user_accounts', {}).get('admin_accounts', 0) }} admins
                    </div>
                    <div class="info-item">
                        <strong>Antivirus</strong>
                        {{ security_audit.antivirus_status.get('product_name', 'Not detected') if security_audit.antivirus_status else 'Not detected' }}
                    </div>
                </div>
                
                {% if security_audit.get('windows_updates', {}).get('issues', []) or security_audit.get('firewall_status', {}).get('issues', []) %}
                <h4 style="margin-top: 25px; margin-bottom: 15px;">Security Issues</h4>
                <ul class="issues-list">
                    {% for issue in security_audit.get('windows_updates', {}).get('issues', []) %}
                    <li class="issue-item critical">{{ issue }}</li>
                    {% endfor %}
                    {% for issue in security_audit.get('firewall_status', {}).get('issues', []) %}
                    <li class="issue-item critical">{{ issue }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
            </div>
        </div>
        
        <!-- Performance Analysis -->
        <div class="section">
            <div class="section-header">Performance Analysis</div>
            <div class="section-content">
                <div class="info-grid">
                    <div class="info-item">
                        <strong>CPU Usage</strong>
                        {{ "%.1f"|format(performance_analysis.get('cpu_usage', {}).get('current_usage', 0)) }}%
                    </div>
                    <div class="info-item">
                        <strong>Memory Usage</strong>
                        {{ "%.1f"|format(performance_analysis.get('memory_usage', {}).get('percent', 0)) }}%
                        ({{ (performance_analysis.get('memory_usage', {}).get('used', 0) / 1073741824) | round(2) }} GB / {{ (performance_analysis.get('memory_usage', {}).get('total', 0) / 1073741824) | round(2) }} GB)
                    </div>
                    <div class="info-item">
                        <strong>Network Connections</strong>
                        {{ performance_analysis.get('network_performance', {}).get('connections', 0) }}
                    </div>
                    <div class="info-item">
                        <strong>Startup Programs</strong>
                        {{ performance_analysis.get('startup_programs', [])|length }}
                    </div>
                </div>
                
                {% if performance_analysis.get('performance_issues', []) %}
                <h4 style="margin-top: 25px; margin-bottom: 15px;">Performance Issues</h4>
                <ul class="issues-list">
                    {% for issue in performance_analysis.get('performance_issues', []) %}
                    <li class="issue-item warning">{{ issue }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
            </div>
        </div>
        
        <!-- Issues Found -->
        {% if issues_found.get('critical', []) or issues_found.get('warning', []) or issues_found.get('info', []) %}
        <div class="section">
            <div class="section-header">Issues Found</div>
            <div class="section-content">
                {% if issues_found.get('critical', []) %}
                <h4 style="color: #dc3545; margin-bottom: 15px;">Critical Issues ({{ issues_found.critical|length }})</h4>
                <ul class="issues-list">
                    {% for issue in issues_found.critical %}
                    <li class="issue-item critical">{{ issue if issue is string else issue.name or issue.description }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
                
                {% if issues_found.get('warning', []) %}
                <h4 style="color: #ffc107; margin-bottom: 15px;">Warnings ({{ issues_found.warning|length }})</h4>
                <ul class="issues-list">
                    {% for issue in issues_found.warning %}
                    <li class="issue-item warning">{{ issue if issue is string else issue.name or issue.description }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
                
                {% if issues_found.get('info', []) %}
                <h4 style="color: #17a2b8; margin-bottom: 15px;">Information ({{ issues_found.info|length }})</h4>
                <ul class="issues-list">
                    {% for issue in issues_found.info %}
                    <li class="issue-item info">{{ issue if issue is string else issue.name or issue.description }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
            </div>
        </div>
        {% endif %}
        
        <!-- Recommendations -->
        {% if recommendations %}
        <div class="section">
            <div class="section-header">Recommendations</div>
            <div class="section-content">
                <div class="recommendations">
                    {% for rec in recommendations %}
                    <div class="recommendation">
                        <h4>{{ rec.description }} <span class="priority {{ rec.priority.lower }}">{{ rec.priority }}</span></h4>
                        <p><strong>Category:</strong> {{ rec.category }}</p>
                        <p><strong>Action:</strong> {{ rec.action }}</p>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>
        {% endif %}
        
        <div class="footer">
            <p>Report generated by Windows System Audit Tool</p>
            <p>This report provides a comprehensive analysis of your system's health, security, and performance.</p>
        </div>
    </div>
</body>
</html>
        """
    
    def _get_repair_html_template(self) -> str:
        """Return HTML template for repair report"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .card h3 {
            color: #28a745;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        
        .card .number {
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
        }
        
        .section {
            background: white;
            margin-bottom: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .section-header {
            background: #28a745;
            color: white;
            padding: 20px;
            font-size: 1.4em;
            font-weight: bold;
        }
        
        .section-content {
            padding: 25px;
        }
        
        .repair-list {
            list-style: none;
        }
        
        .repair-item {
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 5px;
            border-left: 4px solid;
        }
        
        .repair-item.success {
            background: #d4edda;
            border-color: #28a745;
            color: #155724;
        }
        
        .repair-item.failed {
            background: #f8d7da;
            border-color: #dc3545;
            color: #721c24;
        }
        
        .repair-item.warning {
            background: #fff3cd;
            border-color: #ffc107;
            color: #856404;
        }
        
        .reboot-notice {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 5px;
            padding: 20px;
            margin-bottom: 20px;
            text-align: center;
        }
        
        .reboot-notice h3 {
            color: #856404;
            margin-bottom: 10px;
        }
        
        .progress-bar {
            width: 100%;
            height: 30px;
            background: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            margin: 20px 0;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #28a745, #20c997);
            transition: width 0.3s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        
        .footer {
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
        }
        
        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .header h1 {
                font-size: 2em;
            }
            
            .summary-cards {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <p>Generated on {{ timestamp }}</p>
        </div>
        
        {% if reboot_required %}
        <div class="reboot-notice">
            <h3> System Reboot Required </h3>
            <p>Some repairs require a system reboot to take effect. Please restart your computer to complete the repair process.</p>
        </div>
        {% endif %}
        
        <div class="summary-cards">
            <div class="card">
                <h3>Repairs Attempted</h3>
                <div class="number">{{ summary_stats.total_attempted }}</div>
            </div>
            
            <div class="card">
                <h3>Successful</h3>
                <div class="number" style="color: #28a745;">{{ summary_stats.total_successful }}</div>
            </div>
            
            <div class="card">
                <h3>Failed</h3>
                <div class="number" style="color: #dc3545;">{{ summary_stats.total_failed }}</div>
            </div>
            
            <div class="card">
                <h3>Warnings</h3>
                <div class="number" style="color: #ffc107;">{{ summary_stats.total_warnings }}</div>
            </div>
        </div>
        
        <div class="progress-bar">
            <div class="progress-fill" style="width: {{ (summary_stats.total_successful / summary_stats.total_attempted * 100) if summary_stats.total_attempted > 0 else 0 }}%">
                {{ "%.1f"|format((summary_stats.total_successful / summary_stats.total_attempted * 100) if summary_stats.total_attempted > 0 else 0) }}% Complete
            </div>
        </div>
        
        {% if repairs_successful %}
        <div class="section">
            <div class="section-header">Successful Repairs</div>
            <div class="section-content">
                <ul class="repair-list">
                    {% for repair in repairs_successful %}
                    <li class="repair-item success">
                        <strong>Success:</strong> {{ repair }}
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </div>
        {% endif %}
        
        {% if repairs_failed %}
        <div class="section">
            <div class="section-header">Failed Repairs</div>
            <div class="section-content">
                <ul class="repair-list">
                    {% for repair in repairs_failed %}
                    <li class="repair-item failed">
                        <strong>Failed:</strong> {{ repair }}
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </div>
        {% endif %}
        
        {% if warnings %}
        <div class="section">
            <div class="section-header">Warnings</div>
            <div class="section-content">
                <ul class="repair-list">
                    {% for warning in warnings %}
                    <li class="repair-item warning">
                        <strong>Warning:</strong> {{ warning }}
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </div>
        {% endif %}
        
        <div class="footer">
            <p>Repair report generated by Windows System Audit Tool</p>
            <p>If repairs failed, please run the tool as Administrator or perform manual repairs as needed.</p>
        </div>
    </div>
</body>
</html>
        """
