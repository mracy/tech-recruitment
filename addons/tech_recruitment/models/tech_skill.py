# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class TechSkill(models.Model):
    """Technical Skills for Recruitment"""
    _name = 'tech.skill'
    _description = 'Technical Skill'
    _order = 'category_id, sequence, name'
    _rec_name = 'name'

    name = fields.Char('Skill Name', required=True, translate=True)
    code = fields.Char('Code', help='Short code for the skill (e.g., PY, K8S, AWS)')
    description = fields.Text('Description')
    category_id = fields.Many2one('tech.skill.category', 'Category', required=True, ondelete='cascade')
    sequence = fields.Integer('Sequence', default=10)

    # Skill Level
    proficiency_levels = fields.Selection([
        ('beginner', 'Beginner (0-1 year)'),
        ('intermediate', 'Intermediate (1-3 years)'),
        ('advanced', 'Advanced (3-5 years)'),
        ('expert', 'Expert (5+ years)'),
    ], string='Default Proficiency Level', default='intermediate')

    # Skill Type
    skill_type = fields.Selection([
        ('programming', 'Programming Language'),
        ('framework', 'Framework/Library'),
        ('database', 'Database'),
        ('cloud', 'Cloud Platform'),
        ('devops', 'DevOps/Infrastructure'),
        ('tool', 'Development Tool'),
        ('methodology', 'Methodology/Process'),
        ('soft', 'Soft Skill'),
        ('other', 'Other'),
    ], string='Skill Type', required=True, default='programming')

    # Market Demand
    demand_level = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ], string='Market Demand', default='medium')

    # Version tracking
    version = fields.Char('Version', help='Specific version if applicable (e.g., 3.11, 1.28)')
    is_current = fields.Boolean('Current Version', default=True)

    # Related
    related_skill_ids = fields.Many2many('tech.skill', 'tech_skill_related_rel',
        'skill_id', 'related_skill_id', string='Related Skills')
    prerequisite_skill_ids = fields.Many2many('tech.skill', 'tech_skill_prereq_rel',
        'skill_id', 'prereq_skill_id', string='Prerequisite Skills')

    # Icon & Color
    icon = fields.Char('Icon', help='FontAwesome icon class (e.g., fa-python, fa-docker)')
    color = fields.Integer('Color Index', default=0)
    hex_color = fields.Char('Hex Color', default='#3498db')

    # Statistics
    job_count = fields.Integer('Jobs Requiring', compute='_compute_job_count')
    applicant_count = fields.Integer('Applicants with Skill', compute='_compute_applicant_count')

    # Assessment
    has_certification = fields.Boolean('Has Certification')
    certification_names = fields.Text('Certification Names')
    assessment_available = fields.Boolean('Assessment Available', default=False)
    assessment_template_id = fields.Many2one('tech.assessment.template', 'Default Assessment')

    @api.depends('category_id')
    def _compute_job_count(self):
        for skill in self:
            skill.job_count = self.env['tech.job'].search_count([
                ('tech_skill_ids', 'in', skill.id)
            ])

    @api.depends('category_id')
    def _compute_applicant_count(self):
        for skill in self:
            skill.applicant_count = self.env['tech.applicant'].search_count([
                ('tech_skill_ids', 'in', skill.id)
            ])

    @api.model
    def get_skill_categories(self):
        """Get all skills grouped by category"""
        categories = self.env['tech.skill.category'].search([], order='sequence')
        result = {}
        for cat in categories:
            skills = self.search([('category_id', '=', cat.id)], order='sequence')
            result[cat.name] = skills
        return result

    @api.model
    def get_popular_skills(self, limit=10, skill_type=None):
        """Get most in-demand skills"""
        domain = [('demand_level', 'in', ['high', 'critical'])]
        if skill_type:
            domain.append(('skill_type', '=', skill_type))
        return self.search(domain, order='demand_level desc, job_count desc', limit=limit)

    @api.model
    def get_skills_for_job(self, job_title):
        """Get recommended skills for a job title"""
        job_skill_map = {
            'senior developer': ['python', 'javascript', 'sql', 'git', 'docker', 'aws', 'kubernetes', 'ci/cd', 'microservices', 'system design'],
            'devops engineer': ['aws', 'kubernetes', 'docker', 'terraform', 'ansible', 'jenkins', 'gitlab ci', 'prometheus', 'grafana', 'linux', 'python', 'bash'],
            'full stack developer': ['javascript', 'react', 'node.js', 'python', 'sql', 'git', 'docker', 'aws', 'rest api', 'graphql'],
            'backend developer': ['python', 'java', 'go', 'sql', 'nosql', 'docker', 'kubernetes', 'aws', 'microservices', 'message queues'],
            'frontend developer': ['javascript', 'typescript', 'react', 'vue', 'html', 'css', 'webpack', 'jest', 'git', 'rest api'],
            'data engineer': ['python', 'sql', 'spark', 'kafka', 'airflow', 'aws', 'gcp', 'docker', 'kubernetes', 'etl'],
            'ml engineer': ['python', 'tensorflow', 'pytorch', 'sql', 'docker', 'kubernetes', 'aws', 'mlops', 'mlflow', 'kubeflow'],
        }

        skills = []
        for title, skill_names in job_skill_map.items():
            if title.lower() in job_title.lower():
                for skill_name in skill_names:
                    skill = self.search([('name', 'ilike', skill_name)], limit=1)
                    if skill:
                        skills.append(skill)
        return skills


class TechSkillCategory(models.Model):
    """Categories for Technical Skills"""
    _name = 'tech.skill.category'
    _description = 'Technical Skill Category'
    _order = 'sequence, name'

    name = fields.Char('Category Name', required=True, translate=True)
    code = fields.Char('Code', required=True)
    description = fields.Text('Description')
    sequence = fields.Integer('Sequence', default=10)
    icon = fields.Char('Icon', help='FontAwesome icon class')
    color = fields.Integer('Color Index', default=0)
    hex_color = fields.Char('Hex Color', default='#3498db')

    skill_ids = fields.One2many('tech.skill', 'category_id', 'Skills')
    skill_count = fields.Integer('Skill Count', compute='_compute_skill_count')

    # Category Type
    category_type = fields.Selection([
        ('core', 'Core Technologies'),
        ('frontend', 'Frontend'),
        ('backend', 'Backend'),
        ('devops', 'DevOps & Infrastructure'),
        ('data', 'Data & Analytics'),
        ('cloud', 'Cloud Platforms'),
        ('mobile', 'Mobile Development'),
        ('testing', 'Testing & QA'),
        ('security', 'Security'),
        ('soft', 'Soft Skills'),
        ('management', 'Management'),
        ('other', 'Other'),
    ], string='Category Type', default='core')

    @api.depends('skill_ids')
    def _compute_skill_count(self):
        for cat in self:
            cat.skill_count = len(cat.skill_ids)


class TechSkillAssessment(models.Model):
    """Skill Assessment Results for Applicants"""
    _name = 'tech.skill.assessment'
    _description = 'Technical Skill Assessment'
    _order = 'applicant_id, skill_id'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True, ondelete='cascade')
    skill_id = fields.Many2one('tech.skill', 'Skill', required=True, ondelete='cascade')
    assessed_by_id = fields.Many2one('hr.employee', 'Assessed By')
    assessment_date = fields.Date('Assessment Date', default=fields.Date.today)

    # Assessment Scores
    theoretical_score = fields.Float('Theoretical Score (0-100)', default=0)
    practical_score = fields.Float('Practical Score (0-100)', default=0)
    overall_score = fields.Float('Overall Score (0-100)', compute='_compute_overall_score', store=True)

    # Proficiency Level
    proficiency_level = fields.Selection([
        ('none', 'No Knowledge'),
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ], string='Proficiency Level', compute='_compute_proficiency', store=True)

    # Assessment Details
    assessment_method = fields.Selection([
        ('self', 'Self Assessment'),
        ('interview', 'Interview'),
        ('test', 'Technical Test'),
        ('code_review', 'Code Review'),
        ('project', 'Project Review'),
        ('certification', 'Certification'),
    ], string='Assessment Method', default='interview')

    notes = fields.Text('Assessment Notes')
    strengths = fields.Text('Strengths')
    weaknesses = fields.Text('Areas for Improvement')
    recommendation = fields.Selection([
        ('hire', 'Strong Hire'),
        ('lean_hire', 'Lean Hire'),
        ('neutral', 'Neutral'),
        ('lean_no', 'Lean No Hire'),
        ('no_hire', 'No Hire'),
    ], string='Recommendation')

    # Evidence
    evidence_url = fields.Char('Evidence URL')
    evidence_attachment_ids = fields.Many2many('ir.attachment', string='Evidence Documents')

    @api.depends('theoretical_score', 'practical_score')
    def _compute_overall_score(self):
        for record in self:
            record.overall_score = (record.theoretical_score * 0.4 + record.practical_score * 0.6)

    @api.depends('overall_score')
    def _compute_proficiency(self):
        for record in self:
            if record.overall_score >= 90:
                record.proficiency_level = 'expert'
            elif record.overall_score >= 75:
                record.proficiency_level = 'advanced'
            elif record.overall_score >= 60:
                record.proficiency_level = 'intermediate'
            elif record.overall_score >= 40:
                record.proficiency_level = 'beginner'
            else:
                record.proficiency_level = 'none'


class TechApplicantEducation(models.Model):
    """Education History for Applicants"""
    _name = 'tech.applicant.education'
    _description = 'Applicant Education'
    _order = 'start_date desc'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True, ondelete='cascade')
    institution = fields.Char('Institution', required=True)
    degree = fields.Char('Degree', required=True)
    field_of_study = fields.Char('Field of Study')
    degree_level = fields.Selection([
        ('high_school', 'High School'),
        ('diploma', 'Diploma'),
        ('bachelor', "Bachelor's Degree"),
        ('master', "Master's Degree"),
        ('phd', 'PhD'),
        ('other', 'Other'),
    ], string='Degree Level', required=True)
    start_date = fields.Date('Start Date')
    end_date = fields.Date('End Date')
    is_current = fields.Boolean('Currently Studying')
    grade = fields.Char('Grade/GPA')
    description = fields.Text('Description / Achievements')
    attachment_ids = fields.Many2many('ir.attachment', string='Certificates/Diplomas')


class TechApplicantExperience(models.Model):
    """Work Experience for Applicants"""
    _name = 'tech.applicant.experience'
    _description = 'Applicant Work Experience'
    _order = 'start_date desc'

    applicant_id = fields.Many2one('tech.applicant', 'Applicant', required=True, ondelete='cascade')
    company = fields.Char('Company', required=True)
    position = fields.Char('Position', required=True)
    location = fields.Char('Location')
    start_date = fields.Date('Start Date', required=True)
    end_date = fields.Date('End Date')
    is_current = fields.Boolean('Current Position')
    duration_months = fields.Integer('Duration (Months)', compute='_compute_duration', store=True)
    description = fields.Text('Description')
    technologies = fields.Text('Technologies Used')
    achievements = fields.Text('Key Achievements')
    team_size = fields.Integer('Team Size')
    role_type = fields.Selection([
        ('individual', 'Individual Contributor'),
        ('lead', 'Team Lead'),
        ('manager', 'Manager'),
        ('architect', 'Architect'),
        ('consultant', 'Consultant'),
    ], string='Role Type', default='individual')

    @api.depends('start_date', 'end_date', 'is_current')
    def _compute_duration(self):
        for exp in self:
            if exp.is_current:
                end = fields.Date.today()
            else:
                end = exp.end_date

            if exp.start_date and end:
                delta = end - exp.start_date
                exp.duration_months = round(delta.days / 30.44)
            else:
                exp.duration_months = 0