import datetime
import logging

class AccessDeniedError(Exception):
    pass

allowed_roles = ["admin","user","guest"]
Users = {}
log_dict = {}
user_schema = {'name': str, 'age': lambda x: x > 0 }
report_schema = {'role': lambda r : r in allowed_roles}


def validate_input(schema):
    def decorator(function):
        def wrapper(name,age):
            if 'name' in schema:
                rule = schema['name']
                if not isinstance(name,rule):
                    raise TypeError('Name must be a string')
                elif callable(rule) and not rule(name):
                    raise ValueError("name failed validation")

            if 'age' in schema:
                rule = schema['age']
                if not isinstance(age,rule):
                    raise TypeError('Age must be an int')
                elif callable(rule) and not rule(age):
                    raise ValueError("age failed validation")
            
            result = function(name,age)
            return result
        return wrapper
    return decorator


def validate_report(schema):
    def decorator(function):
        def wrapper(role):
            if 'role' in schema:
                rule = schema['role']
                if callable(rule) and not rule(role):
                    raise AccessDeniedError(f"Role {role} cannot generate reports")
                result = function(role)
                return result
        return wrapper
    return decorator


def log_execution(function):
    def wrapper(*args,**kwargs):
        logger = logging.getLogger("decorator_logger")
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('Function name:%(funcName)s,  Informations:%(message)s, TimeStamp:%(asctime)s  ')
        file_handler = logging.FileHandler('Decorator_System.log')
        file_handler.setFormatter(formatter)
        if not logger.handlers: #This prevents duplicate handlers when you call decorated functions multiple times.
            logger.addHandler(file_handler)

        log_dict["Function: "] = function.__name__
        log_dict["Positional arguments: "] = args
        log_dict["Keyword arguments: "] = tuple(kwargs.items())
        log_dict['Execution timestamp: '] = f"{datetime.datetime.now()}"
        print(log_dict)

        result = function(*args,**kwargs)
        return result        
    return wrapper
        
        
        
def cache_result(function):
    cache = {}
    def wrapper(*args,**kwargs):
        key = (args,tuple(kwargs.items()))
        if key in cache:
            print("Returning cached result")
            return cache[key]
        result = function(*args,**kwargs)
        cache[key] = result
        return f"from cache: {result}"
        
    return wrapper
        
        
@log_execution
@cache_result
@validate_input(user_schema)
def register_user(name,age):
    Users[name] = age
    return f"User {name} registered successfully"

@log_execution
@cache_result
@validate_report(report_schema)
def generate_report(role):
    formatted = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"System usuage reported generated.\n Time:{formatted} \nUser: {role}"



name = str(input("Enter user name: "))
age = int(input("Enter user age: "))

register_user(name,age)

role = input("Enter user role: ")
generate_report(role)
