import xmlrpc.client
sock = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
uid = sock.authenticate('odoo', 'admin', 'root', {})
obj = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object')
deps = ['hr', 'hr_recruitment', 'hr_recruitment_skills', 'calendar', 'utm',
        'attachment_indexation', 'web_tour', 'digest', 'hr_skills', 'mail',
        'hr_recruitment_talent_pool', 'hr_referral', 'mail_activity_plan']
for name in deps:
    ids = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search', [[['name', '=', name]]])
    status = 'FOUND' if ids else 'MISSING'
    print(f"{name:40s} {status}")
