# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class HrSkillCategory(models.Model):
    """Categories for organizing skills (Technical, Soft Skills, Languages, etc.)"""
    _name = 'hr.skill.category'
    _description = 'Skill Category'
    _order = 'sequence, name'

    name = fields.Char(string='Category Name', required=True, translate=True)
    sequence = fields.Integer(string='Sequence', default=10)
    description = fields.Text(string='Description')
    color = fields.Integer(string='Color Index')
    skill_ids = fields.One2many('hr.skill.custom', 'category_id', string='Skills')
    skill_count = fields.Integer(string='Number of Skills', compute='_compute_skill_count')

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Category name must be unique!'),
    ]

    @api.depends('skill_ids')
    def _compute_skill_count(self):
        for category in self:
            category.skill_count = len(category.skill_ids)

    def action_view_skills(self):
        """View all skills in this category"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Skills in %s') % self.name,
            'res_model': 'hr.skill.custom',
            'view_mode': 'tree,form',
            'domain': [('category_id', '=', self.id)],
            'context': {'default_category_id': self.id},
        }


class HrSkill(models.Model):
    """Master list of skills that can be assigned to employees"""
    _name = 'hr.skill.custom'
    _description = 'Skill'
    _order = 'category_id, name'

    name = fields.Char(string='Skill Name', required=True, translate=True)
    category_id = fields.Many2one('hr.skill.category', string='Category', required=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    
    # Skill levels configuration
    level_ids = fields.One2many('hr.skill.level.custom', 'skill_id', string='Skill Levels')
    
    # Statistics
    employee_skill_ids = fields.One2many('hr.employee.skill.custom', 'skill_id', string='Employee Skills')
    employee_count = fields.Integer(string='Number of Employees', compute='_compute_employee_count')

    _sql_constraints = [
        ('name_category_unique', 'unique(name, category_id)', 
         'Skill name must be unique within a category!'),
    ]

    @api.depends('employee_skill_ids')
    def _compute_employee_count(self):
        for skill in self:
            skill.employee_count = len(skill.employee_skill_ids.mapped('employee_id'))

    def action_view_employees(self):
        """View employees with this skill"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Employees with %s') % self.name,
            'res_model': 'hr.employee',
            'view_mode': 'kanban,tree,form',
            'domain': [('skill_ids.skill_id', '=', self.id)],
        }


class HrSkillLevel(models.Model):
    """Skill proficiency levels (Beginner, Intermediate, Advanced, Expert)"""
    _name = 'hr.skill.level.custom'
    _description = 'Skill Level'
    _order = 'sequence, level_value desc'

    name = fields.Char(string='Level Name', required=True, translate=True)
    skill_id = fields.Many2one('hr.skill.custom', string='Skill', ondelete='cascade')
    level_value = fields.Integer(
        string='Level Value',
        required=True,
        help='Numeric value for comparison (higher = better). Example: 1=Beginner, 5=Expert'
    )
    sequence = fields.Integer(string='Sequence', default=10)
    description = fields.Text(string='Description')
    color = fields.Integer(string='Color Index', default=0)

    _sql_constraints = [
        ('level_value_positive', 'CHECK(level_value > 0)', 
         'Level value must be positive!'),
    ]

    @api.constrains('skill_id', 'level_value')
    def _check_unique_level_value(self):
        """Ensure level values are unique per skill"""
        for level in self:
            if level.skill_id:
                duplicate = self.search([
                    ('skill_id', '=', level.skill_id.id),
                    ('level_value', '=', level.level_value),
                    ('id', '!=', level.id),
                ])
                if duplicate:
                    raise ValidationError(
                        _('Level value %s already exists for skill %s') % 
                        (level.level_value, level.skill_id.name)
                    )


class HrEmployeeSkill(models.Model):
    """Skills assigned to employees with proficiency level and certification"""
    _name = 'hr.employee.skill.custom'
    _description = 'Employee Skill'
    _rec_name = 'skill_id'
    _order = 'employee_id, skill_id'

    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='cascade',
        index=True
    )
    skill_id = fields.Many2one(
        'hr.skill.custom',
        string='Skill',
        required=True,
        ondelete='restrict',
        index=True
    )
    category_id = fields.Many2one(
        'hr.skill.category',
        string='Category',
        related='skill_id.category_id',
        store=True,
        readonly=True
    )
    level_id = fields.Many2one(
        'hr.skill.level.custom',
        string='Proficiency Level',
        domain="[('skill_id', '=', skill_id)]"
    )
    level_value = fields.Integer(
        string='Level Value',
        related='level_id.level_value',
        store=True,
        readonly=True
    )
    
    # Certification information
    is_certified = fields.Boolean(string='Certified', default=False)
    certification_name = fields.Char(string='Certification Name')
    certification_date = fields.Date(string='Certification Date')
    certification_expiry = fields.Date(string='Expiry Date')
    certification_number = fields.Char(string='Certification Number')
    certification_issuer = fields.Char(string='Issued By')
    is_certification_expired = fields.Boolean(
        string='Certification Expired',
        compute='_compute_certification_expired',
        store=True
    )
    
    # Acquisition information
    acquired_date = fields.Date(string='Acquired Date', default=fields.Date.today)
    years_of_experience = fields.Float(
        string='Years of Experience',
        help='Years of experience with this skill'
    )
    
    # Training
    training_ids = fields.Many2many(
        'hr.training',
        string='Related Trainings',
        help='Trainings related to this skill'
    )
    
    # Notes
    notes = fields.Text(string='Notes')
    
    # Display
    display_name_full = fields.Char(
        string='Full Name',
        compute='_compute_display_name_full'
    )

    _sql_constraints = [
        ('employee_skill_unique', 'unique(employee_id, skill_id)', 
         'This skill is already assigned to the employee!'),
    ]

    @api.depends('certification_expiry')
    def _compute_certification_expired(self):
        today = fields.Date.today()
        for skill in self:
            skill.is_certification_expired = (
                skill.certification_expiry and skill.certification_expiry < today
            )

    @api.depends('skill_id', 'level_id', 'is_certified')
    def _compute_display_name_full(self):
        for skill in self:
            parts = [skill.skill_id.name]
            if skill.level_id:
                parts.append('(%s)' % skill.level_id.name)
            if skill.is_certified:
                parts.append('[Certified]')
            skill.display_name_full = ' '.join(parts)

    @api.onchange('skill_id')
    def _onchange_skill_id(self):
        """Reset level when skill changes"""
        if self.skill_id:
            self.level_id = False

    @api.constrains('certification_date', 'certification_expiry')
    def _check_certification_dates(self):
        """Ensure certification expiry is after certification date"""
        for skill in self:
            if skill.certification_date and skill.certification_expiry:
                if skill.certification_expiry < skill.certification_date:
                    raise ValidationError(
                        _('Certification expiry date cannot be before certification date!')
                    )


class HrTraining(models.Model):
    """Training sessions for skill development"""
    _name = 'hr.training'
    _description = 'Employee Training'
    _order = 'date_start desc'

    name = fields.Char(string='Training Name', required=True)
    description = fields.Text(string='Description')
    skill_ids = fields.Many2many('hr.skill.custom', string='Related Skills')
    
    # Dates
    date_start = fields.Date(string='Start Date')
    date_end = fields.Date(string='End Date')
    duration_hours = fields.Float(string='Duration (Hours)')
    
    # Participants
    employee_ids = fields.Many2many('hr.employee', string='Participants')
    employee_count = fields.Integer(
        string='Number of Participants',
        compute='_compute_employee_count'
    )
    
    # Training details
    training_provider = fields.Char(string='Training Provider')
    location = fields.Char(string='Location')
    cost = fields.Monetary(string='Cost', currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Status
    state = fields.Selection([
        ('planned', 'Planned'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='planned', required=True)
    
    notes = fields.Text(string='Notes')

    @api.depends('employee_ids')
    def _compute_employee_count(self):
        for training in self:
            training.employee_count = len(training.employee_ids)

    @api.constrains('date_start', 'date_end')
    def _check_training_dates(self):
        """Ensure end date is after start date"""
        for training in self:
            if training.date_start and training.date_end:
                if training.date_end < training.date_start:
                    raise ValidationError(
                        _('Training end date cannot be before start date!')
                    )
