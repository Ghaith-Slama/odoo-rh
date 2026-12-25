from odoo import api, fields, models
from datetime import datetime, timedelta


class HrManagementDashboardSimple(models.TransientModel):
    """Simplified dashboard that works without module upgrade"""
    _name = 'hr.management.dashboard.simple'
    _description = 'HR Dashboard - Simple'

    # Text field to display all statistics (no database columns needed!)
    statistics_html = fields.Html(
        string='Dashboard Statistics',
        compute='_compute_statistics',
        store=False
    )

    @api.depends()
    def _compute_statistics(self):
        """Compute all statistics and format as HTML"""
        for record in self:
            try:
                # Calculate all values
                total_emp = self.env['hr.employee'].search_count([])
                total_dept = self.env['hr.department'].search_count([])
                pending = self.env['hr.leave'].search_count([('state', 'in', ('confirm', 'validate1'))])
                approved = self.env['hr.leave'].search_count([('state', '=', 'validate')])
                
                # Attendance from last 30 days
                date_from = datetime.now() - timedelta(days=30)
                attendances = self.env['hr.attendance'].search([
                    ('check_in', '>=', date_from.strftime('%Y-%m-%d 00:00:00'))
                ])
                att_count = len(attendances)
                att_hours = sum(attendances.mapped('worked_hours')) if attendances else 0.0
                
                # Build HTML
                html = f"""
                <div style="font-family: Arial; padding: 20px;">
                    <h2 style="color: #2c3e50;">📊 HR Management Dashboard</h2>
                    
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; margin-top: 20px;">
                        <div style="background: #3498db; color: white; padding: 20px; border-radius: 8px;">
                            <h3 style="margin: 0;">👥 Total Employees</h3>
                            <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{total_emp}</p>
                        </div>
                        
                        <div style="background: #9b59b6; color: white; padding: 20px; border-radius: 8px;">
                            <h3 style="margin: 0;">🏢 Total Departments</h3>
                            <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{total_dept}</p>
                        </div>
                        
                        <div style="background: #e67e22; color: white; padding: 20px; border-radius: 8px;">
                            <h3 style="margin: 0;">⏰ Pending Time Off</h3>
                            <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{pending}</p>
                        </div>
                        
                        <div style="background: #27ae60; color: white; padding: 20px; border-radius: 8px;">
                            <h3 style="margin: 0;">✅ Approved Time Off</h3>
                            <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{approved}</p>
                        </div>
                        
                        <div style="background: #16a085; color: white; padding: 20px; border-radius: 8px;">
                            <h3 style="margin: 0;">📅 Attendance Records (30 days)</h3>
                            <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{att_count}</p>
                        </div>
                        
                        <div style="background: #2980b9; color: white; padding: 20px; border-radius: 8px;">
                            <h3 style="margin: 0;">⏱️ Total Hours Worked</h3>
                            <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{att_hours:.2f}h</p>
                        </div>
                    </div>
                    
                    <p style="margin-top: 20px; color: #7f8c8d; font-size: 12px;">
                        Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                    </p>
                </div>
                """
                
                record.statistics_html = html
                
            except Exception as e:
                record.statistics_html = f"<div style='color: red;'>Error loading dashboard: {str(e)}</div>"
