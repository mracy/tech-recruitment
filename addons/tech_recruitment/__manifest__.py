# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

{
    'name': 'Tech Recruitment Portal',
    'version': '19.0.1.0.0',
    'category': 'Human Resources/Recruitment',
    'summary': 'Complete Recruitment Portal for Senior Developer & DevOps Engineer Position',
    'description': """
Tech Recruitment Portal
========================

A comprehensive recruitment management module built on Odoo 19.0 framework
showcasing the full capabilities for hiring Senior Developer & DevOps Engineers.

Key Features:
-------------
* Job Position Management with detailed requirements
* Applicant Tracking System (ATS) with Kanban pipeline
* Multi-stage recruitment workflow
* Interview scheduling and evaluation
* Document management (CVs, cover letters, portfolios)
* Automated email templates and notifications
* Reporting and analytics dashboard
* Talent pool management
* Integration with HR modules

Job Position: Senior Developer & DevOps Engineer
Location: Kathmandu, Nepal
Department: Engineering
Employment Type: Full-time

Responsibilities Covered:
-------------------------
1. Design, develop, and maintain scalable applications
2. Analyze business processes and transform them into digital solutions
3. Design and manage databases, system architecture, and application workflows
4. Manage DevOps activities (CI/CD, deployments, server admin, AWS)
5. Customize and enhance applications based on requirements
6. Integrate third-party systems, APIs, and external platforms
7. Lead and mentor development team members
8. Troubleshoot technical issues and optimize performance
9. Collaborate with stakeholders
10. Drive continuous improvement

Requirements Implemented:
-------------------------
- Bachelor's Degree in CS/IT/Software Engineering
- 4+ years experience in software development
- Strong application development, database management, system architecture
- Hands-on AWS, CI/CD, Linux, Git, DevOps practices
- Application customization, system integrations, cloud deployments
- Strong analytical, problem-solving, leadership skills

Preferred Qualifications:
-------------------------
- Building complete software products concept to production
- ERP/CRM customization and enterprise applications
- Automation tools and workflow management systems
    """,
    'website': 'https://github.com/techsolutionsnepal/tech-recruitment',
    'depends': [
        'hr',
        'hr_recruitment',
        'hr_recruitment_skills',
        'calendar',
        'utm',
        'attachment_indexation',
        'web_tour',
        'digest',
        'hr_skills',
        'mail',
        'survey',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/tech_recruitment_security.xml',
        'data/tech_recruitment_data.xml',
        'wizard/tech_interview_schedule_views.xml',
        'wizard/tech_applicant_evaluation_views.xml',
    ],
    'demo': [
    ],
    'assets': {
        'web.assets_backend': [
            'tech_recruitment/static/src/scss/tech_recruitment.scss',
            'tech_recruitment/static/src/js/tech_recruitment_dashboard.js',
            'tech_recruitment/static/src/js/tech_kanban_renderer.js',
        ],
        'web.assets_qweb': [
            'tech_recruitment/static/src/xml/tech_recruitment_templates.xml',
        ],
    },
    'qweb': [
        'static/src/xml/tech_recruitment_templates.xml',
    ],
    'license': 'LGPL-3',
    'author': 'Tech Solutions Nepal Pvt. Ltd.',
    'maintainer': 'Tech Solutions Nepal',
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
}