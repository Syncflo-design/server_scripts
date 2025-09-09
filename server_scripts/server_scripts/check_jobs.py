from frappe.utils.background_jobs import get_jobs

def is_job_running():
    jobs = get_jobs()
    for job in jobs.get("default", {}).get("active", []):
        if job.kwargs.get("job_name") == "my_unique_job_name":
            return True
    return False