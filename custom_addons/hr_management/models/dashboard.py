from odoo import api, fields, models
from datetime import datetime, timedelta


class HrManagementDashboard(models.TransientModel):
    _name = 'hr.management.dashboard'
    _description = 'HR Management Dashboard'

    name = fields.Char(string='Dashboard Name', default='HR Dashboard')
    
    # Simple fields that will be populated by default_get (NEVER cached by browser!)
    total_employees = fields.Integer(string='Total Employees', readonly=True)
    active_employees = fields.Integer(string='Active Employees', readonly=True)
    employees_on_leave = fields.Integer(string='Employees On Leave', readonly=True)
    inactive_employees = fields.Integer(string='Inactive Employees', readonly=True)
    total_departments = fields.Integer(string='Total Departments', readonly=True)
    approved_leaves = fields.Integer(string='Approved Leaves', readonly=True)
    pending_leaves = fields.Integer(string='Pending Leaves', readonly=True)
    attendance_count = fields.Integer(string='Attendance Records', readonly=True)
    attendance_hours = fields.Float(string='Total Hours Worked', digits=(16, 2), readonly=True)

    @api.model
    def default_get(self, fields_list):
        """Override default_get to populate fields with FRESH data on EVERY load"""
        res = super(HrManagementDashboard, self).default_get(fields_list)
        
        # Employee statistics - ALWAYS FRESH!
        res['total_employees'] = self.env['hr.employee'].search_count([])
        res['active_employees'] = self.env['hr.employee'].search_count([('employment_status', '=', 'active')])
        res['employees_on_leave'] = self.env['hr.employee'].search_count([('employment_status', '=', 'on_leave')])
        res['inactive_employees'] = self.env['hr.employee'].search_count([('employment_status', '=', 'inactive')])
        
        # Department statistics
        res['total_departments'] = self.env['hr.department'].search_count([])
        
        # Leave statistics
        res['approved_leaves'] = self.env['hr.leave'].search_count([('state', '=', 'validate')])
        res['pending_leaves'] = self.env['hr.leave'].search_count([('state', '=', 'confirm')])
        
        # Attendance last 30 days
        date_from = datetime.now() - timedelta(days=30)
        attendances = self.env['hr.attendance'].search([
            ('check_in', '>=', date_from.strftime('%Y-%m-%d 00:00:00'))
        ])
        res['attendance_count'] = len(attendances)
        res['attendance_hours'] = sum(attendances.mapped('worked_hours')) if attendances else 0.0
        
        return res

    def action_view_employees(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Employees',
            'res_model': 'hr.employee',
            'view_mode': 'kanban,tree,form',
            'domain': [],
        }

    def action_view_departments(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Departments',
            'res_model': 'hr.department',
            'view_mode': 'tree,form',
            'domain': [],
        }

    def action_view_leaves(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Time Off Requests',
            'res_model': 'hr.leave',
            'view_mode': 'tree,form',
            'domain': [],
        }

    def action_view_attendances(self):
        date_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        return {
            'type': 'ir.actions.act_window',
            'name': 'Recent Attendances',
            'res_model': 'hr.attendance',
            'view_mode': 'tree,form',
            'domain': [('check_in', '>=', date_from)],
        }
