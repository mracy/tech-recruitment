# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class TechJob(models.Model):
    """Extended Job Position for Tech Recruitment"""
    _name = 'tech.job'
    _description = 'Tech Job Position'
    _inherit = ['hr.job', 'mail.thread', 'mail.activity.mixin']
    _order = 'sequence, name'

    # Core Identification
    name = fields.Char('Job Title', required=True, tracking=True,
        default='Senior Developer & DevOps Engineer')
    code = fields.Char('Job Code', copy=False, readonly=True,
        default=lambda self: _('New'))

    # Company & Department
    company_id = fields.Many2one('res.company', 'Company', required=True,
        default=lambda self: self.env.company)
    department_id = fields.Many2one('hr.department', 'Department',
        domain="[('company_id', '=', company_id)]", tracking=True)
    manager_id = fields.Many2one('hr.employee', 'Hiring Manager',
        domain="[('department_id', '=', department_id)]", tracking=True)

    # Location & Type
    address_id = fields.Many2one('res.partner', 'Work Location',
        domain="[('type', '!=', 'private')]", tracking=True)
    workplace_type = fields.Selection([
        ('onsite', 'On-site'),
        ('hybrid', 'Hybrid'),
        ('remote', 'Remote'),
    ], string='Workplace Type', default='hybrid', tracking=True)
    country_id = fields.Many2one('res.country', 'Country',
        default=lambda self: self.env.ref('base.np', raise_if_not_found=False))
    state_id = fields.Many2one('res.country.state', 'State/Province')
    city = fields.Char('City', default='Kathmandu')

    # Employment Details
    employment_type = fields.Selection([
        ('fulltime', 'Full-time'),
        ('parttime', 'Part-time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
    ], string='Employment Type', default='fulltime', tracking=True)
    experience_level = fields.Selection([
        ('entry', 'Entry Level (0-2 years)'),
        ('mid', 'Mid Level (2-5 years)'),
        ('senior', 'Senior Level (5-8 years)'),
        ('lead', 'Lead/Principal (8+ years)'),
    ], string='Experience Level', default='senior', tracking=True)

    # Recruitment Numbers
    no_of_recruitment = fields.Integer('Positions to Fill', default=1, tracking=True)
    no_of_hired = fields.Integer('Hired', compute='_compute_hired_count', store=True)
    expected_employees = fields.Integer('Expected Employees', default=1)

    # Salary Information
    salary_min = fields.Monetary('Min Salary (Annual)', currency_field='salary_currency',
        tracking=True, groups='hr_recruitment.group_hr_recruitment_user')
    salary_max = fields.Monetary('Max Salary (Annual)', currency_field='salary_currency',
        tracking=True, groups='hr_recruitment.group_hr_recruitment_user')
    salary_currency = fields.Many2one('res.currency', 'Currency',
        default=lambda self: self.env.company.currency_id)
    salary_period = fields.Selection([
        ('monthly', 'Monthly'),
        ('annual', 'Annual'),
        ('hourly', 'Hourly'),
    ], string='Salary Period', default='annual')
    salary_extra = fields.Text('Additional Benefits',
        groups='hr_recruitment.group_hr_recruitment_user',
        help='Bonus, stock options, insurance, allowances, etc.')

    # Job Description Sections
    description = fields.Html('Job Description', sanitize_attributes=False)
    requirements = fields.Html('Requirements', sanitize_attributes=False)
    responsibilities = fields.Html('Key Responsibilities', sanitize_attributes=False)
    preferred_qualifications = fields.Html('Preferred Qualifications', sanitize_attributes=False)
    benefits = fields.Html('Benefits & Perks', sanitize_attributes=False)

    # Technical Requirements (structured)
    tech_skill_ids = fields.Many2many('tech.skill', 'tech_job_skill_rel',
        'job_id', 'skill_id', string='Required Technical Skills')
    preferred_skill_ids = fields.Many2many('tech.skill', 'tech_job_preferred_skill_rel',
        'job_id', 'skill_id', string='Preferred Technical Skills')
    certification_ids = fields.Many2many('hr.recruitment.degree', 'tech_job_cert_rel',
        'job_id', 'cert_id', string='Required Certifications')

    # Recruitment Process
    stage_ids = fields.Many2many('hr.recruitment.stage', 'tech_job_stage_rel',
        'job_id', 'stage_id', string='Recruitment Stages')
    use_standard_stages = fields.Boolean('Use Standard Stages', default=True)
    interview_plan_id = fields.Many2one('mail.activity.plan', 'Interview Plan')

    # Application Settings
    application_form_id = fields.Many2one('survey.survey', 'Application Form')
    allow_unsolicited = fields.Boolean('Allow Unsolicited Applications', default=True)
    auto_reply = fields.Boolean('Auto Reply to Applications', default=True)
    email_template_id = fields.Many2one('mail.template', 'Auto Reply Template')

    # Status & Publication
    state = fields.Selection([
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('paused', 'Paused'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False,
        group_expand='_expand_states')
    is_published = fields.Boolean('Published on Website', default=False, tracking=True)
    publication_start = fields.Date('Publication Start Date')
    publication_end = fields.Date('Publication End Date')
    website_url = fields.Char('Website URL', compute='_compute_website_url')

    # Statistics
    application_count = fields.Integer('Applications', compute='_compute_application_count')
    open_application_count = fields.Integer('Open Applications', compute='_compute_application_count')
    hired_count = fields.Integer('Hired', compute='_compute_application_count')
    avg_days_to_hire = fields.Float('Avg Days to Hire', compute='_compute_hiring_metrics')
    source_channel_ids = fields.Many2many('utm.source', string='Source Channels')

    # Analytics
    difficulty_level = fields.Selection([
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('very_hard', 'Very Hard'),
    ], string='Hiring Difficulty', compute='_compute_difficulty', store=True)

    # DevOps Specific Fields
    devops_tools = fields.Text('Required DevOps Tools',
        help='Docker, Kubernetes, Jenkins, GitLab CI, Terraform, Ansible, etc.')
    cloud_platforms = fields.Text('Cloud Platforms',
        help='AWS, GCP, Azure, etc.')
    infrastructure_scale = fields.Selection([
        ('small', 'Small (< 10 servers)'),
        ('medium', 'Medium (10-100 servers)'),
        ('large', 'Large (100-1000 servers)'),
        ('enterprise', 'Enterprise (1000+ servers)'),
    ], string='Infrastructure Scale')

    # Sequence for code generation
    sequence = fields.Integer('Sequence', default=10)

    # Override inherited Many2many field to use a separate relation table
    # (hr_recruitment defines favorite_user_ids on hr.job with table 'job_favorite_user_rel')
    favorite_user_ids = fields.Many2many(
        'res.users', 'tech_job_favorite_user_rel',
        'job_id', 'user_id', string='Favorite Users')

    # Override inherited Many2many field to use a separate relation table
    # (hr_recruitment defines extended_interviewer_ids on hr.job with table 'hr_job_extended_interviewer_res_users')
    extended_interviewer_ids = fields.Many2many(
        'res.users', 'tech_job_extended_interviewer_res_users',
        'job_id', 'user_id', string='Extended Interviewers',
        groups="hr_recruitment.group_hr_recruitment_interviewer")

    @api.model
    def _expand_states(self, states, domain, order):
        return ['draft', 'open', 'paused', 'closed', 'cancelled']

    @api.depends('application_count', 'no_of_recruitment')
    def _compute_hired_count(self):
        for job in self:
            hired = self.env['hr.applicant'].search_count([
                ('job_id', '=', job.id),
                ('application_status', '=', 'hired')
            ])
            job.no_of_hired = hired

    def _compute_application_count(self):
        for job in self:
            job.application_count = self.env['hr.applicant'].search_count([
                ('job_id', '=', job.id)
            ])
            job.open_application_count = self.env['hr.applicant'].search_count([
                ('job_id', '=', job.id),
                ('application_status', '=', 'ongoing')
            ])
            job.hired_count = self.env['hr.applicant'].search_count([
                ('job_id', '=', job.id),
                ('application_status', '=', 'hired')
            ])

    def _compute_hiring_metrics(self):
        for job in self:
            hired_apps = self.env['hr.applicant'].search([
                ('job_id', '=', job.id),
                ('application_status', '=', 'hired'),
                ('date_closed', '!=', False),
                ('create_date', '!=', False)
            ])
            if hired_apps:
                total_days = sum(
                    (app.date_closed - app.create_date).days
                    for app in hired_apps
                )
                job.avg_days_to_hire = total_days / len(hired_apps)
            else:
                job.avg_days_to_hire = 0.0

    @api.depends('experience_level', 'no_of_recruitment', 'tech_skill_ids')
    def _compute_difficulty(self):
        for job in self:
            score = 0
            if job.experience_level == 'lead':
                score += 3
            elif job.experience_level == 'senior':
                score += 2
            elif job.experience_level == 'mid':
                score += 1
            score += len(job.tech_skill_ids) * 0.5
            score += job.no_of_recruitment * 0.3

            if score >= 8:
                job.difficulty_level = 'very_hard'
            elif score >= 5:
                job.difficulty_level = 'hard'
            elif score >= 3:
                job.difficulty_level = 'medium'
            else:
                job.difficulty_level = 'easy'

    def _compute_website_url(self):
        for job in self:
            if job.is_published and job.id:
                job.website_url = f'/jobs/{job.id}'
            else:
                job.website_url = False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', _('New')) == _('New'):
                vals['code'] = self.env['ir.sequence'].next_by_code('tech.job') or _('New')
        return super().create(vals_list)

    def action_open(self):
        self.write({'state': 'open'})
        self._create_standard_stages()

    def action_pause(self):
        self.write({'state': 'paused'})

    def action_close(self):
        self.write({'state': 'closed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_set_to_draft(self):
        self.write({'state': 'draft'})

    def _create_standard_stages(self):
        """Create standard recruitment stages for tech positions"""
        if not self.use_standard_stages:
            return

        standard_stages = [
            {'name': 'New Application', 'sequence': 1, 'fold': False},
            {'name': 'CV Screening', 'sequence': 2, 'fold': False},
            {'name': 'Technical Assessment', 'sequence': 3, 'fold': False},
            {'name': 'First Interview', 'sequence': 4, 'fold': False},
            {'name': 'Technical Deep Dive', 'sequence': 5, 'fold': False},
            {'name': 'Culture Fit Interview', 'sequence': 6, 'fold': False},
            {'name': 'Offer Negotiation', 'sequence': 7, 'fold': False},
            {'name': 'Hired', 'sequence': 8, 'fold': True, 'hired_stage': True},
        ]

        stage_ids = []
        for stage_data in standard_stages:
            stage = self.env['hr.recruitment.stage'].create({
                **stage_data,
                'job_ids': [(4, self.id)],
            })
            stage_ids.append(stage.id)

        self.stage_ids = [(6, 0, stage_ids)]

    def get_recruitment_pipeline_data(self):
        """Get pipeline data for dashboard"""
        stages = self.stage_ids.sorted('sequence')
        data = []
        for stage in stages:
            apps = self.env['hr.applicant'].search([
                ('job_id', '=', self.id),
                ('stage_id', '=', stage.id)
            ])
            data.append({
                'stage': stage.name,
                'stage_id': stage.id,
                'count': len(apps),
                'applicants': apps.mapped(lambda a: {
                    'id': a.id,
                    'name': a.partner_name,
                    'email': a.email_from,
                    'priority': a.priority,
                    'days_in_stage': (fields.Datetime.now() - a.date_last_stage_update).days if a.date_last_stage_update else 0,
                }),
            })
        return data

    def action_view_applications(self):
        return {
            'name': _('Applications'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.applicant',
            'view_mode': 'kanban,list,form,activity',
            'domain': [('job_id', '=', self.id)],
            'context': {
                'default_job_id': self.id,
                'default_department_id': self.department_id.id,
            },
        }