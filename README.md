# Tech Recruitment Portal - Odoo 19.0 Module

A comprehensive recruitment management module for Odoo 19.0, specifically designed for hiring **Senior Developer & DevOps Engineers** in Kathmandu, Nepal.

## 🎯 Features

### Core Recruitment Management
- **Job Position Management** - Create and manage tech job positions with detailed requirements
- **Applicant Tracking System (ATS)** - Full candidate lifecycle management
- **Kanban Pipeline** - Visual recruitment pipeline with drag-and-drop
- **Multi-stage Workflow** - Configurable recruitment stages (Screening → Assessment → Interview → Offer → Hired)

### Technical Assessment
- **Skill Management** - 50+ pre-configured technical skills across categories
- **Structured Interviews** - Interview templates with scoring guidelines
- **Technical Assessments** - Coding challenges, system design, DevOps practicals
- **Automated Scoring** - Weighted evaluation system (Technical 40%, Communication 20%, Problem Solving 25%, Culture Fit 15%)

### DevOps-Specific Features
- **DevOps Skill Matrix** - Docker, Kubernetes, Terraform, Ansible, CI/CD, Cloud platforms
- **Infrastructure Assessment** - Practical DevOps evaluation templates
- **Cloud Certification Tracking** - AWS, GCP, Azure certifications
- **System Design Evaluation** - Architecture and scalability assessment

### Talent Management
- **Talent Pools** - Build candidate databases for future roles
- **Referral Program** - Employee referral tracking with bonuses
- **Engagement Tracking** - Automated candidate nurturing campaigns
- **Source Analytics** - Channel effectiveness reporting

### Reporting & Analytics
- **Pipeline Reports** - Real-time funnel visualization
- **Hiring Metrics** - Time-to-hire, conversion rates, interview efficiency
- **Source Effectiveness** - ROI on recruitment channels
- **Interview Analytics** - Interviewer calibration and quality metrics

### Integration
- **Email Templates** - Automated communication at each stage
- **Calendar Integration** - Interview scheduling with calendar invites
- **Document Management** - CV, portfolio, certificate storage
- **HR Module Integration** - Seamless employee onboarding

## 📋 Job Position: Senior Developer & DevOps Engineer

### Key Responsibilities Covered
1. **Design, develop, and maintain scalable applications** based on business requirements
2. **Analyze business processes** and transform them into effective digital solutions
3. **Design and manage databases**, system architecture, and application workflows
4. **Manage DevOps activities** including CI/CD pipelines, deployments, server administration, and AWS cloud infrastructure
5. **Customize and enhance applications** based on client and organizational requirements
6. **Integrate third-party systems**, APIs, and external platforms
7. **Lead and mentor development team members** through code reviews, task allocation, and technical guidance
8. **Troubleshoot technical issues** and optimize application performance
9. **Collaborate with stakeholders** to deliver high-quality software solutions
10. **Drive continuous improvement** in development processes and technology practices

### Requirements Implemented
- ✅ Bachelor's Degree in Computer Science, Information Technology, Software Engineering, or related field
- ✅ Minimum 4+ years of experience in software development and system implementation
- ✅ Strong experience with application development, database management, and system architecture
- ✅ Hands-on experience with AWS, CI/CD pipelines, Linux servers, Git, and DevOps practices
- ✅ Experience in application customization, system integrations, and cloud-based deployments
- ✅ Strong analytical, problem-solving, and leadership skills

### Preferred Qualifications
- ✅ Experience building and deploying complete software products from concept to production
- ✅ Experience with ERP/CRM customization and enterprise applications (Odoo experience highlighted)
- ✅ Experience developing automation tools and workflow management systems

## 🏗️ Architecture

### Models
```
tech.job                 # Extended job positions with tech-specific fields
tech.applicant           # Extended applicants with skills, assessments, experience
tech.stage               # Recruitment stages with automation rules
tech.skill               # Technical skills library (50+ skills)
tech.skill.category      # Skill categorization
tech.interview           # Interview management
tech.interview.feedback  # Structured interview feedback
tech.talent.pool         # Candidate talent pools
tech.recruitment.pipeline.report    # Pipeline analytics view
tech.hiring.metrics.report          # Hiring metrics view
tech.source.effectiveness.report    # Source ROI view
tech.interview.analytics.report     # Interview quality view
```

### Views
- **Kanban** - Pipeline visualization with quick actions
- **List** - Filterable, sortable data grids
- **Form** - Detailed records with notebooks/tabs
- **Graph/Pivot** - Analytics dashboards
- **Calendar** - Interview scheduling
- **Dashboard** - Executive recruitment dashboard

### Security
- **Role-based Access** - Recruiter, Interviewer, Manager permissions
- **Record Rules** - Data isolation by company/department
- **Field-level Security** - Salary info restricted to HR/Managers

## 🚀 Installation

### Prerequisites
- Odoo 19.0
- PostgreSQL 14+
- Python 3.11+

### Dependencies
```python
depends = [
    'hr',
    'hr_recruitment',
    'hr_recruitment_skills',
    'hr_recruitment_talent_pool',
    'calendar',
    'utm',
    'attachment_indexation',
    'web_tour',
    'digest',
    'hr_skills',
    'hr_referral',
    'mail',
    'mail_activity_plan',
]
```

### Install Module
1. Copy `tech_recruitment` to your Odoo addons path
2. Update Apps List (Developer mode → Apps → Update Apps List)
3. Search for "Tech Recruitment Portal"
4. Click Install

## 🐳 Docker Deployment

```yaml
# docker-compose.yml included
services:
  db: postgres:16
  odoo: custom odoo:19.0 with tech_recruitment
  redis: redis:7-alpine (host port 6380)
  nginx: nginx:alpine (reverse proxy + Swagger UI)
```

### Quick Start
```bash
# Start all services
docker compose up -d

# Stop all services
docker compose down

# Rebuild after code changes
docker compose up -d --build
```

### Access URLs

| Service | URL | Port |
|---------|-----|------|
| **Frontend (via Nginx)** | http://localhost | 80 (`NGINX_HTTP_PORT`) |
| **Frontend (direct Odoo)** | http://localhost:8069 | 8069 (`ODOO_HTTP_PORT`) |
| **Longpolling** | http://localhost:8072 | 8072 (`ODOO_LONGPOLLING_PORT`) |
| **Swagger UI / API Docs** | http://localhost/api-docs/ | 80 (via Nginx) |
| **PostgreSQL** | localhost:5432 | 5432 |
| **Redis** | localhost:6380 | 6380 (maps to container 6379) |

> **Note:** Redis host port is mapped to `6380` to avoid conflicts with locally installed Redis. Inside the Docker network, Redis is still reachable at `redis:6379`.

## ⚙️ Configuration

### Environment Variables
Copy `.env.example` to `.env` and update values:
```bash
cp .env.example .env
```

Key variables (see `.env.example` for full list):
```bash
# Database
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_USER=odoo
POSTGRES_PASSWORD=odoo
POSTGRES_DB=odoo

# Odoo
ODOO_ADMIN_PASSWORD=admin123
ODOO_HTTP_PORT=8069
ODOO_LONGPOLLING_PORT=8072

# Nginx
NGINX_HTTP_PORT=80
NGINX_HTTPS_PORT=443

# Redis (host port 6380 maps to container 6379)
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Initial Setup
1. Configure email server (Settings → Technical → Email → Outgoing Mail Servers)
2. Set up UTM sources/mediums for tracking
3. Create interview templates for your process
4. Configure talent pools for your hiring needs
5. Set up email templates for each stage

## 📊 Demo Data

The module includes comprehensive demo data:
- **1 Job Position**: Senior Developer & DevOps Engineer (Kathmandu)
- **3 Sample Applicants** with varying experience levels
- **50+ Technical Skills** across 9 categories
- **14 Recruitment Stages** (Applied → Hired/Rejected)
- **5 Interview Templates** with questions
- **1 Talent Pool** with members
- **Sample Interview Questions** for technical/behavioral assessment

## 🎨 Customization

### Adding New Skills
```xml
<record id="skill_new_tech" model="tech.skill">
    <field name="name">New Technology</field>
    <field name="code">NEW</field>
    <field name="category_id" ref="tech_skill_cat_programming"/>
    <field name="skill_type">programming</field>
    <field name="demand_level">high</field>
</record>
```

### Custom Stage
```xml
<record id="stage_custom" model="tech.stage">
    <field name="name">Custom Stage</field>
    <field name="sequence">5</field>
    <field name="stage_type">interview</field>
    <field name="interviewer_role">tech_lead</field>
    <field name="min_interviewers">2</field>
</record>
```

### Email Templates
Create templates in Settings → Technical → Email → Templates with model `tech.applicant` or `tech.interview`

## 🔧 Development

### Project Structure
```
tech_recruitment/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── tech_job.py
│   ├── tech_applicant.py
│   ├── tech_stage.py
│   ├── tech_skill.py
│   ├── tech_interview.py
│   └── tech_talent_pool.py
├── wizard/
│   ├── __init__.py
│   ├── tech_interview_schedule_wizard.py
│   └── tech_applicant_evaluation_wizard.py
├── reports/
│   ├── __init__.py
│   ├── tech_recruitment_report_models.py
│   ├── tech_recruitment_reports.xml
│   └── tech_recruitment_report_templates.xml
├── views/
│   ├── tech_job_views.xml
│   ├── tech_applicant_views.xml
│   ├── tech_skill_views.xml
│   ├── tech_department_views.xml
│   ├── tech_recruitment_menu.xml
│   └── wizard/*.xml
├── security/
│   ├── ir.model.access.csv
│   └── tech_recruitment_security.xml
├── data/
│   ├── tech_recruitment_data.xml
│   └── tech_recruitment_demo.xml
└── static/
    ├── src/
    │   ├── scss/tech_recruitment.scss
    │   ├── js/tech_recruitment_dashboard.js
    │   ├── js/tech_kanban_renderer.js
    │   └── xml/tech_recruitment_templates.xml
    └── description/
        ├── icon.png
        └── banner.png
```

### Running Tests
```bash
# Unit tests
odoo --test-enable -d test_db -i tech_recruitment --stop-after-init

# With coverage
pytest --cov=tech_recruitment tests/
```

## 📈 Key Metrics Tracked

| Metric | Description |
|--------|-------------|
| Time to Fill | Days from job posting to offer acceptance |
| Time to Hire | Days from application to hire |
| Conversion Rate | Applications → Hired percentage |
| Source ROI | Cost per hire by channel |
| Interview Efficiency | Interviews per hire |
| Candidate Quality | Average assessment scores |
| Pipeline Velocity | Stage transition speed |
| Diversity Metrics | Gender, location, background distribution |

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

LGPL-3.0 - See LICENSE file for details.

## 🏢 Company

**Tech Solutions Nepal Pvt. Ltd.**
- Location: Kathmandu, Nepal
- Email: hr@techsolutionsnepal.com
- Website: https://techsolutionsnepal.com

## 🙏 Acknowledgments

- Built on Odoo 19.0 framework
- Inspired by modern recruitment practices
- Icons from Font Awesome
- Charts from Chart.js

## 📖 API Documentation (Swagger)

The project includes an OpenAPI 3.0 specification served via Swagger UI.

- **Swagger UI:** http://localhost/api-docs/
- **OpenAPI Spec:** http://localhost/api-docs/openapi.yaml

The API documentation covers all Tech Recruitment models:
- `tech.job` — Job position management
- `tech.applicant` — Applicant tracking
- `tech.interview` — Interview scheduling and feedback
- `tech.skill` — Technical skills library
- `tech.stage` — Recruitment pipeline stages
- `tech.talent.pool` — Talent pool management

### Authentication
All API calls use Odoo's JSON-RPC 2.0 endpoint at `/jsonrpc`. Pass credentials
via the `common.authenticate` service to get a UID, then use `object.execute_kw`
with the UID and password/API key for all subsequent calls.

---

**Version**: 19.0.1.0.0  
**Last Updated**: 2025  
**Odoo Version**: 19.0