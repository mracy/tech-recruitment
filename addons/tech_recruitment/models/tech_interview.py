# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError


class TechInterview(models.Model):
    """Interview Management for Tech Recruitment"""
    _name = 'tech.interview'
    _description = 'Technical Interview'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'scheduled_date desc'
    _rec_name = 'display_name'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True, ondelete='cascade')
    job_id = fields.Many2one('hr.job', 'Job Position', related='applicant_id.job_id', store=True)

    # Interview Details
    name = fields.Char('Interview Title', required=True)
    display_name = fields.Char('Display Name', compute='_compute_display_name')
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
    ], string='Interview Type', required=True, default='technical')

    # Scheduling
    scheduled_date = fields.Datetime('Scheduled Date', required=True, tracking=True)
    duration = fields.Integer('Duration (Minutes)', default=60)
    timezone = fields.Char('Timezone', default='Asia/Kathmandu')
    meeting_link = fields.Char('Meeting Link (Zoom/Teams/Meet)')
    meeting_id = fields.Char('Meeting ID')
    meeting_password = fields.Char('Meeting Password')
    location = fields.Char('Physical Location')

    # Interviewers
    interviewer_ids = fields.Many2many('hr.employee', 'tech_interview_interviewer_rel',
        'interview_id', 'interviewer_id', string='Interviewers', required=True)
    primary_interviewer_id = fields.Many2one('hr.employee', 'Primary Interviewer',
        domain="[('id', 'in', interviewer_ids)]")
    interviewer_role = fields.Selection([
        ('hr', 'HR'),
        ('hiring_manager', 'Hiring Manager'),
        ('tech_lead', 'Technical Lead'),
        ('senior_dev', 'Senior Developer'),
        ('devops_engineer', 'DevOps Engineer'),
        ('architect', 'Architect'),
        ('peer', 'Peer Developer'),
    ], string='Interviewer Role')

    # Stage Context
    stage_id = fields.Many2one('hr.recruitment.stage', 'Recruitment Stage',
        related='applicant_id.stage_id', store=True)

    # State Management
    state = fields.Selection([
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
        ('no_show', 'No Show'),
    ], string='Status', default='draft', tracking=True, copy=False)

    # Feedback
    feedback_ids = fields.One2many('tech.interview.feedback', 'interview_id', 'Feedback')
    feedback_count = fields.Integer('Feedback Count', compute='_compute_feedback_count')
    consolidated_feedback = fields.Html('Consolidated Feedback')
    overall_recommendation = fields.Selection([
        ('strong_hire', 'Strong Hire'),
        ('hire', 'Hire'),
        ('lean_hire', 'Lean Hire'),
        ('neutral', 'Neutral'),
        ('lean_no', 'Lean No Hire'),
        ('no_hire', 'No Hire'),
        ('strong_no', 'Strong No Hire'),
    ], string='Overall Recommendation', compute='_compute_overall_recommendation', store=True)

    # Scoring
    technical_score = fields.Float('Technical Score (0-100)')
    communication_score = fields.Float('Communication Score (0-100)')
    problem_solving_score = fields.Float('Problem Solving Score (0-100)')
    culture_fit_score = fields.Float('Culture Fit Score (0-100)')
    overall_score = fields.Float('Overall Score (0-100)', compute='_compute_overall_score', store=True)

    # Notes
    preparation_notes = fields.Html('Preparation Notes')
    interview_notes = fields.Html('Interview Notes')
    follow_up_actions = fields.Text('Follow-up Actions')

    # Reminders
    reminder_sent = fields.Boolean('Reminder Sent', default=False)
    reminder_24h_sent = fields.Boolean('24h Reminder Sent', default=False)
    reminder_1h_sent = fields.Boolean('1h Reminder Sent', default=False)

    # Recording
    recording_url = fields.Char('Recording URL')
    recording_consent = fields.Boolean('Recording Consent', default=False)

    @api.depends('applicant_id', 'interview_type', 'scheduled_date')
    def _compute_display_name(self):
        for interview in self:
            applicant_name = interview.applicant_id.partner_name if interview.applicant_id else 'Unknown'
            date_str = interview.scheduled_date.strftime('%Y-%m-%d %H:%M') if interview.scheduled_date else 'TBD'
            interview.display_name = f'{applicant_name} - {dict(interview._fields["interview_type"].selection).get(interview.interview_type, interview.interview_type)} - {date_str}'

    @api.depends('feedback_ids')
    def _compute_feedback_count(self):
        for interview in self:
            interview.feedback_count = len(interview.feedback_ids)

    @api.depends('feedback_ids.recommendation')
    def _compute_overall_recommendation(self):
        for interview in self:
            if not interview.feedback_ids:
                interview.overall_recommendation = False
                continue

            recommendations = interview.feedback_ids.mapped('recommendation')
            score_map = {
                'strong_hire': 3, 'hire': 2, 'lean_hire': 1,
                'neutral': 0, 'lean_no': -1, 'no_hire': -2, 'strong_no': -3
            }
            avg_score = sum(score_map.get(r, 0) for r in recommendations) / len(recommendations)

            if avg_score >= 2.5:
                interview.overall_recommendation = 'strong_hire'
            elif avg_score >= 1.5:
                interview.overall_recommendation = 'hire'
            elif avg_score >= 0.5:
                interview.overall_recommendation = 'lean_hire'
            elif avg_score >= -0.5:
                interview.overall_recommendation = 'neutral'
            elif avg_score >= -1.5:
                interview.overall_recommendation = 'lean_no'
            elif avg_score >= -2.5:
                interview.overall_recommendation = 'no_hire'
            else:
                interview.overall_recommendation = 'strong_no'

    @api.depends('technical_score', 'communication_score', 'problem_solving_score', 'culture_fit_score')
    def _compute_overall_score(self):
        for interview in self:
            weights = {
                'technical': 0.4,
                'communication': 0.2,
                'problem_solving': 0.25,
                'culture': 0.15
            }
            interview.overall_score = (
                interview.technical_score * weights['technical'] +
                interview.communication_score * weights['communication'] +
                interview.problem_solving_score * weights['problem_solving'] +
                interview.culture_fit_score * weights['culture']
            )

    def action_schedule(self):
        self.write({'state': 'scheduled'})
        self._send_schedule_notifications()

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'done'})
        self._send_completion_notifications()

    def action_cancel(self):
        return {
            'name': _('Cancel Interview'),
            'type': 'ir.actions.act_window',
            'res_model': 'tech.interview.cancel.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_interview_id': self.id},
        }

    def action_reschedule(self):
        return {
            'name': _('Reschedule Interview'),
            'type': 'ir.actions.act_window',
            'res_model': 'tech.interview.reschedule.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_interview_id': self.id},
        }

    def action_no_show(self):
        self.write({'state': 'no_show'})
        self.applicant_id.message_post(
            body=_('Interview marked as No Show: %s') % self.name,
            subtype_xmlid='mail.mt_note'
        )

    def _send_schedule_notifications(self):
        """Send calendar invites and notifications"""
        for interview in self:
            # Create calendar event
            attendees = [(4, emp.user_id.partner_id.id) for emp in interview.interviewer_ids if emp.user_id]
            if interview.applicant_id.partner_id:
                attendees.append((4, interview.applicant_id.partner_id.id))

            event = self.env['calendar.event'].create({
                'name': interview.name,
                'start': interview.scheduled_date,
                'stop': interview.scheduled_date + timedelta(minutes=interview.duration),
                'partner_ids': attendees,
                'description': interview.preparation_notes or '',
                'location': interview.location or interview.meeting_link or '',
                'video_call_provider': 'custom' if interview.meeting_link else False,
                'video_call_link': interview.meeting_link or False,
            })

            # Send notifications to interviewers
            for interviewer in interview.interviewer_ids:
                if interviewer.user_id:
                    interview.message_post(
                        body=_('Interview scheduled: %s on %s') % (
                            interview.name,
                            interview.scheduled_date.strftime('%Y-%m-%d %H:%M')
                        ),
                        partner_ids=[interviewer.user_id.partner_id.id],
                        subtype_xmlid='mail.mt_comment',
                    )

    def _send_completion_notifications(self):
        """Notify hiring team of completion"""
        for interview in self:
            hiring_manager = interview.job_id.manager_id
            if hiring_manager and hiring_manager.user_id:
                interview.message_post(
                    body=_('Interview completed: %s. Feedback available.') % interview.name,
                    partner_ids=[hiring_manager.user_id.partner_id.id],
                    subtype_xmlid='mail.mt_comment',
                )

    def send_reminders(self):
        """Cron job to send interview reminders"""
        now = fields.Datetime.now()
        upcoming = self.search([
            ('state', '=', 'scheduled'),
            ('scheduled_date', '>', now),
        ])

        for interview in upcoming:
            delta = interview.scheduled_date - now
            hours = delta.total_seconds() / 3600

            if 23 <= hours <= 25 and not interview.reminder_24h_sent:
                interview._send_reminder('24h')
                interview.reminder_24h_sent = True
            elif 0.5 <= hours <= 1.5 and not interview.reminder_1h_sent:
                interview._send_reminder('1h')
                interview.reminder_1h_sent = True

    def _send_reminder(self, period):
        for interview in self:
            for interviewer in interview.interviewer_ids:
                if interviewer.user_id:
                    interview.message_post(
                        body=_('Reminder: Interview "%s" in %s (%s)') % (
                            interview.name, period,
                            interview.scheduled_date.strftime('%Y-%m-%d %H:%M')
                        ),
                        partner_ids=[interviewer.user_id.partner_id.id],
                        subtype_xmlid='mail.mt_comment',
                    )


class TechInterviewFeedback(models.Model):
    """Interview Feedback from Interviewers"""
    _name = 'tech.interview.feedback'
    _description = 'Interview Feedback'
    _order = 'create_date desc'

    interview_id = fields.Many2one('tech.interview', 'Interview', required=True, ondelete='cascade')
    applicant_id = fields.Many2one('tech.applicant', 'Applicant', related='interview_id.applicant_id', store=True)
    interviewer_id = fields.Many2one('hr.employee', 'Interviewer', required=True)
    interviewer_role = fields.Selection(related='interview_id.interviewer_role', store=True)

    # Scores
    technical_score = fields.Float('Technical Score (0-100)', required=True)
    communication_score = fields.Float('Communication Score (0-100)', required=True)
    problem_solving_score = fields.Float('Problem Solving Score (0-100)', required=True)
    culture_fit_score = fields.Float('Culture Fit Score (0-100)', required=True)
    overall_score = fields.Float('Overall Score (0-100)', compute='_compute_overall_score', store=True)

    # Recommendation
    recommendation = fields.Selection([
        ('strong_hire', 'Strong Hire'),
        ('hire', 'Hire'),
        ('lean_hire', 'Lean Hire'),
        ('neutral', 'Neutral'),
        ('lean_no', 'Lean No Hire'),
        ('no_hire', 'No Hire'),
        ('strong_no', 'Strong No Hire'),
    ], string='Recommendation', required=True)

    # Detailed Feedback
    strengths = fields.Text('Strengths', required=True)
    weaknesses = fields.Text('Areas for Improvement', required=True)
    detailed_feedback = fields.Html('Detailed Feedback')
    questions_asked = fields.Text('Questions Asked')
    candidate_questions = fields.Text('Candidate Questions')

    # Specific Technical Areas
    coding_ability = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('below_average', 'Below Average'),
        ('poor', 'Poor'),
    ], string='Coding Ability')
    system_design = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('below_average', 'Below Average'),
        ('poor', 'Poor'),
    ], string='System Design')
    devops_knowledge = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('below_average', 'Below Average'),
        ('poor', 'Poor'),
    ], string='DevOps Knowledge')
    debugging_skills = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('below_average', 'Below Average'),
        ('poor', 'Poor'),
    ], string='Debugging Skills')
    communication = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('below_average', 'Below Average'),
        ('poor', 'Poor'),
    ], string='Communication')

    # Decision
    would_work_with = fields.Boolean('Would Work With This Candidate')
    concerns = fields.Text('Concerns/Red Flags')
    hiring_manager_notes = fields.Text('Notes for Hiring Manager')

    # Metadata
    submitted_date = fields.Datetime('Submitted Date', default=fields.Datetime.now)
    is_submitted = fields.Boolean('Submitted', default=True)

    @api.depends('technical_score', 'communication_score', 'problem_solving_score', 'culture_fit_score')
    def _compute_overall_score(self):
        for fb in self:
            fb.overall_score = (
                fb.technical_score * 0.4 +
                fb.communication_score * 0.2 +
                fb.problem_solving_score * 0.25 +
                fb.culture_fit_score * 0.15
            )

    @api.constrains('technical_score', 'communication_score', 'problem_solving_score', 'culture_fit_score')
    def _check_scores(self):
        for fb in self:
            for score_field in ['technical_score', 'communication_score', 'problem_solving_score', 'culture_fit_score']:
                score = getattr(fb, score_field)
                if score < 0 or score > 100:
                    raise ValidationError(_('Scores must be between 0 and 100'))


class TechInterviewTemplate(models.Model):
    """Interview Templates for Consistent Evaluation"""
    _name = 'tech.interview.template'
    _description = 'Interview Template'
    _order = 'sequence, name'

    name = fields.Char('Template Name', required=True)
    description = fields.Text('Description')
    sequence = fields.Integer('Sequence', default=10)
    interview_type = fields.Selection(related='stage_id.stage_type', store=True)
    stage_id = fields.Many2one('tech.stage', 'Stage')

    # Structure
    sections = fields.One2many('tech.interview.template.section', 'template_id', 'Sections')
    duration = fields.Integer('Default Duration (Minutes)', default=60)

    # Scoring Guidelines
    scoring_guide = fields.Html('Scoring Guidelines')
    required_skills = fields.Many2many('tech.skill', string='Required Skills to Assess')

    # Questions
    question_ids = fields.One2many('tech.interview.question', 'template_id', 'Questions')

    # Interviewer Requirements
    min_interviewers = fields.Integer('Minimum Interviewers', default=1)
    required_roles = fields.Many2many('hr.job', string='Required Interviewer Roles')


class TechInterviewTemplateSection(models.Model):
    """Sections within Interview Template"""
    _name = 'tech.interview.template.section'
    _description = 'Interview Template Section'
    _order = 'sequence'

    template_id = fields.Many2one('tech.interview.template', 'Template', required=True, ondelete='cascade')
    name = fields.Char('Section Name', required=True)
    description = fields.Text('Description')
    sequence = fields.Integer('Sequence', default=10)
    duration = fields.Integer('Duration (Minutes)', default=15)
    weight = fields.Float('Weight', default=1.0, help='Weight in overall score calculation')
    question_ids = fields.One2many('tech.interview.question', 'section_id', 'Questions')


class TechInterviewQuestion(models.Model):
    """Interview Questions Bank"""
    _name = 'tech.interview.question'
    _description = 'Interview Question'
    _order = 'sequence, id'

    name = fields.Char('Question', required=True, translate=True)
    template_id = fields.Many2one('tech.interview.template', 'Template')
    section_id = fields.Many2one('tech.interview.template.section', 'Section')
    category_id = fields.Many2one('tech.question.category', 'Category')
    sequence = fields.Integer('Sequence', default=10)

    # Question Details
    question_type = fields.Selection([
        ('behavioral', 'Behavioral'),
        ('technical', 'Technical'),
        ('coding', 'Coding'),
        ('system_design', 'System Design'),
        ('devops', 'DevOps/Infrastructure'),
        ('situational', 'Situational'),
        ('culture', 'Culture Fit'),
    ], string='Question Type', required=True, default='technical')

    difficulty = fields.Selection([
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ], string='Difficulty', default='medium')

    expected_answer = fields.Text('Expected Answer / Key Points')
    evaluation_criteria = fields.Text('Evaluation Criteria')
    follow_up_questions = fields.Text('Follow-up Questions')

    # Skills Assessed
    skill_ids = fields.Many2many('tech.skill', string='Skills Assessed')

    # Metadata
    estimated_time = fields.Integer('Estimated Time (Minutes)', default=10)
    is_active = fields.Boolean('Active', default=True)
    tags = fields.Char('Tags')


class TechQuestionCategory(models.Model):
    """Categories for Interview Questions"""
    _name = 'tech.question.category'
    _description = 'Interview Question Category'
    _order = 'sequence, name'

    name = fields.Char('Category Name', required=True)
    code = fields.Char('Code')
    description = fields.Text('Description')
    sequence = fields.Integer('Sequence', default=10)
    color = fields.Integer('Color Index')


class TechFeedbackTemplate(models.Model):
    """Feedback Templates for Structured Feedback"""
    _name = 'tech.feedback.template'
    _description = 'Feedback Template'
    _order = 'name'

    name = fields.Char('Template Name', required=True)
    description = fields.Text('Description')
    stage_id = fields.Many2one('tech.stage', 'Stage')

    # Sections
    section_ids = fields.One2many('tech.feedback.template.section', 'template_id', 'Sections')


class TechFeedbackTemplateSection(models.Model):
    """Sections in Feedback Template"""
    _name = 'tech.feedback.template.section'
    _description = 'Feedback Template Section'
    _order = 'sequence'

    template_id = fields.Many2one('tech.feedback.template', 'Template', required=True, ondelete='cascade')
    name = fields.Char('Section Name', required=True)
    description = fields.Text('Description')
    sequence = fields.Integer('Sequence', default=10)
    is_required = fields.Boolean('Required', default=True)
    field_type = fields.Selection([
        ('text', 'Text'),
        ('textarea', 'Long Text'),
        ('selection', 'Selection'),
        ('rating', 'Rating (1-5)'),
        ('score', 'Score (0-100)'),
        ('boolean', 'Yes/No'),
    ], string='Field Type', default='textarea')
    selection_options = fields.Char('Selection Options (comma-separated)')


class TechAssessmentTemplate(models.Model):
    """Assessment Templates for Technical Evaluations"""
    _name = 'tech.assessment.template'
    _description = 'Technical Assessment Template'
    _order = 'sequence, name'

    name = fields.Char('Assessment Name', required=True)
    description = fields.Text('Description')
    sequence = fields.Integer('Sequence', default=10)

    # Assessment Type
    assessment_type = fields.Selection([
        ('coding', 'Coding Challenge'),
        ('system_design', 'System Design'),
        ('devops', 'DevOps Practical'),
        ('quiz', 'Technical Quiz'),
        ('take_home', 'Take-home Assignment'),
        ('pair_programming', 'Pair Programming'),
    ], string='Assessment Type', required=True)

    # Configuration
    duration_minutes = fields.Integer('Duration (Minutes)', default=120)
    passing_score = fields.Float('Passing Score', default=70)
    max_score = fields.Float('Max Score', default=100)
    allowed_languages = fields.Char('Allowed Languages (comma-separated)',
        default='Python,JavaScript,Java,Go,TypeScript')
    allowed_tools = fields.Char('Allowed Tools')

    # Questions/Tasks
    task_ids = fields.One2many('tech.assessment.task', 'template_id', 'Tasks')

    # Evaluation
    evaluation_criteria = fields.Html('Evaluation Criteria')
    auto_grade = fields.Boolean('Auto-grade (for coding)', default=False)
    test_cases = fields.Text('Test Cases (for auto-grade)')

    # Access
    is_public = fields.Boolean('Public Template')
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company)


class TechAssessmentTask(models.Model):
    """Individual Tasks in Assessment"""
    _name = 'tech.assessment.task'
    _description = 'Assessment Task'
    _order = 'sequence'

    template_id = fields.Many2one('tech.assessment.template', 'Template', required=True, ondelete='cascade')
    name = fields.Char('Task Name', required=True)
    description = fields.Html('Task Description', required=True)
    sequence = fields.Integer('Sequence', default=10)
    points = fields.Float('Points', default=10)
    difficulty = fields.Selection([
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ], string='Difficulty', default='medium')

    # For coding tasks
    starter_code = fields.Text('Starter Code')
    solution_code = fields.Text('Reference Solution')
    test_cases = fields.Text('Test Cases')

    # Skills tested
    skill_ids = fields.Many2many('tech.skill', string='Skills Tested')


from datetime import timedelta