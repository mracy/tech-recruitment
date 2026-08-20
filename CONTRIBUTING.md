# Contributing to Tech Recruitment Portal

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Commit Messages](#commit-messages)
- [Pull Request Process](#pull-request-process)
- [Testing](#testing)
- [Documentation](#documentation)
- [Release Process](#release-process)

## 🤝 Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/). By participating, you agree to uphold this code.

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Docker & Docker Compose (for containerized development)
- Git
- Odoo 19.0 knowledge

### Fork & Clone

```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/YOUR_USERNAME/tech-recruitment.git
cd tech-recruitment

# Add upstream remote
git remote add upstream https://github.com/techsolutionsnepal/tech-recruitment.git
```

## 🛠️ Development Setup

### Option 1: Docker (Recommended)

```bash
# Generate SSL certificates
make generate-ssl

# Start development environment
make dev

# Access Odoo at http://localhost:8069
# Database: localhost:5432
# Redis: localhost:6379
```

### Option 2: Local Python Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Install pre-commit hooks
pre-commit install

# Configure Odoo
cp config/odoo.conf.local config/odoo.conf
# Edit config/odoo.conf with your database settings

# Run Odoo
odoo -c config/odoo.conf -d odoo -i tech_recruitment
```

### Database Setup

```bash
# Create database
createdb -U odoo odoo

# Or use Docker
docker-compose exec db createdb -U odoo odoo
```

## 📝 Coding Standards

### Python Style

We follow [PEP 8](https://pep8.org/) with these modifications:

- **Line length**: 120 characters (not 79)
- **Formatter**: [Black](https://black.readthedocs.io/) with `--line-length=120`
- **Import sorting**: [isort](https://pycqa.github.io/isort/) with `profile=black`
- **Type hints**: Encouraged for new code

### Odoo-Specific Guidelines

#### Models
```python
# Good: Clear field definitions with help text
class TechJob(models.Model):
    _name = 'tech.job'
    _description = 'Tech Job Position'
    
    name = fields.Char('Job Title', required=True, tracking=True,
        help="The title of the job position")
    
    salary_min = fields.Monetary('Min Salary', currency_field='currency_id',
        groups='hr_recruitment.group_hr_recruitment_user',
        help="Minimum annual salary offered")

# Good: Computed fields with proper dependencies
@api.depends('applicant_ids.stage_id')
def _compute_pipeline_stats(self):
    for job in self:
        # ... computation logic
```

#### Views
```xml
<!-- Good: Proper field widgets and groups -->
<field name="salary_min" groups="hr_recruitment.group_hr_recruitment_user"
    widget="monetary" options="{'currency_field': 'currency_id'}"/>

<!-- Good: Kanban with quick actions -->
<button type="button" class="btn btn-outline-primary" 
    name="action_schedule_interview">Schedule Interview</button>
```

#### Security
```csv
# Good: Proper access rights
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_tech_job_user,tech.job.user,model_tech_job,hr_recruitment.group_hr_recruitment_user,1,1,1,1
access_tech_job_interviewer,tech.job.interviewer,model_tech_job,hr_recruitment.group_hr_recruitment_interviewer,1,0,0,0
```

### JavaScript/TypeScript

- Use ES6+ features
- Follow Odoo's JavaScript coding guidelines
- Components should be modular and reusable

### SCSS/CSS

- Use BEM methodology for class naming
- Variables for colors, spacing, breakpoints
- Mobile-first responsive design

### XML

- 2-space indentation
- Consistent attribute ordering
- Meaningful `id` attributes
- Comments for complex logic

## 💬 Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Formatting, missing semicolons, etc.
- `refactor`: Code restructuring
- `perf`: Performance improvement
- `test`: Adding tests
- `chore`: Maintenance tasks
- `security`: Security fixes

### Examples

```
feat(job): add DevOps tools field to job positions

Add devops_tools, cloud_platforms, and infrastructure_scale fields
to tech.job model for better DevOps role definition.

Closes #123
```

```
fix(applicant): correct overall score calculation

The overall score was not properly weighting soft skills.
Fixed the weight distribution to match specification.

Fixes #456
```

```
docs(readme): update installation instructions

Add Docker-based development setup as primary method.
Remove outdated local installation steps.
```

## 🔄 Pull Request Process

### Before Submitting

1. **Sync with upstream**
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run tests locally**
   ```bash
   make test
   make lint
   ```

3. **Update documentation** if needed

4. **Check for security issues**
   ```bash
   bandit -r addons/tech_recruitment/
   ```

### PR Requirements

- [ ] Clear title following conventional commits
- [ ] Description explains what and why
- [ ] Linked to issue (if applicable)
- [ ] Tests pass
- [ ] Linting passes
- [ ] No merge conflicts
- [ ] Documentation updated
- [ ] Changelog entry added (for features/fixes)

### Review Process

1. Automated checks must pass (CI/CD)
2. At least 1 approval from maintainer
3. Security review for sensitive changes
4. Documentation review for user-facing changes

## 🧪 Testing

### Unit Tests

```bash
# Run all tests
make test

# Run specific test
docker-compose exec odoo python -m pytest tests/test_job_model.py -v

# Run with coverage
docker-compose exec odoo pytest --cov=tech_recruitment tests/
```

### Test Structure

```
tests/
├── test_job_model.py
├── test_applicant_model.py
├── test_stage_model.py
├── test_skill_model.py
├── test_interview_flow.py
├── test_talent_pool.py
├── test_reports.py
└── test_wizards.py
```

### Writing Tests

```python
# Good: Test with proper setup/teardown
class TestTechJob(TestCase):
    def setUp(self):
        self.job = self.env['tech.job'].create({
            'name': 'Test Position',
            'department_id': self.env.ref('hr.department_it').id,
        })
    
    def test_create_standard_stages(self):
        self.job.action_open()
        stages = self.job.stage_ids
        self.assertEqual(len(stages), 14)
        self.assertTrue(any(s.hired_stage for s in stages))
```

### Integration Tests

```bash
# Run integration tests
docker-compose exec odoo pytest tests/integration/ -v
```

## 📚 Documentation

### Types of Documentation

1. **Code Comments** - Inline for complex logic
2. **Docstrings** - For all public methods/classes
3. **README** - Project overview and quick start
4. **Technical Docs** - Architecture, API, data models
5. **User Guide** - End-user documentation
6. **Changelog** - Version history

### Documentation Standards

- Use Markdown for all docs
- Keep README concise (< 500 lines)
- Update docs with code changes
- Include examples for APIs
- Document configuration options

## 🚀 Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):
- `MAJOR.MINOR.PATCH` (e.g., 19.0.1.0.0)
- Odoo version prefix (19.0)
- Module version suffix

### Release Steps

1. **Prepare release branch**
   ```bash
   git checkout -b release/19.0.2.0.0
   ```

2. **Update version files**
   - `__manifest__.py`: `version`
   - `CHANGELOG.md`: Add release notes

3. **Run full test suite**
   ```bash
   make test
   make lint
   ```

4. **Create PR and merge**

5. **Tag release**
   ```bash
   git tag -a 19.0.2.0.0 -m "Release 19.0.2.0.0"
   git push origin 19.0.2.0.0
   ```

6. **GitHub Actions builds and publishes Docker image**

7. **Deploy to staging for verification**

8. **Deploy to production**

## 🐛 Reporting Issues

### Bug Reports

Include:
- Odoo version
- Module version
- Steps to reproduce
- Expected vs actual behavior
- Screenshots/logs
- Environment details

### Feature Requests

Include:
- Use case description
- Proposed solution
- Alternative solutions considered
- Impact assessment

## 📞 Getting Help

- **Documentation**: Check README and docs/
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Security**: security@techsolutionsnepal.com
- **Email**: dev@techsolutionsnepal.com

## 🏷️ Labels

We use these labels for issues/PRs:

- `bug` - Something isn't working
- `enhancement` - New feature or improvement
- `documentation` - Documentation updates
- `good first issue` - Good for newcomers
- `help wanted` - Extra attention needed
- `security` - Security related
- `breaking change` - Breaking API changes
- `wip` - Work in progress

---

Thank you for contributing to Tech Recruitment Portal! 🎉