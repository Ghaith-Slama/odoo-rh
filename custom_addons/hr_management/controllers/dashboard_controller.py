
# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from datetime import datetime, timedelta
import pytz


class HRDashboardController(http.Controller):

    SECTIONS = {
        'employees': {
            'title': 'Employees',
            'subtitle': 'Manage your employees',
            'model': 'hr.employee',
            'fields': [
                'name', 'work_email', 'work_phone',
                'job_id', 'department_id'
            ],
            'order': 'name asc',
            'action_xmlid': 'hr_management.action_hr_management_employees',
        },
        'departments': {
            'title': 'Departments',
            'subtitle': 'Manage organizational departments',
            'model': 'hr.department',
            'fields': ['name', 'manager_id', 'company_id'],
            'order': 'name asc',
            'action_xmlid': 'hr_management.action_hr_management_departments',
        },
        'contracts': {
            'title': 'Contracts',
            'subtitle': 'Monitor employee contracts',
            'model': 'hr.contract',
            'fields': [
                'name', 'employee_id', 'date_start',
                'date_end', 'state'
            ],
            'order': 'date_start desc',
            'action_xmlid': 'hr_management.action_hr_management_contracts',
        },
        'trainings': {
            'title': 'Training',
            'subtitle': 'Manage employee training sessions',
            'model': 'hr.training',
            'fields': [
                'name', 'training_provider', 'date_start',
                'date_end', 'duration_hours',
                'employee_count', 'state'
            ],
            'order': 'date_start desc',
            'action_xmlid': 'hr_management.action_hr_training',
        },
        'skills': {
            'title': 'Skills',
            'subtitle': 'Explore and manage professional skills',
            'model': 'hr.skill',
            'fields': ['name', 'skill_type_id'],
            'order': 'name asc',
            'action_xmlid': 'hr_management.action_hr_skills_standard',
        },
        'leaves': {
            'title': 'Time Off',
            'subtitle': 'Manage employee time-off requests',
            'model': 'hr.leave',
            'fields': [
                'employee_id', 'holiday_status_id',
                'request_date_from', 'request_date_to', 'state'
            ],
            'order': 'request_date_from desc',
            'action_xmlid': 'hr_management.action_hr_management_leaves',
        },
        'attendance': {
            'title': 'Attendance',
            'subtitle': 'Track employee attendance',
            'model': 'hr.attendance',
            'fields': [
                'employee_id', 'check_in',
                'check_out', 'worked_hours'
            ],
            'order': 'check_in desc',
            'action_xmlid': 'hr_management.action_hr_management_attendances',
        },
    }

    # =====================================================
    # MAIN DASHBOARD
    # =====================================================

    @http.route(
        '/hr_management/dashboard',
        type='http',
        auth='user',
        website=True
    )
    def hr_dashboard(self, **kwargs):

        employee_model = request.env['hr.employee']
        department_model = request.env['hr.department']
        leave_model = request.env['hr.leave']
        attendance_model = request.env['hr.attendance']

        total_employees = employee_model.search_count([])
        active_employees = employee_model.search_count([
            ('active', '=', True)
        ])

        departments = department_model.search_count([])

        approved_leaves = leave_model.search_count([
            ('state', '=', 'validate')
        ])

        today = datetime.now().strftime('%Y-%m-%d')

        on_leave = leave_model.search_count([
            ('state', '=', 'validate'),
            ('date_from', '<=', today),
            ('date_to', '>=', today)
        ])

        date_30d = (
            datetime.now() - timedelta(days=30)
        ).strftime('%Y-%m-%d')

        attendances = attendance_model.search([
            ('check_in', '>=', date_30d)
        ])

        total_hours = sum(attendances.mapped('worked_hours'))

        values = {
            'total_employees': total_employees,
            'active_employees': active_employees,
            'departments': departments,
            'approved_leaves': approved_leaves,
            'on_leave': on_leave,
            'inactive': total_employees - active_employees,
            'attendance_count': len(attendances),
            'total_hours': int(total_hours),
            'last_update': datetime.now().strftime('%d/%m/%Y %H:%M'),
        }

        return request.render(
            'hr_management.dashboard_template',
            values
        )

    # =====================================================
    # DEPARTMENTS FORM
    # =====================================================

    @http.route(
        '/hr_management/departments/form',
        type='http',
        auth='user',
        website=True
    )
    def department_form(self, department_id=None, **kwargs):

        department = False

        if department_id:
            try:
                department_id = int(department_id)
            except (TypeError, ValueError):
                return request.not_found()

            department = request.env['hr.department'].browse(
                department_id
            ).exists()

            if not department:
                return request.not_found()

            department.check_access_rights('write')
            department.check_access_rule('write')
        else:
            request.env['hr.department'].check_access_rights('create')

        employees = request.env['hr.employee'].search(
            [('active', '=', True)],
            order='name asc'
        )

        companies = request.env['res.company'].search(
            [],
            order='name asc'
        )

        return request.render(
            'hr_management.department_form_template',
            {
                'department': department,
                'employees': employees,
                'companies': companies,
                'is_edit': bool(department),
            }
        )

    # =====================================================
    # SAVE DEPARTMENT
    # =====================================================

   
    @http.route(
        '/hr_management/departments/save',
        type='http',
        auth='user',
        methods=['POST'],
        website=True,
        csrf=True
    )
    def save_department(self, **post):

        Department = request.env['hr.department']

        name = (post.get('name') or '').strip()

        try:
            manager_id = int(post.get('manager_id') or 0)
            company_id = int(post.get('company_id') or 0)
            department_id = int(post.get('department_id') or 0)
        except (TypeError, ValueError):
            return request.redirect(
                '/hr_management/departments?modal=create&error=invalid'
            )

        if not name:
            error_url = (
                '/hr_management/departments?modal=create&error=required'
            )

            if department_id > 0:
                error_url = (
                    '/hr_management/departments?modal=edit'
                    '&department_id=%s&error=required'
                ) % department_id

            return request.redirect(error_url)

        values = {
            'name': name,
            'manager_id': manager_id or False,
            'company_id': company_id or False,
        }

        if department_id:
            department = Department.browse(department_id).exists()

            if not department:
                return request.not_found()

            department.check_access_rights('write')
            department.check_access_rule('write')
            department.write(values)

        else:
            Department.check_access_rights('create')
            Department.create(values)

        return request.redirect(
            '/hr_management/departments?success=1'
        )


    # =====================================================
    # TRAINING FORM
    # =====================================================

    @http.route(
        '/hr_management/trainings/form',
        type='http',
        auth='user',
        website=True
    )
    def training_form(self, training_id=None, **kwargs):

        Training = request.env['hr.training']
        training = False

        if training_id:
            try:
                training_id = int(training_id)
            except (TypeError, ValueError):
                return request.not_found()

            if training_id <= 0:
                return request.not_found()

            training = Training.browse(training_id).exists()

            if not training:
                return request.not_found()

            training.check_access_rights('write')
            training.check_access_rule('write')
        else:
            Training.check_access_rights('create')

        employees = request.env['hr.employee'].search(
            [('active', '=', True)],
            order='name asc'
        )

        skills = request.env['hr.skill'].search(
            [],
            order='name asc'
        )

        # Convert stored UTC datetimes to the user's timezone.
        user_tz = pytz.timezone(
            request.env.user.tz or 'UTC'
        )

        start_local = False
        end_local = False

        if training and training.start_datetime:
            start_local = (
                pytz.utc.localize(training.start_datetime)
                .astimezone(user_tz)
            )

        if training and training.end_datetime:
            end_local = (
                pytz.utc.localize(training.end_datetime)
                .astimezone(user_tz)
            )

        return request.render(
            'hr_management.training_form_template',
            {
                'training': training,
                'employees': employees,
                'skills': skills,
                'is_edit': bool(training),
                'start_local': start_local,
                'end_local': end_local,
            }
        )

    # =====================================================
    # SAVE TRAINING
    # =====================================================

    @http.route(
        '/hr_management/trainings/save',
        type='http',
        auth='user',
        methods=['POST'],
        website=True,
        csrf=True
    )
    def save_training(self, **post):

        Training = request.env['hr.training']
        Employee = request.env['hr.employee']
        Skill = request.env['hr.skill']

        name = (post.get('name') or '').strip()

        if not name:
            return request.redirect(
                '/hr_management/trainings/form?error=required'
            )

        try:
            training_id = int(post.get('training_id') or 0)

            duration = float(post.get('duration_hours') or 0)
            cost = float(post.get('cost') or 0)

            if duration < 0 or cost < 0:
                return request.redirect(
                    '/hr_management/trainings/form?error=invalid'
                )

            employee_ids = list(set(
                int(value)
                for value in request.httprequest.form.getlist('employee_ids')
                if value
            ))

            skill_ids = list(set(
                int(value)
                for value in request.httprequest.form.getlist('skill_ids')
                if value
            ))

            start_value = (
                post.get('start_datetime') or ''
            ).strip()

            end_value = (
                post.get('end_datetime') or ''
            ).strip()

            # Browser datetime-local values are local user time.
            user_tz = pytz.timezone(
                request.env.user.tz or 'UTC'
            )

            start_local = (
                datetime.strptime(start_value, '%Y-%m-%dT%H:%M')
                if start_value else False
            )

            end_local = (
                datetime.strptime(end_value, '%Y-%m-%dT%H:%M')
                if end_value else False
            )

            # Validate local schedule before converting to UTC.
            if (
                start_local and end_local
                and end_local < start_local
            ):
                return request.redirect(
                    '/hr_management/trainings/form?error=date'
                )

            # Reject ambiguous or nonexistent local times.
            start_dt = (
                user_tz.localize(start_local, is_dst=None)
                .astimezone(pytz.utc)
                .replace(tzinfo=None)
                if start_local else False
            )

            end_dt = (
                user_tz.localize(end_local, is_dst=None)
                .astimezone(pytz.utc)
                .replace(tzinfo=None)
                if end_local else False
            )

            state = post.get('state') or 'planned'

            allowed_states = (
                'planned',
                'ongoing',
                'completed',
                'cancelled',
            )

            if state not in allowed_states:
                return request.redirect(
                    '/hr_management/trainings/form?error=invalid'
                )

        except (
            TypeError,
            ValueError,
            pytz.InvalidTimeError,
        ):
            return request.redirect(
                '/hr_management/trainings/form?error=invalid'
            )

        # Check selected employees.
        if employee_ids:
            employees = Employee.search([
                ('id', 'in', employee_ids),
                ('active', '=', True),
            ])

            if set(employees.ids) != set(employee_ids):
                return request.redirect(
                    '/hr_management/trainings/form?error=invalid'
                )

        # Check selected skills.
        if skill_ids:
            skills = Skill.search([
                ('id', 'in', skill_ids),
            ])

            if set(skills.ids) != set(skill_ids):
                return request.redirect(
                    '/hr_management/trainings/form?error=invalid'
                )

        values = {
            'name': name,
            'training_provider': (
                post.get('training_provider') or ''
            ).strip(),
            'location': (
                post.get('location') or ''
            ).strip(),
            'description': post.get('description') or False,
            'notes': post.get('notes') or False,
            'duration_hours': duration,
            'cost': cost,
            'state': state,

            'employee_ids': [(6, 0, employee_ids)],
            'skill_ids': [(6, 0, skill_ids)],

            # Odoo stores datetime fields as naive UTC.
            'start_datetime': start_dt,
            'end_datetime': end_dt,

            # Legacy date fields retain the user's local dates.
            'date_start': (
                start_local.date() if start_local else False
            ),
            'date_end': (
                end_local.date() if end_local else False
            ),
        }

        if training_id:

            if training_id <= 0:
                return request.not_found()

            training = Training.browse(training_id).exists()

            if not training:
                return request.not_found()

            training.check_access_rights('write')
            training.check_access_rule('write')

            training.write(values)

        else:
            Training.check_access_rights('create')
            Training.create(values)

        return request.redirect('/hr_management/trainings')

    # =====================================================
    # DELETE RECORD - SHARED BY ALL SECTIONS
    # =====================================================
       # =====================================================
    # SAVE EMPLOYEE
    # =====================================================

    @http.route(
        '/hr_management/employees/save',
        type='http',
        auth='user',
        methods=['POST'],
        website=True,
        csrf=True
    )
    def save_employee(self, **post):

        Employee = request.env['hr.employee']

        def redirect_error(error, employee_id=0):
            if employee_id:
                return request.redirect(
                    '/hr_management/employees?modal=edit'
                    '&employee_id=%s&error=%s'
                    % (employee_id, error)
                )

            return request.redirect(
                '/hr_management/employees?modal=create&error=%s'
                % error
            )

        try:
            employee_id = int(post.get('employee_id') or 0)

            def get_id(field_name):
                value = (post.get(field_name) or '').strip()
                return int(value) if value else False

            department_id = get_id('department_id')
            job_id = get_id('job_id')
            parent_id = get_id('parent_id')
            coach_id = get_id('coach_id')
            company_id = get_id('company_id')
            country_id = get_id('private_country_id')

        except (TypeError, ValueError):
            return redirect_error('invalid')

        if employee_id < 0:
            return request.not_found()

        name = (post.get('name') or '').strip()

        if not name:
            return redirect_error('required', employee_id)

        # Validate the selected related records.
        relations = [
            ('hr.department', department_id),
            ('hr.job', job_id),
            ('hr.employee', parent_id),
            ('hr.employee', coach_id),
            ('res.company', company_id),
            ('res.country', country_id),
        ]

        for model_name, record_id in relations:
            if record_id:
                related_record = request.env[model_name].browse(
                    record_id
                ).exists()

                if not related_record:
                    return redirect_error('invalid', employee_id)

        # Validate selection fields.
        employee_type = post.get('employee_type') or 'employee'
        employment_status = (
            post.get('employment_status') or 'active'
        )
        gender = post.get('gender') or False
        marital = post.get('marital') or False
        certificate = post.get('certificate') or False

        allowed_employee_types = {
            'employee', 'student', 'trainee',
            'contractor', 'freelance',
        }

        allowed_statuses = {
            'active', 'on_leave', 'inactive',
        }

        allowed_genders = {
            'male', 'female', 'other',
        }

        allowed_marital = {
            'single', 'married', 'cohabitant',
            'widower', 'divorced',
        }

        allowed_certificates = {
            'graduate', 'bachelor', 'master',
            'doctor', 'other',
        }

        if (
            employee_type not in allowed_employee_types
            or employment_status not in allowed_statuses
            or (gender and gender not in allowed_genders)
            or (marital and marital not in allowed_marital)
            or (
                certificate
                and certificate not in allowed_certificates
            )
        ):
            return redirect_error('invalid', employee_id)

        # Validate date fields.
        joining_date = (post.get('joining_date') or '').strip()
        birthday = (post.get('birthday') or '').strip()

        try:
            if joining_date:
                datetime.strptime(joining_date, '%Y-%m-%d')

            if birthday:
                datetime.strptime(birthday, '%Y-%m-%d')

        except ValueError:
            return redirect_error('invalid', employee_id)

        values = {
            # Professional information
            'name': name,
            'job_id': job_id,
            'department_id': department_id,
            'parent_id': parent_id,
            'coach_id': coach_id,
            'company_id': company_id or False,
            'joining_date': joining_date or False,
            'employment_status': employment_status,
            'employee_type': employee_type,

            # Professional contact
            'work_email': (
                post.get('work_email') or ''
            ).strip() or False,
            'work_phone': (
                post.get('work_phone') or ''
            ).strip() or False,
            'mobile_phone': (
                post.get('mobile_phone') or ''
            ).strip() or False,

            # Personal information
            'private_email': (
                post.get('private_email') or ''
            ).strip() or False,
            'private_phone': (
                post.get('private_phone') or ''
            ).strip() or False,
            'birthday': birthday or False,
            'gender': gender or False,
            'marital': marital or False,
            'private_city': (
                post.get('private_city') or ''
            ).strip() or False,
            'private_country_id': country_id or False,

            # Education
            'certificate': certificate or False,
            'study_field': (
                post.get('study_field') or ''
            ).strip() or False,
            'study_school': (
                post.get('study_school') or ''
            ).strip() or False,

            # Emergency contact
            'emergency_contact': (
                post.get('emergency_contact') or ''
            ).strip() or False,
            'emergency_phone': (
                post.get('emergency_phone') or ''
            ).strip() or False,
        }

        if employee_id:
            employee = Employee.browse(employee_id).exists()

            if not employee:
                return request.not_found()

            employee.check_access_rights('write')
            employee.check_access_rule('write')

            employee.write(values)

        else:
            Employee.check_access_rights('create')

            defaults = Employee.default_get([
                'company_id',
                'employee_type',
                'employment_status',
            ])

            if not values.get('company_id'):
                values['company_id'] = defaults.get('company_id')

            employee = Employee.create(values)

        return request.redirect(
            '/hr_management/employees?modal=edit'
            '&employee_id=%s&success=1'
            % employee.id
        )
    @http.route(
        '/hr_management/<string:section>/delete',
        type='http',
        auth='user',
        methods=['POST'],
        website=True,
        csrf=True
    )
    def delete_record(self, section, **post):

        config = self.SECTIONS.get(section)

        if not config:
            return request.not_found()

        try:
            record_id = int(post.get('record_id', 0))
        except (TypeError, ValueError):
            return request.not_found()

        if record_id <= 0:
            return request.not_found()

        model = request.env[config['model']]
        record = model.browse(record_id).exists()

        if record:
            record.check_access_rights('unlink')
            record.check_access_rule('unlink')
            record.unlink()

        return request.redirect('/hr_management/%s' % section)

   
    # =====================================================
    # HR SECTION PAGES
    # =====================================================

    @http.route(
        '/hr_management/<string:section>',
        type='http',
        auth='user',
        website=True
    )
    def hr_section(self, section, **kwargs):

        config = self.SECTIONS.get(section)

        if not config:
            return request.not_found()

        model = request.env[config['model']]

        records = model.search_read(
            [],
            config['fields'],
            limit=100,
            order=config['order']
        )

        # Display readable names instead of many2one tuples.
        for record in records:
            for field in config['fields']:
                value = record.get(field)

                if isinstance(value, (list, tuple)) and len(value) == 2:
                    record[field] = value[1]

        action = request.env.ref(
            config['action_xmlid'],
            raise_if_not_found=False
        )

        values = {
            'section': section,
            'page_title': config['title'],
            'page_subtitle': config['subtitle'],
            'records': records,
            'fields': config['fields'],
            'total_records': model.search_count([]),
            'action_id': action.id if action else False,
            'model_name': config['model'],
        }

        # Employee modal data
        if section == 'employees':

            Employee = request.env['hr.employee']
            employee_id = kwargs.get('employee_id')
            employee = False

            employee_modal = kwargs.get('modal', '')

            if employee_id and employee_modal in ('edit', 'view'):
                try:
                    employee_id = int(employee_id)
                except (TypeError, ValueError):
                    return request.not_found()

                if employee_id <= 0:
                    return request.not_found()

                employee = Employee.browse(employee_id).exists()

                if not employee:
                    return request.not_found()

                access_mode = 'write' if employee_modal == 'edit' else 'read'
                employee.check_access_rights(access_mode)
                employee.check_access_rule(access_mode)

            elif employee_modal == 'create':
                Employee.check_access_rights('create')

            defaults = Employee.default_get([
                'employee_type',
                'company_id',
                'employment_status',
            ])

            values.update({
                'employee_record': employee,
                'employee_modal': employee_modal,
                'employee_error': kwargs.get('error', ''),
                'employee_success': kwargs.get('success', ''),
                'employee_jobs': request.env['hr.job'].search(
                    [], order='name asc'
                ),
                'employee_departments': request.env['hr.department'].search(
                    [], order='name asc'
                ),
                'employee_companies': request.env['res.company'].search(
                    [], order='name asc'
                ),
                'employee_people': Employee.search(
                    [('active', '=', True)],
                    order='name asc'
                ),
                'employee_countries': request.env['res.country'].search(
                    [], order='name asc'
                ),
                'employee_defaults': defaults,
            })
        # Department modal data
        if section == 'departments':

            department_id = kwargs.get('department_id')
            department = False

            if department_id:
                try:
                    department_id = int(department_id)
                except (TypeError, ValueError):
                    department_id = 0

                if department_id > 0:
                    department = request.env[
                        'hr.department'
                    ].browse(department_id).exists()

                    if department:
                        department.check_access_rights('write')
                        department.check_access_rule('write')

            values.update({
                'employees': request.env['hr.employee'].search(
                    [('active', '=', True)],
                    order='name asc'
                ),
                'companies': request.env['res.company'].search(
                    [],
                    order='name asc'
                ),
                'department_modal': kwargs.get('modal', ''),
                'department_error': kwargs.get('error', ''),
                'department_success': kwargs.get('success', ''),
                'department_record': department,
            })

        return request.render(
            'hr_management.dashboard_section_template',
            values
        )

