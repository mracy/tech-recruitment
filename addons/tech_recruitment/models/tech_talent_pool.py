# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class TechTalentPool(models.Model):
    """Talent Pool for Building Candidate Database"""
    _name = 'tech.talent.pool'
    _description = 'Tech Talent Pool'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char('Pool Name', required=True, tracking=True)
    code = fields.Char('Pool Code', copy=False, readonly=True)
    description = fields.Html('Description', sanitize_attributes=False)

    # Pool Classification
    pool_type = fields.Selection([
        ('general', 'General Talent Pool'),
        ('role_specific', 'Role-Specific Pool'),
        ('skill_specific', 'Skill-Specific Pool'),
        ('alumni', 'Alumni/Previous Applicants'),
        ('referral', 'Referral Pool'),
        ('university', 'University Pipeline'),
        ('diversity', 'Diversity Pool'),
        ('senior', 'Senior Leadership'),
    ], string='Pool Type', required=True, default='general')

    # Target Criteria
    target_job_ids = fields.Many2many('tech.job', 'talent_pool_job_rel',
        'pool_id', 'job_id', string='Target Positions')
    target_skill_ids = fields.Many2many('tech.skill', 'talent_pool_skill_rel',
        'pool_id', 'skill_id', string='Target Skills')
    target_experience_level = fields.Selection([
        ('entry', 'Entry Level'),
        ('mid', 'Mid Level'),
        ('senior', 'Senior Level'),
        ('lead', 'Lead/Principal'),
        ('all', 'All Levels'),
    ], string='Target Experience', default='all')
    target_locations = fields.Many2many('res.country', string='Target Locations')

    # Members
    member_ids = fields.Many2many('tech.applicant', 'talent_pool_member_rel',
        'pool_id', 'applicant_id', string='Pool Members')
    member_count = fields.Integer('Member Count', compute='_compute_member_count', store=True)
    active_member_count = fields.Integer('Active Members', compute='_compute_member_count')

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived'),
    ], string='Status', default='draft', tracking=True)

    # Ownership
    owner_id = fields.Many2one('hr.employee', 'Pool Owner', required=True,
        default=lambda self: self.env.user.employee_id)
    recruiter_ids = fields.Many2many('hr.employee', 'talent_pool_recruiter_rel',
        'pool_id', 'recruiter_id', string='Recruiters')

    # Engagement
    last_engagement_date = fields.Date('Last Engagement')
    engagement_frequency = fields.Selection([
        ('weekly', 'Weekly'),
        ('biweekly', 'Bi-weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ], string='Engagement Frequency', default='monthly')

    # Communication
    email_template_id = fields.Many2one('mail.template', 'Engagement Email Template')
    auto_add_rejected = fields.Boolean('Auto-add Rejected Candidates', default=True)
    auto_add_referred = fields.Boolean('Auto-add Referrals', default=True)

    # Statistics
    hire_count = fields.Integer('Hires from Pool', compute='_compute_hire_count')
    conversion_rate = fields.Float('Conversion Rate (%)', compute='_compute_hire_count')

    @api.depends('member_ids', 'member_ids.application_status')
    def _compute_member_count(self):
        for pool in self:
            pool.member_count = len(pool.member_ids)
            pool.active_member_count = len(
                pool.member_ids.filtered(lambda m: m.application_status == 'ongoing')
            )

    def _compute_hire_count(self):
        for pool in self:
            hired = pool.member_ids.filtered(lambda m: m.application_status == 'hired')
            pool.hire_count = len(hired)
            pool.conversion_rate = (len(hired) / pool.member_count * 100) if pool.member_count > 0 else 0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', _('New')) == _('New'):
                vals['code'] = self.env['ir.sequence'].next_by_code('tech.talent.pool') or _('New')
        return super().create(vals_list)

    def action_activate(self):
        self.write({'state': 'active'})

    def action_archive(self):
        self.write({'state': 'archived'})

    def add_members(self, applicant_ids):
        """Add applicants to talent pool"""
        for pool in self:
            existing = set(pool.member_ids.ids)
            new_members = set(applicant_ids) - existing
            if new_members:
                pool.member_ids = [(4, mid) for mid in new_members]
                # Notify recruiters
                for recruiter in pool.recruiter_ids:
                    if recruiter.user_id:
                        pool.message_post(
                            body=_('Added %d new members to talent pool %s') % (len(new_members), pool.name),
                            partner_ids=[recruiter.user_id.partner_id.id],
                            subtype_xmlid='mail.mt_comment',
                        )

    def remove_member(self, applicant_id):
        """Remove applicant from talent pool"""
        self.member_ids = [(3, applicant_id)]

    def send_engagement_email(self):
        """Send engagement email to pool members"""
        if not self.email_template_id:
            return

        for member in self.member_ids.filtered(lambda m: m.application_status == 'ongoing'):
            if member.email_from:
                self.email_template_id.send_mail(member.id, force_send=True)
                member.message_post(
                    body=_('Engagement email sent from talent pool: %s') % self.name,
                    subtype_xmlid='mail.mt_note',
                )

        self.last_engagement_date = fields.Date.today()

    def get_pool_analytics(self):
        """Get analytics for talent pool"""
        self.ensure_one()
        members = self.member_ids

        analytics = {
            'total_members': len(members),
            'active_members': len(members.filtered(lambda m: m.application_status == 'ongoing')),
            'hired': len(members.filtered(lambda m: m.application_status == 'hired')),
            'rejected': len(members.filtered(lambda m: m.application_status == 'refused')),
            'by_skill': {},
            'by_experience': {},
            'by_location': {},
            'by_source': {},
            'avg_fit_score': 0,
        }

        if members:
            # Skills distribution
            for member in members:
                for skill in member.tech_skill_ids:
                    analytics['by_skill'][skill.name] = analytics['by_skill'].get(skill.name, 0) + 1

            # Experience distribution
            for member in members:
                exp = member.total_experience
                if exp < 2:
                    bucket = '0-2 years'
                elif exp < 5:
                    bucket = '2-5 years'
                elif exp < 8:
                    bucket = '5-8 years'
                else:
                    bucket = '8+ years'
                analytics['by_experience'][bucket] = analytics['by_experience'].get(bucket, 0) + 1

            # Location distribution
            for member in members:
                loc = member.current_location or 'Unknown'
                analytics['by_location'][loc] = analytics['by_location'].get(loc, 0) + 1

            # Source distribution
            for member in members:
                src = member.source_id.name if member.source_id else 'Direct'
                analytics['by_source'][src] = analytics['by_source'].get(src, 0) + 1

            # Average fit score for target jobs
            if self.target_job_ids:
                fit_scores = []
                for member in members:
                    for job in self.target_job_ids:
                        score = member.calculate_fit_score(job.id)
                        fit_scores.append(score)
                if fit_scores:
                    analytics['avg_fit_score'] = sum(fit_scores) / len(fit_scores)

        return analytics


class TechTalentPoolAddApplicants(models.TransientModel):
    """Wizard to Add Applicants to Talent Pool"""
    _name = 'tech.talent.pool.add.applicants'
    _description = 'Add Applicants to Talent Pool'

    talent_pool_ids = fields.Many2many('tech.talent.pool', 'wizard_pool_rel',
        'wizard_id', 'pool_id', string='Talent Pools', required=True)
    applicant_ids = fields.Many2many('tech.applicant', 'wizard_applicant_rel',
        'wizard_id', 'applicant_id', string='Applicants', required=True)
    add_reason = fields.Text('Reason for Adding')
    notify_recruiters = fields.Boolean('Notify Recruiters', default=True)

    def action_add(self):
        for wizard in self:
            for pool in wizard.talent_pool_ids:
                pool.add_members(wizard.applicant_ids.ids)

                # Log reason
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


class TechTalentPoolEngagement(models.Model):
    """Track Engagement Activities with Talent Pool Members"""
    _name = 'tech.talent.pool.engagement'
    _description = 'Talent Pool Engagement'
    _order = 'date desc'

    talent_pool_id = fields.Many2one('tech.talent.pool', 'Talent Pool', required=True, ondelete='cascade')
    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True, ondelete='cascade')

    engagement_type = fields.Selection([
        ('email', 'Email'),
        ('call', 'Phone Call'),
        ('meeting', 'Meeting'),
        ('event', 'Event Invitation'),
        ('newsletter', 'Newsletter'),
        ('job_alert', 'Job Alert'),
        ('linkedin', 'LinkedIn Message'),
        ('other', 'Other'),
    ], string='Engagement Type', required=True)

    date = fields.Date('Date', required=True, default=fields.Date.today)
    subject = fields.Char('Subject')
    description = fields.Text('Description')
    outcome = fields.Selection([
        ('positive', 'Positive Response'),
        ('neutral', 'Neutral'),
        ('negative', 'Negative/Unsubscribe'),
        ('no_response', 'No Response'),
    ], string='Outcome')
    next_action = fields.Text('Next Action')
    next_action_date = fields.Date('Next Action Date')

    initiated_by_id = fields.Many2one('hr.employee', 'Initiated By',
        default=lambda self: self.env.user.employee_id)

    @api.model
    def create(self, vals):
        engagement = super().create(vals)
        # Update pool last engagement date
        if engagement.talent_pool_id:
            engagement.talent_pool_id.last_engagement_date = engagement.date
        return engagement