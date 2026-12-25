
# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class HrEmployeeSkill(models.Model):
    _inherit = 'hr.employee.skill'

    is_certified = fields.Boolean(string='Certified', default=False)
    certification_name = fields.Char(string='Certification Name')
    certification_date = fields.Date(string='Certification Date')
    certification_expiry = fields.Date(string='Expiry Date')
    certification_number = fields.Char(string='Certification Number')
    certification_issuer = fields.Char(string='Issued By')

    is_certification_expired = fields.Boolean(
        string='Certification Expired',
        compute='_compute_certification_expired',
        store=True,
    )

    acquired_date = fields.Date(
        string='Acquired Date',
        default=fields.Date.today,
    )

    years_of_experience = fields.Float(
        string='Years of Experience',
        help='Years of professional experience with this skill.',
    )

    notes = fields.Text(string='Notes')

    training_ids = fields.Many2many(
        comodel_name='hr.training',
        relation='hr_employee_skill_training_rel',
        column1='employee_skill_id',
        column2='training_id',
        string='Related Trainings',
    )

    @api.depends('certification_expiry')
    def _compute_certification_expired(self):
        today = fields.Date.today()
        for record in self:
            record.is_certification_expired = bool(
                record.certification_expiry
                and record.certification_expiry < today
            )

    @api.constrains('certification_date', 'certification_expiry')
    def _check_certification_dates(self):
        for record in self:
            if (
                record.certification_date
                and record.certification_expiry
                and record.certification_expiry < record.certification_date
            ):
                raise ValidationError(
                    _('Certification expiry cannot be before certification date.')
                )

    @api.constrains('years_of_experience')
    def _check_years_of_experience(self):
        for record in self:
            if record.years_of_experience < 0:
                raise ValidationError(
                    _('Years of experience cannot be negative.')
                )


class HrTraining(models.Model):
    _name = 'hr.training'
    _description = 'Employee Training'
    _order = 'date_start desc, name'

    name = fields.Char(string='Training Name', required=True)
    description = fields.Text(string='Description')

    skill_ids = fields.Many2many(
        comodel_name='hr.skill',
        string='Related Skills',
    )

    date_start = fields.Date(string='Start Date')
    date_end = fields.Date(string='End Date')

    start_datetime = fields.Datetime(string='Start Date & Time')
    end_datetime = fields.Datetime(string='End Date & Time')

    duration_hours = fields.Float(string='Duration (Hours)')

    employee_ids = fields.Many2many(
        comodel_name='hr.employee',
        string='Participants',
    )

    employee_count = fields.Integer(
        string='Number of Participants',
        compute='_compute_employee_count',
    )

    training_provider = fields.Char(string='Training Provider')
    location = fields.Char(string='Location')

    cost = fields.Monetary(
        string='Cost',
        currency_field='currency_id',
    )

    currency_id = fields.Many2one(
        comodel_name='res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )

    state = fields.Selection(
        [
            ('planned', 'Planned'),
            ('ongoing', 'Ongoing'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='planned',
        required=True,
    )

    notes = fields.Text(string='Notes')

    @api.depends('employee_ids')
    def _compute_employee_count(self):
        for training in self:
            training.employee_count = len(training.employee_ids)

    @api.constrains('start_datetime', 'end_datetime')
    def _check_training_datetime(self):
        for training in self:
            if (
                training.start_datetime
                and training.end_datetime
                and training.end_datetime < training.start_datetime
            ):
                raise ValidationError(
                    _('Training end time cannot be before start time.')
                )

    @api.constrains('date_start', 'date_end')
    def _check_training_dates(self):
        for training in self:
            if (
                training.date_start
                and training.date_end
                and training.date_end < training.date_start
            ):
                raise ValidationError(
                    _('Training end date cannot be before start date.')
                )

    @api.constrains('duration_hours', 'cost')
    def _check_training_values(self):
        for training in self:
            if training.duration_hours < 0 or training.cost < 0:
                raise ValidationError(
                    _('Training duration and cost cannot be negative.')
                )
