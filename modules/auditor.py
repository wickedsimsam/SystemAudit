"""
System Auditor Module
Comprehensive Windows system assessment and analysis
"""

import platform
import subprocess
import logging
import json
from datetime import datetime
from pathlib import Path
import psutil
import wmi
from typing import Dict, List, Any

class SystemAuditor:
    """Main system auditor class"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.wmi_client = wmi.WMI()
        self.audit_results = {
            'timestamp': datetime.now().isoformat(),
            'system_info': {},
            'security_audit': {},
            'performance_analysis': {},
            'registry_audit': {},
            'file_integrity': {},
            'issues_found': [],
            'recommendations': []
        }
    
    def run_full_audit(self) -> Dict[str, Any]:
        """Run complete system audit"""
        self.logger.info("Starting comprehensive system audit")
        
        try:
            self._gather_system_info()
            self._audit_security()
            self._analyze_performance()
            self._audit_registry()
            self._check_file_integrity()
            self._identify_issues()
            
            self.logger.info("System audit completed successfully")
            return self.audit_results
            
        except Exception as e:
            self.logger.error(f"Audit failed: {str(e)}")
            raise
    
    def _gather_system_info(self):
        """Gather basic system information"""
        self.logger.info("Gathering system information...")
        
        try:
            # OS Information
            self.audit_results['system_info']['os'] = {
                'name': platform.system(),
                'version': platform.version(),
                'release': platform.release(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'architecture': platform.architecture()[0]
            }
            
            # Hardware Information
            self.audit_results['system_info']['hardware'] = {
                'cpu_count': psutil.cpu_count(),
                'cpu_count_logical': psutil.cpu_count(logical=True),
                'memory_total': psutil.virtual_memory().total,
                'memory_available': psutil.virtual_memory().available,
                'disk_partitions': []
            }
            
            # Disk information
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    self.audit_results['system_info']['hardware']['disk_partitions'].append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percent': usage.percent
                    })
                except Exception as e:
                    self.logger.warning(f"Could not get disk usage for {partition.device}: {e}")
            
            # WMI Hardware Information
            for computer in self.wmi_client.Win32_ComputerSystem():
                self.audit_results['system_info']['hardware']['manufacturer'] = computer.Manufacturer
                self.audit_results['system_info']['hardware']['model'] = computer.Model
                self.audit_results['system_info']['hardware']['total_physical_memory'] = computer.TotalPhysicalMemory
            
            # BIOS Information
            for bios in self.wmi_client.Win32_BIOS():
                self.audit_results['system_info']['bios'] = {
                    'version': bios.Version,
                    'manufacturer': bios.Manufacturer,
                    'release_date': bios.ReleaseDate,
                    'serial_number': bios.SerialNumber
                }
            
            # Installed Software
            self.audit_results['system_info']['installed_software'] = []
            for software in self.wmi_client.Win32_Product():
                try:
                    self.audit_results['system_info']['installed_software'].append({
                        'name': software.Name,
                        'version': software.Version,
                        'vendor': software.Vendor,
                        'install_date': software.InstallDate
                    })
                except Exception as e:
                    self.logger.warning(f"Could not get software info: {e}")
            
        except Exception as e:
            self.logger.error(f"Error gathering system info: {e}")
            raise
    
    def _audit_security(self):
        """Audit system security settings"""
        self.logger.info("Auditing security settings...")
        
        try:
            self.audit_results['security_audit'] = {
                'windows_updates': self._check_windows_updates(),
                'firewall_status': self._check_firewall(),
                'user_accounts': self._audit_user_accounts(),
                'permissions': self._check_permissions(),
                'antivirus_status': self._check_antivirus(),
                'system_policies': self._check_system_policies()
            }
        except Exception as e:
            self.logger.error(f"Security audit failed: {e}")
    
    def _check_windows_updates(self) -> Dict[str, Any]:
        """Check Windows Update status"""
        try:
            updates = {
                'last_update_check': None,
                'pending_updates': 0,
                'auto_update_enabled': False,
                'issues': []
            }
            
            # Check Windows Update service
            for service in self.wmi_client.Win32_Service():
                if service.Name == 'wuauserv':
                    updates['auto_update_enabled'] = service.StartMode == 'Auto'
                    if service.State != 'Running':
                        updates['issues'].append('Windows Update service is not running')
            
            return updates
        except Exception as e:
            self.logger.error(f"Error checking Windows Updates: {e}")
            return {'error': str(e)}
    
    def _check_firewall(self) -> Dict[str, Any]:
        """Check Windows Firewall status"""
        try:
            firewall = {
                'domain_profile': 'unknown',
                'private_profile': 'unknown', 
                'public_profile': 'unknown',
                'enabled': False,
                'issues': []
            }
            
            # Check firewall profiles using netsh
            try:
                result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], 
                                      capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    output = result.stdout
                    if 'State                                 ON' in output:
                        firewall['enabled'] = True
            except Exception as e:
                firewall['issues'].append(f'Could not check firewall status: {e}')
            
            return firewall
        except Exception as e:
            self.logger.error(f"Error checking firewall: {e}")
            return {'error': str(e)}
    
    def _audit_user_accounts(self) -> Dict[str, Any]:
        """Audit user accounts and permissions"""
        try:
            accounts = {
                'total_accounts': 0,
                'admin_accounts': 0,
                'disabled_accounts': 0,
                'inactive_accounts': 0,
                'accounts': [],
                'issues': []
            }
            
            for user in self.wmi_client.Win32_UserAccount():
                account_info = {
                    'name': user.Name,
                    'domain': user.Domain,
                    'disabled': user.Disabled,
                    'account_type': user.AccountType,
                    'sid': user.SID
                }
                accounts['accounts'].append(account_info)
                accounts['total_accounts'] += 1
                
                if user.Disabled:
                    accounts['disabled_accounts'] += 1
                
                # Check for admin accounts (simplified)
                if 'Administrator' in user.Name or user.Name.endswith('Admin'):
                    accounts['admin_accounts'] += 1
            
            # Check for potential security issues
            if accounts['admin_accounts'] > 2:
                accounts['issues'].append('Multiple administrator accounts detected')
            
            return accounts
        except Exception as e:
            self.logger.error(f"Error auditing user accounts: {e}")
            return {'error': str(e)}
    
    def _check_permissions(self) -> Dict[str, Any]:
        """Check critical system permissions"""
        permissions = {
            'system32_permissions': 'unknown',
            'windows_permissions': 'unknown',
            'program_files_permissions': 'unknown',
            'issues': []
        }
        
        # Check critical directories permissions
        critical_dirs = [
            r'C:\Windows\System32',
            r'C:\Windows',
            r'C:\Program Files'
        ]
        
        for directory in critical_dirs:
            try:
                if Path(directory).exists():
                    # Basic permission check
                    stat = Path(directory).stat()
                    # Add more detailed permission checks here
                else:
                    permissions['issues'].append(f'{directory} not found')
            except Exception as e:
                permissions['issues'].append(f'Error checking {directory}: {e}')
        
        return permissions
    
    def _check_antivirus(self) -> Dict[str, Any]:
        """Check antivirus status"""
        try:
            antivirus = {
                'installed': False,
                'running': False,
                'up_to_date': False,
                'product_name': None,
                'issues': []
            }
            
            # Check Windows Security Center
            for security_product in self.wmi_client.Win32_SecurityCenter():
                if security_product.productType == 2:  # Antivirus
                    antivirus['installed'] = True
                    antivirus['product_name'] = security_product.displayName
            
            return antivirus
        except Exception as e:
            self.logger.error(f"Error checking antivirus: {e}")
            return {'error': str(e)}
    
    def _check_system_policies(self) -> Dict[str, Any]:
        """Check system security policies"""
        policies = {
            'password_policy': {},
            'account_lockout_policy': {},
            'audit_policy': {},
            'issues': []
        }
        
        try:
            # Get security policy information
            result = subprocess.run(['net', 'accounts'], capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                output = result.stdout
                # Parse password policy information
                for line in output.split('\n'):
                    if 'Password minimum length' in line:
                        policies['password_policy']['min_length'] = line.split(':')[1].strip()
                    elif 'Maximum password age' in line:
                        policies['password_policy']['max_age'] = line.split(':')[1].strip()
        except Exception as e:
            policies['issues'].append(f'Could not retrieve security policies: {e}')
        
        return policies
    
    def _analyze_performance(self):
        """Analyze system performance"""
        self.logger.info("Analyzing system performance...")
        
        try:
            self.audit_results['performance_analysis'] = {
                'cpu_usage': self._analyze_cpu(),
                'memory_usage': self._analyze_memory(),
                'disk_usage': self._analyze_disks(),
                'network_performance': self._analyze_network(),
                'startup_programs': self._analyze_startup_programs(),
                'services': self._analyze_services(),
                'performance_issues': []
            }
        except Exception as e:
            self.logger.error(f"Performance analysis failed: {e}")
    
    def _analyze_cpu(self) -> Dict[str, Any]:
        """Analyze CPU performance"""
        try:
            cpu_info = {
                'current_usage': psutil.cpu_percent(interval=1),
                'average_load': [],
                'core_usage': [],
                'frequency': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
                'temperature': None
            }
            
            # Get per-core usage
            cpu_info['core_usage'] = psutil.cpu_percent(interval=1, percpu=True)
            
            # Check for high CPU usage
            if cpu_info['current_usage'] > 80:
                self.audit_results['performance_analysis']['performance_issues'].append(
                    'High CPU usage detected'
                )
            
            return cpu_info
        except Exception as e:
            self.logger.error(f"Error analyzing CPU: {e}")
            return {'error': str(e)}
    
    def _analyze_memory(self) -> Dict[str, Any]:
        """Analyze memory usage"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            memory_info = {
                'total': memory.total,
                'available': memory.available,
                'used': memory.used,
                'free': memory.free,
                'percent': memory.percent,
                'swap_total': swap.total,
                'swap_used': swap.used,
                'swap_percent': swap.percent
            }
            
            # Check for memory issues
            if memory.percent > 90:
                self.audit_results['performance_analysis']['performance_issues'].append(
                    'High memory usage detected'
                )
            
            return memory_info
        except Exception as e:
            self.logger.error(f"Error analyzing memory: {e}")
            return {'error': str(e)}
    
    def _analyze_disks(self) -> Dict[str, Any]:
        """Analyze disk performance and health"""
        try:
            disk_info = {
                'partitions': [],
                'disk_health': [],
                'fragmentation': []
            }
            
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_io = psutil.disk_io_counters(perdisk=True)
                    
                    partition_info = {
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percent': usage.percent
                    }
                    
                    # Check for low disk space
                    if usage.percent > 90:
                        self.audit_results['performance_analysis']['performance_issues'].append(
                            f'Low disk space on {partition.device}'
                        )
                    
                    disk_info['partitions'].append(partition_info)
                except Exception as e:
                    self.logger.warning(f"Error analyzing partition {partition.device}: {e}")
            
            return disk_info
        except Exception as e:
            self.logger.error(f"Error analyzing disks: {e}")
            return {'error': str(e)}
    
    def _analyze_network(self) -> Dict[str, Any]:
        """Analyze network performance"""
        try:
            network_info = {
                'interfaces': [],
                'io_counters': psutil.net_io_counters()._asdict() if psutil.net_io_counters() else None,
                'connections': len(psutil.net_connections())
            }
            
            # Get network interface details
            for interface, addrs in psutil.net_if_addrs().items():
                interface_info = {
                    'name': interface,
                    'addresses': []
                }
                for addr in addrs:
                    interface_info['addresses'].append({
                        'family': str(addr.family),
                        'address': addr.address,
                        'netmask': addr.netmask,
                        'broadcast': addr.broadcast
                    })
                network_info['interfaces'].append(interface_info)
            
            return network_info
        except Exception as e:
            self.logger.error(f"Error analyzing network: {e}")
            return {'error': str(e)}
    
    def _analyze_startup_programs(self) -> List[Dict[str, Any]]:
        """Analyze startup programs"""
        startup_programs = []
        
        try:
            # Check registry startup locations
            startup_reg_keys = [
                r'SOFTWARE\Microsoft\Windows\CurrentVersion\Run',
                r'SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce',
                r'SOFTWARE\Wow6432Node\Microsoft\Windows\CurrentVersion\Run'
            ]
            
            import winreg
            for key_path in startup_reg_keys:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path)
                    i = 0
                    while True:
                        try:
                            name, value, reg_type = winreg.EnumValue(key, i)
                            startup_programs.append({
                                'name': name,
                                'path': value,
                                'registry_key': key_path,
                                'type': 'system'
                            })
                            i += 1
                        except WindowsError:
                            break
                    winreg.CloseKey(key)
                except Exception as e:
                    self.logger.warning(f"Could not read startup registry key {key_path}: {e}")
        except Exception as e:
            self.logger.error(f"Error analyzing startup programs: {e}")
        
        return startup_programs
    
    def _analyze_services(self) -> List[Dict[str, Any]]:
        """Analyze system services"""
        services = []
        
        try:
            for service in self.wmi_client.Win32_Service():
                service_info = {
                    'name': service.Name,
                    'display_name': service.DisplayName,
                    'state': service.State,
                    'start_mode': service.StartMode,
                    'path_name': service.PathName
                }
                services.append(service_info)
                
                # Check for stopped services that should be running
                if service.StartMode == 'Auto' and service.State != 'Running':
                    self.audit_results['performance_analysis']['performance_issues'].append(
                        f'Service {service.DisplayName} should be running but is stopped'
                    )
        except Exception as e:
            self.logger.error(f"Error analyzing services: {e}")
        
        return services
    
    def _audit_registry(self):
        """Audit Windows Registry for issues"""
        self.logger.info("Auditing Windows Registry...")
        
        try:
            self.audit_results['registry_audit'] = {
                'security_issues': self._check_registry_security(),
                'performance_issues': self._check_registry_performance(),
                'orphaned_entries': self._find_orphaned_entries(),
                'file_associations': self._check_file_associations(),
                'issues': []
            }
        except Exception as e:
            self.logger.error(f"Registry audit failed: {e}")
    
    def _check_registry_security(self) -> List[Dict[str, Any]]:
        """Check registry security settings"""
        security_issues = []
        
        try:
            import winreg
            
            # Check critical registry keys permissions
            critical_keys = [
                (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Run'),
                (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Policies'),
                (winreg.HKEY_CURRENT_USER, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Run')
            ]
            
            for hkey, key_path in critical_keys:
                try:
                    key = winreg.OpenKey(hkey, key_path)
                    # Add security checks here
                    winreg.CloseKey(key)
                except Exception as e:
                    security_issues.append({
                        'key': key_path,
                        'issue': f'Cannot access registry key: {e}'
                    })
        except Exception as e:
            self.logger.error(f"Error checking registry security: {e}")
        
        return security_issues
    
    def _check_registry_performance(self) -> List[Dict[str, Any]]:
        """Check registry for performance issues"""
        performance_issues = []
        
        try:
            # Check for bloated registry keys
            import winreg
            
            large_keys = [
                r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall',
                r'SOFTWARE\Classes',
                r'SYSTEM\CurrentControlSet\Services'
            ]
            
            for key_path in large_keys:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path)
                    count = 0
                    try:
                        winreg.QueryInfoKey(key)
                        # Check if key has too many subkeys
                        # Add specific performance checks here
                    except Exception:
                        pass
                    winreg.CloseKey(key)
                except Exception as e:
                    self.logger.warning(f"Could not check registry key {key_path}: {e}")
        except Exception as e:
            self.logger.error(f"Error checking registry performance: {e}")
        
        return performance_issues
    
    def _find_orphaned_entries(self) -> List[Dict[str, Any]]:
        """Find orphaned registry entries"""
        orphaned = []
        
        try:
            # Check for orphaned uninstall entries
            import winreg
            
            uninstall_key = r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, uninstall_key)
                i = 0
                while True:
                    try:
                        subkey_name = winreg.EnumKey(key, i)
                        subkey = winreg.OpenKey(key, subkey_name)
                        
                        # Check if the program still exists
                        try:
                            install_location = winreg.QueryValueEx(subkey, 'InstallLocation')[0]
                            if install_location and not Path(install_location).exists():
                                orphaned.append({
                                    'name': subkey_name,
                                    'type': 'uninstall',
                                    'issue': 'Program no longer exists'
                                })
                        except FileNotFoundError:
                            pass
                        except Exception:
                            pass
                        
                        winreg.CloseKey(subkey)
                        i += 1
                    except WindowsError:
                        break
                winreg.CloseKey(key)
            except Exception as e:
                self.logger.warning(f"Could not check uninstall entries: {e}")
        except Exception as e:
            self.logger.error(f"Error finding orphaned entries: {e}")
        
        return orphaned
    
    def _check_file_associations(self) -> List[Dict[str, Any]]:
        """Check file associations for issues"""
        issues = []
        
        try:
            import winreg
            
            # Check common file extensions
            extensions = ['.exe', '.txt', '.jpg', '.pdf', '.mp3']
            
            for ext in extensions:
                try:
                    key = winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, ext)
                    try:
                        file_type = winreg.QueryValue(key, '')
                        if not file_type:
                            issues.append({
                                'extension': ext,
                                'issue': 'No file association found'
                            })
                    except Exception as e:
                        issues.append({
                            'extension': ext,
                            'issue': f'Error reading association: {e}'
                        })
                    winreg.CloseKey(key)
                except Exception as e:
                    issues.append({
                        'extension': ext,
                        'issue': f'Cannot access extension key: {e}'
                    })
        except Exception as e:
            self.logger.error(f"Error checking file associations: {e}")
        
        return issues
    
    def _check_file_integrity(self):
        """Check system file integrity"""
        self.logger.info("Checking system file integrity...")
        
        try:
            self.audit_results['file_integrity'] = {
                'system_files': self._check_critical_system_files(),
                'dll_integrity': self._check_dll_integrity(),
                'corrupted_files': [],
                'missing_files': [],
                'issues': []
            }
        except Exception as e:
            self.logger.error(f"File integrity check failed: {e}")
    
    def _check_critical_system_files(self) -> Dict[str, Any]:
        """Check critical system files"""
        critical_files = {
            'checked_files': [],
            'issues': []
        }
        
        try:
            # List of critical system files to check
            files_to_check = [
                r'C:\Windows\System32\kernel32.dll',
                r'C:\Windows\System32\user32.dll',
                r'C:\Windows\System32\ntdll.dll',
                r'C:\Windows\System32\advapi32.dll',
                r'C:\Windows\System32\shell32.dll',
                r'C:\Windows\System32\wininet.dll',
                r'C:\Windows\explorer.exe',
                r'C:\Windows\System32\svchost.exe'
            ]
            
            for file_path in files_to_check:
                try:
                    path = Path(file_path)
                    if path.exists():
                        file_info = {
                            'path': file_path,
                            'size': path.stat().st_size,
                            'modified': datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
                            'hash': self._calculate_file_hash(path)
                        }
                        critical_files['checked_files'].append(file_info)
                    else:
                        critical_files['missing_files'].append(file_path)
                        critical_files['issues'].append(f'Critical system file missing: {file_path}')
                except Exception as e:
                    critical_files['issues'].append(f'Error checking {file_path}: {e}')
        except Exception as e:
            self.logger.error(f"Error checking critical system files: {e}")
        
        return critical_files
    
    def _check_dll_integrity(self) -> Dict[str, Any]:
        """Check DLL integrity"""
        dll_check = {
            'checked_dlls': [],
            'issues': []
        }
        
        try:
            # Check some common DLL files
            system32_path = Path(r'C:\Windows\System32')
            if system32_path.exists():
                common_dlls = ['oleaut32.dll', 'ole32.dll', 'urlmon.dll', 'msvcrt.dll']
                
                for dll in common_dlls:
                    dll_path = system32_path / dll
                    if dll_path.exists():
                        try:
                            dll_info = {
                                'name': dll,
                                'path': str(dll_path),
                                'size': dll_path.stat().st_size,
                                'version': self._get_file_version(str(dll_path))
                            }
                            dll_check['checked_dlls'].append(dll_info)
                        except Exception as e:
                            dll_check['issues'].append(f'Error checking {dll}: {e}')
        except Exception as e:
            self.logger.error(f"Error checking DLL integrity: {e}")
        
        return dll_check
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of file"""
        try:
            import hashlib
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating hash for {file_path}: {e}")
            return "unknown"
    
    def _get_file_version(self, file_path: str) -> str:
        """Get file version information"""
        try:
            import win32api
            import win32con
            
            info = win32api.GetFileVersionInfo(file_path, '\\')
            ms = info['FileVersionMS']
            ls = info['FileVersionLS']
            version = f"{(ms >> 16) & 0xffff}.{(ms & 0xffff)}.{(ls >> 16) & 0xffff}.{ls & 0xffff}"
            return version
        except Exception as e:
            self.logger.error(f"Error getting file version for {file_path}: {e}")
            return "unknown"
    
    def _identify_issues(self):
        """Identify and categorize all issues found"""
        self.logger.info("Identifying system issues...")
        
        all_issues = []
        
        # Collect issues from all audit sections
        if 'issues' in self.audit_results.get('security_audit', {}):
            all_issues.extend(self.audit_results['security_audit']['issues'])
        
        if 'performance_issues' in self.audit_results.get('performance_analysis', {}):
            all_issues.extend(self.audit_results['performance_analysis']['performance_issues'])
        
        if 'issues' in self.audit_results.get('registry_audit', {}):
            all_issues.extend(self.audit_results['registry_audit']['issues'])
        
        if 'issues' in self.audit_results.get('file_integrity', {}):
            all_issues.extend(self.audit_results['file_integrity']['issues'])
        
        # Categorize issues
        self.audit_results['issues_found'] = {
            'critical': [],
            'warning': [],
            'info': []
        }
        
        for issue in all_issues:
            if isinstance(issue, str):
                # Simple string issue - categorize based on keywords
                if any(keyword in issue.lower() for keyword in ['critical', 'security', 'malware', 'virus']):
                    self.audit_results['issues_found']['critical'].append(issue)
                elif any(keyword in issue.lower() for keyword in ['warning', 'high', 'low']):
                    self.audit_results['issues_found']['warning'].append(issue)
                else:
                    self.audit_results['issues_found']['info'].append(issue)
            elif isinstance(issue, dict):
                # Complex issue object
                severity = issue.get('severity', 'info')
                if severity in self.audit_results['issues_found']:
                    self.audit_results['issues_found'][severity].append(issue)
                else:
                    self.audit_results['issues_found']['info'].append(issue)
        
        # Generate recommendations
        self._generate_recommendations()
    
    def _generate_recommendations(self):
        """Generate recommendations based on findings"""
        recommendations = []
        
        # Security recommendations
        security_audit = self.audit_results.get('security_audit', {})
        if security_audit.get('windows_updates', {}).get('issues'):
            recommendations.append({
                'category': 'Security',
                'priority': 'High',
                'description': 'Install Windows Updates',
                'action': 'Run Windows Update to install pending security patches'
            })
        
        if not security_audit.get('firewall_status', {}).get('enabled', False):
            recommendations.append({
                'category': 'Security',
                'priority': 'High',
                'description': 'Enable Windows Firewall',
                'action': 'Enable Windows Firewall to protect against network threats'
            })
        
        # Performance recommendations
        performance = self.audit_results.get('performance_analysis', {})
        memory_usage = performance.get('memory_usage', {})
        if memory_usage.get('percent', 0) > 90:
            recommendations.append({
                'category': 'Performance',
                'priority': 'Medium',
                'description': 'High Memory Usage',
                'action': 'Close unnecessary applications or consider adding more RAM'
            })
        
        # Disk space recommendations
        for partition in performance.get('disk_usage', {}).get('partitions', []):
            if partition.get('percent', 0) > 90:
                recommendations.append({
                    'category': 'Storage',
                    'priority': 'Medium',
                    'description': f'Low Disk Space on {partition.get("device", "Unknown")}',
                    'action': 'Clean up unnecessary files or expand disk space'
                })
        
        self.audit_results['recommendations'] = recommendations
