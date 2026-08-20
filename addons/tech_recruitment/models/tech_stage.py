# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class TechStage(models.Model):
    """Extended Recruitment Stage for Tech Positions"""
    _name = 'tech.stage'
    _description = 'Tech Recruitment Stage'
    _inherit = ['hr.recruitment.stage']
    _order = 'sequence, id'

    # Tech-specific stage types
    stage_type = fields.Selection([
        ('screening', 'Screening'),
        ('assessment', 'Technical Assessment'),
        ('interview', 'Interview'),
        ('evaluation', 'Evaluation'),
        ('offer', 'Offer'),
        ('hired', 'Hired'),
        ('rejected', 'Rejected'),
    ], string='Stage Type', default='screening', required=True)

    # Requirements for this stage
    required_documents = fields.Many2many('ir.attachment', 'tech_stage_required_docs_rel',
        'stage_id', 'attachment_id', string='Required Documents')
    required_assessments = fields.Many2many('tech.assessment.template', string='Required Assessments')
    min_score_required = fields.Float('Minimum Score Required', default=0.0)
    auto_advance_score = fields.Float('Auto-Advance Score', default=0.0,
        help='If applicant scores above this, auto-advance to next stage')

    # Interview Configuration
    interview_template_id = fields.Many2one('tech.interview.template', 'Interview Template')
    interviewer_role = fields.Selection([
        ('hr', 'HR'),
        ('hiring_manager', 'Hiring Manager'),
        ('tech_lead', 'Technical Lead'),
        ('senior_dev', 'Senior Developer'),
        ('devops_engineer', 'DevOps Engineer'),
        ('architect', 'Architect'),
        ('peer', 'Peer Developer'),
    ], string='Primary Interviewer Role')

    # Duration & SLA
    expected_duration_days = fields.Integer('Expected Duration (Days)', default=3)
    sla_days = fields.Integer('SLA (Days)', default=5,
        help='Maximum days applicant should stay in this stage')
    auto_reject_after_sla = fields.Boolean('Auto-Reject After SLA', default=False)

    # Notifications
    notify_hiring_manager = fields.Boolean('Notify Hiring Manager', default=True)
    notify_recruiter = fields.Boolean('Notify Recruiter', default=True)
    notify_interviewers = fields.Boolean('Notify Interviewers', default=True)

    # Stage Actions
    action_on_enter = fields.Selection([
        ('none', 'None'),
        ('send_assessment', 'Send Assessment'),
        ('schedule_interview', 'Schedule Interview'),
        ('request_documents', 'Request Documents'),
        ('send_email', 'Send Email Template'),
    ], string='Action on Enter', default='none')
    email_template_id = fields.Many2one('mail.template', 'Email Template')

    # Feedback Requirements
    require_feedback = fields.Boolean('Require Feedback', default=True)
    feedback_template_id = fields.Many2one('tech.feedback.template', 'Feedback Template')
    min_interviewers = fields.Integer('Minimum Interviewers', default=1)
    consensus_required = fields.Boolean('Consensus Required', default=False)

    # Kanban
    legend_blocked = fields.Char('Blocked Label', default='Blocked')
    legend_done = fields.Char('Ready Label', default='Ready for Next')
    legend_waiting = fields.Char('Waiting Label', default='Waiting')
    legend_normal = fields.Char('In Progress Label', default='In Progress')

    # Tech Job Relation
    tech_job_ids = fields.Many2many('tech.job', 'tech_job_stage_rel',
        'stage_id', 'job_id', string='Tech Jobs')

    # Override inherited Many2many field to use a separate relation table
    # (hr_recruitment defines job_ids on hr.recruitment.stage without explicit relation table)
    job_ids = fields.Many2many('hr.job', 'tech_stage_hr_job_rel',
        'stage_id', 'job_id', string='Job Specific')

    # Color coding
    color = fields.Integer('Color Index', default=0)
    kanban_color = fields.Selection([
        ('red', 'Red'),
        ('orange', 'Orange'),
        ('yellow', 'Yellow'),
        ('green', 'Green'),
        ('blue', 'Blue'),
        ('purple', 'Purple'),
        ('gray', 'Gray'),
    ], string='Kanban Color', default='blue')

    @api.model
    def get_default_stages(self):
        """Get default stages for tech recruitment"""
        return [
            {
                'name': 'Applied',
                'sequence': 1,
                'stage_type': 'screening',
                'fold': False,
                'expected_duration_days': 1,
                'sla_days': 2,
                'kanban_color': 'blue',
                'legend_normal': 'New Application',
            },
            {
                'name': 'CV Screening',
                'sequence': 2,
                'stage_type': 'screening',
                'fold': False,
                'expected_duration_days': 2,
                'sla_days': 3,
                'require_feedback': True,
                'min_interviewers': 1,
                'kanban_color': 'blue',
                'action_on_enter': 'request_documents',
                'legend_normal': 'Under Review',
            },
            {
                'name': 'Technical Assessment',
                'sequence': 3,
                'stage_type': 'assessment',
                'fold': False,
                'expected_duration_days': 5,
                'sla_days': 7,
                'min_score_required': 70,
                'auto_advance_score': 85,
                'kanban_color': 'orange',
                'action_on_enter': 'send_assessment',
                'legend_normal': 'Assessment Sent',
                'legend_done': 'Assessment Completed',
            },
            {
                'name': 'Phone Screen',
                'sequence': 4,
                'stage_type': 'interview',
                'fold': False,
                'expected_duration_days': 3,
                'sla_days': 5,
                'interviewer_role': 'hr',
                'min_interviewers': 1,
                'kanban_color': 'yellow',
                'action_on_enter': 'schedule_interview',
                'legend_normal': 'Scheduled',
                'legend_done': 'Completed',
            },
            {
                'name': 'Technical Interview',
                'sequence': 5,
                'stage_type': 'interview',
                'fold': False,
                'expected_duration_days': 5,
                'sla_days': 7,
                'interviewer_role': 'tech_lead',
                'min_interviewers': 2,
                'consensus_required': True,
                'require_feedback': True,
                'kanban_color': 'yellow',
                'action_on_enter': 'schedule_interview',
                'legend_normal': 'Scheduled',
                'legend_done': 'Feedback Submitted',
            },
            {
                'name': 'System Design / Architecture',
                'sequence': 6,
                'stage_type': 'interview',
                'fold': False,
                'expected_duration_days': 5,
                'sla_days': 7,
                'interviewer_role': 'architect',
                'min_interviewers': 1,
                'require_feedback': True,
                'kanban_color': 'purple',
                'action_on_enter': 'schedule_interview',
                'legend_normal': 'Scheduled',
                'legend_done': 'Feedback Submitted',
            },
            {
                'name': 'DevOps Practical Assessment',
                'sequence': 7,
                'stage_type': 'assessment',
                'fold': False,
                'expected_duration_days': 3,
                'sla_days': 5,
                'min_score_required': 70,
                'kanban_color': 'orange',
                'action_on_enter': 'send_assessment',
                'legend_normal': 'In Progress',
                'legend_done': 'Completed',
            },
            {
                'name': 'Culture Fit / Team Interview',
                'sequence': 8,
                'stage_type': 'interview',
                'fold': False,
                'expected_duration_days': 3,
                'sla_days': 5,
                'interviewer_role': 'peer',
                'min_interviewers': 2,
                'require_feedback': True,
                'kanban_color': 'green',
                'action_on_enter': 'schedule_interview',
                'legend_normal': 'Scheduled',
                'legend_done': 'Feedback Submitted',
            },
            {
                'name': 'Final Evaluation',
                'sequence': 9,
                'stage_type': 'evaluation',
                'fold': False,
                'expected_duration_days': 2,
                'sla_days': 3,
                'require_feedback': True,
                'consensus_required': True,
                'min_interviewers': 3,
                'kanban_color': 'purple',
                'legend_normal': 'Under Review',
                'legend_done': 'Decision Made',
            },
            {
                'name': 'Offer Extended',
                'sequence': 10,
                'stage_type': 'offer',
                'fold': False,
                'expected_duration_days': 5,
                'sla_days': 7,
                'kanban_color': 'green',
                'action_on_enter': 'send_email',
                'legend_normal': 'Offer Sent',
                'legend_done': 'Offer Accepted',
            },
            {
                'name': 'Offer Accepted',
                'sequence': 11,
                'stage_type': 'offer',
                'fold': False,
                'expected_duration_days': 2,
                'sla_days': 3,
                'kanban_color': 'green',
                'legend_normal': 'Accepted',
                'legend_done': 'Onboarding Started',
            },
            {
                'name': 'Hired',
                'sequence': 12,
                'stage_type': 'hired',
                'fold': True,
                'hired_stage': True,
                'kanban_color': 'green',
                'legend_normal': 'Hired',
            },
            {
                'name': 'Rejected',
                'sequence': 13,
                'stage_type': 'rejected',
                'fold': True,
                'kanban_color': 'red',
                'legend_normal': 'Rejected',
            },
            {
                'name': 'Withdrawn',
                'sequence': 14,
                'stage_type': 'rejected',
                'fold': True,
                'kanban_color': 'gray',
                'legend_normal': 'Withdrawn',
            },
        ]

    def create_default_stages(self, job_id=None):
        """Create default stages for a tech job"""
        stages_data = self.get_default_stages()
        created_stages = self.env['tech.stage']

        for stage_data in stages_data:
            stage = self.create(stage_data)
            if job_id:
                stage.write({'tech_job_ids': [(4, job_id)]})
            created_stages |= stage

        return created_stages

    def get_stage_metrics(self, job_id=None):
        """Get metrics for this stage"""
        domain = [('stage_id', '=', self.id)]
        if job_id:
            domain.append(('job_id', '=', job_id))

        applicants = self.env['hr.applicant'].search(domain)

        metrics = {
            'total_applicants': len(applicants),
            'avg_days_in_stage': 0,
            'conversion_rate': 0,
            'rejection_rate': 0,
            'by_priority': {},
            'by_source': {},
        }

        if applicants:
            # Average days in stage
            total_days = sum(
                (fields.Datetime.now() - app.date_last_stage_update).days
                for app in applicants if app.date_last_stage_update
            )
            metrics['avg_days_in_stage'] = total_days / len(applicants) if applicants else 0

            # Priority distribution
            for priority in ['0', '1', '2', '3']:
                count = len(applicants.filtered(lambda a: a.priority == priority))
                metrics['by_priority'][priority] = count

            # Source distribution
            for app in applicants:
                source = app.source_id.name if app.source_id else 'Unknown'
                metrics['by_source'][source] = metrics['by_source'].get(source, 0) + 1

        return metrics