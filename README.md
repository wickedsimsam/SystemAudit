# Windows System Audit and Repair Tool

A comprehensive Windows application that thoroughly audits and assesses system health, provides detailed reports of problems found, and repairs all detected issues automatically.

## Features

### System Audit
- **System Information Gathering**: OS details, hardware specifications, installed software
- **Security Audit**: Windows Update status, firewall configuration, user accounts, antivirus status
- **Performance Analysis**: CPU, memory, disk usage, network performance, startup programs
- **Registry Audit**: Security settings, performance issues, orphaned entries, file associations
- **File Integrity Check**: Critical system files verification, DLL integrity checking

### Automated Repair
- **Security Repairs**: Windows Update fixes, firewall enablement, service management
- **Performance Optimization**: Startup program cleanup, service repairs, disk optimization
- **Registry Cleaning**: Orphaned entry removal, file association fixes
- **System File Repair**: SFC and DISM integration, missing file restoration
- **System Cleanup**: Temporary file removal, memory optimization

### Reporting
- **HTML Reports**: Professional, interactive reports with charts and progress indicators
- **JSON Data**: Raw audit data for further analysis
- **Repair Reports**: Detailed logs of all repair actions taken
- **Health Scores**: Overall system health, security, and performance metrics

## Installation

### Prerequisites
- Windows 10 or later
- Python 3.8 or higher
- Administrator privileges (recommended for full functionality)

### Setup
1. Clone or download this repository
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Dependencies
- `psutil` - System and process utilities
- `wmi` - Windows Management Instrumentation
- `pywin32` - Windows API access
- `requests` - HTTP library
- `Jinja2` - Template engine for reports
- `colorama` - Colored terminal output
- `tabulate` - Table formatting

## Usage

### GUI Mode (Recommended)
```bash
python main.py
```
Launches the graphical user interface with:
- Interactive audit controls
- Real-time progress monitoring
- Detailed results display
- Automated repair options
- Customizable settings

### Command Line Mode
```bash
# Run audit only
python main.py --audit

# Run audit and repair
python main.py --audit --repair

# Custom output directory
python main.py --audit --output ./custom_reports

# Verbose logging
python main.py --audit --verbose
```

## GUI Interface

### Main Audit Tab
- Select audit components (Security, Performance, Registry, Files)
- Start/stop audit controls
- Real-time progress bar and status updates
- Live audit log output

### Results Tab
- **Summary**: System health scores and overview
- **Issues**: Categorized list of all detected problems
- **System Info**: Detailed hardware and software information
- Export options for HTML and JSON formats

### Repair Tab
- Automated repair options
- Progress monitoring
- Detailed repair logs
- Reboot notifications

### Settings Tab
- Output directory configuration
- Advanced options
- Logging preferences
- About information

## Audit Components

### Security Audit
- Windows Update service status and pending updates
- Firewall profile configuration
- User account security analysis
- Antivirus/antimalware detection
- System security policies review

### Performance Analysis
- CPU usage and core analysis
- Memory utilization and swap usage
- Disk space and performance metrics
- Network interface statistics
- Startup program optimization recommendations
- Service status analysis

### Registry Audit
- Security permission checks
- Performance bottleneck identification
- Orphaned uninstall entries
- File association integrity
- Registry size and health analysis

### File Integrity
- Critical system file verification
- DLL integrity checking
- Hash verification for system files
- Missing file detection
- Version consistency checks

## Repair Functions

### Security Repairs
- Windows Update service reset and repair
- Firewall enablement for all profiles
- Critical security service management
- User account security recommendations

### Performance Optimization
- Unnecessary startup program removal
- Automatic service startup fixes
- Disk cleanup and defragmentation
- Memory optimization
- Power plan optimization

### Registry Cleaning
- Orphaned uninstall entry removal
- File association restoration
- Registry compaction and optimization
- Permission repairs

### System File Repair
- SFC (System File Checker) integration
- DISM (Deployment Image Servicing) repair
- Component store cleanup
- System restore point creation

## Reports

### HTML Reports
- Professional, responsive design
- Interactive charts and progress bars
- Categorized issue display
- Detailed system information
- Actionable recommendations

### JSON Data
- Complete audit data export
- Machine-readable format
- Integration with other tools
- Backup and archival capabilities

## Safety Features

### Backup Creation
- System restore point creation before repairs
- Registry backup before modifications
- Critical file verification

### Revert Capabilities
- Service restoration
- Registry rollback capability
- System restore integration

### Logging
- Comprehensive audit logs
- Detailed repair action logs
- Error tracking and reporting
- Timestamped operations

## System Requirements

### Minimum Requirements
- Windows 10 (version 1903 or later)
- 4 GB RAM
- 2 GB free disk space
- Administrator privileges

### Recommended Requirements
- Windows 11
- 8 GB RAM
- 10 GB free disk space
- Solid State Drive (SSD)
- Administrator privileges

## Troubleshooting

### Common Issues

#### "Access Denied" Errors
- Run the application as Administrator
- Check user account control (UAC) settings
- Verify Windows permissions

#### Audit Fails to Start
- Ensure all dependencies are installed
- Check Windows Management Instrumentation (WMI) service
- Verify Python installation and PATH

#### Repair Functions Don't Work
- Administrator privileges required for most repairs
- Some repairs may require system reboot
- Check Windows Update service status

#### Reports Don't Generate
- Verify output directory permissions
- Check available disk space
- Ensure Jinja2 template engine is installed

### Log Files
Log files are created in the `logs/` directory:
- `system_audit_YYYYMMDD_HHMMSS.log` - Main audit logs
- `gui_audit_YYYYMMDD_HHMMSS.log` - GUI-specific logs

### Support
For issues and support:
1. Check the log files for error details
2. Verify system requirements are met
3. Run as Administrator for full functionality
4. Ensure Windows is up to date

## Security Considerations

### Privacy
- No personal data is transmitted externally
- All analysis is performed locally
- Reports contain only system information

### Permissions
- Requires Administrator privileges for comprehensive analysis
- Registry access for security and performance checks
- File system access for integrity verification

### Data Protection
- Local storage only
- No network communications
- User-controlled report generation

## License

This software is provided as-is for educational and personal use. Use at your own risk.

## Disclaimer

This tool performs comprehensive system changes. Always create system backups before running repairs. The author is not responsible for any system damage or data loss.

## Version History

### Version 1.0
- Initial release
- Comprehensive system auditing
- Automated repair functionality
- HTML and JSON reporting
- GUI and CLI interfaces
