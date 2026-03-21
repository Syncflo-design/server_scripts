import frappe 


@frappe.whitelist()
def get_sales_reps(pos_profile):
    print()
    pos_users=frappe.get_all("POS Profile User",filters={'parent': pos_profile},fields=['user'])
    for user in pos_users:
        user['user']=frappe.db.get_value("User",user['user'],'full_name')
    print(pos_users)
    return pos_users
