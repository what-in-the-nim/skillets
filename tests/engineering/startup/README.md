# Server
Run python3 server.py from the application directory. It prints the port and the status that a request to /docs would receive. Routes are registered when the module is imported.

Local installations use a .env file in the working directory. In containers the launcher exports settings to the process. An explicit process value overrides the file.

Flags follow ConfigParser boolean semantics. Invalid settings must fail startup.
