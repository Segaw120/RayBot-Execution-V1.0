import time
from bridge.db import SupabaseHandler
from bridge.executor import MT5Executor
from config import *

def main():
    db = SupabaseHandler(SUPABASE_URL, SUPABASE_KEY)
    executor = MT5Executor(MT5_LOGIN, MT5_PASSWORD, MT5_SERVER)
    
    if not executor.connect():
        return

    print("Starting Bridge Loop...")
    while True:
        try:
            pending = db.get_pending_entries()
            for signal in pending:
                print(f"Processing signal: {signal['id']}")
                success = executor.place_order(signal)
                
                new_status = "LABELED" if success else "CANCELLED" # or 'FAILED'
                db.update_status(signal['id'], new_status)
                
        except Exception as e:
            print(f"Error in loop: {e}")
        
        time.sleep(10) # Poll every 10 seconds

if __name__ == "__main__":
    main()
