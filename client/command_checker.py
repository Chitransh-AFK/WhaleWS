
Main_Commands= ["create","list","start","stop","restart","delete","logs","stats",
                "whale",
                "plan",
                "help","version","exit","-h","--help","--json"
                ]
Sub_Commands= {"connection":{"connect","login","status"}}


def validate_Command(command):
    tokens= command.split()

    if len(tokens)<2:
        if(tokens[0].lower == "list"):
            return {"isValid":True,"reason":"command in database"}
        return {"isValid": False,"reason":"command must have atleast one main command and a subcommand"}

    main_command = tokens[0].lower()
    sub_command=tokens[1].lower()
    if main_command in Main_Commands:
        return {"isValid": True,"reason": "command in database"}
    if sub_command in Sub_Commands:
        return {"isValid":True,"reason": "command in database"}

    else:
        return {"isValid":False,"reason":f"command not in database either {main_command} or {sub_command}"}
    

