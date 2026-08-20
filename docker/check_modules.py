import xmlrpc.client
sock = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
uid = sock.authenticate('odoo', 'admin', 'root', {})
obj = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object')
modules = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search_read', [[['name', 'like', 'hr_recruitment']]], {'fields': ['name', 'state'], 'limit': 50})
for m in modules:
    print(f"{m['name']:45s} {m['state']}")
print("---hr_skills---")
modules2 = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search_read', [[['name', 'like', 'hr_skills']]], {'fields': ['name', 'state'], 'limit': 50})
for m in modules2:
    print(f"{m['name']:45s} {m['state']}")
print("---hr_referral---")
modules3 = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search_read', [[['name', 'like', 'hr_referral']]], {'fields': ['name', 'state'], 'limit': 50})
for m in modules3:
    print(f"{m['name']:45s} {m['state']}")
print("---mail_activity---")
modules4 = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search_read', [[['name', 'like', 'mail_activity']]], {'fields': ['name', 'state'], 'limit': 50})
for m in modules4:
    print(f"{m['name']:45s} {m['state']}")
print("---attachment_indexation---")
modules5 = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search_read', [[['name', 'like', 'attachment_indexation']]], {'fields': ['name', 'state'], 'limit': 50})
for m in modules5:
    print(f"{m['name']:45s} {m['state']}")
