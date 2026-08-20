#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Seed Script for Tech Recruitment Portal
Populates the database with demo data after module installation
"""

import os
import sys
import logging
import time

# Add Odoo to path
sys.path.insert(0, '/usr/src/odoo')
sys.path.insert(0, '/mnt/extra-addons')

import odoo
from odoo.tools.config import config

# Configure logging
logging.basicConfig(level=logging.INFO)
_logger = logging.getLogger(__name__)

def wait_for_odoo():
    """Wait for Odoo to be ready"""
    max_retries = 30
    for i in range(max_retries):
        try:
            # Try to connect to Odoo XML-RPC
            import xmlrpc.client
            sock = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
            version = sock.version()
            _logger.info(f"Odoo version: {version}")
            return True
        except Exception as e:
            _logger.info(f"Waiting for Odoo... ({i+1}/{max_retries})")
            time.sleep(2)
    return False

def install_module_with_demo(db_name, module_name):
    """Install module with demo data"""
    try:
        import xmlrpc.client
        
        # Authenticate as admin
        sock_common = xmlrpc.client.ServerProxy(f'http://localhost:8069/xmlrpc/2/common')
        uid = sock_common.authenticate(db_name, 'admin', os.getenv('ODOO_ADMIN_PASSWORD'), {})
        
        if not uid:
            _logger.error("Authentication failed")
            return False
        
        _logger.info(f"Authenticated as admin (uid: {uid})")
        
        # Get object endpoint
        sock = xmlrpc.client.ServerProxy(f'http://localhost:8069/xmlrpc/2/object')
        
        # Check if module is already installed
        module_ids = sock.execute_kw(db_name, uid, os.getenv('ODOO_ADMIN_PASSWORD'),
            'ir.module.module', 'search', [[('name', '=', module_name), ('state', '=', 'installed')]])
        
        if module_ids:
            _logger.info(f"Module {module_name} already installed")
            return True
        
        # Search for the module ID by name (not yet installed)
        module_ids = sock.execute_kw(db_name, uid, os.getenv('ODOO_ADMIN_PASSWORD'),
            'ir.module.module', 'search', [[('name', '=', module_name)]])

        if not module_ids:
            _logger.error(f"Module {module_name} not found in available modules")
            return False

        _logger.info(f"Found module {module_name} with IDs: {module_ids}")

        # Install module with demo data
        _logger.info(f"Installing module {module_name} with demo data...")
        result = sock.execute_kw(db_name, uid, os.getenv('ODOO_ADMIN_PASSWORD'),
            'ir.module.module', 'button_immediate_install', [module_ids],
            {'context': {'demo': True}})
        
        _logger.info(f"Module installation result: {result}")
        return True
        
    except Exception as e:
        _logger.error(f"Error installing module: {e}")
        return False

def create_sample_data(db_name):
    """Create additional sample data if needed"""
    try:
        import xmlrpc.client
        
        sock_common = xmlrpc.client.ServerProxy(f'http://localhost:8069/xmlrpc/2/common')
        uid = sock_common.authenticate(db_name, 'admin', os.getenv('ODOO_ADMIN_PASSWORD'), {})
        
        if not uid:
            return False
        
        sock = xmlrpc.client.ServerProxy(f'http://localhost:8069/xmlrpc/2/object')
        
        # The demo data is already loaded via the module's demo XML files
        # This function can be extended for additional programmatic data creation
        
        _logger.info("Sample data creation completed")
        return True
        
    except Exception as e:
        _logger.error(f"Error creating sample data: {e}")
        return False

def main():
    """Main seed function"""
    _logger.info("Starting database seed process...")
    
    db_name = os.getenv('POSTGRES_DB', 'odoo')
    module_name = 'tech_recruitment'
    
    # Wait for Odoo to be ready
    if not wait_for_odoo():
        _logger.error("Odoo not ready after timeout")
        sys.exit(1)
    
    _logger.info("Odoo is ready!")
    
    # Install module with demo data
    if not install_module_with_demo(db_name, module_name):
        _logger.error("Failed to install module")
        sys.exit(1)
    
    # Create additional sample data
    if not create_sample_data(db_name):
        _logger.warning("Sample data creation had issues")
    
    _logger.info("Database seed completed successfully!")

if __name__ == '__main__':
    main()