#!/usr/bin/env python3
"""
Test script for Windows System Audit and Repair Tool
"""

import sys
import os
import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import shutil

# Add modules to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.auditor import SystemAuditor
from modules.repairer import SystemRepairer
from modules.reporter import ReportGenerator

class TestSystemAuditor(unittest.TestCase):
    """Test cases for SystemAuditor"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.auditor = SystemAuditor()
    
    def test_auditor_initialization(self):
        """Test auditor initialization"""
        self.assertIsNotNone(self.auditor.logger)
        self.assertIsNotNone(self.auditor.wmi_client)
        self.assertIn('timestamp', self.auditor.audit_results)
    
    @patch('modules.auditor.psutil.cpu_percent')
    @patch('modules.auditor.psutil.virtual_memory')
    @patch('modules.auditor.psutil.disk_partitions')
    def test_gather_system_info(self, mock_partitions, mock_memory, mock_cpu):
        """Test system information gathering"""
        # Mock psutil functions
        mock_cpu.return_value = 25.0
        mock_memory.return_value = Mock(total=8589934592, available=4294967296, 
                                      used=4294967296, free=4294967296, percent=50.0)
        mock_partitions.return_value = [
            Mock(device='C:\\', mountpoint='C:\\', fstype='NTFS')
        ]
        
        # Mock disk usage
        with patch('modules.auditor.psutil.disk_usage') as mock_disk_usage:
            mock_disk_usage.return_value = Mock(total=1000000000000, used=500000000000, 
                                             free=500000000000, percent=50.0)
            
            self.auditor._gather_system_info()
            
            # Check that system info was populated
            self.assertIn('os', self.auditor.audit_results['system_info'])
            self.assertIn('hardware', self.auditor.audit_results['system_info'])
    
    def test_calculate_file_hash(self):
        """Test file hash calculation"""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(b"test content")
            temp_file_path = temp_file.name
        
        try:
            hash_result = self.auditor._calculate_file_hash(temp_file_path)
            self.assertIsInstance(hash_result, str)
            self.assertEqual(len(hash_result), 32)  # MD5 hash length
        finally:
            os.unlink(temp_file_path)
    
    def test_identify_issues(self):
        """Test issue identification"""
        # Add some test issues
        self.auditor.audit_results['security_audit'] = {'issues': ['Test security issue']}
        self.auditor.audit_results['performance_analysis'] = {'performance_issues': ['Test performance issue']}
        
        self.auditor._identify_issues()
        
        self.assertIn('issues_found', self.auditor.audit_results)
        self.assertIn('recommendations', self.auditor.audit_results)

class TestSystemRepairer(unittest.TestCase):
    """Test cases for SystemRepairer"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.repairer = SystemRepairer()
    
    def test_repairer_initialization(self):
        """Test repairer initialization"""
        self.assertIsNotNone(self.repairer.logger)
        self.assertIsNotNone(self.repairer.wmi_client)
        self.assertIn('timestamp', self.repairer.repair_results)
    
    @patch('modules.repairer.subprocess.run')
    def test_execute_command(self, mock_subprocess):
        """Test command execution"""
        # Mock successful command
        mock_subprocess.return_value = Mock(returncode=0, stdout='Success', stderr='')
        
        success, output = self.repairer._execute_command('echo test', 'Test Command')
        
        self.assertTrue(success)
        self.assertEqual(output, 'Success')
    
    @patch('modules.repairer.subprocess.run')
    def test_execute_command_failure(self, mock_subprocess):
        """Test command execution failure"""
        # Mock failed command
        mock_subprocess.return_value = Mock(returncode=1, stdout='', stderr='Error')
        
        success, output = self.repairer._execute_command('false', 'Test Command')
        
        self.assertFalse(success)
        self.assertEqual(output, 'Error')
    
    def test_generate_repair_summary(self):
        """Test repair summary generation"""
        self.repairer.repair_results['repairs_successful'] = ['Repair 1', 'Repair 2']
        self.repairer.repair_results['repairs_failed'] = ['Failed Repair']
        self.repairer.repair_results['warnings'] = ['Warning 1']
        
        summary = self.repairer.generate_repair_summary()
        
        self.assertIn('REPAIR SUMMARY', summary)
        self.assertIn('Repair 1', summary)
        self.assertIn('Failed Repair', summary)
        self.assertIn('Warning 1', summary)

class TestReportGenerator(unittest.TestCase):
    """Test cases for ReportGenerator"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.reporter = ReportGenerator()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.temp_dir)
    
    def test_reporter_initialization(self):
        """Test reporter initialization"""
        self.assertIsNotNone(self.reporter.logger)
        self.assertIsNotNone(self.reporter.report_template)
    
    def test_calculate_summary_stats(self):
        """Test summary statistics calculation"""
        audit_results = {
            'issues_found': {
                'critical': ['Issue 1', 'Issue 2'],
                'warning': ['Warning 1'],
                'info': ['Info 1']
            },
            'security_audit': {'issues': ['Security issue 1', 'Security issue 2']},
            'performance_analysis': {'performance_issues': ['Perf issue 1']}
        }
        
        stats = self.reporter._calculate_summary_stats(audit_results)
        
        self.assertEqual(stats['critical_issues'], 2)
        self.assertEqual(stats['warning_issues'], 1)
        self.assertEqual(stats['info_issues'], 1)
        self.assertEqual(stats['total_issues'], 4)
        self.assertLessEqual(stats['health_score'], 100)
        self.assertGreaterEqual(stats['health_score'], 0)
    
    def test_generate_html_report(self):
        """Test HTML report generation"""
        audit_results = {
            'timestamp': '2023-01-01T00:00:00',
            'system_info': {
                'os': {'name': 'Windows', 'version': '10'},
                'hardware': {
                    'cpu_count': 4,
                    'memory_total': 8589934592,
                    'disk_partitions': [
                        {'device': 'C:', 'total': 1000000000000, 'used': 500000000000, 
                         'free': 500000000000, 'percent': 50.0}
                    ]
                }
            },
            'issues_found': {'critical': [], 'warning': [], 'info': []},
            'recommendations': []
        }
        
        report_path = self.reporter.generate_report(audit_results, self.temp_dir)
        
        self.assertTrue(os.path.exists(report_path))
        self.assertTrue(report_path.endswith('.html'))
        
        # Check HTML content
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('Windows System Audit Report', content)
            self.assertIn('Windows', content)
    
    def test_generate_repair_html_report(self):
        """Test repair HTML report generation"""
        repair_results = {
            'timestamp': '2023-01-01T00:00:00',
            'repairs_attempted': ['Repair 1'],
            'repairs_successful': ['Repair 1'],
            'repairs_failed': [],
            'reboot_required': False,
            'warnings': []
        }
        
        report_path = self.reporter.generate_repair_report(repair_results, self.temp_dir)
        
        self.assertTrue(os.path.exists(report_path))
        self.assertTrue(report_path.endswith('.html'))
        
        # Check HTML content
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('System Repair Report', content)
            self.assertIn('Repair 1', content)

class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.temp_dir)
    
    @patch('modules.auditor.wmi.WMI')
    @patch('modules.auditor.psutil.cpu_percent')
    @patch('modules.auditor.psutil.virtual_memory')
    @patch('modules.auditor.psutil.disk_partitions')
    def test_full_audit_workflow(self, mock_partitions, mock_memory, mock_cpu, mock_wmi):
        """Test complete audit workflow"""
        # Mock all system calls
        mock_cpu.return_value = 25.0
        mock_memory.return_value = Mock(total=8589934592, available=4294967296, 
                                      used=4294967296, free=4294967296, percent=50.0)
        mock_partitions.return_value = [
            Mock(device='C:\\', mountpoint='C:\\', fstype='NTFS')
        ]
        
        # Mock WMI
        mock_wmi_instance = Mock()
        mock_wmi_instance.Win32_ComputerSystem.return_value = [
            Mock(Manufacturer='Test', Model='TestPC', TotalPhysicalMemory=8589934592)
        ]
        mock_wmi_instance.Win32_BIOS.return_value = [
            Mock(Version='1.0', Manufacturer='TestBIOS', ReleaseDate='20200101', SerialNumber='12345')
        ]
        mock_wmi_instance.Win32_Product.return_value = []
        mock_wmi_instance.Win32_Service.return_value = []
        mock_wmi_instance.Win32_UserAccount.return_value = []
        mock_wmi_instance.Win32_SecurityCenter.return_value = []
        mock_wmi.return_value = mock_wmi_instance
        
        with patch('modules.auditor.psutil.disk_usage') as mock_disk_usage:
            mock_disk_usage.return_value = Mock(total=1000000000000, used=500000000000, 
                                             free=500000000000, percent=50.0)
            
            auditor = SystemAuditor()
            results = auditor.run_full_audit()
            
            # Verify results structure
            self.assertIn('timestamp', results)
            self.assertIn('system_info', results)
            self.assertIn('security_audit', results)
            self.assertIn('performance_analysis', results)
            self.assertIn('registry_audit', results)
            self.assertIn('file_integrity', results)
            self.assertIn('issues_found', results)
            self.assertIn('recommendations', results)
    
    def test_report_generation_workflow(self):
        """Test report generation workflow"""
        # Create sample audit results
        audit_results = {
            'timestamp': '2023-01-01T00:00:00',
            'system_info': {
                'os': {'name': 'Windows', 'version': '10', 'processor': 'Test CPU'},
                'hardware': {
                    'cpu_count': 4,
                    'memory_total': 8589934592,
                    'disk_partitions': [
                        {'device': 'C:', 'total': 1000000000000, 'used': 500000000000, 
                         'free': 500000000000, 'percent': 50.0}
                    ]
                }
            },
            'security_audit': {
                'firewall_status': {'enabled': True},
                'windows_updates': {'auto_update_enabled': True},
                'user_accounts': {'total_accounts': 2, 'admin_accounts': 1},
                'issues': []
            },
            'performance_analysis': {
                'cpu_usage': {'current_usage': 25.0},
                'memory_usage': {'total': 8589934592, 'used': 4294967296, 'percent': 50.0},
                'performance_issues': []
            },
            'registry_audit': {'issues': []},
            'file_integrity': {'issues': []},
            'issues_found': {'critical': [], 'warning': [], 'info': []},
            'recommendations': []
        }
        
        reporter = ReportGenerator()
        
        # Generate HTML report
        html_path = reporter.generate_report(audit_results, self.temp_dir)
        self.assertTrue(os.path.exists(html_path))
        
        # Generate repair report
        repair_results = {
            'timestamp': '2023-01-01T00:00:00',
            'repairs_attempted': ['Test Repair'],
            'repairs_successful': ['Test Repair'],
            'repairs_failed': [],
            'reboot_required': False,
            'warnings': []
        }
        
        repair_path = reporter.generate_repair_report(repair_results, self.temp_dir)
        self.assertTrue(os.path.exists(repair_path))

def run_basic_functionality_test():
    """Run basic functionality test without mocking"""
    print("Running basic functionality test...")
    
    try:
        # Test auditor initialization
        print("Testing auditor initialization...")
        auditor = SystemAuditor()
        print("  Auditor initialized successfully")
        
        # Test reporter initialization
        print("Testing reporter initialization...")
        reporter = ReportGenerator()
        print("  Reporter initialized successfully")
        
        # Test repairer initialization
        print("Testing repairer initialization...")
        repairer = SystemRepairer()
        print("  Repairer initialized successfully")
        
        # Test summary statistics calculation
        print("Testing summary statistics...")
        test_audit_data = {
            'issues_found': {
                'critical': ['Test critical issue'],
                'warning': ['Test warning'],
                'info': ['Test info']
            },
            'security_audit': {'issues': ['Security issue']},
            'performance_analysis': {'performance_issues': ['Performance issue']}
        }
        
        stats = reporter._calculate_summary_stats(test_audit_data)
        print(f"  Health score: {stats['health_score']}%")
        print(f"  Security score: {stats['security_score']}%")
        print(f"  Performance score: {stats['performance_score']}%")
        
        print("Basic functionality test PASSED")
        return True
        
    except Exception as e:
        print(f"Basic functionality test FAILED: {e}")
        return False

if __name__ == '__main__':
    print("Windows System Audit Tool - Test Suite")
    print("=" * 50)
    
    # Run basic functionality test first
    basic_test_passed = run_basic_functionality_test()
    
    if basic_test_passed:
        print("\nRunning unit tests...")
        unittest.main(verbosity=2)
    else:
        print("\nSkipping unit tests due to basic functionality failure")
        sys.exit(1)
