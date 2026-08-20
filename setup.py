#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Part of Tech Recruitment Module. See LICENSE file for full copyright and licensing details.

from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# Read requirements
with open(os.path.join(this_directory, 'requirements.txt'), encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='tech-recruitment-portal',
    version='19.0.1.0.0',
    author='Tech Solutions Nepal Pvt. Ltd.',
    author_email='dev@techsolutionsnepal.com',
    description='Complete Recruitment Portal for Senior Developer & DevOps Engineer hiring',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/techsolutionsnepal/tech-recruitment',
    project_urls={
        'Bug Tracker': 'https://github.com/techsolutionsnepal/tech-recruitment/issues',
        'Documentation': 'https://github.com/techsolutionsnepal/tech-recruitment/wiki',
        'Source Code': 'https://github.com/techsolutionsnepal/tech-recruitment',
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Framework :: Odoo',
        'Framework :: Odoo :: 19.0',
        'Intended Audience :: Human Resources',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: GNU Lesser General Public License v3 (LGPLv3)',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.11',
        'Topic :: Office/Business :: Human Resources',
        'Topic :: Office/Business :: Financial',
    ],
    keywords='odoo recruitment hr ats devops hiring',
    packages=find_packages(where='addons'),
    package_dir={'': 'addons'},
    include_package_data=True,
    install_requires=requirements,
    extras_require={
        'dev': [
            'pytest>=7.4.0',
            'pytest-cov>=4.1.0',
            'flake8>=7.0.0',
            'black>=24.0.0',
            'isort>=5.13.0',
            'bandit>=1.7.0',
            'pre-commit>=3.6.0',
        ],
        'docs': [
            'sphinx>=7.0.0',
            'sphinx-rtd-theme>=1.3.0',
        ],
    },
    python_requires='>=3.11',
    zip_safe=False,
    entry_points={
        'odoo.addons': [
            'tech_recruitment = tech_recruitment',
        ],
    },
)