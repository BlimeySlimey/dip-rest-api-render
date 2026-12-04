import re
from fastapi import APIRouter
from mcp_resources.converter_resources import common_password_file

router = APIRouter(prefix="", tags=["password_security"])


# --- Core conversion helpers -------------------------------------------------

#Executes
def check_password_policy(password: str) -> int:
    """
    Take the password and check the strength using the password policy

    Args:
        Password: A string with the user password

    Returns:
        Password int score from 0 to 5. 
    """
    
    score = 0
    
    
    # If the password meets one of the criteria, it will add the score. 1 = weakest 5 = strongest.
    if len(password) >= 10:
        score += 1
    if re.search(r"[A-Z]", password): 
        score += 1
    if re.search(r"[a-z]", password):
        score += 1  
    if re.search(r"[0-9]", password):
        score += 1  
    if re.search(r"[!@#$%^&*(),.?\":{}|<>/']", password):
        score += 1
    return score


def check_if_common(user_password: str) -> str:
    """
    Check to see if the user password is in the common password list. 

    Args:
        user_password: A string with the user password

    Returns:
        String indicating whether the password appears in the common passwords list or not. 
    """
    
    # File is the resource of the JSON common passwords file - try/excpt
    
    
    common_passwords = common_password_file()
    
    if common_passwords is None:
         return "unable to check common passwords." 
    
    password_list = common_passwords.splitlines() 
     
    if user_password in password_list:
        return "It is in the common passwords list."
    else:
        return "It is not in the common passwords list."


# --- FastAPI endpoints -------------------------------------------------------

@router.post("/check-password-strength")
def check_password_strength(password: str):
    """
    Check the strength of a password against the Regex password policy 
    
    Args:
        password: A string with the user password

    Returns:
        Password strength score from 0 to 5. 
    """
    return check_password_policy(password)
    # Take the user password

    # Check the password string against a regex pattern
    # Regex pattern include 10 minimum characters, special characters, digits,
     
# If the string passes the regex, returns strong otherwise weak

    


@router.post("/check-common-passwords")
def check_common_passwords(user_password: str):
    """
    HTTP endpoint: check password is in common passwords document

    Args:
        user_password: User input password  

    Returns:
        String indicating whether the password appears in the common passwords list or not. 
    """

    return check_if_common(user_password)
    # File is the resource of the JSON common passwords file
        # user_password = input("Enter your password: ")
        # if user_password in file:
         #   return(True)
        # else:
         #   return(False)




# --- Metadata for MCP tool registration ----
# Students can edit these sample tool entries or replace them entirely
# with tool definitions for their own assessment context.

TOOL_DEFINITIONS = [
    {
        "name": "password_strength",
        "description": "Check to see if the password is strong or weak",
        "func": check_password_strength,
        "tags": {"password", "strength"},
    },
    {
        "name": "common_passwords",
        "description": "Check to see if the password is in the common passwords list",
        "func": check_common_passwords,
        "tags": {"password", "common"},
    },
]
