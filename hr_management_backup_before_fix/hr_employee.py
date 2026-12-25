from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    joining_date = fields.Date(
        string='Joining Date',
        help='The date on which the employee joined the company.',
    )
    employment_status = fields.Selection(
        [
            ('active', 'Active'),
            ('on_leave', 'On Leave'),
            ('inactive', 'Inactive'),
        ],
        string='Employment Status',
        default='active',
        required=True,
        tracking=True,
    )
    
    # Skills management
    skill_ids = fields.One2many(
        'hr.employee.skill.custom',
        'employee_id',
        string='Skills'
    )
    skill_count = fields.Integer(
        string='Number of Skills',
        compute='_compute_skill_count',
    )
    certified_skill_count = fields.Integer(
        string='Certified Skills',
        compute='_compute_skill_count',
    )

    @api.constrains('joining_date')
    def _check_joining_date(self):
        for employee in self:
            if employee.joining_date and employee.joining_date > fields.Date.today():
                raise ValidationError('The joining date cannot be in the future.')

    @api.depends('skill_ids', 'skill_ids.is_certified')
    def _compute_skill_count(self):
        for employee in self:
            employee.skill_count = len(employee.skill_ids)
            employee.certified_skill_count = len(
                employee.skill_ids.filtered('is_certified')
            )

    def action_view_skills(self):
        """Open employee skills"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Skills',
            'res_model': 'hr.employee.skill.custom',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }

