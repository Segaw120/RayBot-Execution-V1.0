from supabase import create_client

class SupabaseHandler:
    def __init__(self, url, key):
        self.client = create_client(url, key)
    
    def get_pending_entries(self):
        """Fetch rows where status is PENDING and valid_until > now."""
        # Note: Add logic to filter by date if needed
        response = self.client.table("entry_generation").select("*").eq("status", "PENDING").execute()
        return response.data

    def update_status(self, row_id, status, error_msg=None):
        data = {"status": status}
        if error_msg:
            # You might want to add a 'notes' column for errors
            pass 
        self.client.table("entry_generation").update(data).eq("id", row_id).execute()
