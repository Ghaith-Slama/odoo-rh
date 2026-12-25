{
    'name': 'HR Management',
    'version': '17.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Advanced HR management with skills, resource planning and optimization',
    'description': """
        HR Management Extension Module
        ================================
        
        This module extends Odoo HR with advanced features:
        
        * Skills Management
            - Skill categories and hierarchies
            - Proficiency levels
            - Certifications tracking
            - Training management
        
        * Resource Planning (Coming soon)
            - Availability tracking
            - Workload management
            - Project assignments
        
        * Intelligent Resource Allocation (Coming soon)
            - Smart matching algorithms
            - Workload optimization
            - Recommendations engine
        
        * Advanced Dashboard
            - Real-time KPIs
            - Visual analytics
            - Custom reports
    """,
    'author': 'HR Management Team',
    'depends': ['hr', 'hr_contract', 'hr_holidays', 'hr_attendance', 'hr_skills', 'project'],
   'data': [
    'security/hr_management_security.xml',
    'security/ir.model.access.csv',
    'views/hr_management_views.xml',
    'views/employee_views_minimal.xml',
    'views/skills_standard_views.xml',
    'views/training_views.xml',
    'views/dashboard_views.xml',
    'views/dashboard_qweb.xml',
    'views/dashboard_template.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}



