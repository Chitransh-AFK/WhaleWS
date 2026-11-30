def UserInput():
    message = input("WhaleWS>")
    if message.lower()=='whalews --help' or message.lower()=="--help" or message.lower()=="-h" :
        print('''
WhaleWS 0.1 - run containers on a WhaleWS server

USAGE
  whale <command> [arguments] [options]

CONNECTION
  whale connect <server-ip>[:port]   Connect to a server (default port 8765)
  whale login --token <token>        Authenticate this session
  whale status                       Show connection, server and plan

CONTAINERS
  create <name>     Create and start a container
  list              List your containers
  start <name>      Start a stopped container
  stop <name>       Stop a running container
  restart <name>    Restart a container
  delete <name>     Remove a container
  logs <name>       Show recent logs
  stats <name>      Show CPU and RAM use

ACCOUNT
  plan [free|builder]   Show or change your plan

OTHER
  help [command]    Show help (same as --help)
  version           Show client and server version
  exit              Close the connection

OPTIONS (all commands)
  -h, --help        Show help for a command
  --json            Print raw JSON instead of formatted text

Run "whale <command> --help" for details on one command.
''')
        return ""

