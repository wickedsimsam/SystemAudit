"""
GUI Module
Graphical user interface for the Windows System Audit and Repair Tool
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import logging
from datetime import datetime
from pathlib import Path
import webbrowser

from .auditor import SystemAuditor
from .repairer import SystemRepairer
from .reporter import ReportGenerator

class AuditGUI:
    """Main GUI application class"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Windows System Audit and Repair Tool")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Initialize components
        self.auditor = None
        self.repairer = None
        self.reporter = ReportGenerator()
        self.current_audit_results = None
        self.current_repair_results = None
        
        # Setup logging
        self.setup_logging()
        
        # Create GUI
        self.create_widgets()
        
        # Center window
        self.center_window()
    
    def setup_logging(self):
        """Setup logging for GUI"""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f"gui_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Create main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_main_tab()
        self.create_results_tab()
        self.create_repair_tab()
        self.create_settings_tab()
        
        # Create status bar
        self.create_status_bar()
    
    def create_main_tab(self):
        """Create the main audit tab"""
        main_tab = ttk.Frame(self.notebook)
        self.notebook.add(main_tab, text="System Audit")
        
        # Header
        header_frame = ttk.Frame(main_tab)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = ttk.Label(header_frame, text="Windows System Audit Tool", 
                               font=('Arial', 16, 'bold'))
        title_label.pack()
        
        subtitle_label = ttk.Label(header_frame, 
                                  text="Comprehensive system analysis and automated repair")
        subtitle_label.pack()
        
        # Control panel
        control_frame = ttk.LabelFrame(main_tab, text="Audit Controls", padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Audit options
        options_frame = ttk.Frame(control_frame)
        options_frame.pack(fill=tk.X, pady=5)
        
        self.scan_security_var = tk.BooleanVar(value=True)
        security_check = ttk.Checkbutton(options_frame, text="Security Audit", 
                                        variable=self.scan_security_var)
        security_check.pack(side=tk.LEFT, padx=5)
        
        self.scan_performance_var = tk.BooleanVar(value=True)
        performance_check = ttk.Checkbutton(options_frame, text="Performance Analysis", 
                                           variable=self.scan_performance_var)
        performance_check.pack(side=tk.LEFT, padx=5)
        
        self.scan_registry_var = tk.BooleanVar(value=True)
        registry_check = ttk.Checkbutton(options_frame, text="Registry Check", 
                                        variable=self.scan_registry_var)
        registry_check.pack(side=tk.LEFT, padx=5)
        
        self.scan_files_var = tk.BooleanVar(value=True)
        files_check = ttk.Checkbutton(options_frame, text="File Integrity", 
                                     variable=self.scan_files_var)
        files_check.pack(side=tk.LEFT, padx=5)
        
        # Action buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="Start System Audit", 
                                      command=self.start_audit)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="Stop Audit", 
                                     command=self.stop_audit, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.save_button = ttk.Button(button_frame, text="Save Report", 
                                     command=self.save_report, state=tk.DISABLED)
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        # Progress section
        progress_frame = ttk.LabelFrame(main_tab, text="Audit Progress", padding=10)
        progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                           maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        self.status_label = ttk.Label(progress_frame, text="Ready to start audit")
        self.status_label.pack()
        
        # Log output
        log_frame = ttk.LabelFrame(main_tab, text="Audit Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def create_results_tab(self):
        """Create the results display tab"""
        results_tab = ttk.Frame(self.notebook)
        self.notebook.add(results_tab, text="Results")
        
        # Results toolbar
        toolbar_frame = ttk.Frame(results_tab)
        toolbar_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(toolbar_frame, text="Refresh", command=self.refresh_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Export HTML", command=self.export_html_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Export JSON", command=self.export_json_data).pack(side=tk.LEFT, padx=5)
        
        # Results display
        self.results_notebook = ttk.Notebook(results_tab)
        self.results_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Summary tab
        self.create_summary_tab()
        
        # Issues tab
        self.create_issues_tab()
        
        # System info tab
        self.create_system_info_tab()
    
    def create_summary_tab(self):
        """Create summary results tab"""
        summary_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(summary_frame, text="Summary")
        
        # Health scores
        scores_frame = ttk.LabelFrame(summary_frame, text="System Health Scores", padding=10)
        scores_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.overall_score_label = ttk.Label(scores_frame, text="Overall Health: --", 
                                            font=('Arial', 12, 'bold'))
        self.overall_score_label.pack(pady=5)
        
        self.security_score_label = ttk.Label(scores_frame, text="Security: --")
        self.security_score_label.pack(pady=2)
        
        self.performance_score_label = ttk.Label(scores_frame, text="Performance: --")
        self.performance_score_label.pack(pady=2)
        
        # Summary text
        self.summary_text = scrolledtext.ScrolledText(summary_frame, height=20, state=tk.DISABLED)
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_issues_tab(self):
        """Create issues display tab"""
        issues_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(issues_frame, text="Issues Found")
        
        # Issues treeview
        columns = ('Severity', 'Category', 'Description')
        self.issues_tree = ttk.Treeview(issues_frame, columns=columns, show='tree headings')
        self.issues_tree.heading('#0', text='ID')
        self.issues_tree.heading('Severity', text='Severity')
        self.issues_tree.heading('Category', text='Category')
        self.issues_tree.heading('Description', text='Description')
        
        self.issues_tree.column('#0', width=50)
        self.issues_tree.column('Severity', width=100)
        self.issues_tree.column('Category', width=150)
        self.issues_tree.column('Description', width=400)
        
        # Scrollbars
        issues_scroll_y = ttk.Scrollbar(issues_frame, orient=tk.VERTICAL, command=self.issues_tree.yview)
        issues_scroll_x = ttk.Scrollbar(issues_frame, orient=tk.HORIZONTAL, command=self.issues_tree.xview)
        self.issues_tree.configure(yscrollcommand=issues_scroll_y.set, xscrollcommand=issues_scroll_x.set)
        
        # Pack
        self.issues_tree.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
        issues_scroll_y.grid(row=0, column=1, sticky='ns', pady=10)
        issues_scroll_x.grid(row=1, column=0, sticky='ew', padx=10)
        
        issues_frame.grid_rowconfigure(0, weight=1)
        issues_frame.grid_columnconfigure(0, weight=1)
    
    def create_system_info_tab(self):
        """Create system information tab"""
        info_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(info_frame, text="System Info")
        
        # System info text
        self.info_text = scrolledtext.ScrolledText(info_frame, height=25, state=tk.DISABLED)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_repair_tab(self):
        """Create the repair tab"""
        repair_tab = ttk.Frame(self.notebook)
        self.notebook.add(repair_tab, text="Repair")
        
        # Repair controls
        control_frame = ttk.LabelFrame(repair_tab, text="Repair Controls", padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(control_frame, text="Start Auto Repair", 
                  command=self.start_repair).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Stop Repair", 
                  command=self.stop_repair).pack(side=tk.LEFT, padx=5)
        
        # Repair options
        options_frame = ttk.Frame(control_frame)
        options_frame.pack(fill=tk.X, pady=10)
        
        self.repair_security_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Repair Security Issues", 
                       variable=self.repair_security_var).pack(side=tk.LEFT, padx=5)
        
        self.repair_performance_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Optimize Performance", 
                       variable=self.repair_performance_var).pack(side=tk.LEFT, padx=5)
        
        self.repair_registry_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Clean Registry", 
                       variable=self.repair_registry_var).pack(side=tk.LEFT, padx=5)
        
        self.repair_files_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Repair System Files", 
                       variable=self.repair_files_var).pack(side=tk.LEFT, padx=5)
        
        # Repair progress
        repair_progress_frame = ttk.LabelFrame(repair_tab, text="Repair Progress", padding=10)
        repair_progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.repair_progress_var = tk.DoubleVar()
        self.repair_progress_bar = ttk.Progressbar(repair_progress_frame, 
                                                  variable=self.repair_progress_var, 
                                                  maximum=100)
        self.repair_progress_bar.pack(fill=tk.X, pady=5)
        
        self.repair_status_label = ttk.Label(repair_progress_frame, text="Ready to start repairs")
        self.repair_status_label.pack()
        
        # Repair log
        repair_log_frame = ttk.LabelFrame(repair_tab, text="Repair Log", padding=10)
        repair_log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.repair_log_text = scrolledtext.ScrolledText(repair_log_frame, height=15, state=tk.DISABLED)
        self.repair_log_text.pack(fill=tk.BOTH, expand=True)
    
    def create_settings_tab(self):
        """Create the settings tab"""
        settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(settings_tab, text="Settings")
        
        # Output settings
        output_frame = ttk.LabelFrame(settings_tab, text="Output Settings", padding=10)
        output_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(output_frame, text="Report Output Directory:").pack(anchor=tk.W)
        
        output_dir_frame = ttk.Frame(output_frame)
        output_dir_frame.pack(fill=tk.X, pady=5)
        
        self.output_dir_var = tk.StringVar(value="./reports")
        self.output_dir_entry = ttk.Entry(output_dir_frame, textvariable=self.output_dir_var)
        self.output_dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(output_dir_frame, text="Browse", 
                  command=self.browse_output_dir).pack(side=tk.RIGHT, padx=5)
        
        # Advanced settings
        advanced_frame = ttk.LabelFrame(settings_tab, text="Advanced Settings", padding=10)
        advanced_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.verbose_logging_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(advanced_frame, text="Enable Verbose Logging", 
                       variable=self.verbose_logging_var).pack(anchor=tk.W, pady=2)
        
        self.auto_open_report_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(advanced_frame, text="Auto-open Report After Audit", 
                       variable=self.auto_open_report_var).pack(anchor=tk.W, pady=2)
        
        self.create_backup_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(advanced_frame, text="Create System Backup Before Repair", 
                       variable=self.create_backup_var).pack(anchor=tk.W, pady=2)
        
        # About section
        about_frame = ttk.LabelFrame(settings_tab, text="About", padding=10)
        about_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        about_text = """Windows System Audit and Repair Tool
Version 1.0

This comprehensive tool performs:
- System security analysis
- Performance optimization
- Registry integrity checking
- File system verification
- Automated problem repair

For best results, run this tool as Administrator.
        """
        
        about_label = ttk.Label(about_frame, text=about_text, justify=tk.LEFT)
        about_label.pack(padx=10, pady=10)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.status_bar, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.time_label = ttk.Label(self.status_bar, text="", relief=tk.SUNKEN)
        self.time_label.pack(side=tk.RIGHT)
        
        self.update_time()
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def update_time(self):
        """Update time display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def log_message(self, message, level="INFO"):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        self.logger.info(f"{level}: {message}")
    
    def repair_log_message(self, message, level="INFO"):
        """Add message to repair log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.repair_log_text.config(state=tk.NORMAL)
        self.repair_log_text.insert(tk.END, log_entry)
        self.repair_log_text.see(tk.END)
        self.repair_log_text.config(state=tk.DISABLED)
        
        self.logger.info(f"REPAIR {level}: {message}")
    
    def start_audit(self):
        """Start system audit"""
        self.log_message("Starting system audit...")
        
        # Update UI state
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.save_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        
        # Start audit in separate thread
        self.audit_thread = threading.Thread(target=self.run_audit)
        self.audit_thread.daemon = True
        self.audit_thread.start()
    
    def run_audit(self):
        """Run the audit process"""
        try:
            self.auditor = SystemAuditor()
            
            # Update progress
            self.root.after(0, lambda: self.progress_var.set(10))
            self.root.after(0, lambda: self.log_message("Initializing auditor..."))
            
            # Run audit
            self.root.after(0, lambda: self.progress_var.set(30))
            self.root.after(0, lambda: self.log_message("Performing system analysis..."))
            
            self.current_audit_results = self.auditor.run_full_audit()
            
            self.root.after(0, lambda: self.progress_var.set(80))
            self.root.after(0, lambda: self.log_message("Analysis complete, generating report..."))
            
            # Generate report
            report_path = self.reporter.generate_report(self.current_audit_results, 
                                                        self.output_dir_var.get())
            
            self.root.after(0, lambda: self.progress_var.set(100))
            self.root.after(0, lambda: self.log_message(f"Audit complete! Report saved to: {report_path}"))
            
            # Update UI
            self.root.after(0, self.audit_complete)
            
            # Auto-open report if enabled
            if self.auto_open_report_var.get():
                self.root.after(1000, lambda: webbrowser.open(f'file://{report_path}'))
            
        except Exception as e:
            error_msg = f"Audit failed: {str(e)}"
            self.root.after(0, lambda: self.log_message(error_msg, "ERROR"))
            self.root.after(0, self.audit_complete)
    
    def audit_complete(self):
        """Handle audit completion"""
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.save_button.config(state=tk.NORMAL)
        self.status_label.config(text="Audit complete")
        
        # Update results display
        self.refresh_results()
        
        # Switch to results tab
        self.notebook.select(1)
    
    def stop_audit(self):
        """Stop the audit process"""
        self.log_message("Stopping audit...", "WARNING")
        # Note: Actual stopping would require more complex implementation
        self.audit_complete()
    
    def start_repair(self):
        """Start repair process"""
        if not self.current_audit_results:
            messagebox.showwarning("No Audit Data", "Please run a system audit first.")
            return
        
        self.repair_log_message("Starting automated repairs...")
        
        # Update UI state
        self.repair_progress_var.set(0)
        
        # Start repair in separate thread
        self.repair_thread = threading.Thread(target=self.run_repair)
        self.repair_thread.daemon = True
        self.repair_thread.start()
    
    def run_repair(self):
        """Run the repair process"""
        try:
            self.repairer = SystemRepairer()
            
            self.root.after(0, lambda: self.repair_progress_var.set(10))
            self.root.after(0, lambda: self.repair_log_message("Initializing repairer..."))
            
            self.root.after(0, lambda: self.repair_progress_var.set(30))
            self.root.after(0, lambda: self.repair_log_message("Performing repairs..."))
            
            self.current_repair_results = self.repairer.repair_issues(self.current_audit_results)
            
            self.root.after(0, lambda: self.repair_progress_var.set(80))
            self.root.after(0, lambda: self.repair_log_message("Generating repair report..."))
            
            # Generate repair report
            repair_report_path = self.reporter.generate_repair_report(self.current_repair_results, 
                                                                       self.output_dir_var.get())
            
            self.root.after(0, lambda: self.repair_progress_var.set(100))
            self.root.after(0, lambda: self.repair_log_message(f"Repairs complete! Report saved to: {repair_report_path}"))
            
            # Show reboot message if needed
            if self.current_repair_results.get('reboot_required', False):
                self.root.after(0, lambda: messagebox.showwarning(
                    "Reboot Required", 
                    "Some repairs require a system reboot to take effect. Please restart your computer."
                ))
            
            # Auto-open repair report if enabled
            if self.auto_open_report_var.get():
                self.root.after(1000, lambda: webbrowser.open(f'file://{repair_report_path}'))
            
            self.root.after(0, self.repair_complete)
            
        except Exception as e:
            error_msg = f"Repair failed: {str(e)}"
            self.root.after(0, lambda: self.repair_log_message(error_msg, "ERROR"))
            self.root.after(0, self.repair_complete)
    
    def repair_complete(self):
        """Handle repair completion"""
        self.repair_status_label.config(text="Repairs complete")
    
    def stop_repair(self):
        """Stop the repair process"""
        self.repair_log_message("Stopping repairs...", "WARNING")
        self.repair_complete()
    
    def refresh_results(self):
        """Refresh the results display"""
        if not self.current_audit_results:
            return
        
        # Update summary
        self.update_summary_display()
        
        # Update issues
        self.update_issues_display()
        
        # Update system info
        self.update_system_info_display()
    
    def update_summary_display(self):
        """Update summary display"""
        if not self.current_audit_results:
            return
        
        # Calculate scores
        summary_stats = self.reporter._calculate_summary_stats(self.current_audit_results)
        
        self.overall_score_label.config(
            text=f"Overall Health: {summary_stats['health_score']}%"
        )
        self.security_score_label.config(
            text=f"Security: {summary_stats['security_score']}%"
        )
        self.performance_score_label.config(
            text=f"Performance: {summary_stats['performance_score']}%"
        )
        
        # Generate summary text
        summary_text = f"""System Audit Summary
=====================

Audit completed: {self.current_audit_results.get('timestamp', 'Unknown')}

Health Scores:
- Overall: {summary_stats['health_score']}%
- Security: {summary_stats['security_score']}%
- Performance: {summary_stats['performance_score']}%

Issues Found:
- Critical: {summary_stats['critical_issues']}
- Warnings: {summary_stats['warning_issues']}
- Information: {summary_stats['info_issues']}
- Total: {summary_stats['total_issues']}

Recommendations:
"""
        
        for rec in self.current_audit_results.get('recommendations', []):
            summary_text += f"\n- {rec.get('description', 'No description')} [{rec.get('priority', 'Unknown')}]"
        
        self.summary_text.config(state=tk.NORMAL)
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(1.0, summary_text)
        self.summary_text.config(state=tk.DISABLED)
    
    def update_issues_display(self):
        """Update issues tree display"""
        # Clear existing items
        for item in self.issues_tree.get_children():
            self.issues_tree.delete(item)
        
        if not self.current_audit_results:
            return
        
        issues_found = self.current_audit_results.get('issues_found', {})
        issue_id = 1
        
        # Add critical issues
        for issue in issues_found.get('critical', []):
            issue_text = issue if isinstance(issue, str) else issue.get('description', 'Unknown')
            self.issues_tree.insert('', 'end', text=str(issue_id), 
                                   values=('Critical', 'Security', issue_text))
            issue_id += 1
        
        # Add warning issues
        for issue in issues_found.get('warning', []):
            issue_text = issue if isinstance(issue, str) else issue.get('description', 'Unknown')
            self.issues_tree.insert('', 'end', text=str(issue_id), 
                                   values=('Warning', 'Performance', issue_text))
            issue_id += 1
        
        # Add info issues
        for issue in issues_found.get('info', []):
            issue_text = issue if isinstance(issue, str) else issue.get('description', 'Unknown')
            self.issues_tree.insert('', 'end', text=str(issue_id), 
                                   values=('Info', 'General', issue_text))
            issue_id += 1
    
    def update_system_info_display(self):
        """Update system information display"""
        if not self.current_audit_results:
            return
        
        system_info = self.current_audit_results.get('system_info', {})
        
        info_text = "System Information\n"
        info_text += "=" * 50 + "\n\n"
        
        # OS Information
        os_info = system_info.get('os', {})
        info_text += "Operating System:\n"
        info_text += f"  Name: {os_info.get('name', 'Unknown')}\n"
        info_text += f"  Version: {os_info.get('version', 'Unknown')}\n"
        info_text += f"  Architecture: {os_info.get('architecture', 'Unknown')}\n"
        info_text += f"  Processor: {os_info.get('processor', 'Unknown')}\n\n"
        
        # Hardware Information
        hardware = system_info.get('hardware', {})
        info_text += "Hardware:\n"
        info_text += f"  CPU Cores: {hardware.get('cpu_count', 'Unknown')}\n"
        info_text += f"  Total Memory: {hardware.get('memory_total', 0) / 1073741824:.2f} GB\n"
        info_text += f"  Manufacturer: {hardware.get('manufacturer', 'Unknown')}\n"
        info_text += f"  Model: {hardware.get('model', 'Unknown')}\n\n"
        
        # Disk Information
        info_text += "Disk Usage:\n"
        for partition in hardware.get('disk_partitions', []):
            info_text += f"  {partition.get('device', 'Unknown')}: "
            info_text += f"{partition.get('percent', 0):.1f}% used\n"
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
    
    def save_report(self):
        """Save report to custom location"""
        if not self.current_audit_results:
            messagebox.showwarning("No Data", "No audit data to save.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("HTML files", "*.html"), ("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    import json
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(self.current_audit_results, f, indent=2, default=str)
                else:
                    html_content = self.reporter._generate_html_report(self.current_audit_results)
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                
                messagebox.showinfo("Success", f"Report saved to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save report: {str(e)}")
    
    def export_html_report(self):
        """Export HTML report"""
        if not self.current_audit_results:
            messagebox.showwarning("No Data", "No audit data to export.")
            return
        
        self.save_report()
    
    def export_json_data(self):
        """Export JSON data"""
        if not self.current_audit_results:
            messagebox.showwarning("No Data", "No audit data to export.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                import json
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.current_audit_results, f, indent=2, default=str)
                messagebox.showinfo("Success", f"Data exported to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export data: {str(e)}")
    
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)
    
    def run(self):
        """Run the GUI application"""
        self.root.mainloop()
