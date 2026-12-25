# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta


class HrResourceAssignment(models.Model):
    """Assignment of employees to projects and tasks"""
    _name = 'hr.resource.assignment'
    _description = 'Resource Assignment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_start desc, priority desc'

    name = fields.Char(string='Assignment Name', compute='_compute_name', store=True)
    
    # Employee
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    department_id = fields.Many2one(
        'hr.department',
        related='employee_id.department_id',
        string='Department',
        store=True,
        readonly=True
    )
    
    # Project and Task
    project_id = fields.Many2one(
        'project.project.custom',
        string='Project',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    task_id = fields.Many2one(
        'project.task.custom',
        string='Task',
        domain="[('project_id', '=', project_id)]",
        ondelete='cascade',
        tracking=True
    )
    resource_need_id = fields.Many2one(
        'project.resource.need',
        string='Resource Need',
        ondelete='set null'
    )
    
    # Dates
    date_start = fields.Date(string='Start Date', required=True, tracking=True)
    date_end = fields.Date(string='End Date', required=True, tracking=True)
    duration_days = fields.Integer(
        string='Duration (Days)',
        compute='_compute_duration',
        store=True
    )
    
    # Allocation
    allocation_percentage = fields.Float(
        string='Allocation (%)',
        default=100.0,
        help='Percentage of time allocated to this assignment (0-100)'
    )
    estimated_hours = fields.Float(string='Estimated Hours')
    actual_hours = fields.Float(string='Actual Hours')
    
    # Priority
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1', tracking=True)
    
    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('proposed', 'Proposed'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Approval workflow
    proposed_by_id = fields.Many2one(
        'res.users',
        string='Proposed By',
        default=lambda self: self.env.user
    )
    approved_by_id = fields.Many2one('res.users', string='Approved By')
    approval_date = fields.Datetime(string='Approval Date')
    
    # Recommendation
    is_recommended = fields.Boolean(
        string='AI Recommended',
        default=False,
        help='This assignment was recommended by the matching algorithm'
    )
    match_score = fields.Float(
        string='Match Score',
        help='Score from the recommendation algorithm (0-100)'
    )
    recommendation_reason = fields.Text(string='Recommendation Reason')
    
    # Notes
    notes = fields.Text(string='Notes')
    
    # Related fields
    project_manager_id = fields.Many2one(
        'hr.employee',
        related='project_id.manager_id',
        string='Project Manager',
        store=True,
        readonly=True
    )

    @api.depends('employee_id', 'project_id', 'task_id')
    def _compute_name(self):
        for assignment in self:
            parts = [assignment.employee_id.name or 'Employee']
            if assignment.task_id:
                parts.append(assignment.task_id.name)
            elif assignment.project_id:
                parts.append(assignment.project_id.name)
            assignment.name = ' - '.join(parts)

    @api.depends('date_start', 'date_end')
    def _compute_duration(self):
        for assignment in self:
            if assignment.date_start and assignment.date_end:
                delta = assignment.date_end - assignment.date_start
                assignment.duration_days = delta.days + 1
            else:
                assignment.duration_days = 0

    @api.constrains('date_start', 'date_end')
    def _check_dates(self):
        for assignment in self:
            if assignment.date_end < assignment.date_start:
                raise ValidationError(_('End date cannot be before start date!'))

    @api.constrains('allocation_percentage')
    def _check_allocation(self):
        for assignment in self:
            if assignment.allocation_percentage < 0 or assignment.allocation_percentage > 100:
                raise ValidationError(_('Allocation must be between 0 and 100%!'))

    @api.constrains('employee_id', 'date_start', 'date_end')
    def _check_employee_availability(self):
        """Check if employee is not over-allocated"""
        for assignment in self:
            if assignment.state in ('assigned', 'in_progress'):
                # Find overlapping assignments
                overlapping = self.search([
                    ('employee_id', '=', assignment.employee_id.id),
                    ('id', '!=', assignment.id),
                    ('state', 'in', ('assigned', 'in_progress')),
                    '|',
                    '&', ('date_start', '<=', assignment.date_start), 
                         ('date_end', '>=', assignment.date_start),
                    '&', ('date_start', '<=', assignment.date_end), 
                         ('date_end', '>=', assignment.date_end),
                ])
                
                if overlapping:
                    total_allocation = sum(overlapping.mapped('allocation_percentage'))
                    total_allocation += assignment.allocation_percentage
                    
                    if total_allocation > 100:
                        raise ValidationError(
                            _('Employee %s is over-allocated during this period! '
                              'Total allocation: %.1f%%') % 
                            (assignment.employee_id.name, total_allocation)
                        )

    def action_propose(self):
        """Propose the assignment for approval"""
        self.ensure_one()
        if self.state != 'draft':
            raise UserError(_('Only draft assignments can be proposed!'))
        self.write({
            'state': 'proposed',
            'proposed_by_id': self.env.user.id,
        })

    def action_approve(self):
        """Approve and confirm the assignment"""
        for assignment in self:
            if assignment.state != 'proposed':
                raise UserError(_('Only proposed assignments can be approved!'))
            assignment.write({
                'state': 'assigned',
                'approved_by_id': self.env.user.id,
                'approval_date': fields.Datetime.now(),
            })

    def action_reject(self):
        """Reject the assignment"""
        self.ensure_one()
        if self.state != 'proposed':
            raise UserError(_('Only proposed assignments can be rejected!'))
        self.write({'state': 'cancelled'})

    def action_start(self):
        """Start working on the assignment"""
        for assignment in self:
            if assignment.state != 'assigned':
                raise UserError(_('Only assigned assignments can be started!'))
            assignment.write({'state': 'in_progress'})

    def action_complete(self):
        """Mark assignment as completed"""
        for assignment in self:
            if assignment.state != 'in_progress':
                raise UserError(_('Only in-progress assignments can be completed!'))
            assignment.write({'state': 'completed'})

    def action_cancel(self):
        """Cancel the assignment"""
        self.write({'state': 'cancelled'})

    def action_reset_to_draft(self):
        """Reset to draft"""
        self.write({'state': 'draft'})


class HrResourceAvailability(models.Model):
    """Track employee availability for resource planning"""
    _name = 'hr.resource.availability'
    _description = 'Employee Availability'
    _order = 'date desc'

    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='cascade',
        index=True
    )
    date = fields.Date(string='Date', required=True, index=True, default=fields.Date.today)
    
    # Availability status
    is_available = fields.Boolean(string='Available', default=True)
    availability_percentage = fields.Float(
        string='Availability %',
        default=100.0,
        help='Percentage of working time available'
    )
    
    # Reasons for unavailability
    reason_type = fields.Selection([
        ('leave', 'On Leave'),
        ('training', 'Training'),
        ('meeting', 'Meeting'),
        ('project', 'Project Work'),
        ('other', 'Other'),
    ], string='Reason Type')
    
    reason = fields.Text(string='Reason')
    
    # Computed fields
    total_allocation = fields.Float(
        string='Total Allocation %',
        compute='_compute_total_allocation',
        help='Total percentage allocated to assignments'
    )
    remaining_capacity = fields.Float(
        string='Remaining Capacity %',
        compute='_compute_remaining_capacity'
    )

    _sql_constraints = [
        ('employee_date_unique', 'unique(employee_id, date)', 
         'Only one availability record per employee per day!'),
    ]

    def _compute_total_allocation(self):
        """Calculate total allocation from assignments"""
        Assignment = self.env['hr.resource.assignment']
        for availability in self:
            assignments = Assignment.search([
                ('employee_id', '=', availability.employee_id.id),
                ('date_start', '<=', availability.date),
                ('date_end', '>=', availability.date),
                ('state', 'in', ('assigned', 'in_progress')),
            ])
            availability.total_allocation = sum(assignments.mapped('allocation_percentage'))

    @api.depends('availability_percentage', 'total_allocation')
    def _compute_remaining_capacity(self):
        for availability in self:
            availability.remaining_capacity = (
                availability.availability_percentage - availability.total_allocation
            )
