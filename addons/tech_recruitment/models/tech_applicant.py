# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
from odoo.tools import email_normalize, html2plaintext
import re


class TechApplicant(models.Model):
    """Extended Applicant for Tech Recruitment"""
    _name = 'tech.applicant'
    _description = 'Tech Applicant'
    _inherit = ['hr.applicant', 'mail.thread.cc', 'mail.activity.mixin']
    _order = 'priority desc, create_date desc'
    _rec_name = 'partner_name'

    # Additional Personal Info
    date_of_birth = fields.Date('Date of Birth')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not', 'Prefer not to say'),
    ], string='Gender')
    nationality_id = fields.Many2one('res.country', 'Nationality')
    visa_status = fields.Selection([
        ('citizen', 'Citizen'),
        ('permanent', 'Permanent Resident'),
        ('work_permit', 'Work Permit'),
        ('needs_sponsorship', 'Needs Sponsorship'),
        ('student', 'Student Visa'),
        ('dependent', 'Dependent Visa'),
    ], string='Visa Status', default='citizen')
    current_location = fields.Char('Current Location')
    willing_to_relocate = fields.Boolean('Willing to Relocate', default=True)
    notice_period = fields.Integer('Notice Period (Days)', default=30)
    availability_date = fields.Date('Available From')

    # Education
    degree_ids = fields.One2many('tech.applicant.education', 'applicant_id', 'Education')
    highest_degree = fields.Selection([
        ('high_school', 'High School'),
        ('diploma', 'Diploma'),
        ('bachelor', "Bachelor's Degree"),
        ('master', "Master's Degree"),
        ('phd', 'PhD'),
        ('other', 'Other'),
    ], string='Highest Degree', compute='_compute_highest_degree', store=True)

    # Experience
    total_experience = fields.Float('Total Experience (Years)',
        compute='_compute_total_experience', store=True)
    experience_ids = fields.One2many('tech.applicant.experience', 'applicant_id', 'Work Experience')
    current_employer = fields.Char('Current Employer')
    current_designation = fields.Char('Current Designation')
    current_salary = fields.Monetary('Current Salary', currency_field='salary_currency')
    expected_salary = fields.Monetary('Expected Salary', currency_field='salary_currency',
        groups='hr_recruitment.group_hr_recruitment_user')
    salary_currency = fields.Many2one('res.currency', 'Currency',
        default=lambda self: self.env.company.currency_id)

    # Technical Skills
    tech_skill_ids = fields.Many2many('tech.skill', 'tech_applicant_skill_rel',
        'applicant_id', 'skill_id', string='Technical Skills')
    skill_assessment_ids = fields.One2many('tech.skill.assessment', 'applicant_id', 'Skill Assessments')
    certification_ids = fields.Many2many('hr.recruitment.degree', 'tech_applicant_cert_rel',
        'applicant_id', 'cert_id', string='Certifications')
    portfolio_url = fields.Char('Portfolio/GitHub URL')
    linkedin_url = fields.Char('LinkedIn URL')
    stackoverflow_url = fields.Char('Stack Overflow URL')

    # DevOps Specific
    devops_experience = fields.Text('DevOps Experience',
        help='Detail your experience with CI/CD, Infrastructure, Cloud, etc.')
    cloud_certifications = fields.Text('Cloud Certifications',
        help='AWS, GCP, Azure certifications')
    infrastructure_tools = fields.Text('Infrastructure Tools',
        help='Terraform, Ansible, Kubernetes, Docker, etc.')
    monitoring_tools = fields.Text('Monitoring & Logging',
        help='Prometheus, Grafana, ELK, Datadog, etc.')

    # Assessment Scores
    technical_score = fields.Float('Technical Score (0-100)', default=0.0)
    soft_skill_score = fields.Float('Soft Skill Score (0-100)', default=0.0)
    culture_fit_score = fields.Float('Culture Fit Score (0-100)', default=0.0)
    overall_score = fields.Float('Overall Score (0-100)', compute='_compute_overall_score', store=True)

    # Interview Details
    interview_ids = fields.One2many('tech.interview', 'applicant_id', 'Interviews')
    interview_count = fields.Integer('Interview Count', compute='_compute_interview_count')
    next_interview = fields.Datetime('Next Interview', compute='_compute_next_interview')
    last_interview = fields.Datetime('Last Interview', compute='_compute_last_interview')
    interview_feedback = fields.Html('Consolidated Interview Feedback')

    # Documents
    cv_attachment_id = fields.Many2one('ir.attachment', 'CV/Resume')
    cover_letter_id = fields.Many2one('ir.attachment', 'Cover Letter')
    portfolio_attachment_ids = fields.Many2many('ir.attachment', 'tech_applicant_portfolio_rel',
        'applicant_id', 'attachment_id', string='Portfolio Documents')
    other_document_ids = fields.Many2many('ir.attachment', 'tech_applicant_other_rel',
        'applicant_id', 'attachment_id', string='Other Documents')

    # Referral
    referred_by_id = fields.Many2one('hr.employee', 'Referred By')
    referral_code = fields.Char('Referral Code')
    referral_bonus = fields.Monetary('Referral Bonus', currency_field='salary_currency')

    # Source Tracking
    source_id = fields.Many2one('utm.source', 'Source')
    medium_id = fields.Many2one('utm.medium', 'Medium')
    campaign_id = fields.Many2one('utm.campaign', 'Campaign')
    source_description = fields.Text('Source Details')

    # Custom Fields for Senior Dev & DevOps
    years_devops = fields.Integer('Years of DevOps Experience')
    years_development = fields.Integer('Years of Development Experience')
    team_lead_experience = fields.Boolean('Team Lead Experience')
    team_size_managed = fields.Integer('Team Size Managed')
    project_budget_managed = fields.Monetary('Project Budget Managed', currency_field='salary_currency')
    enterprise_experience = fields.Boolean('Enterprise Application Experience')
    erp_crm_experience = fields.Text('ERP/CRM Experience Details')
    automation_experience = fields.Text('Automation Tools Experience')
    workflow_mgmt_experience = fields.Text('Workflow Management Experience')

    # Ranking & Comparison
    rank = fields.Integer('Ranking', help='Internal ranking among applicants')
    percentile = fields.Float('Percentile', help='Percentile among all applicants')

    # Consent & Compliance
    data_consent = fields.Boolean('Data Processing Consent', default=False)
    data_consent_date = fields.Datetime('Consent Date')
    background_check_consent = fields.Boolean('Background Check Consent', default=False)
    reference_check_consent = fields.Boolean('Reference Check Consent', default=False)

    # Override inherited Many2many fields to use separate relation tables
    # (hr_recruitment defines these on hr.applicant with shared relation tables)
    categ_ids = fields.Many2many('hr.applicant.category',
        'tech_applicant_category_rel', 'applicant_id', 'category_id', string="Tags")
    interviewer_ids = fields.Many2many('res.users',
        'tech_applicant_interviewer_rel', 'applicant_id', 'user_id',
        string="Interviewers")

    # Application Status (computed from stage)
    application_status = fields.Selection([
        ('ongoing', 'Ongoing'),
        ('hired', 'Hired'),
        ('refused', 'Refused'),
        ('archived', 'Archived'),
    ], string='Application Status', compute='_compute_application_status',
        store=True, tracking=True)

    @api.depends('stage_id', 'stage_id.hired_stage', 'refuse_reason_id', 'active')
    def _compute_application_status(self):
        for applicant in self:
            if not applicant.active:
                applicant.application_status = 'archived'
            elif applicant.refuse_reason_id:
                applicant.application_status = 'refused'
            elif applicant.stage_id and applicant.stage_id.hired_stage:
                applicant.application_status = 'hired'
            else:
                applicant.application_status = 'ongoing'

    # Technical Assessment
    coding_test_score = fields.Float('Coding Test Score')
    system_design_score = fields.Float('System Design Score')
    devops_practical_score = fields.Float('DevOps Practical Score')

    @api.depends('degree_ids.degree_level')
    def _compute_highest_degree(self):
        degree_order = {
            'phd': 5, 'master': 4, 'bachelor': 3,
            'diploma': 2, 'high_school': 1, 'other': 0
        }
        for applicant in self:
            max_level = max(
                (degree_order.get(d.degree_level, 0) for d in applicant.degree_ids),
                default=0
            )
            for level, value in degree_order.items():
                if value == max_level:
                    applicant.highest_degree = level
                    break
            else:
                applicant.highest_degree = False

    @api.depends('experience_ids.duration_months')
    def _compute_total_experience(self):
        for applicant in self:
            total_months = sum(applicant.experience_ids.mapped('duration_months'))
            applicant.total_experience = total_months / 12.0

    @api.depends('technical_score', 'soft_skill_score', 'culture_fit_score')
    def _compute_overall_score(self):
        for applicant in self:
            weights = {'technical': 0.5, 'soft': 0.25, 'culture': 0.25}
            applicant.overall_score = (
                applicant.technical_score * weights['technical'] +
                applicant.soft_skill_score * weights['soft'] +
                applicant.culture_fit_score * weights['culture']
            )

    def _compute_interview_count(self):
        for applicant in self:
            applicant.interview_count = len(applicant.interview_ids)

    def _compute_next_interview(self):
        for applicant in self:
            upcoming = applicant.interview_ids.filtered(
                lambda i: i.state == 'scheduled' and i.scheduled_date > fields.Datetime.now()
            ).sorted('scheduled_date')
            applicant.next_interview = upcoming[0].scheduled_date if upcoming else False

    def _compute_last_interview(self):
        for applicant in self:
            completed = applicant.interview_ids.filtered(
                lambda i: i.state == 'done'
            ).sorted('scheduled_date', reverse=True)
            applicant.last_interview = completed[0].scheduled_date if completed else False

    @api.constrains('email_from')
    def _check_email(self):
        for applicant in self:
            if applicant.email_from and not email_normalize(applicant.email_from):
                raise ValidationError(_('Invalid email address: %s') % applicant.email_from)

    @api.constrains('portfolio_url', 'linkedin_url', 'stackoverflow_url')
    def _check_urls(self):
        url_pattern = re.compile(
            r'^https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*)$'
        )
        for applicant in self:
            for field_name, url in [
                ('portfolio_url', applicant.portfolio_url),
                ('linkedin_url', applicant.linkedin_url),
                ('stackoverflow_url', applicant.stackoverflow_url)
            ]:
                if url and not url_pattern.match(url):
                    raise ValidationError(_('Invalid URL for %s: %s') % (field_name, url))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Auto-populate from linked CV if provided
            if vals.get('cv_attachment_id') and not vals.get('partner_name'):
                attachment = self.env['ir.attachment'].browse(vals['cv_attachment_id'])
                # Try to extract name from filename
                vals['partner_name'] = attachment.name.replace('.pdf', '').replace('.docx', '').replace('_', ' ').title()
        return super().create(vals_list)

    def write(self, vals):
        # Track stage changes
        if 'stage_id' in vals:
            vals['date_last_stage_update'] = fields.Datetime.now()
            for applicant in self:
                if applicant.stage_id:
                    vals['last_stage_id'] = applicant.stage_id.id
        return super().write(vals)

    def action_schedule_interview(self):
        return {
            'name': _('Schedule Interview'),
            'type': 'ir.actions.act_window',
            'res_model': 'tech.interview.schedule.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_applicant_id': self.id,
                'default_job_id': self.job_id.id,
            },
        }

    def action_send_offer(self):
        return {
            'name': _('Send Offer'),
            'type': 'ir.actions.act_window',
            'res_model': 'tech.offer.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_applicant_id': self.id,
                'default_job_id': self.job_id.id,
            },
        }

    def action_reject(self):
        return {
            'name': _('Reject Applicant'),
            'type': 'ir.actions.act_window',
            'res_model': 'applicant.refuse.reason.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_applicant_ids': self.ids,
            },
        }

    def action_convert_to_employee(self):
        self.ensure_one()
        if self.application_status != 'hired':
            raise UserError(_('Only hired applicants can be converted to employees.'))

        employee_vals = {
            'name': self.partner_name,
            'work_email': self.email_from,
            'work_phone': self.partner_phone,
            'mobile_phone': self.partner_mobile,
            'job_id': self.job_id.id if self.job_id else False,
            'department_id': self.department_id.id if self.department_id else False,
            'address_home_id': self.partner_id.id if self.partner_id else False,
        }

        employee = self.env['hr.employee'].create(employee_vals)
        self.employee_id = employee.id

        return {
            'name': _('Employee'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.employee',
            'view_mode': 'form',
            'res_id': employee.id,
            'target': 'current',
        }

    def get_skill_match_percentage(self, job_id):
        """Calculate skill match percentage against job requirements"""
        job = self.env['tech.job'].browse(job_id)
        if not job or not job.tech_skill_ids:
            return 0.0

        required_skills = set(job.tech_skill_ids.ids)
        applicant_skills = set(self.tech_skill_ids.ids)

        if not required_skills:
            return 0.0

        matched = required_skills & applicant_skills
        return (len(matched) / len(required_skills)) * 100

    def get_missing_skills(self, job_id):
        """Get list of missing required skills"""
        job = self.env['tech.job'].browse(job_id)
        if not job or not job.tech_skill_ids:
            return self.env['tech.skill']

        required_skills = set(job.tech_skill_ids.ids)
        applicant_skills = set(self.tech_skill_ids.ids)
        missing_ids = required_skills - applicant_skills

        return self.env['tech.skill'].browse(list(missing_ids))

    def calculate_fit_score(self, job_id):
        """Calculate comprehensive fit score for a job"""
        job = self.env['tech.job'].browse(job_id)
        if not job:
            return 0.0

        scores = {}
        weights = {
            'skills': 0.35,
            'experience': 0.25,
            'education': 0.15,
            'certifications': 0.10,
            'salary': 0.10,
            'availability': 0.05,
        }

        # Skills match
        scores['skills'] = self.get_skill_match_percentage(job_id)

        # Experience match
        if job.experience_level == 'lead' and self.total_experience >= 8:
            scores['experience'] = 100
        elif job.experience_level == 'senior' and self.total_experience >= 5:
            scores['experience'] = 100
        elif job.experience_level == 'mid' and self.total_experience >= 2:
            scores['experience'] = 100
        elif job.experience_level == 'entry':
            scores['experience'] = 100
        else:
            # Partial score based on how close
            required_years = {'lead': 8, 'senior': 5, 'mid': 2, 'entry': 0}[job.experience_level]
            if required_years > 0:
                scores['experience'] = min(100, (self.total_experience / required_years) * 100)
            else:
                scores['experience'] = 100

        # Education match
        degree_scores = {'phd': 100, 'master': 90, 'bachelor': 80, 'diploma': 60, 'high_school': 40, 'other': 30}
        scores['education'] = degree_scores.get(self.highest_degree, 0)

        # Certifications
        if job.certification_ids:
            required_certs = set(job.certification_ids.ids)
            applicant_certs = set(self.certification_ids.ids)
            matched = required_certs & applicant_certs
            scores['certifications'] = (len(matched) / len(required_certs)) * 100 if required_certs else 100
        else:
            scores['certifications'] = 100

        # Salary expectations
        if self.expected_salary and job.salary_max:
            if self.expected_salary <= job.salary_max:
                scores['salary'] = 100
            elif self.expected_salary <= job.salary_max * 1.2:
                scores['salary'] = 70
            else:
                scores['salary'] = 40
        else:
            scores['salary'] = 70  # Neutral if not specified

        # Availability
        if self.availability_date:
            days_until = (self.availability_date - fields.Date.today()).days
            if days_until <= 30:
                scores['availability'] = 100
            elif days_until <= 60:
                scores['availability'] = 80
            elif days_until <= 90:
                scores['availability'] = 60
            else:
                scores['availability'] = 40
        else:
            scores['availability'] = 70

        # Weighted total
        total = sum(scores[k] * weights[k] for k in weights)
        return round(total, 2)

    def _get_report_base_filename(self):
        return 'Applicant_%s' % self.partner_name.replace(' ', '_')