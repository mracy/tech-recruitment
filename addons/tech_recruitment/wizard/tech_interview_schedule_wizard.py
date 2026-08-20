# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from datetime import timedelta


class TechInterviewScheduleWizard(models.TransientModel):
    """Wizard to Schedule Interviews"""
    _name = 'tech.interview.schedule.wizard'
    _description = 'Schedule Interview Wizard'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True)
    job_id = fields.Many2one('tech.job', 'Job Position', required=True)
    stage_id = fields.Many2one('hr.recruitment.stage', 'Current Stage', required=True)

    scheduled_date = fields.Datetime('Scheduled Date', required=True, default=lambda self: fields.Datetime.now() + timedelta(days=1))
    duration = fields.Integer('Duration (Minutes)', default=60)
    interview_type_selection = fields.Selection([
        ('phone', 'Phone Screen'),
        ('video', 'Video Call'),
        ('onsite', 'On-site'),
        ('technical', 'Technical Interview'),
        ('system_design', 'System Design'),
        ('coding', 'Coding Challenge'),
        ('devops_practical', 'DevOps Practical'),
        ('culture_fit', 'Culture Fit'),
        ('final', 'Final Interview'),
    ], string='Interview Type', required=True)

    interviewer_ids = fields.Many2many('hr.employee', 'wizard_interviewer_rel',
        'wizard_id', 'interviewer_id', string='Interviewers', required=True)
    primary_interviewer_id = fields.Many2one('hr.employee', 'Primary Interviewer')

    meeting_link = fields.Char('Meeting Link')
    meeting_id = fields.Char('Meeting ID')
    meeting_password = fields.Char('Meeting Password')
    location = fields.Char('Physical Location')
    timezone = fields.Char('Timezone', default='Asia/Kathmandu')

    preparation_notes = fields.Html('Preparation Notes')
    send_calendar_invite = fields.Boolean('Send Calendar Invite', default=True)

    @api.onchange('job_id')
    def _onchange_job_id(self):
        if self.job_id:
            # Suggest interviewers based on job
            interviewers = self.job_id.interviewer_ids | self.job_id.manager_id
            if interviewers:
                self.interviewer_ids = [(6, 0, interviewers.ids)]
                if self.job_id.manager_id:
                    self.primary_interviewer_id = self.job_id.manager_id.id

    def action_schedule(self):
        self.ensure_one()
        interview = self.env['tech.interview'].create({
            'applicant_id': self.applicant_id.id,
            'job_id': self.job_id.id,
            'name': '%s - %s' % (self.applicant_id.partner_name, dict(self._fields['interview_type_selection'].selection).get(self.interview_type_selection)),
            'interview_type': self.interview_type_selection,
            'scheduled_date': self.scheduled_date,
            'duration': self.duration,
            'timezone': self.timezone,
            'meeting_link': self.meeting_link,
            'meeting_id': self.meeting_id,
            'meeting_password': self.meeting_password,
            'location': self.location,
            'interviewer_ids': [(6, 0, self.interviewer_ids.ids)],
            'primary_interviewer_id': self.primary_interviewer_id.id,
            'interviewer_role': self.stage_id.interviewer_role,
            'preparation_notes': self.preparation_notes,
            'state': 'scheduled',
        })

        if self.send_calendar_invite:
            interview.action_schedule()

        # Move applicant to interview stage if in assessment stage
        if self.applicant_id.stage_id.stage_type == 'assessment':
            next_stage = self.env['tech.stage'].search([
                ('sequence', '>', self.stage_id.sequence),
                ('stage_type', '=', 'interview'),
                ('tech_job_ids', 'in', self.job_id.id)
            ], order='sequence', limit=1)
            if next_stage:
                self.applicant_id.stage_id = next_stage.id

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'tech.interview',
            'res_id': interview.id,
            'view_mode': 'form',
            'target': 'current',
        }


class TechInterviewCancelWizard(models.TransientModel):
    """Wizard to Cancel Interviews"""
    _name = 'tech.interview.cancel.wizard'
    _description = 'Cancel Interview Wizard'

    interview_id = fields.Many2one('tech.interview', 'Interview', required=True)
    reason = fields.Html('Reason', required=True)
    notify_applicant = fields.Boolean('Notify Applicant', default=True)
    notify_interviewers = fields.Boolean('Notify Interviewers', default=True)

    def action_cancel(self):
        self.ensure_one()
        interview = self.interview_id
        interview.write({
            'state': 'cancelled',
            'interview_notes': (interview.interview_notes or '') + '<p><strong>Cancelled:</strong> %s</p>' % self.reason
        })

        if self.notify_applicant and interview.applicant_id.partner_id:
            interview.message_post(
                body=_('Interview cancelled: %s') % self.reason,
                partner_ids=[interview.applicant_id.partner_id.id],
                subtype_xmlid='mail.mt_comment',
            )

        if self.notify_interviewers:
            for interviewer in interview.interviewer_ids:
                if interviewer.user_id:
                    interview.message_post(
                        body=_('Interview cancelled: %s') % self.reason,
                        partner_ids=[interviewer.user_id.partner_id.id],
                        subtype_xmlid='mail.mt_comment',
                    )

        return {'type': 'ir.actions.act_window_close'}


class TechInterviewRescheduleWizard(models.TransientModel):
    """Wizard to Reschedule Interviews"""
    _name = 'tech.interview.reschedule.wizard'
    _description = 'Reschedule Interview Wizard'

    interview_id = fields.Many2one('tech.interview', 'Interview', required=True)
    new_scheduled_date = fields.Datetime('New Date', required=True)
    reason = fields.Html('Reason', required=True)
    notify_applicant = fields.Boolean('Notify Applicant', default=True)
    notify_interviewers = fields.Boolean('Notify Interviewers', default=True)

    def action_reschedule(self):
        self.ensure_one()
        interview = self.interview_id
        old_date = interview.scheduled_date
        
        interview.write({
            'state': 'rescheduled',
            'scheduled_date': self.new_scheduled_date,
            'interview_notes': (interview.interview_notes or '') + 
                '<p><strong>Rescheduled from %s to %s:</strong> %s</p>' % (
                    old_date.strftime('%Y-%m-%d %H:%M'),
                    self.new_scheduled_date.strftime('%Y-%m-%d %H:%M'),
                    self.reason
                )
        })

        # Update calendar event
        if interview.meeting_link:
            events = self.env['calendar.event'].search([
                ('name', '=', interview.name),
                ('start', '=', old_date),
            ])
            events.write({
                'start': self.new_scheduled_date,
                'stop': self.new_scheduled_date + timedelta(minutes=interview.duration),
            })

        if self.notify_applicant and interview.applicant_id.partner_id:
            interview.message_post(
                body=_('Interview rescheduled to %s: %s') % (
                    self.new_scheduled_date.strftime('%Y-%m-%d %H:%M'),
                    self.reason
                ),
                partner_ids=[interview.applicant_id.partner_id.id],
                subtype_xmlid='mail.mt_comment',
            )

        if self.notify_interviewers:
            for interviewer in interview.interviewer_ids:
                if interviewer.user_id:
                    interview.message_post(
                        body=_('Interview rescheduled to %s: %s') % (
                            self.new_scheduled_date.strftime('%Y-%m-%d %H:%M'),
                            self.reason
                        ),
                        partner_ids=[interviewer.user_id.partner_id.id],
                        subtype_xmlid='mail.mt_comment',
                    )

        return {'type': 'ir.actions.act_window_close'}


class TechOfferWizard(models.TransientModel):
    """Wizard to Send Job Offers"""
    _name = 'tech.offer.wizard'
    _description = 'Send Job Offer Wizard'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True)
    job_id = fields.Many2one('tech.job', 'Job Position', required=True)

    salary_offered = fields.Monetary('Offered Salary', required=True, currency_field='salary_currency', groups="hr_recruitment.group_hr_recruitment_user")
    salary_currency = fields.Many2one('res.currency', 'Currency', required=True,
        default=lambda self: self.env.company.currency_id)
    salary_period = fields.Selection([
        ('monthly', 'Monthly'),
        ('annual', 'Annual'),
    ], string='Salary Period', default='annual')
    start_date = fields.Date('Start Date', required=True)
    offer_valid_until = fields.Date('Offer Valid Until', required=True,
        default=lambda self: fields.Date.today() + timedelta(days=14))
    benefits_included = fields.Html('Benefits Included')

    email_template_id = fields.Many2one('mail.template', 'Email Template')
    send_email = fields.Boolean('Send Email', default=True)
    additional_message = fields.Html('Additional Message')

    @api.onchange('job_id')
    def _onchange_job_id(self):
        if self.job_id:
            self.salary_offered = self.job_id.salary_max or self.job_id.salary_min
            self.salary_currency = self.job_id.salary_currency
            self.salary_period = self.job_id.salary_period

    def action_send_offer(self):
        self.ensure_one()
        
        # Create offer record (could be extended to a separate model)
        offer_data = {
            'applicant_id': self.applicant_id.id,
            'job_id': self.job_id.id,
            'salary_offered': self.salary_offered,
            'salary_currency': self.salary_currency.id,
            'salary_period': self.salary_period,
            'start_date': self.start_date,
            'valid_until': self.offer_valid_until,
            'benefits': self.benefits_included,
            'message': self.additional_message,
        }

        # Move applicant to offer stage
        offer_stage = self.env['tech.stage'].search([
            ('stage_type', '=', 'offer'),
            ('tech_job_ids', 'in', self.job_id.id)
        ], order='sequence', limit=1)
        if offer_stage:
            self.applicant_id.stage_id = offer_stage.id

        # Send email
        if self.send_email:
            template = self.email_template_id or self.env.ref('tech_recruitment.email_template_job_offer', raise_if_not_found=False)
            if template:
                template.send_mail(self.applicant_id.id, force_send=True, email_values={
                    'email_to': self.applicant_id.email_from,
                })

        # Log activity
        self.applicant_id.message_post(
            body=_('Job offer sent with salary %s %s/%s') % (
                self.salary_currency.symbol, self.salary_offered, self.salary_period
            ),
            subtype_xmlid='mail.mt_note',
        )

        return {
            'type': 'ir.actions.act_window_close'
        }


class TechApplicantEvaluationWizard(models.TransientModel):
    """Wizard for Applicant Evaluation"""
    _name = 'tech.applicant.evaluation.wizard'
    _description = 'Applicant Evaluation Wizard'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True)
    job_id = fields.Many2one('tech.job', 'Job Position', required=True)

    technical_score = fields.Float('Technical Score (0-100)', required=True, default=0)
    communication_score = fields.Float('Communication Score (0-100)', required=True, default=0)
    problem_solving_score = fields.Float('Problem Solving Score (0-100)', required=True, default=0)
    culture_fit_score = fields.Float('Culture Fit Score (0-100)', required=True, default=0)
    overall_recommendation = fields.Selection([
        ('strong_hire', 'Strong Hire'),
        ('hire', 'Hire'),
        ('lean_hire', 'Lean Hire'),
        ('neutral', 'Neutral'),
        ('lean_no', 'Lean No Hire'),
        ('no_hire', 'No Hire'),
        ('strong_no', 'Strong No Hire'),
    ], string='Overall Recommendation', required=True)

    strengths = fields.Html('Strengths', required=True)
    weaknesses = fields.Html('Areas for Improvement', required=True)
    concerns = fields.Html('Concerns/Red Flags')
    would_work_with = fields.Boolean('Would Work With This Candidate')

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

    @api.constrains('technical_score', 'communication_score', 'problem_solving_score', 'culture_fit_score')
    def _check_scores(self):
        for record in self:
            for field_name in ['technical_score', 'communication_score', 'problem_solving_score', 'culture_fit_score']:
                score = getattr(record, field_name)
                if score < 0 or score > 100:
                    raise ValidationError(_('Scores must be between 0 and 100'))

    def action_submit_evaluation(self):
        self.ensure_one()
        
        # Create interview feedback record
        feedback = self.env['tech.interview.feedback'].create({
            'interview_id': self.env.context.get('active_id') or False,
            'applicant_id': self.applicant_id.id,
            'interviewer_id': self.env.user.employee_id.id,
            'technical_score': self.technical_score,
            'communication_score': self.communication_score,
            'problem_solving_score': self.problem_solving_score,
            'culture_fit_score': self.culture_fit_score,
            'recommendation': self.overall_recommendation,
            'strengths': self.strengths,
            'weaknesses': self.weaknesses,
            'concerns': self.concerns,
            'would_work_with': self.would_work_with,
            'coding_ability': self.coding_ability,
            'system_design': self.system_design,
            'devops_knowledge': self.devops_knowledge,
            'debugging_skills': self.debugging_skills,
            'communication': self.communication,
        })

        # Update applicant scores if this is the latest evaluation
        self.applicant_id.write({
            'technical_score': self.technical_score,
            'soft_skill_score': (self.communication_score + self.culture_fit_score) / 2,
            'culture_fit_score': self.culture_fit_score,
        })

        # Check if we should advance stage based on recommendation
        positive_recommendations = ['strong_hire', 'hire', 'lean_hire']
        if self.overall_recommendation in positive_recommendations:
            current_stage = self.applicant_id.stage_id
            next_stage = self.env['tech.stage'].search([
                ('sequence', '>', current_stage.sequence),
                ('tech_job_ids', 'in', self.job_id.id)
            ], order='sequence', limit=1)
            if next_stage and not next_stage.hired_stage:
                self.applicant_id.stage_id = next_stage.id

        return {'type': 'ir.actions.act_window_close'}


class TechTalentPoolAddApplicants(models.TransientModel):
    """Wizard to Add Applicants to Talent Pool"""
    _name = 'tech.talent.pool.add.applicants'
    _description = 'Add Applicants to Talent Pool'

    talent_pool_ids = fields.Many2many('tech.talent.pool', 'wizard_pool_rel',
        'wizard_id', 'pool_id', string='Talent Pools', required=True)
    applicant_ids = fields.Many2many('tech.applicant', 'wizard_applicant_rel',
        'wizard_id', 'applicant_id', string='Applicants', required=True)
    add_reason = fields.Html('Reason for Adding')
    notify_recruiters = fields.Boolean('Notify Recruiters', default=True)

    def action_add(self):
        for wizard in self:
            for pool in wizard.talent_pool_ids:
                pool.add_members(wizard.applicant_ids.ids)

                for applicant in wizard.applicant_ids:
                    applicant.message_post(
                        body=_('Added to talent pool: %s. Reason: %s') % (
                            pool.name, wizard.add_reason or 'N/A'
                        ),
                        subtype_xmlid='mail.mt_note',
                    )

                if wizard.notify_recruiters:
                    for recruiter in pool.recruiter_ids:
                        if recruiter.user_id:
                            pool.message_post(
                                body=_('%d applicants added to talent pool: %s') % (
                                    len(wizard.applicant_ids), pool.name
                                ),
                                partner_ids=[recruiter.user_id.partner_id.id],
                                subtype_xmlid='mail.mt_comment',
                            )

        return {'type': 'ir.actions.act_window_close'}