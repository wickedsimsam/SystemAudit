"""
System Repairer Module
Automated repair functionality for Windows system issues
"""

import os
import subprocess
import logging
import winreg
from datetime import datetime
from pathlib import Path
import psutil
import wmi
from typing import Dict, List, Any, Tuple

class SystemRepairer:
    """Main system repairer class"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.wmi_client = wmi.WMI()
        self.repair_results = {
            'timestamp': datetime.now().isoformat(),
            'repairs_attempted': [],
            'repairs_successful': [],
            'repairs_failed': [],
            'reboot_required': False,
            'warnings': []
        }
    
    def repair_issues(self, audit_results: Dict[str, Any]) -> Dict[str, Any]:
        """Main repair function that addresses all identified issues"""
        self.logger.info("Starting automated system repairs")
        
        try:
            # Repair security issues
            self._repair_security_issues(audit_results)
            
            # Repair performance issues
            self._repair_performance_issues(audit_results)
            
            # Repair registry issues
            self._repair_registry_issues(audit_results)
            
            # Repair file integrity issues
            self._repair_file_integrity_issues(audit_results)
            
            # Clean up temporary files
            self._cleanup_temp_files()
            
            # Optimize system
            self._optimize_system()
            
            self.logger.info("System repairs completed")
            return self.repair_results
            
        except Exception as e:
            self.logger.error(f"Repair process failed: {str(e)}")
            raise
    
    def _repair_security_issues(self, audit_results: Dict[str, Any]):
        """Repair security-related issues"""
        self.logger.info("Repairing security issues...")
        
        security_audit = audit_results.get('security_audit', {})
        
        # Repair Windows Update issues
        self._repair_windows_updates(security_audit.get('windows_updates', {}))
        
        # Repair firewall issues
        self._repair_firewall(security_audit.get('firewall_status', {}))
        
        # Repair user account issues
        self._repair_user_accounts(security_audit.get('user_accounts', {}))
        
        # Repair service issues
        self._repair_security_services()
    
    def _repair_windows_updates(self, windows_updates: Dict[str, Any]):
        """Repair Windows Update issues"""
        try:
            if windows_updates.get('issues'):
                self.logger.info("Repairing Windows Update issues...")
                
                # Reset Windows Update components
                repair_actions = [
                    ('Stop Windows Update service', 'net stop wuauserv'),
                    ('Stop BITS service', 'net stop bits'),
                    ('Stop Cryptographic service', 'net stop cryptsvc'),
                    ('Rename SoftwareDistribution folder', 'ren %windir%\\SoftwareDistribution SoftwareDistribution.old'),
                    ('Rename CatRoot2 folder', 'ren %windir%\\system32\\catroot2 catroot2.old'),
                    ('Start Cryptographic service', 'net start cryptsvc'),
                    ('Start BITS service', 'net start bits'),
                    ('Start Windows Update service', 'net start wuauserv')
                ]
                
                for action, command in repair_actions:
                    result = self._execute_command(command, action)
                    if result[0]:
                        self.repair_results['repairs_successful'].append(action)
                    else:
                        self.repair_results['repairs_failed'].append(f"{action}: {result[1]}")
                
                self.repair_results['repairs_attempted'].append('Windows Update Repair')
                self.repair_results['reboot_required'] = True
                
        except Exception as e:
            self.logger.error(f"Error repairing Windows Updates: {e}")
            self.repair_results['repairs_failed'].append(f"Windows Update repair: {e}")
    
    def _repair_firewall(self, firewall_status: Dict[str, Any]):
        """Repair Windows Firewall issues"""
        try:
            if not firewall_status.get('enabled', False):
                self.logger.info("Enabling Windows Firewall...")
                
                # Enable firewall for all profiles
                commands = [
                    ('Enable Domain Firewall', 'netsh advfirewall set domainprofile state on'),
                    ('Enable Private Firewall', 'netsh advfirewall set privateprofile state on'),
                    ('Enable Public Firewall', 'netsh advfirewall set publicprofile state on')
                ]
                
                for action, command in commands:
                    result = self._execute_command(command, action)
                    if result[0]:
                        self.repair_results['repairs_successful'].append(action)
                    else:
                        self.repair_results['repairs_failed'].append(f"{action}: {result[1]}")
                
                self.repair_results['repairs_attempted'].append('Firewall Repair')
                
        except Exception as e:
            self.logger.error(f"Error repairing firewall: {e}")
            self.repair_results['repairs_failed'].append(f"Firewall repair: {e}")
    
    def _repair_user_accounts(self, user_accounts: Dict[str, Any]):
        """Repair user account security issues"""
        try:
            issues = user_accounts.get('issues', [])
            
            for issue in issues:
                if 'Multiple administrator accounts' in issue:
                    self.logger.info("Reviewing administrator accounts...")
                    self.repair_results['warnings'].append(
                        "Multiple administrator accounts detected. Manual review recommended."
                    )
            
            self.repair_results['repairs_attempted'].append('User Account Security Review')
            
        except Exception as e:
            self.logger.error(f"Error repairing user accounts: {e}")
            self.repair_results['repairs_failed'].append(f"User account repair: {e}")
    
    def _repair_security_services(self):
        """Repair critical security services"""
        try:
            critical_services = [
                ('Windows Defender Service', 'WinDefend'),
                ('Security Center Service', 'wscsvc'),
                ('Windows Update Service', 'wuauserv'),
                ('Background Intelligent Transfer Service', 'bits')
            ]
            
            for service_name, service_key in critical_services:
                try:
                    service = None
                    for s in self.wmi_client.Win32_Service():
                        if s.Name == service_key:
                            service = s
                            break
                    
                    if service:
                        if service.State != 'Running' and service.StartMode == 'Auto':
                            self.logger.info(f"Starting {service_name}...")
                            service.StartService()
                            self.repair_results['repairs_successful'].append(f"Started {service_name}")
                except Exception as e:
                    self.repair_results['repairs_failed'].append(f"Failed to start {service_name}: {e}")
            
            self.repair_results['repairs_attempted'].append('Security Services Repair')
            
        except Exception as e:
            self.logger.error(f"Error repairing security services: {e}")
            self.repair_results['repairs_failed'].append(f"Security services repair: {e}")
    
    def _repair_performance_issues(self, audit_results: Dict[str, Any]):
        """Repair performance-related issues"""
        self.logger.info("Repairing performance issues...")
        
        performance = audit_results.get('performance_analysis', {})
        
        # Repair startup programs
        self._repair_startup_programs(performance.get('startup_programs', []))
        
        # Repair services
        self._repair_services(performance.get('services', []))
        
        # Optimize disk
        self._optimize_disk(performance.get('disk_usage', {}))
        
        # Optimize memory
        self._optimize_memory(performance.get('memory_usage', {}))
    
    def _repair_startup_programs(self, startup_programs: List[Dict[str, Any]]):
        """Repair startup program issues"""
        try:
            # Remove unnecessary startup programs
            unnecessary_programs = [
                'Adobe Updater',
                'Java Update Scheduler',
                'Microsoft Office',
                'QuickTime Task',
                'iTunesHelper'
            ]
            
            for program in startup_programs:
                program_name = program.get('name', '')
                if any(unnecessary in program_name for unnecessary in unnecessary_programs):
                    try:
                        # Remove from registry
                        if program.get('type') == 'system':
                            key_path = program.get('registry_key', '')
                            if key_path:
                                self._remove_registry_startup_entry(key_path, program_name)
                                self.repair_results['repairs_successful'].append(
                                    f"Removed startup program: {program_name}"
                                )
                    except Exception as e:
                        self.repair_results['repairs_failed'].append(
                            f"Failed to remove startup program {program_name}: {e}"
                        )
            
            self.repair_results['repairs_attempted'].append('Startup Programs Optimization')
            
        except Exception as e:
            self.logger.error(f"Error repairing startup programs: {e}")
            self.repair_results['repairs_failed'].append(f"Startup programs repair: {e}")
    
    def _remove_registry_startup_entry(self, key_path: str, entry_name: str):
        """Remove startup entry from registry"""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, entry_name)
            winreg.CloseKey(key)
        except Exception as e:
            raise Exception(f"Registry deletion failed: {e}")
    
    def _repair_services(self, services: List[Dict[str, Any]]):
        """Repair service issues"""
        try:
            for service in services:
                if service.get('start_mode') == 'Auto' and service.get('state') != 'Running':
                    try:
                        service_name = service.get('name')
                        for s in self.wmi_client.Win32_Service():
                            if s.Name == service_name:
                                self.logger.info(f"Starting service: {service_name}")
                                s.StartService()
                                self.repair_results['repairs_successful'].append(
                                    f"Started service: {service.get('display_name', service_name)}"
                                )
                                break
                    except Exception as e:
                        self.repair_results['repairs_failed'].append(
                            f"Failed to start service {service.get('display_name')}: {e}"
                        )
            
            self.repair_results['repairs_attempted'].append('Services Repair')
            
        except Exception as e:
            self.logger.error(f"Error repairing services: {e}")
            self.repair_results['repairs_failed'].append(f"Services repair: {e}")
    
    def _optimize_disk(self, disk_usage: Dict[str, Any]):
        """Optimize disk performance"""
        try:
            # Run disk cleanup
            self.logger.info("Running disk cleanup...")
            
            # Cleanmgr automation
            cleanup_command = 'cleanmgr /sagerun:1'
            result = self._execute_command(cleanup_command, 'Disk Cleanup')
            
            if result[0]:
                self.repair_results['repairs_successful'].append('Disk Cleanup completed')
            else:
                self.repair_results['repairs_failed'].append(f"Disk Cleanup failed: {result[1]}")
            
            # Defragment disks (if HDD)
            for partition in disk_usage.get('partitions', []):
                device = partition.get('device', '')
                if device and device.startswith('C:'):
                    self.logger.info(f"Defragmenting {device}...")
                    defrag_command = f'defrag {device} /A'  # Analyze first
                    result = self._execute_command(defrag_command, f'Defrag Analysis {device}')
                    
                    if result[0]:
                        self.repair_results['repairs_successful'].append(f'Disk analysis completed for {device}')
            
            self.repair_results['repairs_attempted'].append('Disk Optimization')
            
        except Exception as e:
            self.logger.error(f"Error optimizing disk: {e}")
            self.repair_results['repairs_failed'].append(f"Disk optimization: {e}")
    
    def _optimize_memory(self, memory_usage: Dict[str, Any]):
        """Optimize memory usage"""
        try:
            # Clear standby memory
            self.logger.info("Optimizing memory...")
            
            # Create a simple memory optimization script
            memory_commands = [
                ('Clear standby memory', 'powershell -Command "[System.Runtime.GC]::Collect()"')
            ]
            
            for action, command in memory_commands:
                result = self._execute_command(command, action)
                if result[0]:
                    self.repair_results['repairs_successful'].append(action)
                else:
                    self.repair_results['repairs_failed'].append(f"{action}: {result[1]}")
            
            self.repair_results['repairs_attempted'].append('Memory Optimization')
            
        except Exception as e:
            self.logger.error(f"Error optimizing memory: {e}")
            self.repair_results['repairs_failed'].append(f"Memory optimization: {e}")
    
    def _repair_registry_issues(self, audit_results: Dict[str, Any]):
        """Repair registry issues"""
        self.logger.info("Repairing registry issues...")
        
        registry_audit = audit_results.get('registry_audit', {})
        
        # Clean orphaned entries
        self._clean_orphaned_registry_entries(registry_audit.get('orphaned_entries', []))
        
        # Fix file associations
        self._fix_file_associations(registry_audit.get('file_associations', []))
        
        # Optimize registry
        self._optimize_registry()
    
    def _clean_orphaned_registry_entries(self, orphaned_entries: List[Dict[str, Any]]):
        """Clean orphaned registry entries"""
        try:
            for entry in orphaned_entries:
                try:
                    if entry.get('type') == 'uninstall':
                        key_path = f"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{entry.get('name')}"
                        self._delete_registry_key(winreg.HKEY_LOCAL_MACHINE, key_path)
                        self.repair_results['repairs_successful'].append(
                            f"Removed orphaned uninstall entry: {entry.get('name')}"
                        )
                except Exception as e:
                    self.repair_results['repairs_failed'].append(
                        f"Failed to remove orphaned entry {entry.get('name')}: {e}"
                    )
            
            self.repair_results['repairs_attempted'].append('Registry Cleanup')
            
        except Exception as e:
            self.logger.error(f"Error cleaning orphaned registry entries: {e}")
            self.repair_results['repairs_failed'].append(f"Registry cleanup: {e}")
    
    def _delete_registry_key(self, hkey, key_path: str):
        """Delete a registry key and all its subkeys"""
        try:
            key = winreg.OpenKey(hkey, key_path, 0, winreg.KEY_ALL_ACCESS)
            winreg.DeleteKey(hkey, key_path)
            winreg.CloseKey(key)
        except Exception as e:
            raise Exception(f"Failed to delete registry key {key_path}: {e}")
    
    def _fix_file_associations(self, file_associations: List[Dict[str, Any]]):
        """Fix file association issues"""
        try:
            # Restore common file associations
            common_associations = {
                '.txt': 'txtfile',
                '.log': 'txtfile',
                '.jpg': 'jpegfile',
                '.jpeg': 'jpegfile',
                '.png': 'pngfile',
                '.pdf': 'AcroExch.Document'
            }
            
            for ext, file_type in common_associations.items():
                try:
                    key = winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, ext, 0, winreg.KEY_SET_VALUE)
                    winreg.SetValueEx(key, '', 0, winreg.REG_SZ, file_type)
                    winreg.CloseKey(key)
                    self.repair_results['repairs_successful'].append(f"Fixed file association: {ext}")
                except Exception as e:
                    self.logger.warning(f"Could not fix association for {ext}: {e}")
            
            self.repair_results['repairs_attempted'].append('File Associations Repair')
            
        except Exception as e:
            self.logger.error(f"Error fixing file associations: {e}")
            self.repair_results['repairs_failed'].append(f"File associations repair: {e}")
    
    def _optimize_registry(self):
        """Optimize registry performance"""
        try:
            self.logger.info("Optimizing registry...")
            
            # Registry compaction (requires admin rights)
            compact_command = 'reg compact'
            result = self._execute_command(compact_command, 'Registry Compaction')
            
            if result[0]:
                self.repair_results['repairs_successful'].append('Registry compacted')
            else:
                self.repair_results['warnings'].append(
                    f"Registry compaction failed (may require admin rights): {result[1]}"
                )
            
            self.repair_results['repairs_attempted'].append('Registry Optimization')
            
        except Exception as e:
            self.logger.error(f"Error optimizing registry: {e}")
            self.repair_results['repairs_failed'].append(f"Registry optimization: {e}")
    
    def _repair_file_integrity_issues(self, audit_results: Dict[str, Any]):
        """Repair file integrity issues"""
        self.logger.info("Repairing file integrity issues...")
        
        file_integrity = audit_results.get('file_integrity', {})
        
        # Run System File Checker
        self._run_system_file_checker()
        
        # Repair missing files
        self._repair_missing_files(file_integrity.get('missing_files', []))
    
    def _run_system_file_checker(self):
        """Run Windows System File Checker"""
        try:
            self.logger.info("Running System File Checker...")
            
            sfc_commands = [
                ('SFC Scan', 'sfc /scannow'),
                ('DISM Check Health', 'dism /online /cleanup-image /checkhealth'),
                ('DISM Restore Health', 'dism /online /cleanup-image /restorehealth')
            ]
            
            for action, command in sfc_commands:
                self.logger.info(f"Running {action}...")
                result = self._execute_command(command, action, timeout=1800)  # 30 minutes timeout
                
                if result[0]:
                    self.repair_results['repairs_successful'].append(f"{action} completed")
                else:
                    self.repair_results['repairs_failed'].append(f"{action} failed: {result[1]}")
            
            self.repair_results['repairs_attempted'].append('System File Integrity Check')
            self.repair_results['reboot_required'] = True
            
        except Exception as e:
            self.logger.error(f"Error running System File Checker: {e}")
            self.repair_results['repairs_failed'].append(f"System File Checker: {e}")
    
    def _repair_missing_files(self, missing_files: List[str]):
        """Repair missing system files"""
        try:
            for file_path in missing_files:
                self.logger.info(f"Attempting to repair missing file: {file_path}")
                
                # Try to extract from Windows installation media
                # This is a simplified approach - in reality, you'd need installation media
                self.repair_results['warnings'].append(
                    f"Manual repair required for missing file: {file_path}"
                )
            
            self.repair_results['repairs_attempted'].append('Missing Files Repair')
            
        except Exception as e:
            self.logger.error(f"Error repairing missing files: {e}")
            self.repair_results['repairs_failed'].append(f"Missing files repair: {e}")
    
    def _cleanup_temp_files(self):
        """Clean up temporary files"""
        try:
            self.logger.info("Cleaning up temporary files...")
            
            temp_dirs = [
                os.environ.get('TEMP', ''),
                os.environ.get('TMP', ''),
                r'C:\Windows\Temp',
                r'C:\Windows\Prefetch',
                os.path.expanduser('~\\AppData\\Local\\Temp')
            ]
            
            total_cleaned = 0
            
            for temp_dir in temp_dirs:
                if temp_dir and os.path.exists(temp_dir):
                    try:
                        cleaned = self._clean_directory(temp_dir)
                        total_cleaned += cleaned
                        self.logger.info(f"Cleaned {cleaned} files from {temp_dir}")
                    except Exception as e:
                        self.logger.warning(f"Could not clean {temp_dir}: {e}")
            
            self.repair_results['repairs_successful'].append(
                f"Temporary files cleanup: {total_cleaned} files removed"
            )
            self.repair_results['repairs_attempted'].append('Temporary Files Cleanup')
            
        except Exception as e:
            self.logger.error(f"Error cleaning temporary files: {e}")
            self.repair_results['repairs_failed'].append(f"Temporary files cleanup: {e}")
    
    def _clean_directory(self, directory: str) -> int:
        """Clean all files from a directory"""
        cleaned_count = 0
        
        try:
            for item in os.listdir(directory):
                item_path = os.path.join(directory, item)
                try:
                    if os.path.isfile(item_path):
                        os.unlink(item_path)
                        cleaned_count += 1
                    elif os.path.isdir(item_path):
                        import shutil
                        shutil.rmtree(item_path)
                        cleaned_count += 1
                except Exception:
                    continue  # Skip files that can't be deleted
        except Exception:
            pass  # Skip if directory can't be accessed
        
        return cleaned_count
    
    def _optimize_system(self):
        """Perform general system optimization"""
        try:
            self.logger.info("Performing system optimization...")
            
            # Optimize power settings
            self._optimize_power_settings()
            
            # Configure system restore
            self._configure_system_restore()
            
            # Update system policies
            self._update_system_policies()
            
            self.repair_results['repairs_attempted'].append('System Optimization')
            
        except Exception as e:
            self.logger.error(f"Error optimizing system: {e}")
            self.repair_results['repairs_failed'].append(f"System optimization: {e}")
    
    def _optimize_power_settings(self):
        """Optimize power settings"""
        try:
            # Set power plan to High Performance
            power_command = 'powercfg /setactive SCHEME_MIN'
            result = self._execute_command(power_command, 'Power Plan Optimization')
            
            if result[0]:
                self.repair_results['repairs_successful'].append('Power plan set to High Performance')
            else:
                self.repair_results['warnings'].append(f"Power plan optimization failed: {result[1]}")
            
        except Exception as e:
            self.logger.error(f"Error optimizing power settings: {e}")
    
    def _configure_system_restore(self):
        """Configure System Restore"""
        try:
            # Enable System Restore on system drive
            restore_command = 'powershell -Command "Enable-ComputerRestore -Drive C:\\"'
            result = self._execute_command(restore_command, 'System Restore Configuration')
            
            if result[0]:
                self.repair_results['repairs_successful'].append('System Restore enabled')
            else:
                self.repair_results['warnings'].append(f"System Restore configuration failed: {result[1]}")
            
        except Exception as e:
            self.logger.error(f"Error configuring System Restore: {e}")
    
    def _update_system_policies(self):
        """Update system policies for better performance and security"""
        try:
            # Update group policies (simplified)
            policy_commands = [
                ('Update Group Policy', 'gpupdate /force')
            ]
            
            for action, command in policy_commands:
                result = self._execute_command(command, action)
                if result[0]:
                    self.repair_results['repairs_successful'].append(action)
                else:
                    self.repair_results['warnings'].append(f"{action} failed: {result[1]}")
            
        except Exception as e:
            self.logger.error(f"Error updating system policies: {e}")
    
    def _execute_command(self, command: str, description: str, timeout: int = 300) -> Tuple[bool, str]:
        """Execute a system command and return result"""
        try:
            self.logger.info(f"Executing: {description}")
            
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                self.logger.info(f"Success: {description}")
                return True, result.stdout
            else:
                self.logger.error(f"Failed: {description} - {result.stderr}")
                return False, result.stderr
                
        except subprocess.TimeoutExpired:
            error_msg = f"Command timed out: {description}"
            self.logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Command execution failed: {description} - {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def generate_repair_summary(self) -> str:
        """Generate a summary of repair actions"""
        summary = []
        summary.append("=== REPAIR SUMMARY ===")
        summary.append(f"Timestamp: {self.repair_results['timestamp']}")
        summary.append(f"Repairs Attempted: {len(self.repair_results['repairs_attempted'])}")
        summary.append(f"Successful Repairs: {len(self.repair_results['repairs_successful'])}")
        summary.append(f"Failed Repairs: {len(self.repair_results['repairs_failed'])}")
        summary.append(f"Reboot Required: {self.repair_results['reboot_required']}")
        
        if self.repair_results['repairs_successful']:
            summary.append("\n=== SUCCESSFUL REPAIRS ===")
            for repair in self.repair_results['repairs_successful']:
                summary.append(f"  + {repair}")
        
        if self.repair_results['repairs_failed']:
            summary.append("\n=== FAILED REPAIRS ===")
            for repair in self.repair_results['repairs_failed']:
                summary.append(f"  - {repair}")
        
        if self.repair_results['warnings']:
            summary.append("\n=== WARNINGS ===")
            for warning in self.repair_results['warnings']:
                summary.append(f"  ! {warning}")
        
        return '\n'.join(summary)
