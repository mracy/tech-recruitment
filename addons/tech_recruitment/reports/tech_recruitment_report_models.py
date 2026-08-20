# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.tools import SQL


class TechRecruitmentPipelineReport(models.Model):
    """Recruitment Pipeline Report"""
    _name = 'tech.recruitment.pipeline.report'
    _description = 'Recruitment Pipeline Report'
    _auto = False
    _order = 'job_id, stage_sequence'

    job_id = fields.Many2one('tech.job', 'Job Position', readonly=True)
    stage_id = fields.Many2one('hr.recruitment.stage', 'Stage', readonly=True)
    stage_name = fields.Char('Stage Name', readonly=True)
    stage_type = fields.Selection([
        ('screening', 'Screening'),
        ('assessment', 'Assessment'),
        ('interview', 'Interview'),
        ('evaluation', 'Evaluation'),
        ('offer', 'Offer'),
        ('hired', 'Hired'),
        ('rejected', 'Rejected'),
    ], string='Stage Type', readonly=True)
    stage_sequence = fields.Integer('Stage Sequence', readonly=True)
    count = fields.Integer('Applicant Count', readonly=True)
    avg_days_in_stage = fields.Float('Avg Days in Stage', readonly=True)

    def init(self):
        self._cr.execute("""
            DROP VIEW IF EXISTS tech_recruitment_pipeline_report;
            CREATE VIEW tech_recruitment_pipeline_report AS (
                SELECT
                    ROW_NUMBER() OVER (ORDER BY a.job_id, a.stage_id) as id,
                    a.job_id,
                    a.stage_id,
                    s.name as stage_name,
                    NULL::varchar as stage_type,
                    s.sequence as stage_sequence,
                    COUNT(*) as count,
                    AVG(EXTRACT(EPOCH FROM (NOW() - a.date_last_stage_update)) / 86400) as avg_days_in_stage
                FROM tech_applicant a
                LEFT JOIN hr_recruitment_stage s ON a.stage_id = s.id
                WHERE a.job_id IS NOT NULL
                GROUP BY a.job_id, a.stage_id, s.name, s.sequence
            )
        """)


class TechHiringMetricsReport(models.Model):
    """Hiring Metrics Report"""
    _name = 'tech.hiring.metrics.report'
    _description = 'Hiring Metrics Report'
    _auto = False
    _order = 'month desc, job_id'

    job_id = fields.Many2one('tech.job', 'Job Position', readonly=True)
    month = fields.Char('Month', readonly=True)
    applications = fields.Integer('Applications', readonly=True)
    screened = fields.Integer('Screened', readonly=True)
    interviewed = fields.Integer('Interviewed', readonly=True)
    hired = fields.Integer('Hired', readonly=True)
    rejected = fields.Integer('Rejected', readonly=True)
    conversion_rate = fields.Float('Conversion Rate (%)', readonly=True)
    avg_time_to_hire = fields.Float('Avg Time to Hire (Days)', readonly=True)
    avg_interviews_per_hire = fields.Float('Avg Interviews per Hire', readonly=True)

    def init(self):
        self._cr.execute("""
            DROP VIEW IF EXISTS tech_hiring_metrics_report;
            CREATE VIEW tech_hiring_metrics_report AS (
                SELECT
                    ROW_NUMBER() OVER (ORDER BY a.job_id, TO_CHAR(a.create_date, 'YYYY-MM')) as id,
                    a.job_id,
                    TO_CHAR(a.create_date, 'YYYY-MM') as month,
                    COUNT(*) as applications,
                    COUNT(CASE WHEN a.stage_id IS NOT NULL THEN 1 END) as screened,
                    COUNT(CASE WHEN EXISTS(SELECT 1 FROM tech_interview ti WHERE ti.applicant_id = a.id) THEN 1 END) as interviewed,
                    COUNT(CASE WHEN hs.hired_stage THEN 1 END) as hired,
                    COUNT(CASE WHEN a.refuse_reason_id IS NOT NULL THEN 1 END) as rejected,
                    CASE WHEN COUNT(*) > 0
                        THEN ROUND(COUNT(CASE WHEN hs.hired_stage THEN 1 END)::numeric / COUNT(*) * 100, 2)
                        ELSE 0 END as conversion_rate,
                    AVG(CASE WHEN hs.hired_stage AND a.date_closed IS NOT NULL
                        THEN EXTRACT(EPOCH FROM (a.date_closed - a.create_date)) / 86400 END) as avg_time_to_hire,
                    AVG(CASE WHEN hs.hired_stage
                        THEN (SELECT COUNT(*) FROM tech_interview i WHERE i.applicant_id = a.id AND i.state = 'done') END) as avg_interviews_per_hire
                FROM tech_applicant a
                LEFT JOIN hr_recruitment_stage hs ON a.stage_id = hs.id
                WHERE a.job_id IS NOT NULL
                GROUP BY a.job_id, TO_CHAR(a.create_date, 'YYYY-MM')
            )
        """)


class TechSourceEffectivenessReport(models.Model):
    """Source Effectiveness Report"""
    _name = 'tech.source.effectiveness.report'
    _description = 'Source Effectiveness Report'
    _auto = False
    _order = 'applications desc'

    source_id = fields.Many2one('utm.source', 'Source', readonly=True)
    medium_id = fields.Many2one('utm.medium', 'Medium', readonly=True)
    campaign_id = fields.Many2one('utm.campaign', 'Campaign', readonly=True)
    applications = fields.Integer('Applications', readonly=True)
    screened = fields.Integer('Screened', readonly=True)
    interviewed = fields.Integer('Interviewed', readonly=True)
    hired = fields.Integer('Hired', readonly=True)
    conversion_rate = fields.Float('Conversion Rate (%)', readonly=True)
    cost_per_hire = fields.Float('Cost per Hire', readonly=True)

    def init(self):
        self._cr.execute("""
            DROP VIEW IF EXISTS tech_source_effectiveness_report;
            CREATE VIEW tech_source_effectiveness_report AS (
                SELECT
                    ROW_NUMBER() OVER (ORDER BY a.source_id, a.medium_id, a.campaign_id) as id,
                    a.source_id,
                    a.medium_id,
                    a.campaign_id,
                    COUNT(*) as applications,
                    COUNT(CASE WHEN a.stage_id IS NOT NULL THEN 1 END) as screened,
                    COUNT(CASE WHEN EXISTS(SELECT 1 FROM tech_interview ti WHERE ti.applicant_id = a.id) THEN 1 END) as interviewed,
                    COUNT(CASE WHEN hs.hired_stage THEN 1 END) as hired,
                    CASE WHEN COUNT(*) > 0
                        THEN ROUND(COUNT(CASE WHEN hs.hired_stage THEN 1 END)::numeric / COUNT(*) * 100, 2)
                        ELSE 0 END as conversion_rate,
                    CASE WHEN COUNT(CASE WHEN hs.hired_stage THEN 1 END) > 0
                        THEN 0 -- Would need cost data from UTM campaigns
                        ELSE 0 END as cost_per_hire
                FROM tech_applicant a
                LEFT JOIN hr_recruitment_stage hs ON a.stage_id = hs.id
                WHERE a.source_id IS NOT NULL
                GROUP BY a.source_id, a.medium_id, a.campaign_id
            )
        """)


class TechInterviewAnalyticsReport(models.Model):
    """Interview Analytics Report"""
    _name = 'tech.interview.analytics.report'
    _description = 'Interview Analytics Report'
    _auto = False
    _order = 'interviewer_id, interview_type'

    interviewer_id = fields.Many2one('hr.employee', 'Interviewer', readonly=True)
    interview_type = fields.Selection([
        ('phone', 'Phone Screen'),
        ('video', 'Video Call'),
        ('onsite', 'On-site'),
        ('technical', 'Technical Interview'),
        ('system_design', 'System Design'),
        ('coding', 'Coding Challenge'),
        ('devops_practical', 'DevOps Practical'),
        ('culture_fit', 'Culture Fit'),
        ('final', 'Final Interview'),
        ('offer', 'Offer Discussion'),
    ], string='Interview Type', readonly=True)
    stage_id = fields.Many2one('hr.recruitment.stage', 'Stage', readonly=True)
    count = fields.Integer('Interview Count', readonly=True)
    completed = fields.Integer('Completed', readonly=True)
    avg_technical_score = fields.Float('Avg Technical Score', readonly=True)
    avg_communication_score = fields.Float('Avg Communication Score', readonly=True)
    avg_problem_solving_score = fields.Float('Avg Problem Solving Score', readonly=True)
    avg_culture_fit_score = fields.Float('Avg Culture Fit Score', readonly=True)
    avg_overall_score = fields.Float('Avg Overall Score', readonly=True)
    hire_recommendation_rate = fields.Float('Hire Recommendation Rate (%)', readonly=True)

    def init(self):
        self._cr.execute("""
            DROP VIEW IF EXISTS tech_interview_analytics_report;
            CREATE VIEW tech_interview_analytics_report AS (
                SELECT
                    ROW_NUMBER() OVER (ORDER BY irel.interviewer_id, i.interview_type, i.stage_id) as id,
                    irel.interviewer_id,
                    i.interview_type,
                    i.stage_id,
                    COUNT(DISTINCT i.id) as count,
                    COUNT(CASE WHEN i.state = 'done' THEN 1 END) as completed,
                    AVG(i.technical_score) as avg_technical_score,
                    AVG(i.communication_score) as avg_communication_score,
                    AVG(i.problem_solving_score) as avg_problem_solving_score,
                    AVG(i.culture_fit_score) as avg_culture_fit_score,
                    AVG(i.overall_score) as avg_overall_score,
                    CASE WHEN COUNT(CASE WHEN f.recommendation IN ('strong_hire', 'hire', 'lean_hire') THEN 1 END) > 0
                        THEN ROUND(COUNT(CASE WHEN f.recommendation IN ('strong_hire', 'hire', 'lean_hire') THEN 1 END)::numeric / COUNT(f.id) * 100, 2)
                        ELSE 0 END as hire_recommendation_rate
                FROM tech_interview i
                JOIN tech_interview_interviewer_rel irel ON irel.interview_id = i.id
                LEFT JOIN tech_interview_feedback f ON f.interview_id = i.id
                WHERE irel.interviewer_id IS NOT NULL
                GROUP BY irel.interviewer_id, i.interview_type, i.stage_id
            )
        """)


class TechRecruitmentReportWizard(models.TransientModel):
    """Wizard to Generate Recruitment Reports"""
    _name = 'tech.recruitment.report.wizard'
    _description = 'Recruitment Report Wizard'

    report_type = fields.Selection([
        ('pipeline', 'Pipeline Report'),
        ('hiring', 'Hiring Metrics'),
        ('source', 'Source Effectiveness'),
        ('interviews', 'Interview Analytics'),
        ('applicant', 'Applicant Detail'),
        ('job', 'Job Position Detail'),
    ], string='Report Type', required=True)

    date_from = fields.Date('From Date', default=lambda self: fields.Date.today().replace(day=1))
    date_to = fields.Date('To Date', default=fields.Date.today)
    job_ids = fields.Many2many('tech.job', string='Job Positions')
    department_ids = fields.Many2many('hr.department', string='Departments')
    stage_ids = fields.Many2many('hr.recruitment.stage', string='Stages')

    format = fields.Selection([
        ('pdf', 'PDF'),
        ('xlsx', 'Excel'),
        ('csv', 'CSV'),
    ], string='Format', default='pdf')

    def generate_report(self):
        self.ensure_one()
        
        # Build domain
        domain = []
        if self.date_from:
            domain.append(('create_date', '>=', self.date_from))
        if self.date_to:
            domain.append(('create_date', '<=', self.date_to))
        if self.job_ids:
            domain.append(('job_id', 'in', self.job_ids.ids))
        if self.department_ids:
            domain.append(('department_id', 'in', self.department_ids.ids))

        if self.report_type == 'pipeline':
            return self._generate_pipeline_report(domain)
        elif self.report_type == 'hiring':
            return self._generate_hiring_report(domain)
        elif self.report_type == 'source':
            return self._generate_source_report(domain)
        elif self.report_type == 'interviews':
            return self._generate_interview_report(domain)
        elif self.report_type == 'applicant':
            return self._generate_applicant_report(domain)
        elif self.report_type == 'job':
            return self._generate_job_report(domain)

    def _generate_pipeline_report(self, domain):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Pipeline Report'),
            'res_model': 'tech.recruitment.pipeline.report',
            'view_mode': 'graph,pivot,list',
            'domain': domain,
        }

    def _generate_hiring_report(self, domain):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Hiring Metrics Report'),
            'res_model': 'tech.hiring.metrics.report',
            'view_mode': 'graph,pivot,list',
            'domain': domain,
        }

    def _generate_source_report(self, domain):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Source Effectiveness Report'),
            'res_model': 'tech.source.effectiveness.report',
            'view_mode': 'graph,pivot,list',
            'domain': domain,
        }

    def _generate_interview_report(self, domain):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Interview Analytics Report'),
            'res_model': 'tech.interview.analytics.report',
            'view_mode': 'graph,pivot,list',
            'domain': domain,
        }

    def _generate_applicant_report(self, domain):
        applicants = self.env['tech.applicant'].search(domain)
        return {
            'type': 'ir.actions.report',
            'report_name': 'tech_recruitment.tech_recruitment_applicant_report',
            'report_type': self.format,
            'data': {'ids': applicants.ids},
        }

    def _generate_job_report(self, domain):
        jobs = self.env['tech.job'].search(domain)
        return {
            'type': 'ir.actions.report',
            'report_name': 'tech_recruitment.tech_recruitment_job_report',
            'report_type': self.format,
            'data': {'ids': jobs.ids},
        }