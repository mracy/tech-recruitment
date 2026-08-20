import xmlrpc.client
sock = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
uid = sock.authenticate('odoo', 'admin', 'root', {})
obj = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object')
# Update the module list to pick up manifest changes
result = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'update_list', [])
print(f"Module list updated: {result}")
# Verify tech_recruitment is still found
ids = obj.execute_kw('odoo', uid, 'root', 'ir.module.module', 'search', [[['name', '=', 'tech_recruitment']]])
print(f"tech_recruitment IDs: {ids}")
