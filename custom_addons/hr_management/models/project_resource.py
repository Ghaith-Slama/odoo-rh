# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ProjectProject(models.Model):
    """Extension of project.project for resource management"""
    _name = 'project.project.custom'
    _description = 'Project with Resource Management'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, date_start desc, name'

    name = fields.Char(string='Project Name', required=True, tracking=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    
    # Dates
    date_start = fields.Date(string='Start Date', tracking=True)
    date_end = fields.Date(string='End Date', tracking=True)
    
    # Priority and Status
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1', tracking=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('planning', 'Planning'),
        ('in_progress', 'In Progress'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Organization
    department_id = fields.Many2one('hr.department', string='Department')
    manager_id = fields.Many2one('hr.employee', string='Project Manager', tracking=True)
    
    # Tasks and Resources
    task_ids = fields.One2many('project.task.custom', 'project_id', string='Tasks')
    task_count = fields.Integer(string='Tasks', compute='_compute_task_count')
    
    resource_need_ids = fields.One2many(
        'project.resource.need',
        'project_id',
        string='Resource Needs'
    )
    resource_need_count = fields.Integer(
        string='Resource Needs',
        compute='_compute_resource_need_count'
    )
    
    assignment_ids = fields.One2many(
        'hr.resource.assignment',
        'project_id',
        string='Assignments'
    )
    assignment_count = fields.Integer(
        string='Assignments',
        compute='_compute_assignment_count'
    )
    
    # Statistics
    total_estimated_hours = fields.Float(
        string='Total Estimated Hours',
        compute='_compute_hours',
        store=True
    )
    total_progress = fields.Float(
        string='Overall Progress (%)',
        compute='_compute_progress',
        store=True
    )
    
    # Colors for kanban
    color = fields.Integer(string='Color Index')

    @api.depends('task_ids')
    def _compute_task_count(self):
        for project in self:
            project.task_count = len(project.task_ids)

    @api.depends('resource_need_ids')
    def _compute_resource_need_count(self):
        for project in self:
            project.resource_need_count = len(project.resource_need_ids)

    @api.depends('assignment_ids')
    def _compute_assignment_count(self):
        for project in self:
            project.assignment_count = len(project.assignment_ids)

    @api.depends('task_ids.estimated_hours')
    def _compute_hours(self):
        for project in self:
            project.total_estimated_hours = sum(project.task_ids.mapped('estimated_hours'))

    @api.depends('task_ids.progress')
    def _compute_progress(self):
        for project in self:
            if project.task_ids:
                project.total_progress = sum(project.task_ids.mapped('progress')) / len(project.task_ids)
            else:
                project.total_progress = 0.0

    @api.constrains('date_start', 'date_end')
    def _check_project_dates(self):
        for project in self:
            if project.date_start and project.date_end:
                if project.date_end < project.date_start:
                    raise ValidationError(_('End date cannot be before start date!'))

    def action_view_tasks(self):
        """View project tasks"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Tasks'),
            'res_model': 'project.task.custom',
            'view_mode': 'tree,form,kanban',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id},
        }

    def action_view_resource_needs(self):
        """View resource needs"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Resource Needs'),
            'res_model': 'project.resource.need',
            'view_mode': 'tree,form',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id},
        }

    def action_view_assignments(self):
        """View assignments"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Assignments'),
            'res_model': 'hr.resource.assignment',
            'view_mode': 'tree,form',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id},
        }


class ProjectTaskCustom(models.Model):
    """Custom tasks with skill requirements"""
    _name = 'project.task.custom'
    _description = 'Task with Skill Requirements'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, date_start, name'

    name = fields.Char(string='Task Name', required=True, tracking=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    
    # Relations
    project_id = fields.Many2one(
        'project.project.custom',
        string='Project',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    parent_task_id = fields.Many2one(
        'project.task.custom',
        string='Parent Task',
        ondelete='cascade'
    )
    child_task_ids = fields.One2many(
        'project.task.custom',
        'parent_task_id',
        string='Subtasks'
    )
    
    # Dates
    date_start = fields.Date(string='Start Date', tracking=True)
    date_end = fields.Date(string='End Date', tracking=True)
    date_deadline = fields.Date(string='Deadline')
    
    # Priority and Status
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1', tracking=True)
    
    state = fields.Selection([
        ('todo', 'To Do'),
        ('in_progress', 'In Progress'),
        ('review', 'In Review'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='todo', required=True, tracking=True)
    
    # Work estimation
    estimated_hours = fields.Float(string='Estimated Hours', default=0.0)
    progress = fields.Float(string='Progress (%)', default=0.0)
    
    # Skills required
    required_skill_ids = fields.Many2many(
        'hr.skill.custom',
        'task_skill_rel',
        'task_id',
        'skill_id',
        string='Required Skills'
    )
    required_skill_count = fields.Integer(
        string='Skills Required',
        compute='_compute_skill_count'
    )
    
    # Resource requirements
    resources_needed = fields.Integer(
        string='Number of Resources Needed',
        default=1,
        help='How many people are needed for this task'
    )
    
    # Assignments
    assignment_ids = fields.One2many(
        'hr.resource.assignment',
        'task_id',
        string='Assignments'
    )
    assigned_count = fields.Integer(
        string='Assigned Resources',
        compute='_compute_assigned_count'
    )
    is_fully_assigned = fields.Boolean(
        string='Fully Assigned',
        compute='_compute_fully_assigned',
        store=True
    )
    
    # Colors for kanban
    color = fields.Integer(string='Color Index')
    
    # Related fields from project
    project_manager_id = fields.Many2one(
        'hr.employee',
        related='project_id.manager_id',
        string='Project Manager',
        store=True,
        readonly=True
    )

    @api.depends('required_skill_ids')
    def _compute_skill_count(self):
        for task in self:
            task.required_skill_count = len(task.required_skill_ids)

    @api.depends('assignment_ids')
    def _compute_assigned_count(self):
        for task in self:
            task.assigned_count = len(task.assignment_ids.filtered(
                lambda a: a.state in ('assigned', 'in_progress')
            ))

    @api.depends('assigned_count', 'resources_needed')
    def _compute_fully_assigned(self):
        for task in self:
            task.is_fully_assigned = (
                task.assigned_count >= task.resources_needed
            )

    @api.constrains('date_start', 'date_end')
    def _check_task_dates(self):
        for task in self:
            if task.date_start and task.date_end:
                if task.date_end < task.date_start:
                    raise ValidationError(_('End date cannot be before start date!'))

    @api.constrains('progress')
    def _check_progress(self):
        for task in self:
            if task.progress < 0 or task.progress > 100:
                raise ValidationError(_('Progress must be between 0 and 100!'))

    @api.constrains('resources_needed')
    def _check_resources_needed(self):
        for task in self:
            if task.resources_needed < 1:
                raise ValidationError(_('At least 1 resource is needed!'))


class ProjectResourceNeed(models.Model):
    """Detailed resource needs for projects"""
    _name = 'project.resource.need'
    _description = 'Project Resource Need'
    _order = 'priority desc, date_start'

    name = fields.Char(string='Need Description', required=True)
    
    # Relations
    project_id = fields.Many2one(
        'project.project.custom',
        string='Project',
        required=True,
        ondelete='cascade',
        index=True
    )
    task_id = fields.Many2one(
        'project.task.custom',
        string='Specific Task',
        ondelete='cascade'
    )
    
    # Dates
    date_start = fields.Date(string='Start Date', required=True)
    date_end = fields.Date(string='End Date', required=True)
    
    # Priority
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1')
    
    # Requirements
    required_skill_ids = fields.Many2many(
        'hr.skill.custom',
        'resource_need_skill_rel',
        'need_id',
        'skill_id',
        string='Required Skills'
    )
    minimum_skill_level = fields.Integer(
        string='Minimum Skill Level',
        default=1,
        help='Minimum proficiency level required (1-5)'
    )
    
    resources_count = fields.Integer(
        string='Number of Resources',
        default=1,
        required=True
    )
    estimated_hours = fields.Float(string='Estimated Hours per Resource')
    
    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('partially_filled', 'Partially Filled'),
        ('filled', 'Filled'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)
    
    # Assignments
    assignment_ids = fields.One2many(
        'hr.resource.assignment',
        'resource_need_id',
        string='Assignments'
    )
    filled_count = fields.Integer(
        string='Filled Positions',
        compute='_compute_filled_count'
    )
    
    notes = fields.Text(string='Notes')

    @api.depends('assignment_ids')
    def _compute_filled_count(self):
        for need in self:
            need.filled_count = len(need.assignment_ids.filtered(
                lambda a: a.state in ('assigned', 'in_progress')
            ))

    @api.constrains('date_start', 'date_end')
    def _check_dates(self):
        for need in self:
            if need.date_end < need.date_start:
                raise ValidationError(_('End date cannot be before start date!'))

    @api.constrains('resources_count')
    def _check_resources_count(self):
        for need in self:
            if need.resources_count < 1:
                raise ValidationError(_('At least 1 resource is needed!'))

    @api.onchange('filled_count', 'resources_count')
    def _onchange_filled_count(self):
        """Auto-update state based on filled positions"""
        for need in self:
            if need.filled_count == 0:
                if need.state != 'draft':
                    need.state = 'open'
            elif need.filled_count < need.resources_count:
                need.state = 'partially_filled'
            elif need.filled_count >= need.resources_count:
                need.state = 'filled'
