# Changelog

All notable changes to the Tech Recruitment Portal will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [19.0.1.0.0] - 2024-01-15

### Added
- **Core Recruitment Module** - Complete ATS for tech hiring
- **Tech Job Model** - Extended job positions with DevOps-specific fields
  - Workplace type (On-site/Hybrid/Remote)
  - Experience levels (Entry/Mid/Senior/Lead)
  - Salary ranges with currency support
  - DevOps tools, cloud platforms, infrastructure scale
  - Technical skill requirements with proficiency levels
- **Tech Applicant Model** - Comprehensive candidate profiles
  - Education history with degree levels
  - Work experience with technologies and achievements
  - Technical skills with assessment scores
  - DevOps experience, cloud certifications, infrastructure tools
  - Enterprise/ERP/CRM experience tracking
  - Automation and workflow management experience
  - Overall fit scoring (Technical 40%, Communication 20%, Problem Solving 25%, Culture Fit 15%)
- **Recruitment Stages** - 14 pre-configured stages
  - Applied → CV Screening → Technical Assessment → Phone Screen
  - Technical Interview → System Design → DevOps Practical
  - Culture Fit → Final Evaluation → Offer Extended → Offer Accepted
  - Hired / Rejected / Withdrawn
  - Stage automation (auto-advance, SLA, notifications)
- **Technical Skills Library** - 50+ pre-configured skills
  - Categories: Programming, Frameworks, Databases, Cloud, DevOps, Tools, Methodologies, Soft Skills
  - Demand levels (Low/Medium/High/Critical)
  - Certification tracking
  - Visual indicators with colors and icons
- **Interview Management** - Structured interview process
  - Interview templates with sections and scoring guides
  - Question bank with categories and difficulty levels
  - Multi-interviewer feedback with consensus requirements
  - Calendar integration with meeting links
  - Automated reminders (24h, 1h before)
- **Talent Pools** - Candidate database management
  - Role-specific, skill-specific, alumni, referral pools
  - Engagement tracking with frequency settings
  - Analytics dashboard per pool
  - Auto-add rejected/referred candidates
- **Reporting & Analytics** - 4 analytical views
  - Recruitment Pipeline (funnel visualization)
  - Hiring Metrics (time-to-hire, conversion rates)
  - Source Effectiveness (channel ROI)
  - Interview Analytics (interviewer calibration)
- **Security** - Role-based access control
  - Recruiter, Interviewer, Manager permissions
  - Record rules for data isolation
  - Field-level security for salary info
- **Demo Data** - Comprehensive sample data
  - Senior Developer & DevOps Engineer position (Kathmandu)
  - 3 sample applicants with varying experience
  - Complete skill matrix for DevOps roles
  - Interview templates and questions
  - Talent pool with members

### Changed
- N/A (Initial release)

### Deprecated
- N/A

### Removed
- N/A

### Fixed
- N/A

### Security
- Implemented proper record rules for multi-company environments
- Salary fields restricted to HR/Recruitment managers
- Interview feedback only visible to interviewers and hiring managers
- Talent pool access limited to owners and recruiters

---

## Upcoming Features (Roadmap)

### [19.0.2.0.0] - Planned
- **AI-Powered Screening** - Resume parsing and skill extraction
- **Video Interview Integration** - Zoom/Teams/Meet native integration
- **Assessment Platform** - Built-in coding challenges with auto-grading
- **Mobile App** - Recruiter mobile application
- **Advanced Analytics** - Predictive hiring analytics

### [19.0.3.0.0] - Planned
- **Candidate Portal** - Self-service application tracking
- **Referral Gamification** - Leaderboards and rewards
- **Diversity Analytics** - EEOC compliance reporting
- **Integration Marketplace** - LinkedIn, GitHub, Stack Overflow
- **Workflow Automation** - Custom recruitment workflows

---

## Migration Guide

### From Custom Recruitment Solutions
1. Export existing data (jobs, candidates, stages)
2. Map fields to Tech Recruitment models
3. Import using Odoo's data import tools
4. Configure stages to match your process
5. Set up skill library for your tech stack
6. Train team on new interview templates

### Database Migration
```bash
# Backup existing database
pg_dump -U odoo -d odoo > backup_before_migration.sql

# Run migration
odoo -d odoo -u tech_recruitment --stop-after-init

# Verify data integrity
odoo -d odoo --test-enable -i tech_recruitment --stop-after-init
```

---

## Support

For issues and feature requests, please use the GitHub issue tracker.
For security issues, email security@techsolutionsnepal.com