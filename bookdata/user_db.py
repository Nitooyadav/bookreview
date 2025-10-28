from bookreview import app, db, User
from tabulate import tabulate

def short_hash(h: str, keep_tail=6):
    """Show the algorithm and last few chars of the hashed password for clarity."""
    if not h:
        return ""
    algo = h.split(':')[0] if ':' in h else h[:10]
    tail = h[-keep_tail:]
    return f"{algo}...{tail}"

with app.app_context():
    users = User.query.all()
    if not users:
        print("No users found in the database.")
    else:
        rows = [(u.id, u.email, short_hash(u.password)) for u in users]
        print(tabulate(rows, headers=["ID", "Email", "Password (short)"], tablefmt="grid"))
