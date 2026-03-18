# Local Syslog Ingestion Directory

If you plan to bypass the `psutil` OS metric ingestion and explicitly analyze raw UNIX syslogs, Windows Event logs, or application logs, drop them in this directory!

You can update `backend/log_generator.py` to open and `tail` files residing in this folder instead of executing `psutil` polls.

**Note:** The `.gitignore` is configured to ignore any `.log` files in this directory to prevent accidental massive log uploads to GitHub.
